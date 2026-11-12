---
id: REQ-20
title: Versions are tags, the lock doesn't write itself: changing the lock needs no commit
status: done
priority: high
about: [lock]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: [REQ-18]
created: 2026-11-12
updated: 2026-11-12
basis_design: 35df9961a036de5e
basis_scenarios: 986584276304f4f2
merged: main@92d474bb8cb8
---

# REQ-20 Versions are tags, the lock doesn't write itself: changing the lock needs no commit

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12 (split out of REQ-18)

Current state: the framework repository's lock holds one of this repository's own commits, and a commit can't contain its own hash, so changing the lock always takes an extra commit. Forgetting to change it causes trouble: REQ-1's commit had the lock pointing at `29362bb` from before a rewrite, REQ-2 moved the lock to the equally unfetchable `a8b2ea9`, and new machines couldn't fetch the engine. The `VERSION` file and the version number are two copies of the same thing.

What's wanted:
- An engine version is an annotated tag named with the version number, recording the date, who and the basis; no `VERSION` kept.
- The framework repository's lock is written once: use the latest version in this repository. Upgrading is cutting a new tag on a commit where all scenarios pass and generated files are assembled by that version, with no extra commit on main and the lock unchanged; other machines use it on their next run. Rolling back is also cutting a new tag.
- A game repository's lock names a specific upstream version and its commit, erroring if what's fetched doesn't match; upgrading is changing this line.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 现在req18是不是太大了，需不需要拆分需求实现呢？还是你有信心能在一个需求中做完 (quantuzo)
- 2026-11-12 拆吧，听你的，另外各个需求的设计确认和场景批准我现在直接同意，你不要问我了 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md`: "Versions are tags, the lock doesn't write itself".

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
`scenarios/todo/`:
- `lock-latest-version.sh`: the framework repository's lock says "the latest version", with no `VERSION`; no tag is cut when the scenarios don't all pass or the generated files weren't assembled by this version; upgrading cuts an annotated tag (who, when, basis), with no extra commit on main and the lock unchanged; another machine uses it once it gets the tag; rolling back is cutting a new version pointing to an old commit.

Rewrites of approved ones (same names in `scenarios/todo/`, replacing the originals when implemented):
- `framework-own-engine.sh`: the lock goes from "one of its own commits" to "the latest version", and changing the lock becomes cutting a new version.
- `engine-by-lock.sh`: a game repository's lock also records the version; new versions come from tags, not `VERSION`; added: if upstream moves a version to another commit, fetching reports an error.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
