"""Registry: deliverable kinds, gates, to-dos, hooks, commands and entries provided by enabled modules."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from .base import LOOM_DIR, die, load_config
from .module import Module, available_modules
from .branch import Ledger
from .document import Doc, parse_blocks, split_front
from .entries import Entry
from .activation import Activation


# The ledger's own settings: present whatever the ledger is about.
#   stale_after_hours  how long a claim may go quiet (ledger writes, branch commits, workspace changes all count) before it's listed as "suspected interrupted" and can be taken over with --takeover
#   agents_md_budget   line budget for the generated AGENTS.md (every session reads it), checked by ./loom check
#   work_records       which directory of the code tree holds work records (entries with record = "work"): one file per deliverable <dir>/<ID>.md
SETTINGS = {"stale_after_hours": 2, "agents_md_budget": 120, "work_records": "records"}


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
        self.who: dict[str, str] = {"human": "human"}   # whose to-do it is: a human, or a name a module's [who] declares (→ what humans see)
        self.human_fields: set[str] = set()     # module human_fields: fields only humans may fill, beyond gates
        self.reconcile: list[str] = []          # module reconcile: at end-of-session reconciliation, where each decision from the conversation is written back
        for m in self.enabled:
            self.who.update(m.data.get("who", {}))
            self.human_fields |= set(m.data.get("human_fields", []))
            self.reconcile += [m.data["reconcile"].strip("\n")] if m.data.get("reconcile") else []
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
                k.setdefault("id_format", "sequence")
                if k["id_format"] not in ("sequence", "uuid"):
                    die(f"deliverable kind {k['name']} (module {m.name}): id_format must be 'sequence' or 'uuid', got {k['id_format']!r}")
                k.setdefault("terminal", [])
                k.setdefault("from_prefixes", [])
                k.setdefault("enums", {})
                k.setdefault("required", {})
                k.setdefault("no_open_questions", [])
                k.setdefault("required_sections", {})
                k.setdefault("fixed", {})         # {status: [fields]}: fields that can't change once the deliverable has reached that status
                k.setdefault("done", "done")      # those depending on it wait for it to enter this status
                self.kinds[k["name"]] = k
            self.gates += [dict(g, module=m.name) for g in m.data.get("gates", [])]
            self.inbox += [dict(i, module=m.name) for i in m.data.get("inbox", [])]
            self.hooks += [dict(h, module=m, _key=f"{m.name}:{i}") for i, h in enumerate(m.data.get("hooks", []))]
            self.writable += [dict(w, module=m.name) for w in m.data.get("writable", [])]
        self._apply_extensions()
        self.warnings: list[str] = []
        for attr, label, title in (("gates", "gate", "name"), ("inbox", "to-do line", "title")):
            active = []
            for declaration in getattr(self, attr):
                if declaration["kind"] not in self.kinds:
                    name = declaration.get(title, declaration.get("id", ""))
                    self.warnings.append(
                        f"module {declaration['module']}: skipping {label} {name!r}; "
                        f"kind {declaration['kind']!r} isn't enabled"
                    )
                else:
                    active.append(declaration)
            setattr(self, attr, active)
        self.entries: list[Entry] = []
        for m in self.enabled:
            for e in m.data.get("entries", []):
                if e["kind"] not in self.kinds:
                    continue                      # kinds declared for modules not enabled are ignored
                if any(x.kind == e["kind"] and x.name == e["name"] for x in self.entries):
                    die(f"entry name conflict: {e['kind']}.{e['name']} (module {m.name})")
                if e.get("record", "ledger") not in ("ledger", "work"):
                    die(f"entry {e['kind']}.{e['name']} (module {m.name}): record can only be ledger or work (work record)")
                self.entries.append(Entry(e["kind"], e["name"], e["anchor"], e["line"], e.get("label", ""),
                                          e.get("prefix", ""), e.get("enums", {}), e.get("routed", False), m.name,
                                          e.get("blocks") or {}, e.get("human", False), e.get("record") == "work"))
        anchors: dict[str, set] = {}              # an entry whose kind's template has no block for its anchor brings its own section
        for e in self.entries:
            if e.kind not in anchors:
                text = self.template(e.kind).read_text(encoding="utf-8")
                anchors[e.kind] = {b.anchor for b in parse_blocks(split_front(text)[1].splitlines())}
            e.in_template = e.anchor in anchors[e.kind]
        self.prefix_to_kind = {k["prefix"]: n for n, k in self.kinds.items()}
        self.activation = Activation(self.enabled, self.kinds, self.hooks)
        self.ledger = Ledger(root, self.config.get("ledger", {}))
        self.ledger_root = self.ledger.path

    def _apply_extensions(self):
        """Add each enabled module's [[extends]] declarations to kinds declared elsewhere."""
        allowed = {"kind", "required", "required_sections", "merge", "claim"}
        structural = {"statuses", "terminal", "prefix", "dir", "template", "id_format"}
        sources = {
            (name, key): kind["module"].name
            for name, kind in self.kinds.items()
            for key in ("merge", "claim")
            if kind.get(key)
        }
        for m in self.enabled:
            for extension in m.data.get("extends", []):
                name = extension.get("kind")
                if name not in self.kinds:
                    continue                      # extensions for kinds whose module isn't enabled are ignored
                extra = set(extension) - allowed
                if extra:
                    key = sorted(extra)[0]
                    if key in structural:
                        die(f"module {m.name} can't extend {name}'s {key}; what a kind is stays with module {self.kinds[name]['module'].name}")
                    die(f"module {m.name}'s extension of {name} has unsupported key {key!r}")
                kind = self.kinds[name]
                statuses = set(kind["statuses"])
                for key in ("required", "required_sections"):
                    additions = extension.get(key, {})
                    for status, values in additions.items():
                        self._extension_status(m, name, status, statuses)
                        current = kind[key].setdefault(status, [])
                        current.extend(value for value in values if value not in current)
                for key in ("merge", "claim"):
                    if key not in extension:
                        continue
                    if previous := sources.get((name, key)):
                        die(f"modules {previous} and {m.name} both set {key} for {name}; only one module can set it")
                    value = extension[key]
                    if key == "merge" and "at" in value:
                        self._extension_status(m, name, value["at"], statuses)
                    if key == "claim":
                        for status in self._status_values(value.get("from")) + self._status_values(value.get("to")):
                            self._extension_status(m, name, status, statuses)
                    kind[key] = value
                    sources[(name, key)] = m.name

    @staticmethod
    def _status_values(value) -> list[str]:
        if value is None:
            return []
        return value if isinstance(value, list) else [value]

    @staticmethod
    def _extension_status(module: Module, kind: str, status: str, statuses: set[str]):
        if status not in statuses:
            die(f"module {module.name}'s extension of {kind} names status {status!r}, which that kind doesn't have")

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

    def capability(self, name: str) -> dict:
        """The one resolved provider contract, or the capability's explicit fallback."""
        return self.activation.contract(name)

    def setting(self, key: str):
        """The ledger's own settings (SETTINGS): the engine provides defaults, the project overrides them in [settings] in loom.toml."""
        return self.config.get("settings", {}).get(key, SETTINGS[key])

    def kind_of(self, id_: str) -> str:
        for prefix in sorted(self.prefix_to_kind, key=len, reverse=True):
            if id_.startswith(prefix + "-"):
                return self.prefix_to_kind[prefix]
        return ""

    def gate_fields(self, kind: str, status: str, current: str = "") -> list[tuple[str, str]]:
        out = []
        for g in self.gates:
            direct = status in g.get("to", []) and (not current or current == g.get("from"))
            later = status in g.get("after", []) and (not current or current in g.get("to", []) + g.get("after", []))
            if g["kind"] == kind and (direct or later):
                out += [(f, g.get("name", g["id"])) for f in g.get("fields", [])]
        return out

    def template(self, kind: str) -> Path:
        k = self.kinds[kind]
        return k["module"].dir / k["template"]

    def entries_of(self, kind: str) -> list["Entry"]:
        return [e for e in self.entries if e.kind == kind]

    def owned(self, kind: str, work: bool = False) -> frozenset:
        """Anchors of the sections a deliverable of this kind owns: its template's and its enabled entries'. With a ledger, the work-record sections
        (entries declared record = "work", with their sub-blocks) belong to the work record (work=True), the rest to the ledger copy (work=False)."""
        cache = self.__dict__.setdefault("_owned", {})
        if (kind, work) not in cache:
            blocks = {b.anchor: b for b in parse_blocks(split_front(self.template(kind).read_text(encoding="utf-8"))[1].splitlines())}
            elsewhere = {e.anchor for e in self.entries_of(kind) if e.work} if self.ledger.enabled else set()

            def in_work(a: str) -> bool:
                while a:
                    if a in elsewhere:
                        return True
                    a = blocks[a].parent if a in blocks else ""
                return False
            anchors = set(blocks) | {e.anchor for e in self.entries_of(kind)}
            cache[(kind, work)] = frozenset(a for a in anchors if in_work(a) == work)
        return cache[(kind, work)]

    def entry(self, kind: str, name: str) -> "Entry":
        for e in self.entries_of(kind):
            if name in (e.name, e.label, e.prefix):
                return e
        avail = "  ".join(f"{e.name} ({e.label})" if e.label else e.name for e in self.entries_of(kind))
        die(f"{kind} has no entry {name!r}; available: {avail or 'none'}")

    # ---------------------------------------------------------------- hooks
    def hooks_at(self, point: str, doc: "Doc | None", extra: dict | None):
        """Hooks on point: (module, hook, command, environment)."""
        for h in self.hooks:
            if h.get("on") != point or self.activation.hook_state(h) != "active":
                continue
            m: Module = h["module"]
            env = self.env(m, point)  # hook scripts can import loom directly
            if doc:
                env.update(LOOM_ID=doc.id, LOOM_DOC=str(doc.path))
            else:                         # moments not targeting a deliverable: LOOM_ID left by an outer hook doesn't count
                env.pop("LOOM_ID", None)
                env.pop("LOOM_DOC", None)
            env.update(extra or {})
            yield m, h, h["run"].replace("{module}", str(m.dir)).replace("{python}", sys.executable), env

    def ask(self, point: str, doc: "Doc | None" = None, env: dict | None = None) -> list[tuple[str, str]]:
        """The engine asks a question at the point moment and returns each module's answer as (module, the hook's stdout; empty doesn't count). Stops if one can't answer (non-zero exit code)."""
        out = []
        for m, h, cmd, e in self.hooks_at(point, doc, env):
            r = subprocess.run(cmd, shell=True, cwd=self.root, env=e, capture_output=True, text=True)
            if r.returncode != 0:
                die(f"module {m.name}'s {point} hook couldn't answer:\n{(r.stderr or r.stdout).strip()}")
            if r.stdout.strip():
                out.append((m.name, r.stdout))
        return out

    def run_hooks(self, point: str, doc: "Doc | None" = None, quiet=False, env: dict | None = None,
                  stop_on_failure=False) -> list[str]:
        """Run hooks on point and return their failures; optionally stop after the first refusal."""
        failures = []
        for m, h, cmd, env in self.hooks_at(point, doc, env):
            if not quiet and not h.get("quiet"):
                print(f"  ↳ hook {m.name}:{point} — {h.get('description', cmd)}")
            r = subprocess.run(cmd, shell=True, cwd=self.root, env=env, capture_output=True, text=True)
            out = (r.stdout + r.stderr).strip()
            if r.returncode != 0:
                failures.append(f"[{m.name}] {h.get('description', cmd)}\n" + "\n".join("      " + l for l in out.splitlines()))
                if stop_on_failure:
                    break
            elif out and not quiet:
                print("\n".join("      " + l for l in out.splitlines()))
        return failures
