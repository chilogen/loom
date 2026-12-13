"""Synchronize framework snags through versioned GitHub issue markers."""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import re
import unicodedata

import loom
from snag_gh import (
    LABEL,
    clean_title,
    die_gh,
    gh,
    handoff,
    is_uuid4,
    issue_location,
    mark,
    marker,
    snag_uuid,
    upstream_github,
)
from snag_sync import receive, released, track, trailers, upgraded


def search(repo, query):
    q = f"repo:{repo} label:{LABEL} is:issue {query}".strip()
    data = gh("api", "-X", "GET", "search/issues", "-f", f"q={q}", "-f", "per_page=20")
    return list(data.get("items", []))[:20]


def ensure_label(repo):
    try:
        gh("label", "create", LABEL, "-R", repo, "--force",
           "--description", "Framework snag synchronized by Loom", "--color", "5319e7")
    except RuntimeError:
        pass


def exact(repo, key):
    return [x for x in search(repo, f'"loomsource_{key}" in:body') if marker(x.get("body", "")).get("source_key") == key]


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.sub(r"[^\w]+", " ", text, flags=re.UNICODE).split())


def tokens(text):
    out = {w for w in normalized(text).split() if len(w) >= 2}
    if len(out) <= 1:
        compact = normalized(text).replace(" ", "")
        out |= {compact[i:i + 2] for i in range(max(0, len(compact) - 1))}
    return out


def score(a, b):
    ratio = difflib.SequenceMatcher(None, normalized(a), normalized(b)).ratio()
    ta, tb = tokens(a), tokens(b)
    shared = len(ta & tb)
    jac = shared / len(ta | tb) if ta | tb else 0
    return max(ratio, jac), jac, shared


def body_summary(doc) -> str:
    parts = []
    for anchor in ("need", "gap"):
        block = doc.block(anchor)
        if block:
            text = loom.strip_comments("\n".join(doc.body.splitlines()[block.start + 1:block.end])).strip()
            if text:
                parts.append(text)
    return " ".join(parts)


def candidates(repo, title, body_text=""):
    title_words = sorted(tokens(title), key=lambda x: (-len(x), x))
    body_words = [w for w in sorted(tokens(body_text), key=lambda x: (-len(x), x)) if w not in title_words]
    queries = [f'"{title}" in:title']
    if body_words:
        queries += [f"{w} in:title" for w in title_words[:2]]
        queries.append(f"{body_words[0]} in:body")
    else:
        queries += [f"{w} in:title" for w in title_words[:3]]
    merged = {}
    for query in queries[:4]:
        for item in search(repo, f"is:open {query}"):
            if item.get("state") == "open" and not item.get("pull_request"):
                merged[item.get("html_url") or item.get("url")] = item
    ranked = []
    for item in merged.values():
        title_val, jac, shared = score(title, item.get("title", ""))
        body_jac, body_shared = 0.0, 0
        if body_text and item.get("body"):
            _, body_jac, body_shared = score(body_text, item.get("body", ""))
        combined = max(title_val, 0.70 * title_val + 0.30 * body_jac)
        if (combined >= .55 and (shared >= 1 or combined >= .72)) or (body_jac >= .35 and body_shared >= 3):
            ranked.append((combined, item,
                           f"title={title_val:.3f}, body={body_jac:.3f}, jaccard={jac:.3f}, shared={shared}"))
    return sorted(ranked, key=lambda x: (-x[0], int(x[1].get("number", 0))))[:10]


def finish_sent(reg, d, url):
    mark(reg, d.id, {"status": "sent", "direction": "reported", "issue_url": url,
                     "sent_to": url, "send_phase": "received"})
    print(f"{d.id} → {url}")


def validate_link(repo, url, snag_id="", status="", phase=""):
    got_repo, n = issue_location(url)
    if got_repo.lower() != repo.lower():
        loom.die(f"{url} is not in {repo}")
    try:
        issue = gh("api", f"repos/{repo}/issues/{n}")
    except RuntimeError as e:
        die_gh("link lookup", e, snag_id=snag_id, status=status, phase=phase)
    labels = {x.get("name") for x in issue.get("labels", [])}
    if issue.get("pull_request") or LABEL not in labels or not marker(issue.get("body", "")):
        loom.die(f"{url} is not an attachable {LABEL} issue")
    return issue


