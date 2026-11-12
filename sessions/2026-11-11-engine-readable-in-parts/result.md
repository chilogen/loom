---
status: done        # in design | building | done | dropped
date: 2026-11-12
---
# Results

## Verification

- `scenarios/run`: all fourteen scenarios pass, including the new `practice-swapped.sh` and `module-answers-by-code.sh`.
- The output of seventy-odd commands on the example project was compared line by line with before the change, and every difference is intended: `report` and `snag` became module commands; "(triaged by alice)" in destinations became "(alice)"; when a status transition is refused, the declared conditions and the hook's conditions are listed all at once; in `show` the fix view moved before the chains; the getting-off-the-ground to-do group sorts after gates; in checks, core's errors are grouped under "[core] relations between thread, task and feedback".
- Re-ran after splitting into packages: all fourteen scenarios pass, and the output of seventy-odd commands is identical word for word to before the split, apart from dates; the page's home renders.
- Changed and new rules pass `jitr unit test --offline` and are enabled; the three new rules with script judgments (the example tests skip scripts) were also fed nine events by hand, and both hits and misses were as expected. The conflicts `jitr check` reports are between global and built-in rules, not touched this time.

## Confirmed by quantuzo (2026-11-12)

Decided by me first as delegated, then confirmed by quantuzo after I explained each one:

- The four principles of `design/engine-words.md`; two new scenarios (approval lines already written as quantuzo).
- Hooks answer via subprocess (the same channel as existing hooks); on the example project, `next` and `show` with hooks take about 0.22 s, `board` without hooks about 0.12 s.
- `history <thread>` brings in tasks by the `parts` the kind declares, no longer hard-coded.
- The "swap the practice" scenario swaps only the declarations in `.loom/core/module.toml`; core's role and rule files stay where they are.
- The extra third rule `loom-dev.engine-layers` (layer direction) stays.
- Changes in the output of the commands listed under "Verification" above.
- Process: a requirement moves into the session when work starts, the design draft is in the session and goes into `design/` once confirmed. This time's design draft was written before the new process was settled, so it went into `design/` from the start.

## No loose ends left

- core is still always enabled, containing both what every project needs and the game-making practice; the engine reads core's `[config]` by name (how long until a claim counts as interrupted, AGENTS.md line budget). Belongs to "Loom builds Loom": that requirement file was updated to the current facts (the engine no longer knows practice words; core holds two kinds of things), without saying how to split, left for that work to decide.
- Claims visible only on this branch: quantuzo decided to solve it in "Loom builds Loom".

## Addendum (2026-11-12)

- `scenarios/run`: all fourteen scenarios pass; `jitr unit test loom-dev.requirement --offline`: all three pass.
- Didn't claim "Loom builds Loom"; it's still in `requirements/`, to be moved into a session when a new session starts work.
