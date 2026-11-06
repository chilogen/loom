# asset-pipeline — asset production line

Make "what assets the game needs" a trackable deliverable, and make **art direction** a human gate.

## Why it's needed
- AI can generate assets in bulk, but only humans can judge "is the style consistent" → **art gate**.
- Asset origin (hand-drawn / AI-generated / licensed / purchased) determines whether it can be used commercially → every asset must record its origin and license, and `check` checks it.
- Asset needs are scattered across threads' specs and get missed without central management → the ASSET deliverable.

## Guides
```
the thread's Spec · Asset needs ──planner──▶ ASSET(requested)
                              │ needs project/art-direction.md confirmed (blocked by a hook)
                              ▼
                  loom-asset-producer produces → ASSET(producing → review)
                              │
                         Art gate: humans review the art direction
                              ▼
                  approved (goes into assets/) / rejected (redo with the reason attached)
```

## Provides
| Capability | Content |
|---|---|
| Deliverable | `ASSET-`, in `pipeline/assets/` |
| Human gate | art gate (`art`) |
| Agent | `loom-asset-producer` |
| Hooks | `asset:producing` blocks an unconfirmed art direction; `check` validates files/origin/license |
| Project files | generates `project/art-direction.md` when enabled (the art direction, maintained by humans) |
