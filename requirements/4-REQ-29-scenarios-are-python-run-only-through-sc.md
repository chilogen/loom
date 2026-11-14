---
id: REQ-29
title: Scenarios are Python, run only through scenarios/run, and a failed step names itself
status: wanted
priority:
about: [scenario, acceptance]
owner: developer
design_by:
scenarios_by:
from: []
created: 2026-11-14
updated: 2026-11-14
---

# REQ-29 Scenarios are Python, run only through scenarios/run, and a failed step names itself

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: the 46 scenarios, their helper library and `scenarios/run` are shell. Two things went wrong while a mid-tier model worked on FIX-1, FIX-2 and FIX-3. It ran scenario files directly with `bash` instead of through `scenarios/run`, so they ran without the world `run` builds for them (the temporary upstream, the fresh game repository, the example project, the run's own cache). And when a step in the middle of a shell scenario fails, the script carries on unless that very line has its own `|| fail`, so the failure is hard to spot. One scenario has been hiding a real problem this way: `fresh-game.sh` passes while checking zero deliverables.

Wanted: every scenario is Python, and new ones are written in Python only. A scenario runs only through `scenarios/run`; started any other way it refuses and says how to run it. A step that fails stops the scenario and the report says which step, what it ran and what came out.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-14 之前我们很担心弱模型的工作能力，果然发生了这种情况，一个中等模型还不是弱模型,在执行FIX 1 2 3的时候，没有使用scenarios/run命令，而是直接bash 执行了脚本。同时暴露出了一个问题，shell脚本中间步骤执行错误的话，不好识别。所以你看是不是把我们的场景脚本全部迁移成python，之后也都用python会比较好。另外在python里解决执行环境验证，只允许run调用，而不允许直接执行。 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

