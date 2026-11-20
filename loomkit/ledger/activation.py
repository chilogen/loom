"""Resolve module capabilities and hook anchors into one inspectable activation graph."""
from __future__ import annotations

from pathlib import PurePosixPath


class Activation:
    """Definition/provider/consumer seams plus validated hook contributions."""

    def __init__(self, modules, kinds: dict, hooks: list[dict]):
        self.modules = list(modules)
        self.definitions: dict[str, dict] = {}
        self.providers: dict[str, list[dict]] = {}
        self.consumers: dict[str, list[dict]] = {}
        self.capability_states: dict[str, str] = {}
        self.module_states = {m.name: "active" for m in self.modules}
        self.hook_states: dict[str, str] = {}
        self.hook_points: dict[str, str] = {}
        self.errors: list[str] = []
        self._read_capabilities()
        self._resolve_capabilities()
        self._resolve_cycles()
        self._resolve_hooks(kinds, hooks)

    def _error(self, text: str):
        if text not in self.errors:
            self.errors.append(text)

    def _state(self, module: str, state: str):
        if state == "invalid" or self.module_states.get(module) != "invalid":
            self.module_states[module] = state

    def _read_capabilities(self):
        for module in self.modules:
            for declaration in module.data.get("capabilities", []):
                name = declaration.get("name", "").strip()
                if not name:
                    self._error(f"module {module.name} declares a capability without a name")
                    self._state(module.name, "invalid")
                elif name in self.definitions:
                    owner = self.definitions[name]["module"].name
                    self._error(f"capability {name} is defined by both {owner} and {module.name}")
                    self._state(owner, "invalid")
                    self._state(module.name, "invalid")
                else:
                    self.definitions[name] = {"module": module, "declaration": declaration}
            for declaration in module.data.get("provides", []):
                name = declaration.get("capability", "").strip()
                self.providers.setdefault(name, []).append({"module": module, "declaration": declaration})
            for declaration in module.data.get("consumes", []):
                name = declaration.get("capability", "").strip()
                self.consumers.setdefault(name, []).append({"module": module, "declaration": declaration})

    def _resolve_capabilities(self):
        names = set(self.definitions) | set(self.providers) | set(self.consumers)
        for name in sorted(names):
            definition = self.definitions.get(name)
            providers = self.providers.get(name, [])
            consumers = self.consumers.get(name, [])
            if not definition:
                participants = ", ".join(x["module"].name for x in providers + consumers)
                self.capability_states[name] = "invalid"
                self._error(f"capability {name or '(unnamed)'} is used but not defined ({participants})")
                for item in providers + consumers:
                    self._state(item["module"].name, "invalid")
                continue
            cardinality = definition["declaration"].get("cardinality", "one")
            if cardinality not in ("one", "many"):
                self.capability_states[name] = "invalid"
                self._error(f"capability {name} has invalid cardinality {cardinality!r}; use one or many")
                self._state(definition["module"].name, "invalid")
                continue
            if cardinality == "one" and len(providers) > 1:
                owners = ", ".join(x["module"].name for x in providers)
                self.capability_states[name] = "invalid"
                self._error(f"capability {name} has duplicate single providers: {owners}; enable one or an explicit composite provider")
                for item in providers:
                    self._state(item["module"].name, "invalid")
                continue
            missing = [x for x in consumers if x["declaration"].get("required", True) and not providers]
            if missing:
                users = ", ".join(x["module"].name for x in missing)
                self.capability_states[name] = "waiting"
                self._error(f"capability {name} has no provider; required by {users} (waiting)")
                for item in missing:
                    self._state(item["module"].name, "waiting")
                continue
            self.capability_states[name] = "active"
            required = set(definition["declaration"].get("contract", []))
            for item in providers:
                contract = item["declaration"].get("contract", {})
                absent = sorted(required - set(contract))
                if absent:
                    self.capability_states[name] = "invalid"
                    self._state(item["module"].name, "invalid")
                    self._error(f"provider {item['module'].name} has incomplete {name} contract; missing {', '.join(absent)}")
                if name == "scenario":
                    self._validate_scenario(item["module"].name, contract)

    def _validate_scenario(self, module: str, contract: dict):
        for key in ("draft", "active"):
            value = str(contract.get(key, ""))
            path = PurePosixPath(value)
            if value and (path.is_absolute() or ".." in path.parts):
                self.capability_states["scenario"] = "invalid"
                self._state(module, "invalid")
                self._error(f"provider {module} has unsafe scenario {key} path {value!r}; it must stay inside the project")
        draft, active = str(contract.get("draft", "")).rstrip("/"), str(contract.get("active", "")).rstrip("/")
        if draft and active and draft == active:
            self.capability_states["scenario"] = "invalid"
            self._state(module, "invalid")
            self._error(f"provider {module} scenario draft and active paths overlap: {draft!r}, {active!r}")

    def _resolve_cycles(self):
        edges: dict[str, list[tuple[str, str]]] = {}
        for capability, consumers in self.consumers.items():
            providers = self.providers.get(capability, [])
            if self.capability_states.get(capability) != "active" or len(providers) != 1:
                continue
            provider = providers[0]["module"].name
            for consumer in consumers:
                owner = consumer["module"].name
                if owner != provider:
                    edges.setdefault(owner, []).append((provider, capability))
        visiting: list[str] = []
        done: set[str] = set()

        def visit(node: str):
            if node in done:
                return
            if node in visiting:
                return
            visiting.append(node)
            for target, capability in edges.get(node, []):
                if target in visiting:
                    start = visiting.index(target)
                    nodes = visiting[start:] + [target]
                    labels = []
                    for left, right in zip(nodes, nodes[1:]):
                        cap = next(c for t, c in edges.get(left, []) if t == right)
                        labels.append(f"{left} -[{cap}]-> {right}")
                        self.capability_states[cap] = "invalid"
                    self._error("capability cycle: " + "; ".join(labels))
                    for owner in nodes:
                        self._state(owner, "invalid")
                else:
                    visit(target)
            visiting.pop()
            done.add(node)

        for module in sorted(edges):
            visit(module)

    def _resolve_hooks(self, kinds: dict, hooks: list[dict]):
        points: dict[str, str] = {}
        for module in self.modules:
            for declaration in module.data.get("hook_points", []):
                name = declaration.get("name", "").strip()
                if not name:
                    self._error(f"module {module.name} declares a hook point without a name")
                    self._state(module.name, "invalid")
                elif module.name != "core" and not name.startswith(module.name + ":"):
                    self._error(f"module {module.name} custom hook point {name!r} must be namespaced as {module.name}:…")
                    self._state(module.name, "invalid")
                elif name in points:
                    self._error(f"hook point {name} is declared by both {points[name]} and {module.name}")
                    self._state(module.name, "invalid")
                else:
                    points[name] = module.name
        for kind, declaration in kinds.items():
            points.setdefault(f"new:{kind}", declaration["module"].name)
            for status in declaration["statuses"]:
                points.setdefault(f"{kind}:{status}", declaration["module"].name)
        self.hook_points = points
        for hook in hooks:
            point, module = hook.get("on", ""), hook["module"].name
            state = "active" if point in points else "invalid"
            self.hook_states[hook["_key"]] = state
            if state == "invalid":
                self._state(module, "invalid")
                self._error(f"module {module} hook {point}: unknown hook point")

    def hook_state(self, hook: dict) -> str:
        return self.hook_states.get(hook.get("_key", ""), "invalid")

    def contract(self, name: str) -> dict:
        providers = self.providers.get(name, [])
        if self.capability_states.get(name) != "active" or len(providers) != 1:
            return {"mode": "ledger-only"} if name == "scenario" and not providers else {}
        item = providers[0]
        return dict(item["declaration"].get("contract", {}), provider=item["module"].name)

    def capability_rows(self) -> list[str]:
        rows = []
        for name in sorted(self.definitions):
            providers = ",".join(x["module"].name for x in self.providers.get(name, [])) or ("ledger-only" if name == "scenario" else "(missing)")
            consumers = ",".join(x["module"].name for x in self.consumers.get(name, [])) or "-"
            rows.append(f"  capability {name:<18} {self.capability_states.get(name, 'invalid'):<8} provider={providers} consumers={consumers}")
        return rows

    def scenario_guidance(self) -> str:
        contract = self.contract("scenario")
        if contract.get("mode") == "ledger-only":
            return (
                "## Scenario contract\n\n"
                "Scenario approval is ledger-only. Do not materialize scenario artifacts: "
                "record each approved behavior only in the deliverable's scenario section."
            )
        if not contract:
            return "## Scenario contract\n\nThe scenario provider is invalid; fix `./loom check` before proceeding."
        return (
            "## Scenario contract\n\n"
            f"The active provider is `{contract['provider']}`. Record approval in the ledger using "
            f"`{contract['reference']}` references. Draft artifacts live at `{contract['draft']}` in the workspace; "
            f"preserve approval by `{contract['approval_preserving_move']}` into `{contract['active']}`. "
            f"Run `{contract['runner']}` for acceptance. On main, keep `{contract['main']}` scenario artifacts."
        )

    def hook_rows(self, hooks: list[dict]) -> list[str]:
        return [f"  hook {h.get('on', ''):<24} {self.hook_state(h):<8} module={h['module'].name}" for h in hooks]

    def hook_point_rows(self) -> list[str]:
        return [f"  hook-point {name:<18} active   owner={owner}" for name, owner in sorted(self.hook_points.items())]

    def contribution_rows(self) -> list[str]:
        labels = (
            ("kinds", "kind", "name"),
            ("entries", "entry", "name"),
            ("gates", "gate", "id"),
            ("inbox", "inbox", "title"),
            ("commands", "command", "name"),
            ("extends", "extends", "kind"),
            ("writable", "writable", "kind"),
        )
        rows = []
        for module in self.modules:
            state = self.module_states[module.name]
            for key, label, field in labels:
                for item in module.data.get(key, []):
                    rows.append(f"  {label} {str(item.get(field, '')):<24} {state:<8} module={module.name}")
        return rows
