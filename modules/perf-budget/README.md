# perf-budget — performance budget

Move "is the game running smoothly enough" from something found only in playtests to a condition on a build becoming playable.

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
   The capture command belongs to the project (it's engine-related); making it is a requirement like any other.

## Behavior
- Runs on `./loom set BUILD-x status=ready` (playtest-kit's build); refuses when over budget, naming the items over it.
- Can also be run by hand: `./loom hook build:ready --id BUILD-x`.
