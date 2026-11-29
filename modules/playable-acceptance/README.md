# playable-acceptance — independent pre-merge play

Enabling this optional module is the whole workflow choice. It automatically adds an independent playable-acceptance condition before a requirement may enter `done`; without the module, dev behaves unchanged.

The developer writes each approved scenario in `@scenarios` as `- <reference>: <behavior>` (for example, `- reset-cart: resetting returns the cart to its start`; `—`, `–`, or `-` may also separate a space-free, colon-free `<reference>` from the behavior, and every reference must be unique). Loom validates these references fail-fast on entering `building` and again on `./loom acceptance submit <REQ-ID>`.

The developer commits a candidate and runs `./loom acceptance submit <REQ-ID>`. Loom pins that commit in an `ACCEPT-` deliverable and queues a fresh `play-acceptor` order. The order contains the exact candidate, the source requirement's already confirmed Design and approved Scenarios, and the canonical `scenario=<reference>` keys to assess. It contains neither the developer conversation nor another play guide.

The acceptor autonomously uses the consuming project's existing environment and player-visible product paths. The module is engine-neutral: it does not initialize Unity or another engine, launch a player, generate input scripts, expose test-only state controls, or prescribe whether continuous play should reset or restart. Those are execution choices made from the real project and its approved criteria.

Each approved scenario receives one `pass`, `fail`, or `unable` assessment with an observation and optional evidence locator. Only a complete all-pass verdict for the current commit permits landing. Failure and inability are shown back to the developer; another product commit makes the old verdict stale.

This is conformance review of an unmerged candidate. `playtest-kit` remains a separate post-main human exploration loop whose feedback can create future work and constrain release; neither lifecycle supplies the other's verdict.

