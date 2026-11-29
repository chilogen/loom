"""Synchronize framework snags through versioned GitHub issue markers."""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import re
import shutil
import subprocess
import unicodedata
import urllib.parse
import uuid
from pathlib import Path

import loom

GITHUB_RE = re.compile(r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$")
ISSUE_RE = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)(?:#.*)?$")
MARKER_RE = re.compile(r"<!--\s*loom-snag:v1\s*\n(\{.*?\})\s*\n-->", re.S)
OUTCOME_RE = re.compile(r"<!--\s*loom-snag-outcome:v1\s*\n(\{.*?\})\s*\n-->", re.S)
TITLE_PREFIX_RE = re.compile(r"^\s*\[?SNAG-[^\s\]]+\]?\s*[:\-]?\s*", re.I)
LABEL = "loom:snag"
OVERLAP = dt.timedelta(minutes=10)


def is_uuid4(value: str) -> bool:
    try:
        parsed_u = uuid.UUID(value)
        return parsed_u.version == 4 and value == str(parsed_u)
    except (ValueError, AttributeError, TypeError):
        return False


def snag_uuid(d) -> str:
    raw = str(d.id).removeprefix("SNAG-")
    if is_uuid4(raw):
        return raw
    existing = str(d.meta.get("source_key") or "")
    if is_uuid4(existing):
        return existing
    loom.die(f"{d.id} does not have a valid UUIDv4 snag ID (expected SNAG-<uuid4>)")


def clean_title(title: str) -> str:
    cleaned = TITLE_PREFIX_RE.sub("", title or "").strip()
    return cleaned or (title or "").strip()


def die_gh(step: str, err: Exception, snag_id: str = "", status: str = "", phase: str = ""):
    detail = str(err).strip() or "GitHub CLI request failed"
    low = detail.lower()
    lines = [f"snag {step} failed: {detail}"]
    if snag_id:
        state = f"{status}/{phase}" if phase else status
        if state:
            lines.append(f"  local state: {snag_id} is {state}")
    if "gh auth login" in low or "authentication" in low or "http 401" in low or "not logged" in low:
        lines.append("  recovery: authenticate with `gh auth login`, then retry"
                     + (f" `./loom snag send {snag_id}`" if snag_id else ""))
    elif phase == "dispatched" and snag_id:
        lines.append(f"  recovery: create result is uncertain; outbox remains dispatched — retry `./loom snag send {snag_id}` "
                     f"to recover by UUID, or link an existing issue with `./loom snag send {snag_id} --link <issue-url>`")
    elif snag_id:
        lines.append(f"  recovery: check network/repository access and retry `./loom snag send {snag_id}`")
    loom.die("\n".join(lines))


def gh(*args, input_text=None):
    if not shutil.which("gh"):
        loom.die("needs the GitHub CLI (gh), logged in with `gh auth login`")
    if input_text is None:
        r = subprocess.run(["gh", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    else:
        r = subprocess.run(["gh", *args], input=input_text, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip() or "GitHub request failed")
    text = r.stdout.strip()
    return json.loads(text) if text.startswith(("{", "[")) else text


def issue_location(url):
    m = ISSUE_RE.match(url)
    if not m:
        loom.die(f"not a GitHub issue URL: {url}")
    return m.group(1), int(m.group(2))


def parsed(regex, body):
    m = regex.search(body or "")
    try:
        return json.loads(m.group(1)) if m else {}
    except json.JSONDecodeError:
        return {}


def marker(body): return parsed(MARKER_RE, body)
def outcome(body): return parsed(OUTCOME_RE, body)


def upstream_github(reg):
    src = loom.read_lock(reg.root)[0]
    local = reg.root / Path(src).expanduser() if src else None
    if local and not GITHUB_RE.match(src) and local.is_dir():
        src = loom.git("remote", "get-url", "origin", cwd=local, check=False).stdout.strip()
    m = GITHUB_RE.match(src)
    return m.group(1) if m else ""


def source_repo_name(reg) -> str:
    origin = loom.git("remote", "get-url", "origin", cwd=reg.root, check=False).stdout.strip()
    m = GITHUB_RE.match(origin)
    return m.group(1) if m else reg.root.name


def source_marker(reg, d):
    data = {"source_repo": source_repo_name(reg), "source_key": d.meta["source_key"]}
    return "<!-- loom-snag:v1\n" + json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n-->"


def handoff(reg, d):
    body = re.sub(r"^# .*\n", "", loom.strip_comments(d.body), count=1).strip()
    return (source_marker(reg, d) + f"\nLoom source: loomsource_{d.meta['source_key']}\n\n"
            f"> Loom snag from `{source_repo_name(reg)}`. Version {d.meta.get('loom_version') or '?'}.\n\n{body}\n")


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


def mark(reg, id_, updates):
    def write():
        pl = loom.Pipeline(reg)
        pl.transition(pl.get(id_), updates)
    reg.ledger.write(write)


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


def sync_file(reg): return reg.ledger_root / ".loom-snag-sync.json"


def receive(reg):
    repo = os.environ.get("LOOM_CFG_SNAG_REPO", "").strip()
    if not repo:
        return
    label = os.environ.get("LOOM_CFG_SNAG_LABEL", LABEL)
    p, state = sync_file(reg), {}
    if p.exists():
        state = json.loads(p.read_text())
    watermark = state.get("updated_at", "")
    if watermark:
        w = dt.datetime.fromisoformat(watermark.replace("Z", "+00:00")) - OVERLAP
        endpoint = f"repos/{repo}/issues?state=all&labels={urllib.parse.quote(label)}&since={urllib.parse.quote(w.isoformat().replace('+00:00', 'Z'))}&per_page=100"
    else:
        endpoint = f"repos/{repo}/issues?state=open&labels={urllib.parse.quote(label)}&per_page=100"
    try:
        issues = gh("api", "--paginate", endpoint)
    except RuntimeError as e:
        die_gh("receive", e)
    now = dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")

    def write():
        pl = loom.Pipeline(reg)
        by_url = {str(x.meta.get("issue_url")): x for x in pl.of("snag") if x.meta.get("issue_url")}
        for item in issues[:5000]:
            m = marker(item.get("body", ""))
            key = str(m.get("source_key") or "")
            if item.get("pull_request") or not is_uuid4(key):
                continue
            url = item.get("html_url", "")
            if url in by_url:
                d = by_url[url]
                pl.transition(d, {"title": item.get("title", d.meta.get("title", "")),
                                  "remote_updated_at": item.get("updated_at", "")})
            elif item.get("state") == "open":
                candidate_id = f"SNAG-{key}"
                explicit_id = candidate_id if candidate_id not in pl.docs else ""
                doc = loom.create(reg, "snag", item.get("title", "received snag"), id_=explicit_id, sets=[
                    "direction=received", f"issue_url={url}", f"sent_to={url}",
                    f"source_key={key}",
                    f"remote_updated_at={item.get('updated_at', '')}"])
                pl.docs[doc.id] = doc
                by_url[url] = doc
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"updated_at": now}, sort_keys=True) + "\n")
    reg.ledger.write(write)


