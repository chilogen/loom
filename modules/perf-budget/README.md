# perf-budget — performance budget

Move "is the game running smoothly enough" from something found only in playtests to an automatic block at build time.

## Configuration
1. Write the budget in `project/perf-budget.toml` (generated when enabled); the suffixes `_max` / `_min` mean upper / lower bound:
   ```toml
   frame_ms_p95_max = 16.7
   memory_mb_max = 1024
   ```
2. Configure the capture command in `loom.toml`; it must print JSON metrics on stdout (named like the budget, without the suffix):
   ```toml
   [module.perf-budget]
   command = "python3 tools/perf/run_benchmark.py --scene arena"
   ```
   The capture command itself belongs to the project (it's engine-related), usually implemented as a `lane: tool` TASK split out by planner.

## Behavior
- Runs automatically on `./loom set BUILD-xxxx status=ready`; refuses when over budget and outputs the items over budget.
- The integration Agent should write the metrics into the BUILD's `## Automated tests`.
- Can also be run by hand: `./loom hook build:ready --id BUILD-xxxx`.
