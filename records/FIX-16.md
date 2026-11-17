---
id: FIX-16
title: engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given
---
# FIX-16 engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-16 -->

## Thoughts <!-- @thoughts -->
- 2026-11-17 developer: Cause: init writes str(LOOM_DIR) into the lock, and LOOM_DIR = Path(__file__).resolve()…; CPython also realpaths sys.path[0], so even __file__ unresolved would already be the real path — the invoked path must come from sys.argv[0] (os.path.abspath, no resolve), used only when it is this engine's loom.py, else fall back to LOOM_DIR. upgrade writes the source as given by --source or the old lock, never LOOM_DIR, so it has no such issue.
- 2026-11-17 developer: caused_by: REQ-1 introduced the one-line loom.lock and init's write_lock(root, str(LOOM_DIR), ...) (8d371b9); REQ-20 (92d474b) only added the version field to the same calls and wrote the approved scenario that exposed it. The resolved LOOM_DIR as engine location predates both (initial commit), but recording it in loom.lock starts with REQ-1.

## Changes <!-- @changes -->
- loomkit/ledger/base.py: engine_dir_as_invoked() — the engine directory as invoked (os.path.abspath of argv[0], symlinks kept) when argv[0] is this engine's loom.py, else LOOM_DIR. loomkit/commands/init.py: both lock writes use it in place of str(LOOM_DIR); LOOM_DIR and its other uses unchanged; upgrade unchanged (writes the source as given). Guard header set to Approved: quantuzo and moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
- 2026-11-17 Before the fix: scenarios/run scenarios/todo/init-lock-path-as-given.py FAIL (lock records …/real/upstream, expected …/link/upstream), with the symlinked TMPDIR and with TMPDIR set to its resolved path.
- 2026-11-17 After the fix, under the real symlinked TMPDIR (/tmp/bm1000/… → /home/a/.cache/botmux/session-tmp/…): scenarios/run init-lock-path-as-given engine-by-lock init-with-practice fresh-game lock-latest-version all pass.
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)
