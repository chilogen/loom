**Asset rules (asset-pipeline)**
- Every item in the "Asset needs" table of a thread's spec needs a matching `ASSET-` (created by planner: `./loom new asset "<name>" --from THREAD-xxxx --set type=<…>`).
- Read `project/art-direction.md` before producing; while it isn't confirmed by a human, `asset:producing` is refused — push for human confirmation then, don't go around it.
- AI-generated assets must state the tool/model, prompt, seed or parameters in `## Generation record`, for reproduction and license audits.
- External assets (licensed/purchased) must fill in `license` and cite the source in the body.
- Assets can be referenced by `game/` only after `approved`.