def track(reg):
    req = loom.Pipeline(reg).get(os.environ["LOOM_ID"])
    pl = loom.Pipeline(reg)
    for source in req.lst("from"):
        d = pl.docs.get(source)
        if d and d.kind == "snag" and d.meta.get("direction") == "received" and d.status == "open":
            pl.transition(d, {"status": "tracking"})


def trailer_urls(reg, doc):
    pl, out, seen, todo = loom.Pipeline(reg), [], set(), list(doc.lst("from"))
    while todo:
        id_ = todo.pop(0)
        if id_ in seen or id_ not in pl.docs:
            continue
        seen.add(id_); d = pl.docs[id_]
        if d.kind == "snag" and d.meta.get("direction") == "received" and d.meta.get("issue_url"):
            out.append(str(d.meta["issue_url"]))
        todo.extend(d.lst("from"))
    return list(dict.fromkeys(out))


def trailers(reg):
    for url in trailer_urls(reg, loom.Pipeline(reg).get(os.environ["LOOM_ID"])):
        print(f"Loom-Fixes-Snag: {url}")


def comments(repo, n): return list(gh("api", "--paginate", f"repos/{repo}/issues/{n}/comments"))


def fixing_commit(root, release_commit, url):
    raw = loom.git("log", release_commit, "--format=%H%x1f%B%x1e", cwd=root).stdout
    for record in raw.split("\x1e"):
        sha, _, message = record.strip().partition("\x1f")
        if any(line.strip() == f"Loom-Fixes-Snag: {url}" for line in message.splitlines()):
            req = next((line.split(":", 1)[1].strip() for line in message.splitlines() if line.startswith("Loom-Id:")), "")
            return sha, req
    return "", ""


