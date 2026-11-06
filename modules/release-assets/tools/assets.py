"""release-assets: the asset manifest goes into git; asset files (content-addressed by sha256) go to a GitHub Release or a shared directory.

Each line of the manifest assets.manifest: <sha256> <size> <path>, sorted by path — one asset per line, merged line by line like code when branches merge,
A conflict happens only when two branches change the same asset (exactly the real conflict a human needs to decide).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from fnmatch import fnmatch
from pathlib import Path

import loom

ROOT = Path(os.environ["LOOM_ROOT"])


def cfg(key, default=""):
    v = os.environ.get(f"LOOM_CFG_{key.upper()}", default)
    if isinstance(v, str) and v[:1] in "[{":
        return json.loads(v)
    return v


MANIFEST = ROOT / cfg("manifest", "assets.manifest")
TRACK, KEEP = cfg("track", []), cfg("keep", [])
GH_LIMIT = 2 * 1024 ** 3


def die(msg):
    sys.exit(f"loom assets: {msg}")


def run(cmd, cwd=ROOT, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        die(f"{' '.join(map(str, cmd))} failed:\n{(r.stderr or r.stdout).strip()}")
    return r


def common_dir() -> Path:
    return Path(run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"]).stdout.strip())


def match(rel: str, pats) -> bool:
    return any(fnmatch(rel, p) if "/" in p else fnmatch(rel.rsplit("/", 1)[-1], p) for p in pats)


def tracked(rel: str) -> bool:
    return match(rel, TRACK) and not match(rel, KEEP)


# ------------------------------------------------------------------ manifest and local state
def read_manifest() -> dict[str, tuple[str, int]]:
    out = {}
    if MANIFEST.is_file():
        for n, line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split(" ", 2)
            if len(parts) != 3 or len(parts[0]) != 64:
                die(f"{MANIFEST.name}:{n} malformed: {line}")
            out[parts[2]] = (parts[0], int(parts[1]))
    return out


def write_manifest(m: dict):
    lines = ["# loom asset manifest: asset files aren't in git; get them with ./loom assets pull. Format: <sha256> <bytes> <path>"]
    lines += [f"{sha} {size} {path}" for path, (sha, size) in sorted(m.items())]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")


STATE_FILE = None


def load_state() -> dict:
    global STATE_FILE
    STATE_FILE = common_dir() / "loom-assets.json"
    s = json.loads(STATE_FILE.read_text()) if STATE_FILE.is_file() else {}
    s.setdefault("hash", {})
    s.setdefault("synced", {}).setdefault(str(ROOT), {})
    return s


def save_state(s):
    STATE_FILE.write_text(json.dumps(s, ensure_ascii=False))


def file_sha(p: Path, state) -> str:
    st = p.stat()
    key = str(p.resolve())
    c = state["hash"].get(key)
    if c and c[0] == st.st_mtime_ns and c[1] == st.st_size:
        return c[2]
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    state["hash"][key] = [st.st_mtime_ns, st.st_size, h.hexdigest()]
    return h.hexdigest()


def local_files() -> list[str]:
    """Files in the workspace covered by track rules (they are already ignored by .gitignore)."""
    out = run(["git", "ls-files", "--others", "--ignored", "--exclude-standard", "-z"]).stdout.split("\0")
    return sorted(f for f in out if f and not f.startswith(".ledger/") and tracked(f))


# ------------------------------------------------------------------ storage backends
def cache_dir() -> Path:
    d = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "loom" / "blobs"
    d.mkdir(parents=True, exist_ok=True)
    return d


class DirStore:
    def __init__(self):
        if not cfg("dir"):
            die("the dir backend needs [module.release-assets] dir configured")
        self.base = Path(os.path.expanduser(cfg("dir")))

    def _p(self, sha):
        return self.base / "blobs" / sha[:2] / sha

    def has(self, sha):
        return self._p(sha).is_file()

    def put(self, sha, src: Path):
        self._p(sha).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, self._p(sha))

    def get(self, sha, dst: Path):
        if not self.has(sha):
            die(f"{sha} missing from storage")
        shutil.copyfile(self._p(sha), dst)

    def publish(self, tag, files, title, notes, prerelease, target):
        d = self.base / "releases" / tag
        d.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy2(f, d / Path(f).name)
        (d / "RELEASE.md").write_text(f"# {title}\n\ncommit: {target}\n\n{notes}\n", encoding="utf-8")
        return str(d)


class GitHubStore:
    """One Release per first two characters of the sha (loom-blobs-xx); file names in the Release are the sha256.
    256 shards × 1000 files per Release; single-file limit 2GiB."""

    def __init__(self):
        if not shutil.which("gh"):
            die("needs the GitHub CLI: https://cli.github.com/ ; after installing, gh auth login")
        self.repo = cfg("repo") or run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"]).stdout.strip()
        self._names: dict[str, set | None] = {}

    def _tag(self, sha):
        return f"loom-blobs-{sha[:2]}"

    def _list(self, tag):
        if tag not in self._names:
            r = run(["gh", "release", "view", tag, "--repo", self.repo, "--json", "assets", "-q", ".assets[].name"], check=False)
            self._names[tag] = set(r.stdout.split()) if r.returncode == 0 else None
        return self._names[tag]

    def has(self, sha):
        names = self._list(self._tag(sha))
        return bool(names) and sha in names

    def put(self, sha, src: Path):
        if src.stat().st_size >= GH_LIMIT:
            die(f"{src} exceeds GitHub Release's 2GiB single-file limit; split or compress it")
        tag = self._tag(sha)
        if self._list(tag) is None:
            run(["gh", "release", "create", tag, "--repo", self.repo, "--prerelease", "--title", f"loom blobs {sha[:2]}",
                 "--notes", "Loom asset storage shard (content-addressed), managed by ./loom assets. Do not modify or delete by hand."])
            self._names[tag] = set()
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d) / sha
            shutil.copyfile(src, tmp)
            run(["gh", "release", "upload", tag, str(tmp), "--repo", self.repo, "--clobber"])
        self._names[tag].add(sha)

    def get(self, sha, dst: Path):
        with tempfile.TemporaryDirectory() as d:
            run(["gh", "release", "download", self._tag(sha), "--repo", self.repo, "--pattern", sha, "--dir", d])
            shutil.move(str(Path(d) / sha), dst)

    def publish(self, tag, files, title, notes, prerelease, target):
        cmd = ["gh", "release", "create", tag, *map(str, files), "--title", title, "--notes", notes]
        if prerelease:
            cmd.append("--prerelease")
        if target:
            cmd += ["--target", target]
        run(cmd)  # builds are released to the game repository itself (where playtesters download them)
        return run(["gh", "release", "view", tag, "--json", "url", "-q", ".url"]).stdout.strip()


def store():
    return {"github": GitHubStore, "dir": DirStore}.get(cfg("backend", "github"), lambda: die("unknown backend"))()


def fetch_blob(st, sha) -> Path:
    c = cache_dir() / sha
    if not c.is_file():
        st.get(sha, c)
        h = hashlib.sha256(c.read_bytes()).hexdigest()
        if h != sha:
            c.unlink()
            die(f"downloaded content failed verification: {sha}")
    return c


# ------------------------------------------------------------------ commands
def compute_status(state):
    man = read_manifest()
    synced = state["synced"][str(ROOT)]
    rows = {"new": [], "modified": [], "outdated": [], "missing": [], "ok": []}
    for path, (sha, _) in man.items():
        p = ROOT / path
        if not p.is_file():
            rows["missing"].append(path)
            continue
        cur = file_sha(p, state)
        if cur == sha:
            rows["ok"].append(path)
        elif synced.get(path) == cur:
            rows["outdated"].append(path)   # unchanged locally, only the manifest was updated (after switching branches/merging)
        else:
            rows["modified"].append(path)
    rows["new"] = [f for f in local_files() if f not in man]
    return man, rows


def cmd_status():
    state = load_state()
    man, rows = compute_status(state)
    save_state(state)
    labels = {"new": "new file (push adds it to the manifest)", "modified": "modified locally (push uploads it)",
              "outdated": "manifest updated (get it with pull)", "missing": "missing locally (get it with pull)"}
    for k, label in labels.items():
        if rows[k]:
            print(f"■ {label} ({len(rows[k])})")
            print("\n".join("  " + x for x in rows[k]))
    print(f"manifest has {len(man)} assets, {len(rows['ok'])} in sync")
    in_git = [f for f in run(["git", "ls-files"]).stdout.splitlines() if tracked(f)]
    if in_git:
        print("⚠ these large files were committed to git (git rm --cached, then push):\n" + "\n".join("  " + f for f in in_git))


def cmd_push(paths, prune):
    state = load_state()
    man, rows = compute_status(state)
    targets = [p.rstrip("/") for p in paths] if paths else rows["new"] + rows["modified"]
    st = store() if targets else None
    synced = state["synced"][str(ROOT)]
    for rel in targets:
        p = ROOT / rel
        if not p.is_file():
            die(f"{rel} doesn't exist")
        if not tracked(rel):
            die(f"{rel} isn't covered by the track rules (manage it with git directly, or adjust track in loom.toml)")
        sha = file_sha(p, state)
        if not st.has(sha):
            print(f"  ↑ {rel} ({p.stat().st_size // 1024} KiB)")
            st.put(sha, p)
        man[rel] = (sha, p.stat().st_size)
        synced[rel] = sha
    if prune:
        for rel in rows["missing"]:
            print(f"  - {rel}")
            man.pop(rel, None)
            synced.pop(rel, None)
    write_manifest(man)
    save_state(state)
    print(f"updated {MANIFEST.name}; commit it together with the related code")


def cmd_pull(force, quiet):
    if not MANIFEST.is_file():
        return
    state = load_state()
    man, rows = compute_status(state)
    synced = state["synced"][str(ROOT)]
    todo = rows["missing"] + rows["outdated"] + (rows["modified"] if force else [])
    st = store() if todo else None
    for rel in todo:
        sha = man[rel][0]
        blob = fetch_blob(st, sha)
        dst = ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(blob, dst)
        synced[rel] = sha
        if not quiet:
            print(f"  ↓ {rel}")
    # Files no longer in the manifest and unchanged locally: delete, so the workspace matches the current branch
    for rel, sha in list(synced.items()):
        if rel not in man:
            p = ROOT / rel
            if p.is_file() and file_sha(p, state) == sha:
                p.unlink()
                if not quiet:
                    print(f"  - {rel}")
            synced.pop(rel)
    save_state(state)
    if rows["modified"] and not force:
        print(f"loom assets: {len(rows['modified'])} assets have local changes, not overwritten (push to upload, or pull --force to discard)")


def cmd_publish(args):
    build = None
    if args and args[0] == "--build":
        build, args = args[1], args[2:]
    reg = loom.Registry(ROOT)
    pl = loom.Pipeline(reg)
    if build:
        b = pl.get(build)
        tag = f"build-{b.meta.get('version') or b.meta.get('title')}"
        files = args
        notes = "\n\n".join(f"## {blk.title}\n{loom.strip_comments(b.section('@' + blk.anchor))}"
                              for blk in loom.template_blocks(reg, "build") if blk.anchor in ("run", "changes", "known-issues", "focus"))
        title, pre, target = f"{build} {b.meta.get('title')} (playtest build)", True, b.meta.get("commit", "")
    else:
        if not args:
            die("usage: loom assets publish <tag> <files...>  or  loom assets publish --build <BUILD-ID> <files...>")
        tag, files = args[0], args[1:]
        title, notes, pre = tag, f"Release {tag}", False
        target = run(["git", "rev-parse", tag], check=False).stdout.strip()
    if not files:
        die("no files to publish")
    url = store().publish(tag, [ROOT / f for f in files], title, notes, pre, target)
    print(f"released {tag}: {url}")
    if build:
        subprocess.run([sys.executable, str(Path(os.environ["LOOM_HOME"]) / "loom.py"), "--root", str(ROOT),
                        "set", build, f"release={url}"])


HOOK = """#!/bin/sh
# loom:release-assets — automatically pull the assets in the current branch's manifest after switching branches / merging
[ "$3" = "0" ] && exit 0
[ -x ./loom ] && ./loom assets pull --quiet || true
"""


def cmd_init():
    lines = list(TRACK) + [f"!{k}" for k in KEEP]
    lines += [f"!{p[:-2]}**/" for p in TRACK if p.endswith("/**")]  # allow re-including keep files under ignored directories
    lines.append(f"!{MANIFEST.name}")
    if loom.write_gitignore_block(ROOT, "release-assets", lines):
        print("  ~ .gitignore (loom:release-assets)")
    hooks = Path(run(["git", "rev-parse", "--path-format=absolute", "--git-path", "hooks"]).stdout.strip())
    try:
        if not str(hooks).startswith(str(common_dir())):
            raise PermissionError(f"core.hooksPath points outside the repository: {hooks}")
        hooks.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"  ! auto-pull hook not installed ({e}); run ./loom assets pull by hand after switching branches")
        hooks = None
    for name in ("post-checkout", "post-merge") if hooks else ():
        h = hooks / name
        if h.is_file() and "loom:release-assets" not in h.read_text():
            print(f"  ! {h} already exists, not overwritten; add it by hand: ./loom assets pull --quiet")
            continue
        h.write_text(HOOK)
        h.chmod(0o755)
    print("Asset management ready")


def cmd_check():
    read_manifest()
    in_git = [f for f in run(["git", "ls-files"]).stdout.splitlines() if tracked(f)]
    if in_git:
        die("large files were committed to git: " + ", ".join(in_git[:10]) + " (git rm --cached, then ./loom assets push)")


def dirty(_ev) -> bool:
    """Judgment for rule loom.assets-unpushed: there are added or changed assets not yet uploaded."""
    if not MANIFEST.is_file() and not local_files():
        return False
    state = load_state()
    _, rows = compute_status(state)
    save_state(state)
    return bool(rows["new"] or rows["modified"])


def main(argv):
    act = argv[0] if argv else "status"
    rest = argv[1:]
    if act == "status":
        cmd_status()
    elif act == "push":
        cmd_push([x for x in rest if not x.startswith("--")], "--prune" in rest)
    elif act == "pull":
        cmd_pull("--force" in rest, "--quiet" in rest)
    elif act == "publish":
        cmd_publish(rest)
    elif act == "init":
        cmd_init()
    elif act == "check":
        cmd_check()
    elif act == "dirty":
        loom.guard_main({"dirty": dirty}, "dirty")
    else:
        die(f"unknown action {act}")


if __name__ == "__main__":
    main(sys.argv[1:])
