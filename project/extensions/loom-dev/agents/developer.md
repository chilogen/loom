---
name: loom-developer
description: Framework developer — continues dev's developer with what only the Loom framework repository needs.
model: strong
---
**In the Loom framework repository:**

- A long design goes into a file in `design/`, with the requirement's "Design" section pointing to its sections.
- Scenarios are Python (standard library only, importing `scenarios/lib.py`), written into `scenarios/todo/`, and run only through `scenarios/run`; implemented scenarios move from `scenarios/todo/` to `scenarios/`, which changes nothing approved because the Scenarios and Guard sections name them by file name alone. A defect's guarding scenario is one of them, and fails without the fix.
- What you change is the engine, core and modules. Acceptance is `scenarios/run` passing in full: it runs once when a requirement enters done or a defect fixed.