def released(reg):
    version, release_commit = os.environ["LOOM_RELEASE_VERSION"], os.environ["LOOM_RELEASE_COMMIT"]
    planned = []
    for d in loom.Pipeline(reg).of("snag", "tracking"):
        url = str(d.meta.get("issue_url", "")); commit, requirement = fixing_commit(reg.root, release_commit, url)
        if not commit: continue
        repo, n = issue_location(url)
        payload = {"outcome": "fixed", "version": version, "commit": commit, "requirement": requirement}
        try:
            prior = [(c, outcome(c.get("body", ""))) for c in comments(repo, n)]
            hit = next(((c, x) for c, x in prior if x == payload), None)
            if hit:
                outcome_url = hit[0].get("html_url", "")
            else:
                body = "<!-- loom-snag-outcome:v1\n" + json.dumps(payload, separators=(",", ":")) + "\n-->"
                result = gh("api", f"repos/{repo}/issues/{n}/comments", "-X", "POST", "--input", "-", input_text=json.dumps({"body": body}))
                outcome_url = result.get("html_url", "") if isinstance(result, dict) else ""
            gh("api", f"repos/{repo}/issues/{n}", "-X", "PATCH", "-f", "state=closed")
        except RuntimeError as e:
            die_gh("release outcome publish", e, snag_id=d.id, status=d.status)
        planned.append((d.id, url, outcome_url, commit))

    def write():
        pl = loom.Pipeline(reg)
        for id_, url, outcome_url, commit in planned:
            pl.transition(pl.get(id_), {"status": "fixed", "terminal_issue_url": url, "outcome_url": outcome_url,
                                       "fixed_version": version, "fixed_commit": commit, "verified": "published"})
    if planned: reg.ledger.write(write)


def fetch_outcomes(url):
    seen = set()
    while url not in seen and len(seen) < 20:
        seen.add(url); repo, n = issue_location(url); gh("api", f"repos/{repo}/issues/{n}")
        found = [(c, outcome(c.get("body", ""))) for c in comments(repo, n)]
        found = [(c, x) for c, x in found if x]
        if not found: return url, {}, ""
        c, x = found[-1]
        if x.get("outcome") == "duplicate" and x.get("canonical"):
            url = x["canonical"]; continue
        return url, x, c.get("html_url", "")
    raise RuntimeError("duplicate outcome chain loops or exceeds 20 issues")


def replace_resolution(doc, text):
    block = doc.block("resolution")
    if block:
        lines = doc.body.splitlines(); lines[block.start + 1:block.end] = [text]
        doc.body = "\n".join(lines) + "\n"; loom.save_doc(doc, {})


def upgraded(reg):
    source, version, locked = loom.read_lock(reg.root); local = reg.root / Path(source).expanduser()
    remote = GITHUB_RE.match(source)
    verified = []
    for d in loom.Pipeline(reg).of("snag", "sent"):
        try:
            terminal, data, outcome_url = fetch_outcomes(str(d.meta.get("issue_url", "")))
        except RuntimeError as e:
            die_gh("upgrade outcome lookup", e, snag_id=d.id, status=d.status)
        if data.get("outcome") != "fixed": continue
        commit = str(data.get("commit", ""))
        if local.is_dir():
            if not commit or loom.git("cat-file", "-e", f"{commit}^{{commit}}", cwd=local, check=False).returncode:
                loom.die(f"{d.id}'s fixing commit {commit or '(none)'} is not present")
            if loom.git("merge-base", "--is-ancestor", commit, locked, cwd=local, check=False).returncode:
                loom.die(f"{d.id}'s fixing commit {commit} is not an ancestor of locked engine {locked}")
            msg = loom.git("show", "-s", "--format=%B", commit, cwd=local).stdout
        elif remote:
            repo = remote.group(1)
            try:
                commit_data = gh("api", f"repos/{repo}/commits/{commit}")
                comparison = gh("api", f"repos/{repo}/compare/{commit}...{locked}")
            except RuntimeError as e:
                die_gh("upgrade commit verification", e, snag_id=d.id, status=d.status)
            if comparison.get("status") not in ("ahead", "identical"):
                loom.die(f"{d.id}'s fixing commit {commit} is not an ancestor of locked engine {locked}")
            msg = commit_data.get("commit", {}).get("message", "")
        else:
            loom.die(f"can't verify {d.id}: engine source {source!r} is neither a local repository nor GitHub")
        if f"Loom-Fixes-Snag: {terminal}" not in msg:
            loom.die(f"{d.id}'s fixing commit lacks Loom-Fixes-Snag: {terminal}")
        verified.append((d.id, terminal, data.get("version", version), commit, outcome_url))

    def write():
        pl = loom.Pipeline(reg)
        for id_, terminal, fixed_version, commit, outcome_url in verified:
            d = pl.get(id_)
            loom.save_doc(d, {"terminal_issue_url": terminal, "outcome_url": outcome_url, "fixed_version": fixed_version,
                              "fixed_commit": commit, "verified": "locked-ancestor"})
            replace_resolution(d, f"Verified {commit} from {fixed_version} at {terminal} is an ancestor of the locked engine; now run the Acceptance above.")
    if verified: reg.ledger.write(write)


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
            globals()[a.command](reg)
    except RuntimeError as e:
        die_gh(a.command, e)


if __name__ == "__main__":
    main()
