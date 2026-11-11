# A project can require certain judgments to be made by hand

Raised by: quantuzo, 2026-11-11
Design: `design/posting.md` "Doing and judging each have their own entry"
About: gate, judgment

Currently every gate has two paths: a human approves by hand on the page, or an Agent posts by proxy with `LOOM_GATE_BY`. The ledger records which one, but a project has no way to require that a gate accept only by hand.
