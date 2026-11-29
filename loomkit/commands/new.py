"""./loom new: create a deliverable (ID, template, basis, write the new ID back to the entry it was derived from)."""
from __future__ import annotations

import argparse
import json
import os
import re

from ..ledger.base import die, loom_version, today
from ..ledger.document import Doc, format_value, load_doc, split_front
from ..ledger.entries import entry_items
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline, artifact_stem, parse_kv, slugify
from ..ledger.standing import about_of, check_standing
from ..ledger.relations import check_supersedes
from ..ledger.work import drop_sections, entry_docs, resolve, work_anchors
from .about import format_matches, search


def cmd_new(reg: Registry, a):
    reg.ledger.write(lambda: create(reg, a.kind, a.title, a.from_, a.slug, a.set))


def create(reg: Registry, kind: str, title: str, from_=None, slug=None, sets=None, gate_by: str = "", quiet_hooks=False, id_: str = "") -> Doc:
    """Create a deliverable (called inside a ledger transaction). gate_by: whose judgment this creation is (defaults to LOOM_GATE_BY)."""
    a = argparse.Namespace(kind=kind, title=title, from_=from_, slug=slug, set=sets)
    pl = Pipeline(reg)
    if a.kind not in reg.kinds:
        die(f"unknown kind {a.kind!r}; available: {' '.join(reg.kinds)}")
    k = reg.kinds[a.kind]
    if id_:
        if not id_.startswith(k["prefix"] + "-"):
            die(f"explicit ID {id_!r} must start with {k['prefix']}-")
        if id_ in pl.docs:
            die(f"deliverable {id_} already exists")
    else:
        id_ = pl.next_id(a.kind)
    sets = dict(parse_kv(x) for x in a.set or [])
    check_standing(id_, sets)
    check_supersedes(reg, pl.docs, id_, sets)
    slug = a.slug if a.slug is not None else slugify(a.title)
    stable_stem = f"{id_}-{slug}" if slug else id_
    stem = artifact_stem(id_, slug, sets.get("priority"))
    froms, routes = [], []            # --from <ID>#<entry>: the source is that deliverable, and the new ID is written back into that entry's "→ destination"
    for f in a.from_ or []:
        doc_id, _, entry_id = f.partition("#")
        if doc_id not in pl.docs:
            die(f"--from {doc_id} doesn't exist")
        if entry_id:
            routes.append((doc_id, entry_id))
        if doc_id not in froms:
            froms.append(doc_id)
    gate_by = gate_by or os.environ.get("LOOM_GATE_BY", "").strip()
    judged_now = set()                # entries whose destination is decided by humans and not yet decided: this creation is the human's judgment, and the destination records who
    for doc_id, entry_id in routes:   # first make sure the entries exist and can be derived from, then create
        src = pl.docs[doc_id]
        e, it = next(((e, it) for e in reg.entries_of(src.kind) for x in entry_docs(reg, src, e) for it in entry_items(x, e)
                      if it["fields"].get("id") == entry_id and not it.get("loose")), (None, None))
        if it is None:
            die(f"{doc_id} has no well-formed {entry_id}")
        if e.human and not it["fields"].get("route", ""):
            if not gate_by:
                die(f"nobody has decided where {doc_id}#{entry_id} goes. That's a human's judgment: if the human decided in this conversation, "
                    f"then LOOM_GATE_BY=<human> ./loom new …; if it isn't decided, stop and ask a human (./loom next human)")
            judged_now.add((doc_id, entry_id))
    # Creating is entering the first status (the template's status:): its required fields must come with --set, and modules answer
    # what needs computing (new:<kind>, seeing the --set fields). Both before anything is written: a refused creation leaves nothing.
    first = first_status(reg.template(a.kind).read_text(encoding="utf-8"))
    problems = [f"needs --set {f}=…" for f in k["required"].get(first, []) if not str(sets.get(f) or "").strip()]
    problems += reg.run_hooks(f"new:{a.kind}", quiet=True, env={"LOOM_FROM": " ".join(a.from_ or []),
                                                                 "LOOM_SETS": json.dumps(sets, ensure_ascii=False)})
    if problems:
        die(f"can't create {a.kind}:\n" + "\n".join("  " + f for f in problems))
    if k["from_prefixes"] and not any(
        any(f.startswith(p + "-") for p in k["from_prefixes"]) for f in froms
    ):
        die(f"{a.kind} needs a basis: --from {' / '.join(p + '-x' for p in k['from_prefixes'])}")
    code = ""
    if k.get("code_dir"):
        code_dir = reg.root / k["code_dir"] / stable_stem
        code = pl.rel(code_dir) + "/"
    text = reg.template(a.kind).read_text(encoding="utf-8")
    subst = {"id": id_, "title": a.title, "date": today(), "from": format_value(froms), "code": code,
             "version": loom_version()}
    for key, val in subst.items():
        text = text.replace("{{" + key + "}}", val)
    text = re.sub(r"\{\{from\.(\w+)\}\}\n?", lambda m: collect_from(reg, pl, froms, m.group(1)), text)
    if anchors := work_anchors(reg, a.kind):       # how it was made lives in the work record: the ledger copy doesn't carry those sections empty
        fm, body = split_front(text)
        text = ("---\n" + "".join(l + "\n" for l in fm) + "---\n" if fm is not None else "") + drop_sections(body, anchors)
    out = pl.root / k["dir"] / f"{stem}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    if code:
        code_dir.mkdir(parents=True, exist_ok=True)
        if k.get("code_template"):
            t = (k["module"].dir / k["code_template"]).read_text(encoding="utf-8")
            (code_dir / "README.md").write_text(t.replace("{{id}}", id_).replace("{{title}}", a.title), encoding="utf-8")
    reg.ledger.note("new", id_, f"new {a.kind}", rank=3)
    print(f"{id_}  {pl.rel(out)}")
    if code:
        print(f"code  {code}")
    doc = load_doc(out, a.kind, owned=reg.owned(a.kind))
    pl.docs[id_] = doc
    for doc_id, entry_id in routes:
        src = pl.docs[doc_id]
        val = f"{id_} ({gate_by})" if (doc_id, entry_id) in judged_now else id_
        line = resolve(reg, src, entry_id, val, append_ids=True)
        print(f"  ↳ {doc_id}#{entry_id}: {line}")
    reg.run_hooks(f"{a.kind}:{doc.status}", doc, quiet=quiet_hooks)
    reg.run_hooks("derived", doc, quiet=quiet_hooks)
    if sets:
        pl.transition(doc, sets)
    # The creation notice and explicit pre-create query share one matcher.
    # Similarity advises; it never blocks work a human may judge distinct.
    query = " ".join([a.title, *about_of(doc)]).strip()
    if matches := search(pl, query, exclude={id_}):
        print("  ↳ possible duplicates:")
        print(format_matches(matches, query))
    return doc


def first_status(template: str) -> str:
    """The status a deliverable is created in: the template's status: field."""
    fm, _ = split_front(template)
    return next((l.split(":", 1)[1].strip() for l in fm or [] if l.startswith("status:")), "")


def collect_from(reg: Registry, pl: "Pipeline", froms: list[str], what: str) -> str:
    """Template placeholders {{from.list}}: list of sources (with the deliverables composing them); {{from.<entry-name>}}: this kind of entry gathered from every source."""
    out = []
    for f in froms:
        d = pl.docs[f]
        if what == "list":
            parts = [t.id for t in pl.parts(d)]
            out.append(f"- {d.id} {d.meta.get('title', '')}" + (f" ({', '.join(parts)})" if parts else ""))
        elif any(e.name == what for e in reg.entries_of(d.kind)):
            e = reg.entry(d.kind, what)
            out += [f"- {d.id} " + re.sub(r"^-\s*(\[[ xX]\]\s*)?", "", it["line"])
                    for x in entry_docs(reg, d, e) for it in entry_items(x, e) if not it.get("loose")]
    return "".join(l + "\n" for l in out)
