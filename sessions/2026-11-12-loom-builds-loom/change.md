# Changes

- The requirement is claimed from `requirements/` into this session.
- New design `design/project.md` (confirmed by quantuzo): a project is one locked engine version, one practice, and the project's own content; core keeps only what holds when the practice is swapped; the engine doesn't live in the project, and the repository has only a one-line lock; the framework development practice is the framework repository's own extension; rules that hold on both sides exist only once.
- `design/engine-words.md`: "priority" and "about" added to the ledger words the engine knows (a consequence of the new design).
- `requirements/1-high-readable-page.md`: used to preserve "copy `.loom/` into a game repository and it runs", now "depends only on the Python standard library and runs once the engine is fetched" (quantuzo agreed to fold it into this one).
- The framework code hasn't been touched yet.
