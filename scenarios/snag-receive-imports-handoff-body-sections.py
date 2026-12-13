# Scenario: snag receive writes the GitHub issue handoff body sections into the local received snag and refreshes them on remote updates
# Checks: REQ-41 Design "Receiving at the working-state boundary" (design/snags.md)
from lib import *
import stat


fake = Path(str(GAME) + ".receive-body")
fake.mkdir()
phase = fake / "phase"
phase.write_text("bootstrap")
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys

joined = " ".join(sys.argv[1:])
phase = open(os.environ["GH_PHASE"]).read().strip()
uid = "11111111-1111-4111-8111-111111111111"

body_v1 = f"""<!-- loom-snag:v1
{{"source_key":"{uid}","source_repo":"acme/game"}}
-->
Loom source: loomsource_{uid}

> Loom snag from `acme/game`. Version v0.4.0.

## What I was doing
Working on REQ-12 as developer, trying to inspect a received snag.

## What I need to know
Where the handoff context of a received snag is stored locally.

## Entry points already tried
Ran `./loom show SNAG-1` and saw only empty sections.

## Gap
`snag receive` drops the issue body instead of importing its sections.

## How the framework should fill it
Import each handoff section from the GitHub issue into the local received snag.

## Acceptance
Running `./loom show <SNAG-ID> doing need tried gap proposal accept workaround` shows every section from the issue.

## How I got past it at the time
Read the GitHub issue manually in the browser.
"""

body_v2 = f"""<!-- loom-snag:v1
{{"source_key":"{uid}","source_repo":"acme/game"}}
-->
Loom source: loomsource_{uid}

> Loom snag from `acme/game`. Version v0.4.0.

## What I was doing
Working on REQ-12 as developer, trying to inspect a received snag.

## What I need to know
Where the handoff context of a received snag is stored locally.

## Entry points already tried
Ran `./loom show SNAG-1` and saw only empty sections.

## Gap
Updated gap: both initial bootstrap and incremental updates dropped the issue body.

## How the framework should fill it
Import and refresh every handoff section when the remote issue changes.

## Acceptance
Running `./loom show <SNAG-ID> doing need tried gap proposal accept workaround` shows every section from the issue.

## How I got past it at the time
Used `gh issue view` until receive was fixed.
"""

if "issues" in joined:
    issue = {
        "number": 7,
        "html_url": "https://github.com/acme/loom/issues/7",
        "url": "https://api.github.com/repos/acme/loom/issues/7",
        "state": "open",
        "title": "received snag misses handoff body",
        "updated_at": "2026-12-13T10:00:00Z" if phase == "bootstrap" else "2026-12-13T10:05:00Z",
        "labels": [{"name": "loom:snag"}],
        "body": body_v1 if phase == "bootstrap" else body_v2,
    }
    print(json.dumps([issue]))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)

config = Path("loom.toml")
config.write_text(config.read_text() + '\n[module.core]\nsnag_repo = "acme/loom"\nsnag_label = "loom:snag"\n')
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_PHASE": str(phase)}

snag_id = "SNAG-11111111-1111-4111-8111-111111111111"

loom("snag", "receive", env=env)

contains(loom("show", snag_id, "doing"), "Working on REQ-12 as developer")
contains(loom("show", snag_id, "need"), "Where the handoff context of a received snag is stored locally.")
contains(loom("show", snag_id, "tried"), "Ran `./loom show SNAG-1` and saw only empty sections.")
contains(loom("show", snag_id, "gap"), "`snag receive` drops the issue body instead of importing its sections.")
contains(loom("show", snag_id, "proposal"), "Import each handoff section from the GitHub issue into the local received snag.")
contains(loom("show", snag_id, "accept"), "shows every section from the issue.")
contains(loom("show", snag_id, "workaround"), "Read the GitHub issue manually in the browser.")

phase.write_text("updated")
loom("snag", "receive", env=env)

updated_gap = loom("show", snag_id, "gap")
contains(updated_gap, "Updated gap: both initial bootstrap and incremental updates dropped the issue body.")
absent(updated_gap, "`snag receive` drops the issue body instead of importing its sections.")
contains(loom("show", snag_id, "proposal"), "Import and refresh every handoff section when the remote issue changes.")
contains(loom("show", snag_id, "workaround"), "Used `gh issue view` until receive was fixed.")
