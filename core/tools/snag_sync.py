"""Receive, track, release, and upgrade synchronization hooks for framework snags."""
from __future__ import annotations

import datetime as dt
import json
import os
import urllib.parse
from pathlib import Path

import loom
from snag_body import apply_handoff_body
from snag_gh import (
    GITHUB_RE,
    LABEL,
    OVERLAP,
    comments,
    die_gh,
    gh,
    is_uuid4,
    issue_location,
    marker,
    outcome,
)


def sync_file(reg):
    return reg.ledger_root / ".loom-snag-sync.json"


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
            body = item.get("body", "")
            m = marker(body)
            key = str(m.get("source_key") or "")
            if item.get("pull_request") or not is_uuid4(key):
                continue
            url = item.get("html_url", "")
            if url in by_url:
                d = by_url[url]
                pl.transition(d, {"title": item.get("title", d.meta.get("title", "")),
                                  "remote_updated_at": item.get("updated_at", "")})
                if apply_handoff_body(d, body):
                    loom.save_doc(d, {})
            elif item.get("state") == "open":
                candidate_id = f"SNAG-{key}"
                explicit_id = candidate_id if candidate_id not in pl.docs else ""
                doc = loom.create(reg, "snag", item.get("title", "received snag"), id_=explicit_id, sets=[
                    "direction=received", f"issue_url={url}", f"sent_to={url}",
                    f"source_key={key}",
                    f"remote_updated_at={item.get('updated_at', '')}"])
                if apply_handoff_body(doc, body):
                    loom.save_doc(doc, {})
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
        seen.add(id_)
        d = pl.docs[id_]
        if d.kind == "snag" and d.meta.get("direction") == "received" and d.meta.get("issue_url"):
            out.append(str(d.meta["issue_url"]))
        todo.extend(d.lst("from"))
    return list(dict.fromkeys(out))


def trailers(reg):
    for url in trailer_urls(reg, loom.Pipeline(reg).get(os.environ["LOOM_ID"])):
        print(f"Loom-Fixes-Snag: {url}")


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
        url = str(d.meta.get("issue_url", ""))
        commit, requirement = fixing_commit(reg.root, release_commit, url)
        if not commit:
            continue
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
    if planned:
        reg.ledger.write(write)


def fetch_outcomes(url):
    seen = set()
    while url not in seen and len(seen) < 20:
        seen.add(url)
        repo, n = issue_location(url)
        gh("api", f"repos/{repo}/issues/{n}")
        found = [(c, outcome(c.get("body", ""))) for c in comments(repo, n)]
        found = [(c, x) for c, x in found if x]
        if not found:
            return url, {}, ""
        c, x = found[-1]
        if x.get("outcome") == "duplicate" and x.get("canonical"):
            url = x["canonical"]
            continue
        return url, x, c.get("html_url", "")
    raise RuntimeError("duplicate outcome chain loops or exceeds 20 issues")


def replace_resolution(doc, text):
    block = doc.block("resolution")
    if block:
        lines = doc.body.splitlines()
        lines[block.start + 1:block.end] = [text]
        doc.body = "\n".join(lines) + "\n"
        loom.save_doc(doc, {})


def upgraded(reg):
    source, version, locked = loom.read_lock(reg.root)
    local = reg.root / Path(source).expanduser()
    remote = GITHUB_RE.match(source)
    verified = []
    for d in loom.Pipeline(reg).of("snag", "sent"):
        try:
            terminal, data, outcome_url = fetch_outcomes(str(d.meta.get("issue_url", "")))
        except RuntimeError as e:
            die_gh("upgrade outcome lookup", e, snag_id=d.id, status=d.status)
        if data.get("outcome") != "fixed":
            continue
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
    if verified:
        reg.ledger.write(write)
