"""Rules pack: render the jit-rules judgment units in each module's rules/, assemble them into .jitr/loom, and attach it to the project's jitr profile."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from ..ledger.base import GENERATED_HEADER, die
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


def jitr_profile(root: Path) -> str:
    f = root / ".jitr" / "profile.yaml"
    m = re.search(r"^name:\s*(\S+)", f.read_text(encoding="utf-8"), re.M) if f.is_file() else None
    return m.group(1) if m else ""


def jitr_refresh(root: Path):
    """After the rules pack changes, make jitr reconfirm (jitr only delivers content that was tested and not changed since)."""
    name = jitr_profile(root)
    if not name or not (r := _jitr(root, "pack", "list", "--profile", name, "--json")) or r.returncode:
        return
    if not any(p.get("name") == "loom" for p in json.loads(r.stdout).get("data", [])):
        return
    r = _jitr(root, "pack", "update", "loom", "--profile", name)
    print("  ~ jitr rules pack updated" if r.returncode == 0 else f"  ! jitr pack update loom failed:\n{(r.stderr or r.stdout).strip()}")


def jitr_setup(root: Path):
    """Attach the rules pack to the project's jitr profile: if there is no profile, create and register one."""
    if not shutil.which("jitr"):
        print("  ! jitr isn't installed: process rules won't be delivered automatically (run ./loom setup again after installing)")
        return
    if not (root / RULES_PACK / "pack.yaml").is_file():
        return
    prof = root / ".jitr" / "profile.yaml"
    if not prof.is_file():
        name = slugify(root.name) or "game"
        prof.write_text(f"name: {name}\npacks:\n  - name: core\n    source: builtin\nsettings: {{}}\n", encoding="utf-8")
        print(f"  + .jitr/profile.yaml (jitr profile {name})")
    name = jitr_profile(root)
    r = _jitr(root, "profile", "list", "--json")
    registered = r and r.returncode == 0 and any(
        Path(x.get("path", "")).resolve() == prof.parent.resolve() for x in json.loads(r.stdout).get("data", []))
    if not registered:
        r = _jitr(root, "profile", "register", str(prof.parent))
        if r.returncode:
            print(f"  ! jitr profile register failed: {(r.stderr or r.stdout).strip()}")
            return
    if re.search(r"^\s*- name: loom\s*$", prof.read_text(encoding="utf-8"), re.M):
        jitr_refresh(root)
        return
    r = _jitr(root, "pack", "add", str(root / RULES_PACK), "--profile", name)
    if r.returncode:
        print(f"  ! jitr pack add failed:\n{(r.stderr or r.stdout).strip()}")
        return
    # jitr records absolute paths; change it to "loom" relative to the profile so the repository works on any machine
    abs_src = str((root / RULES_PACK).resolve())
    for f in (prof, prof.parent / "jitr.lock"):
        if f.is_file():
            f.write_text(f.read_text(encoding="utf-8").replace(f"source: {abs_src}", "source: loom"), encoding="utf-8")
    print("  + jitr rules pack loom attached (see it with jitr unit list)")
