**Asset rules (asset-pipeline)**
- An asset a requirement needs is an `ASSET-` derived from it: `./loom new asset "<name>" --from REQ-x --set type=<…>`.
- Read `project/art-direction.md` before producing; while it isn't confirmed by a human, `asset:producing` is refused — push for human confirmation then, don't go around it.
- AI-generated assets must state the tool/model, prompt, seed or parameters in `## Generation record`, for reproduction and license audits.
- External assets (licensed/purchased) must fill in `license` and cite the source in the body.
- Assets can be referenced by `game/` only after `approved`.
