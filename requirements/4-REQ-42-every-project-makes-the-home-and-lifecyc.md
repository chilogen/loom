---
id: REQ-42
title: Every project makes the home and lifecycle of its acceptance scenarios explicit
status: wanted
priority:
about: [scenario, acceptance, ledger, workspace]
owner: developer
design_by:
scenarios_by:
decided_by:
from: [REQ-34]
created: 2026-11-20
updated: 2026-11-20
---

# REQ-42 Every project makes the home and lifecycle of its acceptance scenarios explicit

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-20 from thinking about game development, but required as a project-independent contract.

Current state: dev asks a human to approve a requirement's Scenarios section and tells an Agent to list each scenario by file name alone, "in the form this project accepts work". It does not require that form to name where executable or otherwise materialized scenario artifacts live, whether they belong to the shared ledger or the code history, when they move, and what reaches main. loom-dev supplies that missing convention only for this repository: the approved meaning/list is in the ledger, while Python implementations start in scenarios/todo/, move to scenarios/, and land on main with the requirement. A new project can therefore leave an Agent to invent a location and lifecycle.

Wanted: every practice or project using scenario approval exposes one unambiguous scenario-storage contract before an Agent writes a scenario. The contract distinguishes the human-approved basis that collaborators must act on immediately from any executable/materialized artifact that travels with code, names the latter's directories and lifecycle, and says what is present in the ledger, a requirement workspace, and main. Generated guidance and the acceptance command agree on that contract, so a fresh project cannot silently choose its own placement.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 游戏的场景文件没有指定放在什么地方，可能会被 Agent 放到需求分支中然后合并回 main，而不是像当前框架项目一样维护在 ledger 中；总的来说就是没说清楚该放哪里。这个问题本质上是通用问题，不要局限在游戏开发。 (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 Should the generic invariant keep the current framework split: the human-approved scenario meaning and list are ledger facts, while executable/materialized scenario artifacts live in the requirement workspace and land on main; or should those artifacts themselves live in the ledger? Recommendation: keep the split, because executable artifacts must version with the code they accept, and make it explicit rather than treating the framework repository as a special case.
- [ ] Q-2 Who declares the concrete artifact directories and lifecycle: the dev practice, each project in loom.toml, or an acceptance capability module? Recommendation: the acceptance capability/project declares them in machine-readable configuration, while dev only requires that a contract exists; a practice scaffold may supply the default.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

