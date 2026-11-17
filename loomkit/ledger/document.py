"""Deliverable document: frontmatter, splitting into blocks by anchor, judging section content."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .base import QUESTIONS_ANCHOR, die


# ====================================================================== deliverables
@dataclass
class Doc:
    path: Path
    kind: str
    meta: dict
    body: str
    raw_meta_lines: list[str] = field(default_factory=list)
    owned: frozenset | None = None   # anchors of the sections this document owns (Registry.owned); None: every anchored heading is its own

    @property
    def id(self) -> str:
        return str(self.meta.get("id", ""))

    @property
    def status(self) -> str:
        return str(self.meta.get("status", ""))

    def lst(self, key: str) -> list[str]:
        v = self.meta.get(key)
        if v in (None, ""):
            return []
        return v if isinstance(v, list) else [v]

    @property
    def lines(self) -> list[str]:
        return self.body.splitlines()

    def blocks(self) -> list["Block"]:
        """Blocks of the body (flattened in order of appearance), its own sections only; for anchors see parse_blocks."""
        return parse_blocks(self.lines, self.owned)

    def block(self, anchor: str) -> "Block | None":
        return next((b for b in self.blocks() if b.anchor == anchor), None)

    def named(self, name: str) -> "Block | None":
        return named(self.blocks(), name)

    def section(self, anchor: str) -> str:
        """All body text of the block at the anchor (sub-blocks included), e.g. section("@spec.ac"). Empty string if not found."""
        if not anchor.startswith("@"):
            die(f"section() only accepts anchors (written like \"@spec.ac\"), got {anchor!r}")
        b = self.block(anchor[1:])
        return "".join(l + "\n" for l in self.lines[b.start + 1:b.end]) if b else ""

    def open_questions(self) -> list[str]:
        sec = self.section("@" + QUESTIONS_ANCHOR)
        return [l.strip() for l in sec.splitlines() if re.match(r"^\s*-\s*\[ \]", l)]


# ---------------------------------------------------------------- blocks and anchors
# Headings in templates are written as `## Spec <!-- @spec -->`: the heading text is for humans and may be changed; `@spec` is a stable anchor for programs (a contract).
HEADING_RE = re.compile(r"^(#{2,4})\s+(.+?)\s*$")


ANCHOR_RE = re.compile(r"\s*<!--\s*@([A-Za-z0-9_.-]+)\s*-->\s*$")
ANCHOR_ANYWHERE_RE = re.compile(r"<!--\s*@([A-Za-z0-9_.-]+)\s*-->")


FENCE_RE = re.compile(r"^\s*(```|~~~)")


@dataclass
class Block:
    level: int
    title: str
    anchor: str
    start: int          # line of the heading
    end: int            # end of the block (the next heading of the same or higher level)
    own_end: int        # end of its own body (the first subheading)
    parent: str = ""    # parent block anchor

    def own(self, lines: list[str]) -> list[str]:
        return lines[self.start + 1:self.own_end]


def named(parts: list, name: str):
    """The part a command names (show, write): by its anchor, else by its heading. One resolver, so reading and writing a section never disagree about a name."""
    name = name.lstrip("@")
    return next((p for p in parts if p.anchor == name), None) or next((p for p in parts if p.anchor and p.title == name), None)


def parse_heading(line: str) -> tuple[int, str, str] | None:
    m = HEADING_RE.match(line)
    if not m:
        return None
    text = m.group(2)
    a = ANCHOR_RE.search(text)
    return len(m.group(1)), (text[:a.start()].strip() if a else text), (a.group(1) if a else "")


def parse_blocks(lines: list[str], owned: frozenset | set | None = None) -> list[Block]:
    """Split into blocks by anchored level 2–4 headings: a section is only what an anchor marks; a heading without one is body text, and # inside code blocks is not a heading.
    With owned, an anchored heading whose anchor isn't in it (a section left by a module since removed) still ends every block before it, but is no block:
    it and what follows up to the next anchored heading belong to no section, so nothing reads, lists or writes it."""
    heads, fence = [], False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line):
            fence = not fence
        elif not fence and (h := parse_heading(line)) and h[2]:
            heads.append((i, *h))
    foreign = lambda a: owned is not None and a not in owned  # noqa: E731
    out: list[Block] = []
    stack: list[Block] = []
    for j, (i, lvl, title, anchor) in enumerate(heads):
        if foreign(anchor):
            stack.clear()
            continue
        end = next((k for k, l2, _, a2 in heads[j + 1:] if l2 <= lvl or foreign(a2)), len(lines))
        own_end = heads[j + 1][0] if j + 1 < len(heads) and heads[j + 1][0] < end else end
        while stack and stack[-1].level >= lvl:
            stack.pop()
        p = stack[-1] if stack else None
        b = Block(lvl, title, anchor, i, end, own_end, p.anchor if p else "")
        out.append(b)
        stack.append(b)
    return out


def parse_value(v: str):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip() for x in v[1:-1].split(",") if x.strip()]
    return v


def format_value(v) -> str:
    return "[" + ", ".join(v) + "]" if isinstance(v, list) else str(v)


def split_front(text: str):
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines(keepends=True)
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return [l.rstrip("\n") for l in lines[1:i]], "".join(lines[i + 1:])
    return None, text


def load_doc(path: Path, kind: str, text: str | None = None, owned: frozenset | None = None) -> Doc:
    """Read a deliverable; if text is given, use it (for example the copy already committed on a branch); path is only its location; owned: see Doc.owned."""
    fm, body = split_front(path.read_text(encoding="utf-8") if text is None else text)
    meta = {}
    for line in fm or []:
        if line.strip() and not line.lstrip().startswith("#") and ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = parse_value(v)
    return Doc(path, kind, meta, body, fm or [], owned)


def save_doc(doc: Doc, updates: dict):
    lines = list(doc.raw_meta_lines)
    for k, v in updates.items():
        new = f"{k}: {format_value(v)}".rstrip()
        for i, l in enumerate(lines):
            if re.match(rf"^{re.escape(k)}\s*:", l):
                lines[i] = new
                break
        else:
            lines.append(new)
        doc.meta[k] = v
    doc.raw_meta_lines = lines
    doc.path.write_text("---\n" + "\n".join(lines) + "\n---\n" + doc.body, encoding="utf-8")


def strip_comments(s: str) -> str:
    return re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()


def has_content(text: str) -> bool:
    """Whether there is real content besides comments, subheadings, table headers, empty table rows, "none" and placeholders like "- someone:"."""
    lines = [l.strip() for l in strip_comments(text).splitlines()]
    sep = lambda s: bool(re.fullmatch(r"\|[\s:|-]+\|", s))  # noqa: E731
    for i, s in enumerate(lines):
        if not s or s.startswith("#") or s in ("none", "-", "- [ ]") or sep(s):
            continue
        if i + 1 < len(lines) and sep(lines[i + 1]):           # table header
            continue
        if s.startswith("|") and not "".join(c.strip() for c in s.strip("|").split("|")):
            continue
        if re.fullmatch(r"-\s*[^：:]{1,24}[：:]", s):            # empty placeholders like "- In scope:"
            continue
        return True
    return False
