# release-assets — large files stay out of git

The asset manifest `assets.manifest` goes into git, and asset files are stored by content hash in GitHub Releases (or a shared directory). Full description in section 5 of `modules/branching/docs/40-branches.md`.

| Capability | Content |
|---|---|
| Commands | `loom assets status / push [path] [--prune] / pull [--force] / publish <tag> <files…> / publish --build <BUILD-ID> <files…> / init` |
| hook `workspace:ready` | pulls assets into the worktree after `./loom start` checks it out |
| hook `setup` | writes the `.gitignore` block; installs a git hook that runs `assets pull` automatically after switching branches/merging |
| hook `check` | the manifest is well-formed; no large files were committed to git |
| Rules | see `rules/` (`./loom modules` lists the titles) |

Prerequisite: install the GitHub CLI and `gh auth login`. Suggest creating an empty asset repository (with at least one commit) and filling it in as `repo`.
Limits: GitHub Release single file < 2GiB; each storage shard (by the first two characters of the hash, 256 in all) holds at most 1000 files.
Local cache: `~/.cache/loom/blobs/`, shared across worktrees and branches.
