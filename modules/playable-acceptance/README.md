# playable-acceptance — independent pre-merge play

Enabling this optional module is the whole workflow choice. It automatically adds an independent playable-acceptance condition before a requirement may enter `done`; without the module, dev behaves unchanged.

The developer writes each approved scenario in `@scenarios` as `- <reference>: <behavior>` (for example, `- reset-cart: resetting returns the cart to its start`; `—`, `–`, or `-` may also separate a space-free, colon-free `<reference>` from the behavior, and every reference must be unique). Loom validates these references fail-fast on entering `building` and again on `./loom acceptance submit <REQ-ID>`.

The developer commits a candidate and runs `./loom acceptance submit <REQ-ID>`. When `[module.dev] verify` is configured, Loom runs it first on that clean candidate and refuses submission without creating an `ACCEPT-` if it fails or dirties the worktree; on a clean pass, Loom records a tamper-resistant `verify_*` attestation directly on the pinned `ACCEPT-` deliverable. Loom queues a fresh `play-acceptor` order containing the exact candidate, the source requirement's already confirmed Design and approved Scenarios, any submit-time verification summary, and the canonical `scenario=<reference>` keys to assess. It contains neither the developer conversation nor another play guide.

The acceptor autonomously uses the consuming project's existing environment and player-visible product paths. The module is engine-neutral: it does not initialize Unity or another engine, launch a player, generate input scripts, expose test-only state controls, or prescribe whether continuous play should reset or restart. Those are execution choices made from the real project and its approved criteria.

Each approved scenario receives one `pass`, `fail`, or `unable` assessment with an observation and optional evidence locator. Only a complete all-pass verdict for the current commit permits landing. When landing the exact same clean commit with the exact same `[module.dev] verify` command, `dev` reuses the trusted submit-time attestation from the passing `ACCEPT-` instead of running `verify` a second time; any commit change, rebase, dirty worktree, or command change forces a fresh `verify` run. Failure and inability are shown back to the developer; another product commit makes the old verdict stale.

This is conformance review of an unmerged candidate. `playtest-kit` remains a separate post-main human exploration loop whose feedback can create future work and constrain release; neither lifecycle supplies the other's verdict.

