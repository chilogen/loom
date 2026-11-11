# Thoughts

Loom should separate the long-lasting "what counts" from the "how to do it" that changes with model capability. The engine guards only the ledger, entry conditions, gates, claims and rules; roles, pipelines and the collaboration practices of medium-to-large games are replaceable content. Loom can orchestrate orders, but must not read model sessions or tool calls or take over the model loop, or it would become another harness.

Medium-to-large games can't be validated by making only a small game. Constraints that hold across features and across time need another dimension, hence the new "warp": one promise, one territory, one check. A thread records the start and end of one feature; warps carry cross-thread constraints like performance, save compatibility and overall pacing. Technical judgments land as executable checks as far as possible, reviewed by another identity; humans judge only consequences that can truly be found by playing.

Stop maintaining `CHANGELOG.md`. The repository history and the sessions bound to commits already give a way to trace back by change; upgrades show the titles of relevant upstream commits since the installed commit, avoiding a log that grows forever and needs duplicate upkeep.

The framework repository uses "one thing, one session". Simple work uses a single file; complex work splits into request, plan, change, result; they aren't read normally, only after finding a commit via `git blame`. jitr checks for the session on commit, and templates reduce the unevenness of filling it in. Until committed, it's all the same thing; if it later turns out to be just a few lines, first let a human decide whether to fold it into the current session, so the record doesn't outweigh the change; otherwise switch worktrees.

Game repositories don't keep framework sessions, but ledger commits record the harness session ID, so you can go back to the original session if needed. Tasks gain "Approach and trade-offs", so tracing back the code shows why it was done this way without keeping all the day-to-day conversation.

Task branches allow any number of development commits, squashed at `finish` into one commit carrying the task ID. That way one task on main maps to one commit, and lines of code trace straight back to the task and session. To keep this model, "one commit per FB", fixup/autosquash and `pluck` for pulling single FBs out of a batch are dropped; if one item in a batch fails, the whole task is sent back.

Both designs were confirmed by quantuzo. Approval and confirmation signatures in scenarios and design files are unified as quantuzo; the git author still follows the repository config and isn't changed in this work.
