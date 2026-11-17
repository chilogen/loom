"""Rules pack: render the jit-rules judgment units in each module's rules/, assemble them into .jitr/loom, and attach it to the project's jitr profile."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from ..ledger.base import GENERATED_HEADER, die, is_git, main_worktree
from ..ledger.module import Module
from ..ledger.registry import Registry
from ..ledger.pipeline import slugify


RULES_PACK = ".jitr/loom"       # jit-rules rules pack: assembled from each module's rules/, referenced in the profile by the relative path "loom"


RULE_SLOT = re.compile(r"\{\{\s*([\w.:/-]+?)(?:\|(\w+))?\s*\}\}")


def rule_title(path: Path) -> str:
    m = re.search(r"^title:\s*(.+)$", path.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def render_rule(reg: Registry, m: Module, path: Path) -> str:
    """Replace placeholders in rules with assembly-time values so rules are self-contained: when config changes, the rules pack hash changes and jitr asks for reconfirmation.

    {{cfg.<key>}}        this module's config (loom.toml's [module.<name>] overrides module.toml's [config])
    {{gate_fields}}     fields only humans may fill (gate fields, plus those modules declare in human_fields)
    {{rule_titles}}     the list of all enabled rules (- `name`: title), generated from rule files, so it can't drift
    {{include:<path>}}  inline a file under this module's rules/ (shared script snippets)
    Filters: |py → Python literal; |alt → regex alternation a|b|c; none → as-is (non-strings written as JSON)
    """
    ctx = {"gate_fields": sorted(gate_field_names(reg)),
           "rule_titles": "\n".join(f"- `{r.stem}`: {rule_title(r)}" for x in reg.enabled for r in x.rules())}
    ctx.update({f"cfg.{k}": v for k, v in reg.module_config(m).items()})
    rules_dir = (m.dir / "rules").resolve()

    def fill(mt):
        key, flt = mt.group(1), mt.group(2)
        if key.startswith("include:"):
            f = (rules_dir / key[8:]).resolve()
            if not f.is_relative_to(rules_dir) or not f.is_file():
                die(f"{path}: can't find {key[8:]} to inline")
            return f.read_text(encoding="utf-8").rstrip("\n")
        if key not in ctx:
            die(f"{path}: unknown placeholder {{{{{key}}}}} (available: {', '.join(sorted(ctx))})")
        v = ctx[key]
        if flt == "py":
            return repr(v)
        if flt == "alt":
            return "|".join(re.escape(x) for x in v)
        if flt:
            die(f"{path}: unknown filter |{flt} (available: py, alt)")
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

    return RULE_SLOT.sub(fill, path.read_text(encoding="utf-8"))


def rules_pack(reg: Registry) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for m in reg.enabled:
        for r in m.rules():
            key = f"{RULES_PACK}/units/{r.name}"
            if key in out:
                die(f"rule name conflict: {r.name} (module {m.name})")
            out[key] = render_rule(reg, m, r).encode()
    if out:
        # The pack's version comes from the content of the rules: generated files are determined only by their sources and carry no engine version (versions are tags on assembled commits, see ./loom upgrade)
        digest = hashlib.sha256(b"".join(k.encode() + b"\0" + v for k, v in sorted(out.items()))).hexdigest()[:12]
        out[f"{RULES_PACK}/pack.yaml"] = (
            f"# {GENERATED_HEADER}\nname: loom\nversion: {digest}\n"
            "description: Loom's process rules — remind or stop at the moment a boundary is crossed, instead of asking you to read the manual first\n").encode()
    return out


def gate_field_names(reg: Registry) -> set[str]:
    """Fields only a human may fill: each gate's fields, plus those modules declare in human_fields."""
    return {f for g in reg.gates for f in g.get("fields", [])} | reg.human_fields


# ---------------------------------------------------------------- jit-rules bridge
def _jitr(root: Path, *args) -> subprocess.CompletedProcess | None:
    exe = shutil.which("jitr")
    return subprocess.run([exe, *args], cwd=root, capture_output=True, text=True) if exe else None


