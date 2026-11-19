---
id: REQ-43
title: Project initialization reveals the capabilities a newcomer can use and helps choose them
status: wanted
priority:
about: [module, capability, init, discovery]
owner: developer
design_by:
scenarios_by:
decided_by:
from: [REQ-35]
created: 2026-11-20
updated: 2026-11-20
---

# REQ-43 Project initialization reveals the capabilities a newcomer can use and helps choose them

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-20 from the prototype capability in game development, but required as a general initialization experience.

Current state: initialization selects a practice and enables only its base modules. Available optional modules are discoverable after the fact through ./loom modules, and loom.toml contains a comment pointing at that command, but the new user's initial path neither presents the capabilities relevant to the chosen practice nor helps enable them. For example, a new game repository starts on dev + game-dev while prototype, playtest-kit, asset-pipeline, perf-budget and release-assets remain disabled; a newcomer cannot benefit from a capability they do not know exists.

Wanted: when a project is initialized, the newcomer sees the capabilities available and relevant to the chosen practice, what each changes, and which are already enabled, and has an obvious path to choose or enable the ones the project needs. The experience is driven by module metadata rather than game-specific knowledge or a hard-coded list, remains useful as modules are added, and leaves the resulting selection explicit and reproducible in the project.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 游戏场景有原型模块，但是初始化仓库的时候不知道，所以没有初始化启用，没有达到开箱即用的效果；一个新用户肯定不知道哪些功能可用。这个问题本质上是通用问题，不要局限在游戏开发。 (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 What should initialization do with capabilities relevant to the chosen practice: enable a practice-declared recommended set by default, ask interactively, or keep the base minimal and only print the catalog? Recommendation: apply a practice-declared default set non-interactively for out-of-box use, report the remaining relevant options, and offer explicit --with/--without overrides so the result is reproducible.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

