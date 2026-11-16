---
id: FIX-11
title: The framework repository's rules pack can't be attached to jitr: four generated units' examples contradict their own triggers, so none of Loom's rules are delivered here
status: fixed
violates: REQ-1
at:
repro: In this repository (or a fresh clone) with jitr e1a57a8 installed, run ./loom setup: it prints 'jitr pack add failed' naming loom-dev.design-doc, loom-dev.from-scratch, loom.conventions and loom.gate-human; jitr pack list shows only the builtin core pack and the committed .jitr/profile.yaml lists only core. Failing examples: design-doc expects a hit on sessions/…/design.md (trigger: design/*.md); from-scratch on migrations/0004-rename.py (trigger: loom.py, loomkit/**, core/**, modules/**); conventions on project/tech-stack.md (trigger: project/AGENTS.project.md, project/extensions/*/rules/**); gate-human on 'loom set … approved_by=director' (approved_by is not a gate field of this practice). Expected per REQ-1: the rules moved into the practice's rules/ are delivered by jitr after ./loom setup. Observed 2026-11-16.
owner: developer
caused_by: REQ-1
decided_by:
from: [REQ-13]
created: 2026-11-16
updated: 2026-11-16
about: [rule]
scenario_by: quantuzo
basis_guard: e31cf90a779b9d54
merged: main@8552309d0c39
---

# FIX-11 The framework repository's rules pack can't be attached to jitr: four generated units' examples contradict their own triggers, so none of Loom's rules are delivered here

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-11), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
Judged (REQ-1): the framework repository is a Loom project; the rules that used to live in `.jitr/units/` moved into the practice's `rules/`, are assembled into the `.jitr/loom/` pack and delivered by jitr. REQ-1 left attaching the pack as a step ("run `./loom setup` in the main checkout", L-1 → REQ-13). Seen: that step can't succeed. `jitr pack add` refuses the whole pack because four generated units carry examples that contradict their own triggers (examples still name the old layout and another practice's gate fields): `loom-dev.design-doc`, `loom-dev.from-scratch`, `loom.conventions`, `loom.gate-human`. The committed `.jitr/profile.yaml` lists only the builtin pack. So since 2026-11-12 none of Loom's rules have been delivered in this repository, on any machine, and "jitr puts each rule in front of you the moment you hit a boundary" doesn't hold here.

Expected: `./loom setup` in this repository attaches the pack without complaint and its rules are delivered.

Derived from REQ-13, which a human dropped in favour of this defect (2026-11-16): it has a repro and an acceptable behavior, and no design to decide.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- `scenarios/todo/framework-rules-delivered.py`: in a copy of the framework repository, `./loom setup` doesn't print "pack add failed", `jitr pack list` shows the `loom` pack, and a PreToolUse Write that would create a deliverable with a status inside the snapshot is blocked by `loom/loom.ledger-cli`. Needs a jitr that knows the `stop` event (e1a57a8 does). Fails before the fix at the first check: setup prints "jitr pack add failed" naming the four units.

## Said <!-- @said -->
- 2026-11-16 好的，改成FIX，REQ13我同意drop，你帮我执行吧 (quantuzo)
- 2026-11-16 落地所有fix，顺序按照你规划，串行，一个subagent负责一个，你负责调度 (quantuzo)
- 2026-11-16 Loom 登记时按'这个目录的 profile'来指，而不是按名字这个修法合理，不用做开发和测试隔离环境，隔离目录就好了 (quantuzo)
- 2026-11-16 不让git跟踪这两个文件是合理的 (.jitr/profile.yaml, .jitr/jitr.lock) (quantuzo)
