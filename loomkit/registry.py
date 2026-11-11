"""Registry: deliverable kinds, gates, to-dos, hooks, commands and entries provided by enabled modules."""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import datetime as _dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("Loom needs Python 3.11+ (it uses the standard library's tomllib)")

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403


# ====================================================================== registry
class Registry:
    """Merge core + enabled modules + project extensions into one runtime view."""

    def __init__(self, root: Path):
        self.root = root
        self.config = load_config(root)
        self.available = available_modules(root)
        wanted = ["core"] + list(self.config.get("modules", []))
        wanted += [n for n, m in self.available.items() if m.origin == "extension"]  # project extensions are always enabled
        self.enabled: list[Module] = []
        for n in dict.fromkeys(wanted):
            if n not in self.available:
                die(f"loom.toml enables a nonexistent module {n!r} (see available modules with loom modules)")
            self.enabled.append(self.available[n])
        names = {m.name for m in self.enabled}
        for m in self.enabled:
            for r in m.data.get("requires", []):
                if r not in names:
                    die(f"module {m.name} depends on {r}; run loom enable {r} first")

        self.kinds: dict[str, dict] = {}
        self.gates: list[dict] = []
        self.inbox: list[dict] = []
        self.hooks: list[dict] = []
        self.commands: dict[str, dict] = {}
        self.writable: list[dict] = []          # [[writable]]: where an order for some kind of deliverable may write (declared only, not enforced)
        for m in self.enabled:
            for c in m.data.get("commands", []):
                if c["name"] in self.commands:
                    die(f"command name conflict: {c['name']} (module {m.name})")
                self.commands[c["name"]] = dict(c, module=m)
            for k in m.data.get("kinds", []):
                if k["name"] in self.kinds:
                    die(f"deliverable kind conflict: {k['name']} (module {m.name})")
                if any(x["prefix"] == k["prefix"] for x in self.kinds.values()):
                    die(f"ID prefix conflict: {k['prefix']} (module {m.name})")
                k = dict(k, module=m)
                k.setdefault("terminal", [])
                k.setdefault("from_prefixes", [])
                k.setdefault("enums", {})
                k.setdefault("required", {})
                k.setdefault("no_open_questions", [])
                k.setdefault("required_sections", {})
                self.kinds[k["name"]] = k
            self.gates += [dict(g, module=m.name) for g in m.data.get("gates", [])]
            self.inbox += [dict(i, module=m.name) for i in m.data.get("inbox", [])]
            self.hooks += [dict(h, module=m) for h in m.data.get("hooks", [])]
            self.writable += [dict(w, module=m.name) for w in m.data.get("writable", [])]
        for g in self.gates:
            if g["kind"] not in self.kinds:
                die(f"gate {g.get('name', g['id'])} references a kind that isn't enabled: {g['kind']}")
        self.entries: list[Entry] = []
        for m in self.enabled:
            for e in m.data.get("entries", []):
                if e["kind"] not in self.kinds:
                    continue                      # kinds declared for modules not enabled are ignored
                if any(x.kind == e["kind"] and x.name == e["name"] for x in self.entries):
                    die(f"entry name conflict: {e['kind']}.{e['name']} (module {m.name})")
                self.entries.append(Entry(e["kind"], e["name"], e["anchor"], e["line"], e.get("label", ""),
                                          e.get("prefix", ""), e.get("enums", {}), e.get("routed", False), m.name, e.get("blocks", False)))
        self.prefix_to_kind = {k["prefix"]: n for n, k in self.kinds.items()}
        self.ledger = Ledger(root, self.config.get("ledger", {}))
        self.ledger_root = self.ledger.path

    def env(self, m: Module, point: str = "") -> dict:
        env = dict(os.environ, LOOM_ROOT=str(self.root), LOOM_HOME=str(LOOM_DIR), LOOM_MODULE_DIR=str(m.dir),
                   LOOM_LEDGER=str(self.ledger_root), LOOM_POINT=point, PYTHONPATH=str(LOOM_DIR),
                   PYTHONUNBUFFERED="1")
        for k, v in self.module_config(m).items():
            env[f"LOOM_CFG_{k.upper()}"] = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
        return env

    def module_config(self, m: Module) -> dict:
        cfg = dict(m.data.get("config", {}))
        cfg.update(self.config.get("module", {}).get(m.name, {}))
        return cfg

    def kind_of(self, id_: str) -> str:
        return self.prefix_to_kind.get(id_.rsplit("-", 1)[0], "")

    def gate_fields(self, kind: str, status: str) -> list[tuple[str, str]]:
        out = []
        for g in self.gates:
            if g["kind"] == kind and status in g.get("to", []) + g.get("after", []):
                out += [(f, g.get("name", g["id"])) for f in g.get("fields", [])]
        return out

    def template(self, kind: str) -> Path:
        k = self.kinds[kind]
        return k["module"].dir / k["template"]

    def entries_of(self, kind: str) -> list["Entry"]:
        return [e for e in self.entries if e.kind == kind]

    def entry(self, kind: str, name: str) -> "Entry":
        for e in self.entries_of(kind):
            if name in (e.name, e.label, e.prefix):
                return e
        avail = "  ".join(f"{e.name} ({e.label})" if e.label else e.name for e in self.entries_of(kind))
        die(f"{kind} has no entry {name!r}; available: {avail or 'none'}")

    # ---------------------------------------------------------------- hooks
    def run_hooks(self, point: str, doc: "Doc | None" = None, quiet=False) -> list[str]:
        """Run every hook on point and return a list of failures."""
        failures = []
        for h in self.hooks:
            if h.get("on") != point:
                continue
            m: Module = h["module"]
            env = self.env(m, point)  # hook scripts can import loom directly
            if doc:
                env.update(LOOM_ID=doc.id, LOOM_DOC=str(doc.path))
            cmd = h["run"].replace("{module}", str(m.dir)).replace("{python}", sys.executable)
            if not quiet:
                print(f"  ↳ hook {m.name}:{point} — {h.get('description', cmd)}")
            r = subprocess.run(cmd, shell=True, cwd=self.root, env=env, capture_output=True, text=True)
            out = (r.stdout + r.stderr).strip()
            if r.returncode != 0:
                failures.append(f"[{m.name}] {h.get('description', cmd)}\n" + "\n".join("      " + l for l in out.splitlines()))
            elif out and not quiet:
                print("\n".join("      " + l for l in out.splitlines()))
        return failures