def send(reg, id_, link="", force_create=False):
    reg.ledger.refresh()
    pl = loom.Pipeline(reg)
    d = pl.get(id_)
    if d.kind != "snag" or d.status not in ("open", "sending"):
        loom.die(f"{d.id} is {d.status}; only open or sending snags can be handed over")
    repo = upstream_github(reg)
    if not repo:
        loom.die("can't find upstream Loom's GitHub repository (check loom.lock)")
    key = snag_uuid(d)
    if d.status == "open":
        if problems := [p for p in pl.entry_problems(d, "sending") if "source_key" not in p]:
            loom.die(f"{d.id} can't be handed upstream yet:\n" + "\n".join("  - " + p for p in problems))
        mark(reg, d.id, {"status": "sending", "direction": "reported",
                         "source_key": key, "send_phase": "prepared"})
        d = loom.Pipeline(reg).get(id_)
    key = str(d.meta.get("source_key") or key)
    if not is_uuid4(key):
        loom.die(f"{d.id} has non-UUID source_key {key!r}; expected UUIDv4")
    phase = str(d.meta.get("send_phase") or "")
    try:
        matches = exact(repo, key)
    except RuntimeError as e:
        die_gh("exact UUID lookup", e, snag_id=d.id, status=d.status, phase=phase)
    if len(matches) > 1:
        loom.die("protocol conflict: several issues carry the same UUID marker; a human must merge duplicates")
    if matches:
        return finish_sent(reg, d, matches[0]["html_url"])
    if phase == "dispatched":
        loom.die(f"create result is still uncertain for {d.id}: search has not indexed UUID {key}; "
                 f"retry `./loom snag send {d.id}` later and do not create again, or link with `--link <issue-url>`")
    if link:
        return finish_sent(reg, d, validate_link(repo, link, snag_id=d.id, status=d.status, phase=phase)["html_url"])
    title = clean_title(str(d.meta.get("title", "")))
    try:
        ranked = candidates(repo, title, body_summary(d))
    except RuntimeError as e:
        die_gh("duplicate candidate search", e, snag_id=d.id, status=d.status, phase=phase)
    if ranked and not force_create:
        lines = ["possible existing snag issues; nothing was created or linked:"]
        lines += [f"  #{x.get('number')} {x.get('html_url')} {x.get('title')} score {why}" for _, x, why in ranked]
        loom.die("\n".join(lines) + f"\nuse `./loom snag send {d.id} --link <url>`, or `--create` to explicitly create a distinct issue")
    mark(reg, d.id, {"send_phase": "dispatched", "dispatched_at": dt.datetime.now(dt.timezone.utc).isoformat()})
    d = loom.Pipeline(reg).get(id_)
    ensure_label(repo)
    try:
        result = gh("issue", "create", "-R", repo, "--label", LABEL, "--title",
                    title, "--body-file", "-", input_text=handoff(reg, d))
    except RuntimeError as e:
        die_gh("issue create", e, snag_id=d.id, status="sending", phase="dispatched")
    finish_sent(reg, d, str(result).strip().splitlines()[-1])


COMMANDS = {
    "receive": receive,
    "track": track,
    "trailers": trailers,
    "released": released,
    "upgraded": upgraded,
}


def main():
    parser = argparse.ArgumentParser(
        prog="loom snag",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Synchronize framework snags (SNAG-<uuid4>) with upstream Loom GitHub issues.",
        epilog=(
            "Prerequisites:\n"
            "  - GitHub CLI (`gh`) installed and authenticated (`gh auth login`).\n"
            "  - Upstream Loom GitHub repository configured in `loom.lock`.\n\n"
            "Run `./loom snag send -h` for sending, deduplication, and recovery details."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser(
        "send",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        help="hand a local snag upstream as a GitHub issue (idempotent by UUIDv4)",
        description=(
            "Hand a local framework snag (SNAG-<uuid4>) upstream to Loom's GitHub repository.\n"
            "Each snag's UUIDv4 is written into the issue body marker (`<!-- loom-snag:v1 -->`)\n"
            "for exact idempotent retries; upstream issue titles never carry a SNAG-* prefix."
        ),
        epilog=(
            "Workflow & recovery:\n"
            "  1. Exact UUID lookup recovers an already-created issue without creating a duplicate.\n"
            "  2. Cross-user search checks open `loom:snag` issues by title and body keywords.\n"
            "     If candidates are found, nothing is created — choose `--link <url>` or `--create`.\n"
            "  3. If creation fails ambiguously (`sending/dispatched`), retry `./loom snag send <ID>`\n"
            "     to recover by UUID, or attach an existing issue with `--link <url>`."
        ),
    )
    p.add_argument("id", help="local snag ID (SNAG-<uuid4>)")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--link", metavar="URL", help="link this snag to an existing upstream loom:snag issue URL")
    group.add_argument("--create", action="store_true", help="explicitly create a new issue after reviewing candidates")
    sub.add_parser("receive", help="import open/updated upstream loom:snag issues into this ledger")
    sub.add_parser("track", help="hook: mark received snags as tracking when derived work is created")
    sub.add_parser("trailers", help="hook: emit Loom-Fixes-Snag commit trailers on landing")
    sub.add_parser("released", help="hook: publish fixed outcomes on upstream issues for a release")
    sub.add_parser("upgraded", help="hook: verify upstream fixed commits against the locked engine")
    a = parser.parse_args()
    reg = loom.project()
    try:
        if a.command == "send":
            send(reg, a.id, a.link or "", a.create)
        else:
            COMMANDS[a.command](reg)
    except RuntimeError as e:
        die_gh(a.command, e)


if __name__ == "__main__":
    main()
