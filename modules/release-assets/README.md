# release-assets — large files stay out of git

The asset manifest `assets.manifest` goes into git; asset files are stored by content hash in GitHub Releases (or a shared directory).

```
In git: assets.manifest          In GitHub Releases (asset repository):
  <sha256> <size> assets/sfx/parry.wav     loom-blobs-3f/  3f9a… (the file name is the content hash)
  <sha256> <size> assets/art/hero.psd      loom-blobs-a0/  a07c…
```

- **Manifest in git, files in the store.** One asset per line; the manifest travels with a requirement's branch and lands with it, so asset versions always match code versions. A conflict happens only when two pieces of work change the same asset — a real conflict a human decides.
- Files are stored by content hash: the same file is stored once, old versions stay retrievable, and checking out any past commit gets the assets of that time.
- `./loom assets push` uploads added and changed files and updates the manifest (commit it with the code); `./loom assets pull` fetches what the manifest names. A workspace an order prepares is pulled automatically.
- Which files count as assets is `[module.release-assets] track / keep` in `loom.toml`; they're written into `.gitignore`, and `./loom check` refuses large files committed to git by mistake.
- **Build artifacts** go to a Release too: `./loom assets publish --build BUILD-7 game.zip` creates a prerelease `build-<version>` in the game repository for playtesters to download; the link is written back into the build.
- Suggest a separate empty repository as the asset store (`repo = "you/my-game-assets"`), so the game repository's Releases page isn't flooded with storage shards. Without GitHub, `backend = "dir"` points to a NAS or a synced directory.

| Capability | Content |
|---|---|
| Commands | `loom assets status / push [path] [--prune] / pull [--force] / publish <tag> <files…> / publish --build <BUILD-ID> <files…> / init` |
| hook `workspace:ready` | pulls assets into a workspace when it becomes ready |
| hook `setup` | writes the `.gitignore` block; installs a git hook that runs `assets pull` automatically after switching branches/merging |
| hook `check` | the manifest is well-formed; no large files were committed to git |
| Rules | see `rules/` (`./loom modules` lists the titles) |

Prerequisite for the GitHub backend: install the GitHub CLI and `gh auth login`. Suggest creating an empty asset repository (with at least one commit) and filling it in as `repo`.
Limits: GitHub Release single file < 2GiB; each storage shard (by the first two characters of the hash, 256 in all) holds at most 1000 files.
Local cache: `~/.cache/loom/blobs/`, shared across workspaces and branches.
