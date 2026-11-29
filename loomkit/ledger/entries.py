"""Entries: content in a block, one per line, with a format declared by [[entries]] (write / read back / resolve)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .base import die, today
from .document import Block, Doc, parse_blocks, split_front

if TYPE_CHECKING:
    from .registry import Registry


# ---------------------------------------------------------------- entries
# Content in a block, one per line, numbered or read back by programs (FB-n, Q-n, AC-n, a line of a tuning log…).
# Modules declare their line formats in [[entries]] in module.toml: the same format is used both for writing (loom add) and reading (check / export).
#   {name}      field; {id} auto-numbered by prefix, {n} table row number auto-incremented, {date} defaults to today
#   [?…{x}…]    optional fragment: omitted entirely when field x is empty
#   - [ ]       checkbox: checked on resolve
#   routed=true the line may end with "→ destination" (written by resolve, or written back automatically by new --from ID#entry)
ENTRY_TOKEN_RE = re.compile(r"\[\?(.*?)\]|\{(\w+)\}")


ENTRY_AUTO = ("id", "n", "date")


ID_LIKE_RE = re.compile(r"\b[A-Z]+-(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\d+)\b")


@dataclass
class Entry:
    kind: str
    name: str
    anchor: str
    line: str
    label: str = ""
    prefix: str = ""
    enums: dict = field(default_factory=dict)
    routed: bool = False
    module: str = ""
    blocks: dict = field(default_factory=dict)   # {status, restore}: the deliverable the entry's from field points to is set to status on append, and restored to restore when the last one is resolved
    human: bool = False     # the destination is a human's judgment: resolving it needs a human present (by hand, or LOOM_GATE_BY stating who decided)
    work: bool = False      # record = "work": how it was made, recorded in the work record in the executor's workspace, not the ledger (ledger/work.py)

    in_template: bool = True   # the kind's template has a block for this anchor; if not, the section is appended the first time an entry is written

    def section(self) -> str:
        """The heading of the section this entry brings when the kind's template has none."""
        return f"## {self.label or self.name.capitalize()} <!-- @{self.anchor} -->"

    @property
    def checkbox(self) -> bool:
        return self.line.startswith("- [ ]")

    @property
    def table(self) -> bool:
        return self.line.startswith("|")

    def fields(self) -> list[tuple[str, bool]]:
        """[(field, required)], in order of appearance."""
        out = []
        for m in ENTRY_TOKEN_RE.finditer(self.line):
            if m.group(1) is not None:
                out += [(f, False) for f in re.findall(r"\{(\w+)\}", m.group(1))]
            else:
                out.append((m.group(2), True))
        return out

    def render(self, vals: dict) -> str:
        def opt(m):
            inner = m.group(1)
            if m.group(2) is not None:
                return str(vals.get(m.group(2), ""))
            if any(not vals.get(f) for f in re.findall(r"\{(\w+)\}", inner)):
                return ""
            return re.sub(r"\{(\w+)\}", lambda x: str(vals[x.group(1)]), inner)
        return ENTRY_TOKEN_RE.sub(opt, self.line)

    def regex(self) -> re.Pattern:
        def lit(s: str) -> str:
            s = re.escape(s).replace(r"\[\ \]", r"\[(?P<_box>[ xX])\]")
            return re.sub(r"(\\\ )+", r"\\s*", s)

        def fld(name: str) -> str:
            if name == "id":
                return rf"(?P<id>{re.escape(self.prefix)}-\d+)"
            if name == "n":
                return r"(?P<n>\d+)"
            if name == "date":
                return r"(?P<date>\d{4}-\d{2}-\d{2})"
            if name in self.enums:
                return f"(?P<{name}>" + "|".join(re.escape(v) for v in self.enums[name]) + ")"
            return rf"(?P<{name}>.+?)"

        pat, pos = "", 0
        for m in ENTRY_TOKEN_RE.finditer(self.line):
            pat += lit(self.line[pos:m.start()])
            if m.group(1) is not None:
                inner, ip, ipos = m.group(1), "", 0
                for f in re.finditer(r"\{(\w+)\}", inner):
                    ip += lit(inner[ipos:f.start()]) + fld(f.group(1))
                    ipos = f.end()
                pat += f"(?:{ip}{lit(inner[ipos:])})?"
            else:
                pat += fld(m.group(2))
            pos = m.end()
        pat += lit(self.line[pos:].rstrip())
        if self.routed:
            pat += r"(?:\s*→\s*(?P<route>.*?))?"
        return re.compile(r"^\s*" + pat + r"\s*$")

    def parse(self, line: str) -> dict | None:
        m = self.regex().match(line)
        if not m:
            return None
        d = {k: (v or "").strip() for k, v in m.groupdict().items() if not k.startswith("_")}
        if self.checkbox:
            d["done"] = (m.group("_box") or " ").lower() == "x"
        if self.routed:
            d["route"] = d.get("route") or ""
        return d

    def looks_like(self, line: str) -> bool:
        """Lines that don't match the format but look like they meant to be this kind of entry (for check warnings and lenient reading in export)."""
        s = line.strip()
        if self.prefix:
            return bool(re.match(rf"^-\s*(\[[ xX]\]\s*)?{re.escape(self.prefix)}-\d+\b", s))
        return self.table and s.startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|", s)


