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
- 2026-11-20 我认为这三种方案都不太合理，应该是有一个插件，就类似prototype一样，比如unity_asset，由unity_asset决定怎么管理资产，我们现在有这种方便，而且简单的增加插件的方案吗？ (quantuzo)

## Open questions <!-- @questions -->
- [ ] Q-1 Should the generic invariant keep the current framework split: the human-approved scenario meaning and list are ledger facts, while executable/materialized scenario artifacts live in the requirement workspace and land on main; or should those artifacts themselves live in the ledger? Recommendation: keep the split, because executable artifacts must version with the code they accept, and make it explicit rather than treating the framework repository as a special case.
- [x] Q-2 Who declares the concrete artifact directories and lifecycle: the dev practice, each project in loom.toml, or an acceptance capability module? Recommendation: the acceptance capability/project declares them in machine-readable configuration, while dev only requires that a contract exists; a practice scaffold may supply the default. → 由一个启用的场景/验收插件声明和执行场景制品的存储与生命周期，类似 prototype 或 unity-assets 对自身制品负责；dev 只保留场景批准门并要求插件把合同暴露给指导和校验，不直接规定目录。项目通过启用插件来选择方案。 (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Proposed design, awaiting the answers to Q-1 and Q-2 and then human confirmation.

1. **The approved basis and scenario artifacts are different records.** The requirement's Scenarios section (and a defect's Guard section) remains in the shared ledger: it names each scenario by file name alone and states the behavior the human approved. That basis is immediately visible to every workspace and does not move. An executable or otherwise materialized scenario is code: it lives in the requirement workspace, versions with the product it accepts, and reaches main only when that requirement lands. It is never stored in the ledger. Why: judgment must coordinate current work immediately, while executable acceptance must be reproducible at the product commit it accepted.

2. **`dev` requires one machine-readable scenario-storage contract; the project or a capability that extends its acceptance supplies it.** The contract is part of `[module.dev]` configuration because the scenario gate belongs to `dev`. It explicitly selects one of two modes:
   - `ledger-only`: the approved descriptions are the complete scenarios and no Agent may invent a materialized scenario artifact;
   - `tracked`: the contract names the draft directory, the active directory, and the project's acceptance command. A practice scaffold may provide these values, but after initialization they are project facts, visible without reading engine source.

   Enabling a separate scenario/acceptance capability may contribute the tracked defaults and format-specific guidance, but it does not own a second approval gate or a second lifecycle. Missing, partial, absolute, escaping, or overlapping tracked paths are invalid. Why: `dev` owns the invariant; projects own their technology and directories.

3. **A tracked artifact has one lifecycle.** Before scenario approval it is written only in the requirement workspace's draft directory. Approval binds the ledger text, not that path. During building the artifact stays on the requirement branch; when it is implemented it moves, without renaming, to the active directory. Landing is refused if an artifact for the requirement remains in the draft directory. The landing commit puts the active artifact and the accepted product change on main together; main never receives that requirement's draft artifact. Moving draft → active therefore does not stale the approval, because the ledger lists only the stable file name.

4. **Generated instructions expose the same state table before an Agent writes a scenario.** The developer role, entry guide, generated AGENTS.md, requirement template, and defect guidance say, from the resolved contract:
   - ledger: approved file name plus human-readable guarantee; no materialized artifact;
   - requirement workspace before implementation: artifact in the configured draft directory;
   - requirement workspace after implementation: same file name in the configured active directory;
   - main before landing: neither artifact from this requirement;
   - main after landing: the artifact in the active directory only.

   In `ledger-only` mode they instead say that no artifact is allowed. Generic `dev` guidance no longer says only “in the form this project accepts work”.

5. **Validation and acceptance use the same contract.** `loom check` reports an absent or invalid contract before development guidance can silently choose a directory. In tracked mode the configured acceptance entry is what landing runs, and generated guidance names that command together with the two directories. Project scaffolds and their acceptance scenarios assert the same values. The Loom framework repository declares its existing contract explicitly: draft `scenarios/todo/`, active `scenarios/`, acceptance `scenarios/run`; `loom-dev` retains only the Python format and runner-specific rules.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