def _loom_pack(root: Path) -> dict | None:
    """The rules pack as this directory's jitr profile lists it (status ok / modified / missing), or None when it isn't listed. jitr is always asked
    about "the profile of this directory", never by name: names repeat across checkouts of one repository."""
    r = _jitr(root, "pack", "list", "--json")
    if not r or r.returncode:
        return None
    return next((p for p in json.loads(r.stdout).get("data", []) if p.get("name") == "loom"), None)


def jitr_refresh(root: Path):
    """After ./loom sync rewrites the rules pack, make jitr reconfirm (jitr only delivers content that was tested and not changed since); the lock
    it rewrites is committed with the change, so every checkout that gets the pack gets its confirmation too."""
    if not (root / ".jitr" / "profile.yaml").is_file() or not _loom_pack(root):
        return
    r = _jitr(root, "pack", "update", "loom")
    print("  ~ jitr rules pack updated" if r.returncode == 0 else f"  ! jitr pack update loom failed:\n{(r.stderr or r.stdout).strip()}")


def jitr_forget(root: Path) -> bool:
    """Before this directory goes away, unregister the jitr profile registered there: a registered path that no longer exists breaks jitr for every project.
    True when nothing is left registered there (no profile, no jitr, unregistered, or never registered)."""
    prof = root / ".jitr"
    if not (prof / "profile.yaml").is_file() or not shutil.which("jitr"):
        return True
    if _jitr(root, "profile", "unregister", str(prof)).returncode == 0:
        print(f"  - jitr profile {prof} unregistered")
        return True
    r = _jitr(root, "profile", "list", "--json")
    if r.returncode == 0 and not any(Path(x.get("path", "")).resolve() == prof.resolve() for x in json.loads(r.stdout).get("data", [])):
        return True
    print(f"  ! jitr profile {prof} couldn't be unregistered: {(r.stderr or r.stdout).strip()}")
    return False


def _register(jdir: Path) -> bool:
    """Register this checkout's profile with jitr: its registry holds absolute paths, so each checkout registers its own. Already registered is done."""
    r = _jitr(jdir, "profile", "list", "--json")
    if r and r.returncode == 0 and any(Path(x.get("path", "")).resolve() == jdir.resolve() for x in json.loads(r.stdout).get("data", [])):
        return True
    r = _jitr(jdir, "profile", "register", str(jdir))
    out = (r.stderr or r.stdout).strip()
    if r.returncode and "已注册" not in out:
        print(f"  ! jitr profile register failed: {out}")
        return False
    return True


def jitr_setup(root: Path):
    """Have jitr deliver the rules pack in this checkout. The profile (.jitr/profile.yaml, the pack by the relative source "loom") and jitr's lock
    are the repository's: they travel with the rules and land with them, so a checkout that has them only registers. A project that has none yet
    gets them written and the pack confirmed once, to be committed."""
    if not shutil.which("jitr"):
        print("  ! jitr isn't installed: process rules won't be delivered automatically (run ./loom setup again after installing)")
        return
    if not (root / RULES_PACK / "pack.yaml").is_file():
        return
    jdir = root / ".jitr"
    prof = jdir / "profile.yaml"
    if not prof.is_file():
        name = slugify((main_worktree(root) if is_git(root) else root).name) or "game"   # the repository's name, the same from any checkout
        prof.write_text(f"name: {name}\npacks:\n  - name: core\n    source: builtin\n  - name: loom\n    source: loom\nsettings: {{}}\n", encoding="utf-8")
        print(f"  + .jitr/profile.yaml (jitr profile {name}; commit it with .jitr/jitr.lock)")
    if not _register(jdir):
        return
    if (_loom_pack(root) or {}).get("status") != "missing":
        return
    # The pack isn't confirmed in the lock yet: jitr resolves an unconfirmed source against its working directory, so confirm it from .jitr/.
    r = _jitr(jdir, "pack", "update", "loom")
    if r.returncode:
        print(f"  ! jitr pack update loom failed:\n{(r.stderr or r.stdout).strip()}")
        return
    print("  + jitr rules pack loom attached (see it with jitr unit list)")
