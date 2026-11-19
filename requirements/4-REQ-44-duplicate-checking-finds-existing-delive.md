---
id: REQ-44
title: Duplicate checking searches deliverable content, not only exact about tags
status: wanted
priority:
about: [search, duplicate, discovery, ledger]
owner: developer
design_by:
scenarios_by:
decided_by:
from: [REQ-1]
created: 2026-11-20
updated: 2026-11-20
---

# REQ-44 Duplicate checking finds existing deliverables from a natural-language restatement

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by quantuzo on 2026-11-20 after the existing duplicate check failed to find REQ-41 when its problem was restated.

Current state: ./loom about <concept> compares one query string only with exact values in the about field. It ignores titles and deliverable sections, so an Agent must already know the old tag to find the old work. In the observed case, ./loom about queries returned nothing; REQ-41 was recovered only by using rg over the workspace and following matching implementation words to its ledger record. The entry guide nevertheless presents about as the check for whether "the same thing" already exists.

Wanted: the existing duplicate-check entry searches the canonical ledger's deliverable content as well as explicit about tags and returns useful, ranked candidates for a natural-language query. Exact concept matches remain strongest; matches in the title and human-written problem statement outrank incidental mentions elsewhere; unrelated deliverables are not presented as likely duplicates, and no plausible match is stated plainly. ./loom about with no query continues to list concepts. The first version is a deterministic, offline, dynamically computed full-text search with no separate index or vector service, and both the pre-create workflow and creation-time duplicate notice use the same search behavior.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-20 当前索引机制没有办法找到相似需求。rg 虽然不是更合理的产品接口，但说明搜索交付物全文比只匹配 about 标签更有用；当前最简单的方案是保留 about 接口，改成标签优先的加权全文匹配，暂不引入向量检索。废弃 FIX-24，换成 REQ。 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation.

1. **One query path, no stored search index.** ./loom about with no argument keeps listing the concepts in use. With an argument it treats the argument as search text and computes candidates from the current canonical ledger state on every run. It does not search the exported .ledger snapshot, source files or work records, and it adds no database, embedding model or network dependency. Why: every machine can reproduce the answer offline, and there is no second state to become stale.
2. **Explicit concepts remain the strongest evidence, not the only evidence.** An exact about match ranks first, then title, Wanted and Said, then open questions, Design and Scenarios/Guard. Identifier and exact phrase matches strengthen a candidate; shared query terms add evidence; incidental matches in lower-weight fields cannot outrank a clear problem-statement match. The result names the fields that caused each candidate to rank. Why: an Agent can judge why something was suggested instead of trusting an opaque score.
3. **Search suggests; it does not decide duplication.** The command shows a small ranked candidate set and plainly says when nothing plausible matched. A match does not block creation or merge items automatically: whether two pieces of work are actually one is a judgment made after reading them. The entry guide requires this query before creation, and ./loom new uses the proposed title and about values through the same matcher for its duplicate notice, so the two paths cannot disagree.
4. **This step is lexical and deliberately bounded.** Matching is deterministic and tolerant of case, punctuation, word order and partial overlap, including text without spaces; it is not promised to understand synonyms or translate between languages. If real use shows that weighted full text still misses materially similar work, semantic retrieval is a later requirement with its own accuracy, privacy and dependency decisions. Why: fix the demonstrated exact-tag blind spot with the smallest inspectable mechanism first.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

