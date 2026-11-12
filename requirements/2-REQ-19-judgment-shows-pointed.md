---
id: REQ-19
title: Humans interact with Loom on the page, not just look at a list
status: wanted
priority: mid
about: [page, judgment, scenario]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-19 Humans interact with Loom on the page, not just look at a list

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12

Current state: the `./loom open` page is just a list: judgment cards waiting on a human plus the board, and all a human can do is click an option. A judgment card's basis is only the original text of that section of the requirement, usually pointers to design files and scenario scripts, with the content not visible. So in practice the human listens to paraphrases in the AI chat, asks questions, follows up, changes their mind, and then has the AI post it by proxy; REQ-18's design and scenarios went through that way, and the page played no part.

Wanted: humans can interact with Loom on the page, not just look at a list and click buttons. What kind of interaction exactly hasn't been thought through — that itself needs thinking through first; don't go straight to "expanding the design text and scenario content on the card" (that's only one symptom, not the whole).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 但是当前这些场景，审批啥的，都是看不到的，只能在AI聊天里说是吧 (quantuzo)
- 2026-11-12 这个需求19还是不对，我需要的是一种交互，页面现在太简单了，只是一个列表，但是怎样我确实没有想好 (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 What does a human need to do on the page: only look and judge, or also ask, follow up, annotate, change their mind, raise new things?
- [ ] Q-2 How does interaction on the page relate to the AI chat: replace it, sit beside it, or hand a question from the page to the AI?
- [ ] Q-3 What needs to be visible when judging: the design, scenarios and code changes the basis points to — expanded how far?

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
