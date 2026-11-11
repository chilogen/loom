# An order taken for the wrong role shouldn't claim the task

Raised by: quantuzo, 2026-11-11
Design: none yet (related: `design/posting.md` "Order: one role, one ID, one claim")
About: order, claim, role

Taking an order is claiming, currently regardless of role: running `./loom order TASK-x --as reviewer` on a task in `todo` claims it as `owner: reviewer` and sets it `doing`. `./loom run` doesn't dispatch like that; it only happens when someone takes the wrong order by hand. The engine doesn't know roles, so which role can claim what must be declared by modules, and how to declare it hasn't been thought out.
