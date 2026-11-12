---
id: REQ-19
title: Judgment cards show the design text and scenario content the basis points to
status: wanted
priority:
about: [page, judgment, scenario]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-19 Judgment cards show the design text and scenario content the basis points to

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12

Current state: on the `./loom open` page, the basis of the "Confirm design" and "Approve scenarios" cards is only the original text of the requirement's "Design" and "Scenarios" sections, which usually contain only pointers (a section of `design/xxx.md`, `scenarios/todo/xxx.sh`). The human can't see the design text or scenario scripts on the page, only hear paraphrases in the AI chat, violating `design/posting.md` "a judgment brought before a human is self-contained: read in one place, made in one place". REQ-18's two gates went through that way.

What's wanted: the judgment card directly expands what the basis points to: the original text of the design sections it points to, and the "Scenario" and "Checks" header lines of each scenario file (with the script expandable); the content is taken from the branch the requirement is on. Without opening any file or asking an AI, the human can make both judgments on the page.

Related: REQ-2 (page renders Markdown).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 但是当前这些场景，审批啥的，都是看不到的，只能在AI聊天里说是吧 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
