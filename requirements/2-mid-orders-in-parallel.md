# Several orders running at once

Raised by: quantuzo, 2026-11-11
Design: `design/posting.md` "Shape", "Driving is a program"
About: driver, order

Currently `./loom run` dispatches one order at a time, waiting for it to finish before the next. In the design several implementations run in parallel, each in its own worktree. `cmd_run` re-reads the ledger every round, there's no global lock, and claiming is the only lock, so going parallel doesn't touch the structure.
