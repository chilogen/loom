# Record the session locator when issuing an order

Raised by: quantuzo, 2026-11-11
Design: `design/posting.md` "Two kinds of record, each recording one thing"
About: order, session

In the design, when a harness issues an order it can give `./loom` a session locator, which `./loom` only stores and never reads, for that harness's interface to jump back to the session. There's nowhere to store it now.
