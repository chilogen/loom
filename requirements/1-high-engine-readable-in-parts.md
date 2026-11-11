# Changing one part of the engine doesn't require reading the whole engine first

Raised by: quantuzo, 2026-11-11
Design: none yet
About: engine

When implementing orders, the entry point for judgments and the driver, about 3000 lines were read before starting, about a third of it caused by structure:

- Every file in `loomkit/` imports its upstream files wholesale with `from .x import *`. Seeing a name, you can't tell where it comes from without reading all the upstream files.
- core's words are hard-coded in the engine. The design says the engine doesn't know words like thread and task, but `derived_next`, `entry_problems` and `check.py` check `doc.kind == "task"`, `"thread"`, `"build"` directly. Changing one practice means reading both `core/module.toml` and the engine.
- `loomkit/deliverables.py` holds eight things: new, show, set, add, resolve, claim, board, snag handoff; using one or two of its functions still means paging through the whole file.
