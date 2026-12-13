"""Parse a GitHub snag issue handoff body and write its sections into a local snag."""
from __future__ import annotations

import re

H2_RE = re.compile(r"^##\s+(.+?)\s*$")
ANCHOR_RE = re.compile(r"\s*<!--\s*@([A-Za-z0-9_.-]+)\s*-->\s*$")
ANCHOR_ANYWHERE_RE = re.compile(r"<!--\s*@[A-Za-z0-9_.-]+\s*-->")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def _leading_comment(lines: list[str]) -> list[str]:
    if not lines or not lines[0].strip().startswith("<!--"):
        return []
    for i, line in enumerate(lines):
        if "-->" in line:
            return lines[:i + 1]
    return list(lines)


def _match_anchor(heading_text: str, by_anchor: dict[str, str], by_title: dict[str, str]) -> str:
    m = ANCHOR_RE.search(heading_text)
    if m and m.group(1) in by_anchor:
        return m.group(1)
    title = heading_text[:m.start()].strip() if m else heading_text.strip()
    return by_title.get(title.casefold(), "")


def parse_handoff_sections(body: str, doc) -> dict[str, str]:
    """Extract level-2 handoff sections from a GitHub issue body keyed by snag block anchor."""
    blocks = [b for b in doc.blocks() if b.anchor and b.level == 2]
    by_anchor = {b.anchor: b.anchor for b in blocks}
    by_title = {b.title.strip().casefold(): b.anchor for b in blocks}

    sections: dict[str, list[str]] = {}
    current = ""
    fence = False
    for line in (body or "").splitlines():
        if FENCE_RE.match(line):
            fence = not fence
            if current:
                sections[current].append(line)
            continue
        if not fence:
            hm = H2_RE.match(line)
            if hm:
                current = _match_anchor(hm.group(1), by_anchor, by_title)
                if current:
                    sections.setdefault(current, [])
                continue
        if current:
            sections[current].append(line)

    out: dict[str, str] = {}
    for anchor, raw_lines in sections.items():
        cleaned = ANCHOR_ANYWHERE_RE.sub("", "\n".join(raw_lines)).strip()
        out[anchor] = cleaned
    return out


def apply_handoff_body(doc, body: str) -> bool:
    """Write parsed GitHub handoff sections into doc.body; return True if doc.body changed."""
    sections = parse_handoff_sections(body, doc)
    if not sections:
        return False

    original = doc.body
    for anchor, text in sections.items():
        if anchor == "resolution" and not text:
            continue
        block = doc.block(anchor)
        if not block:
            continue
        lines = doc.lines
        keep = _leading_comment(lines[block.start + 1:block.end])
        given = text.splitlines() if text else []
        new_lines = keep + given + [""]
        doc.body = "".join(line + "\n" for line in lines[:block.start + 1] + new_lines + lines[block.end:])
    return doc.body != original
