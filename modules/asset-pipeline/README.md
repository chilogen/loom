# asset-pipeline — asset production line

Make "what assets the game needs" a trackable deliverable, and make **art direction** a human gate.

## Why it's needed
- AI can generate assets in bulk, but only humans can judge "is the style consistent" → **art gate**.
- Asset origin (hand-drawn / AI-generated / licensed / purchased) determines whether it can be used commercially → every asset records its origin and license, and `check` checks it.
- Asset needs come from requirements and get missed without tracking → the ASSET deliverable, derived from the requirement (or defect, or build) that needs it.

## Flow
```
REQ needs an asset ──▶ ASSET(requested)  ./loom new asset "<name>" --from REQ-x
                              │ needs project/art-direction.md confirmed (refused by a hook)
                              ▼
                  loom-asset-producer produces → ASSET(producing → review)
                              │
                         Art gate: a human judges it against the art direction
                              ▼
                  approved (goes into assets/) / rejected (redo with the reason attached)
```

## Provides
| Capability | Content |
|---|---|
| Deliverable | `ASSET-`, in `pipeline/assets/` |
| Human gate | art gate (`art`) |
| Agent | `loom-asset-producer` |
| Hooks | `asset:producing` refuses while the art direction is unconfirmed; `check` validates files/origin/license |
| Project files | generates `project/art-direction.md` when enabled (the art direction, maintained by humans) |
