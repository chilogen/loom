"""./loom about: weighted full-text search over the canonical ledger."""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass

from ..ledger.document import Doc, strip_comments
from ..ledger.pipeline import Pipeline
from ..ledger.registry import Registry
from ..ledger.standing import about_of
from ..ledger.todo import fmt


SEARCH_SECTIONS = (
    ("Wanted", "want", 7.0),
    ("Wrong", "wrong", 7.0),
    ("Said", "said", 7.0),
    ("Questions", "questions", 3.0),
    ("Design", "design", 3.0),
    ("Scenarios", "scenarios", 3.0),
    ("Guard", "guard", 3.0),
)
MAX_RESULTS = 8
STOP_WORDS = frozenset("a an and are as at be by for from in is it of on or the to with".split())


@dataclass
class Match:
    doc: Doc
    score: float
    covered: int
    total: int
    reasons: dict[str, list[str]]


def normalize(text: str) -> str:
    """Comparable text: Unicode-compatible, case-insensitive, punctuation as spaces."""
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    return " ".join(re.sub(r"[^\w]+", " ", text, flags=re.UNICODE).split())


def _is_cjk(char: str) -> bool:
    n = ord(char)
    return (0x3400 <= n <= 0x4DBF or 0x4E00 <= n <= 0x9FFF or
            0xF900 <= n <= 0xFAFF or 0x3040 <= n <= 0x30FF or
            0xAC00 <= n <= 0xD7AF)


def units(text: str) -> list[str]:
    """Query units: words, plus bigrams for runs normally written without spaces."""
    out: list[str] = []
    for part in normalize(text).split():
        found = ([part[i:i + 2] for i in range(len(part) - 1)]
                 if len(part) > 1 and all(_is_cjk(c) for c in part)
                 else ([] if part in STOP_WORDS else [part]))
        for unit in found:
            if unit not in out:
                out.append(unit)
    return out


def _fields(doc: Doc) -> list[tuple[str, str, float, bool]]:
    fields = [
        ("ID", doc.id, 20.0, True),
        ("about", " ".join(about_of(doc)), 16.0, True),
        ("title", str(doc.meta.get("title", "")), 10.0, False),
        ("status", doc.status, 1.0, True),
    ]
    fields += [(label, strip_comments(doc.section("@" + anchor)), weight, False)
               for label, anchor, weight in SEARCH_SECTIONS]
    return fields


def _has(text: str, unit: str) -> bool:
    """A whole token or lexical partial; repetition never changes the answer."""
    normalized = normalize(text)
    return unit in normalized.split() or unit in normalized.replace(" ", "")


def search(pl: Pipeline, query: str, *, exclude: set[str] | None = None) -> list[Match]:
    """Rank current ledger deliverables for query; no persisted index or workspace files."""
    query_units = units(query)
    if not query_units:
        return []
    excluded = exclude or set()
    docs = [d for d in pl.docs.values() if d.id not in excluded]
    corpus = {d.id: _fields(d) for d in docs}
    frequencies = {
        unit: sum(any(_has(text, unit) for _, text, _, _ in corpus[d.id]) for d in docs)
        for unit in query_units
    }
    phrase = normalize(query)
    matches: list[Match] = []
    for doc in docs:
        reasons: dict[str, list[str]] = {}
        score = 0.0
        covered: set[str] = set()
        for label, text, weight, exact_field in corpus[doc.id]:
            normalized = normalize(text)
            hit = [unit for unit in query_units if _has(normalized, unit)]
            if not hit:
                continue
            reasons[label] = hit
            covered.update(hit)
            for unit in hit:
                rarity = math.log((len(docs) + 1) / (frequencies[unit] + 1)) + 1
                exact = 1.5 if exact_field and unit in normalized.split() else 1.0
                score += weight * rarity * exact
            if phrase and phrase in normalized:
                score += weight * 0.75
        if covered:
            matches.append(Match(doc, score, len(covered), len(query_units), reasons))
    matches.sort(key=lambda m: (m.covered == m.total, m.covered / m.total, m.score, m.doc.id), reverse=True)
    return matches[:MAX_RESULTS]


def format_matches(matches: list[Match], query: str) -> str:
    if not matches:
        return f'no plausible match for "{query}"'
    lines = []
    for match in matches:
        lines.append(fmt(match.doc))
        why = "; ".join(f"{field}=" + ",".join(found) for field, found in match.reasons.items())
        lines.append(f"  matched: {why}")
    return "\n".join(lines)


def related(pl: Pipeline, concept: str) -> list[Doc]:
    """Compatibility for callers that need the documents, now in ranked order."""
    return [match.doc for match in search(pl, concept)]


def cmd_about(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    query = " ".join(a.concept).strip()
    if query:
        print(format_matches(search(pl, query), query))
        return
    count: dict[str, int] = {}
    for doc in pl.docs.values():
        for concept in about_of(doc):
            count[concept] = count.get(concept, 0) + 1
    if not count:
        print("No deliverable states what it's about yet (./loom set <ID> about=<concept>,<concept>)")
    for concept, n in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {concept}  {n}")
