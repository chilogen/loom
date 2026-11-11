# Changes

- Revised `design/posting.md`: made explicit that Loom doesn't touch models and that the ledger records the provenance of evidence and judgments, and narrowed the invariant core to the ledger, entry conditions, gates, claims and the rules engine.
- Added and confirmed `design/weave.md`: describes horizontal feature evolution and vertical long-term constraints of medium-to-large games with threads and warps, limits the scope of human judgment, and demotes roles and pipelines to replaceable defaults.
- Deleted `CHANGELOG.md` and the requirements to maintain it everywhere; the framework payload no longer carries it, and upgrade output lists the relevant upstream git commits instead.
- Added two session templates, simple and complex; added a commit check rule and enabled the related framework rules; stated in `AGENTS.md` the boundaries of sessions, folding in small changes, and worktrees.
- The task template gains a required "Approach and trade-offs"; the Claude adapter declares the session environment variable, and ledger commits automatically get the `Loom-Session` trailer.
- Task merges become a squash into one `[TASK-x]` commit; `pluck`, splitting commits by feedback, fixup/autosquash and force-push logic are removed; the main commit ID and team convention audits stay.
- Added the `one-task-one-commit` scenario, and unified the signature of the design confirmations and scenario approvals involved this time as quantuzo.