def entry_items(doc: Doc, e: Entry, lines: list[str] | None = None) -> list[dict]:
    """Every line of this kind of entry in the block: {line, row, fields}; lines that don't match the format carry loose=True."""
    lines = doc.lines if lines is None else lines
    b = doc.block(e.anchor)
    if not b:
        return []
    out, in_comment, header_seen = [], False, False
    for i in range(b.start + 1, b.own_end):
        s = lines[i]
        if "<!--" in s and "-->" not in s.split("<!--", 1)[1]:
            in_comment = True
            continue
        if in_comment:
            in_comment = "-->" not in s
            continue
        if e.table and s.strip().startswith("|") and not header_seen:
            header_seen = True                    # table header
            continue
        if e.table and re.fullmatch(r"\s*\|[\s:|-]+\|\s*", s):
            continue
        if (f := e.parse(s)) is not None:
            out.append({"line": s.strip(), "row": i, "fields": f})
        elif e.looks_like(s):
            m = ID_LIKE_RE.search(s)
            out.append({"line": s.strip(), "row": i, "fields": {"id": m.group(0)} if m and e.prefix else {},
                        "loose": True})
    return out


def entry_add(doc: Doc, e: Entry, vals: dict) -> tuple[str, str]:
    """Write an entry into a block; returns (entry ID or row number, the written line). Only changes doc.body, does not write to disk."""
    b = doc.block(e.anchor)
    if not b and not e.in_template:
        doc.body = doc.body.rstrip("\n") + "\n\n" + e.section() + "\n"    # an entry declared on a kind brings its own section, appended when first written
        b = doc.block(e.anchor)
    if not b:
        die(f"{doc.id} has no anchor @{e.anchor} (old format? run ./loom check)")
    lines = doc.lines
    items = entry_items(doc, e, lines)
    vals = {k: v for k, v in vals.items()}
    if "id" in [f for f, _ in e.fields()] and not vals.get("id"):
        nums = [int(x["fields"]["id"].rsplit("-", 1)[1]) for x in items if x["fields"].get("id")]
        vals["id"] = f"{e.prefix}-{max(nums, default=0) + 1}"
    if "n" in [f for f, _ in e.fields()] and not vals.get("n"):
        nums = [int(x["fields"]["n"]) for x in items if str(x["fields"].get("n", "")).isdigit()]
        vals["n"] = str(max(nums, default=0) + 1)
    vals.setdefault("date", today())
    for f, required in e.fields():
        v = str(vals.get(f, ""))
        if required and not v:
            die(f"entry {e.name} needs {f}=… (format: {e.line})")
        if "\n" in v:
            die(f"{f} can't contain line breaks: one entry per line")
        if e.table and "|" in v:
            die(f"{f} can't contain | (it would break the table)")
        if f in e.enums and v and v not in e.enums[f]:
            die(f"{f}={v!r} is invalid; valid values: {' '.join(e.enums[f])}")
    unknown = set(vals) - {f for f, _ in e.fields()} - set(ENTRY_AUTO)
    if unknown:
        die(f"entry {e.name} has no field {', '.join(sorted(unknown))} (format: {e.line})")
    text = e.render(vals)
    own = list(range(b.start + 1, b.own_end))
    placeholder = [i for i in own if lines[i].strip() in ("none", "- [ ]")]
    if placeholder and not items:
        lines[placeholder[0]] = text
    else:
        if e.table:
            rows = [i for i in own if lines[i].strip().startswith("|")]
            at = rows[-1] + 1 if rows else None
        else:
            at = None
        if at is None:
            filled = [i for i in own if lines[i].strip()]
            at = filled[-1] + 1 if filled else b.start + 1
        lines.insert(at, text)
    doc.body = "\n".join(lines) + "\n"
    return vals.get("id") or vals.get("n") or "", text


def entry_resolve(doc: Doc, entry_id: str, route: str, reg: "Registry", append_ids=False) -> str:
    """Check the checkbox / write "→ destination". append_ids: append instead of overwrite when a destination already exists (one entry derives several deliverables)."""
    lines = doc.lines
    for e in reg.entries_of(doc.kind):
        if not e.prefix or not entry_id.startswith(e.prefix + "-"):
            continue
        for it in entry_items(doc, e, lines):
            if it["fields"].get("id") != entry_id or it.get("loose"):
                continue
            s = lines[it["row"]]
            if e.checkbox:
                s = re.sub(r"\[ \]", "[x]", s, count=1)
            if route:
                if not e.routed:
                    die(f"entries like {entry_id} have no destination (→); they can only be checked")
                old = it["fields"].get("route", "")
                if old:
                    s = s[:s.rindex("→")].rstrip()
                    if append_ids:
                        route = f"{old}, {route}"
                s = f"{s} → {route}"
            elif not e.checkbox:
                die(f"{entry_id}: needs a destination: ./loom resolve {doc.id}#{entry_id} \"<destination>\"")
            lines[it["row"]] = s
            doc.body = "\n".join(lines) + "\n"
            return s.strip()
        die(f"{doc.id} has no well-formed {entry_id} (see format problems with ./loom check)")
    die(f"{doc.kind} has no entries numbered {entry_id.rsplit('-', 1)[0]}-")


def template_blocks(reg: "Registry", kind: str) -> list[Block]:
    return parse_blocks(split_front(reg.template(kind).read_text(encoding="utf-8"))[1].splitlines())
