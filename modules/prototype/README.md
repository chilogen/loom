# prototype — trying a direction before its design is confirmed

A prototype answers an uncertain direction ("does a parry feel good at 9 frames?") before a human confirms the requirement's design. It isn't a status and adds no step: enable it, and a requirement that needs one gets one.

- It lives in the requirement's own workspace, under `prototypes/<name>/`, so it reaches main only when the requirement lands, and with it.
- Tuning while playing it with the human is recorded as it happens: `./loom add <REQ> tuning change="parry window 6 → 9 frames" said="<their words>"`. It goes into the requirement's work record and lands with it.
- Prototype code is disposable: production code (`game/`, `tools/`; `[module.prototype] production` in `loom.toml`) doesn't reference `prototypes/`. What carries over is rewritten to production standards; `./loom check` names any file that still leans on a prototype.
