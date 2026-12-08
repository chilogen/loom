"""./loom check: deliverable format, entry conditions, chains, module hooks, generated files."""
from __future__ import annotations

import subprocess
import uuid

from ..ledger.entries import entry_items, template_blocks
from ..ledger.registry import Registry
from ..ledger.gates import outdated
from ..ledger.merge import stray_pointers
from ..ledger.relations import RELATIONS, supersession_problems
from ..ledger.pipeline import Pipeline
from ..ledger.standing import archived, filename_number
from ..ledger.work import work_anchors
from ..assembly.sync import build_agents_md, sync


# ---------------------------------------------------------------- check
def cmd_check(reg: Registry, a) -> int:
    reg.ledger.refresh()
    pl = Pipeline(reg)
    errors = [f"{pl.rel(p)}: {m}" for p, m in pl.bad]
    errors += list(reg.activation.errors)
    warns: list[str] = list(reg.warnings)
    for d in pl.docs.values():
        k = reg.kinds[d.kind]
        if archived(d, k["terminal"]):                      # finished and sunk: an archive, still a reference target, not checked
            continue
        where = pl.rel(d.path)
        E = lambda m: errors.append(f"{where}: {m}")  # noqa: E731
        W = lambda m: warns.append(f"{where}: {m}")  # noqa: E731
        for f in ("id", "title", "status", "created", "updated"):
            if not d.meta.get(f):
                E(f"missing field {f}")
        if k.get("id_format") == "uuid":
            suffix = d.id.removeprefix(k["prefix"] + "-")
            try:
                parsed = uuid.UUID(suffix)
                if parsed.version != 4 or suffix != str(parsed):
                    E(f"ID {d.id} must be {k['prefix']}-<lowercase-uuid4>")
            except ValueError:
                E(f"ID {d.id} must be {k['prefix']}-<lowercase-uuid4>")
        expected = f"{filename_number(d.meta.get('priority'), d.status, k['terminal'])}-{d.id}"
        if d.path.stem != expected and not d.path.stem.startswith(expected + "-"):
            E(f"file name should start with {expected}")
        if d.status not in k["statuses"]:
            E(f"invalid status {d.status!r}; valid values: {' '.join(k['statuses'])}")
        for f, allowed in k["enums"].items():
            v = d.meta.get(f)
            if v and v not in allowed:
                E(f"{f}={v!r} is invalid; valid values: {' '.join(allowed)}")
        for msg in pl.entry_problems(d, d.status):
            E(f"status {d.status}: {msg}")
        for key in RELATIONS:
            for x in d.lst(key):
                if x not in pl.docs:
                    E(f"{key} references a nonexistent {x}")
        for msg in supersession_problems(reg, pl.docs, d.id, d.lst("supersedes")):
            E(msg)
        if k["from_prefixes"] and not any(
            any(x.startswith(p + "-") for p in k["from_prefixes"]) for x in d.lst("from")
        ):
            E(f"from must include at least one {'/'.join(p + '-' for p in k['from_prefixes'])}")
        for g in outdated(reg, d):
            W(f"{g.get('name', g['id'])}: the basis changed after approval; waiting for a human to approve again (./loom next human)")
        blocks = d.blocks()
        have = {b.anchor for b in blocks if b.anchor}
        kept_elsewhere = work_anchors(reg, d.kind)          # sections of the work record aren't in the ledger copy
        for tb in template_blocks(reg, d.kind):             # written before the template gained it (an upgrade): ./loom write adds it at its template place
            if tb.anchor and tb.anchor not in have and tb.anchor not in kept_elsewhere and tb.parent not in kept_elsewhere:
                W(f"no section '{'#' * tb.level} {tb.title} <!-- @{tb.anchor} -->' (written before the template had it); "
                  f"./loom write {d.id} {tb.anchor} adds it")
        for x in sorted({b.anchor for b in blocks if b.anchor and sum(c.anchor == b.anchor for c in blocks) > 1}):
            E(f"duplicate anchor @{x}")
        for e in reg.entries_of(d.kind):
            items = entry_items(d, e)
            for it in items:
                if it.get("loose"):
                    W(f"this line in @{e.anchor} doesn't match the entry format \"{e.line}\": {it['line'][:50]}")
            ids = [it["fields"]["id"] for it in items if it["fields"].get("id")]
            for x in sorted({i for i in ids if ids.count(i) > 1}):
                E(f"duplicate entry ID {x}")
        if k.get("code_dir") and d.meta.get("code") and not reg.ledger.enabled \
                and not (reg.root / str(d.meta["code"])).is_dir():
            E(f"code directory doesn't exist: {d.meta['code']}")
    # ---- every pointer on main is in the ledger's history
    errors += stray_pointers(reg)
    # ---- module hooks
    for m, h, cmd, env in reg.hooks_at("check", None, None):       # lines in the output starting with WARN are warnings; the rest are errors when the exit code is non-zero
        r = subprocess.run(cmd, shell=True, cwd=reg.root, env=env, capture_output=True, text=True)
        lines = (r.stdout + r.stderr).strip().splitlines()
        warns += [l[5:] for l in lines if l.startswith("WARN ")]
        if r.returncode != 0:
            errors.append(f"[{m.name}] {h.get('description', cmd)}\n" + "\n".join("      " + l for l in lines if not l.startswith("WARN ")))
        else:
            for line in lines:
                if not line.startswith("WARN "):
                    print(line)
    # ---- are generated files up to date (real projects only)
    if (reg.root / "loom.toml").is_file() and sync(reg, dry=True):
        warns.append("generated files (AGENTS.md / .claude/ etc.) aren't up to date; run ./loom sync")
    budget = int(reg.setting("agents_md_budget"))
    if (reg.root / "loom.toml").is_file() and budget and (n := len(build_agents_md(reg).splitlines())) > budget:
        warns.append(f"AGENTS.md has {n} lines, over the budget of {budget} (every session reads it): trim project/AGENTS.project.md, "
                     "Turn constraints whose trigger moment can be named into rules, or disable modules not in use")
    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(pl.docs)} deliverables, {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0
