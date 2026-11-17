---
id: REQ-39
title: ./loom show names the sections it prints; without names it shows only the overview
status: done
priority:
about: [ledger, order]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
basis_design: 2fcb8f7deabdf7df
basis_scenarios: c7fa15202777519c
merged: main@c5e81bdbc6e1
---

# REQ-39 ./loom show names the sections it prints; without names it shows only the overview

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Today `./loom show <ID>` prints the whole document: the ledger copy, then the work record, then module context and the Chains. An Agent that needs one section copies the whole output, cuts a piece out itself and writes it back; the cut can run past the section's end and carry other sections with it (FIX-22: REQ-35's Scenarios section was written back with the work record attached). Nothing actually needs the full text.

Wanted: `./loom show <ID>` alone answers "what is this and where does it stand" — its front matter (status, owner, who judged, …), the list of its sections and its chains — with no body text. To read content you name the sections, one or several in one call, and each comes back clearly marked with which section it is and whether it is in the ledger or the work record. The whole-document output is gone, with no compatibility path.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->
- [x] Q-1 What does taking an order (./loom order <ID> --as <role>) hand over as context: (a) the overview, the same as ./loom show <ID>, plus the module context part's name if there is one — the taker names the sections it needs next; or (b) the whole ledger document plus module context, as today. Recommendation: (a). The order's context today is the same whole-document copy that show is retiring, and the same copy-and-cut follows from it; one way of seeing a deliverable, not two. Cost: approved scenario order-complete.py asserts the Wanted text is in the order's context and would be revised to read it with ./loom show REQ-3 want. → Overview: an order's context is the overview, like show without names; the Agent names the sections it needs. Decided by quantuzo.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
Draft, awaiting human confirmation.

Principles (the human's, standing): no duplication, no compatibility. The whole-document output is removed outright; no scenario asserts it is gone.

1. **The overview is what the deliverable is and where it stands, never what it says.** `./loom show <ID>` prints: the ledger path, the front matter as stored, the list of parts that can be named — each with its name (anchor), heading, which document holds it (ledger, or work record with its path) and whether it holds anything beyond its guidance comment (for an entry section, how many entries) — and the Chains. No body text, not even the template's guidance comments: those are writing help that comes with a named section, and lifecycle rules reach Agents through jitr. Chains stay in the overview: they are relations, the same kind of fact as `from` and `supersedes` in the front matter, and say where the deliverable stands, not what it says.
2. **Sections are named the way `write` names them, as positional arguments: `./loom show <ID> <name>…`.** One resolver serves both commands (anchor, or heading), so reading and writing a section can never disagree about what a name means. The `<ID>#<part>` form of show is removed: two spellings of one request is duplication. (`resolve <ID>#<entry>` and `--from <ID>#<entry>` are references to a single item in other commands and stay as they are.)
   - A name is a section anchor, an entry id (`Q-1`), or `context`. Names are unique across the ledger document and the work record (one template per kind, split by the practice's declaration), so a name points to exactly one place; the caller never says which, and the output doesn't either — the overview already says where each part lives.
   - Parts print in the order first named, each once. Any unknown name refuses the whole call before printing anything, listing what can be named: partial output could pass for complete.
3. **The anchor that delimits a section in storage delimits it in output.** Each named section prints as its own anchored heading line exactly as stored (`## Design <!-- @design -->`), then its content verbatim — exactly what `write` replaces, guidance comment included, so read → edit → write round-trips. Nothing else is added: no extra header, no line count, no origin. This holds because FIX-22 makes every anchored heading a section boundary and makes `write` refuse text containing any section anchor, so no section's content can contain one.
   - An entry is delimited by what delimits it in storage: its section's anchored heading, followed by the named entry lines (an entry is one line and carries its own id). Entries named from one section print under one heading; naming a section and one of its entries prints the section once.
   - `context` prints under `## Context <!-- @context -->`, then the modules' answers. `context` is a reserved anchor: a template anchor of that name is refused at `sync`, and a module answer containing a section anchor is refused, naming the module — the same rule `write` applies to text.
4. **Module context is a part like any other.** What the `context` moment answers (a module's view of what a taker needs) is content, so it appears in the overview's part list only when a module answers for this deliverable, and is read by naming it. Since REQ-35 retires weave, the remaining answerer is the chores probe in module-answers-by-code.py.
5. **Every other reader of the full show moves to what it actually needs, nothing kept for it:**
   - the page and `export`: already read the block-tree JSON, never show — unchanged. `export` stays the page's data source, not an Agent reading path.
   - the checkpoint rule: runs `show <ID>` only for its exit code (does the deliverable exist) — the overview keeps that; unchanged.
   - `snag send` without a GitHub upstream says "hand the content of ./loom show …": it prints the handoff text it would have sent instead (it already composes it).
   - "Given an ID, run `./loom show <ID>`" in core and dev `AGENTS.base.md` (and generated AGENTS.md via sync): add "then name the sections you need". The loom skill ("to see how far it has got") already means the overview — unchanged. The `loom.py` usage line and README row are reworded. The extend skill's `context` row says it is read as the named part `context`.
   - weave agents and docs, playtest-kit skills: retired or reshaped by REQ-35; whichever lands second carries the change.
   - `./loom order`: its context is the overview, the same as show without names (Q-1); the taker names the sections it needs.
6. **Approved scenarios that read body text through the full show move to named sections — migration, not compatibility.** Front-matter and chains checks need no change (the overview carries them). Splits like `.split("## Results", 1)` become `show <ID> results`. FIX-22's guarding scenario (in flight) uses `#section` and the full show; whichever of the two lands second migrates it. This requirement lands after FIX-22: point 3 stands on its boundary rule.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Written for approval. Four are new; eighteen revise approved scenarios by migration only: each check that read section text out of the whole-document output now reads it from the named section; every check, positive and negative, is kept, and nothing asserts the old output is gone. About 100 other show calls (32 more files) check front matter or chains, which the overview carries: unchanged.

New:
- show-gives-the-overview.py: `./loom show <ID>` alone prints the front matter, every part that can be named with the document holding it (ledger, or the work record's path) and whether it holds anything (`empty`, `1 entry`), and the chains; the text of the sections, guidance comments included, is not in it.
- show-prints-named-sections.py: naming work-record and ledger sections and an entry id in one call prints them in the order named; the output is split by the stored anchored headings (an entry under its section's heading) and each section's content is verbatim, a plain `##` heading inside it included; a section named twice, or with one of its entries, prints once and whole.
- show-refuses-unknown-name.py: an unknown section name or entry id among known ones refuses the call, naming it and listing what can be named, and prints none of the parts.
- show-names-module-context.py: a module's context answer appears in the overview as the part `context` only once there is an answer, prints under `## Context <!-- @context -->` when named, and is listed in an order's context; an answer carrying a section anchor is refused naming the module, and a template taking the reserved anchor is refused at sync.

Revised (before → after):
- acceptance-refusal-keeps-failure-details.py: `absent(record, "Acceptance passed")` → `absent(loom("show", "REQ-1", "results"), "Acceptance passed")`.
- completion-is-serial.py: `contains(loom("show", "REQ-2"), "still writing while the other is accepted")` → `contains(loom("show", "REQ-2", "said"), …)`.
- defect-fixed-guarded.py: `for text in ("status: fixed", "caused_by: REQ-1", "Acceptance passed (`true`"): contains(out, text)` → the loop over `("status: fixed", "caused_by: REQ-1")`, then `contains(loom("show", "FIX-1", "results"), "Acceptance passed (`true`")`.
- dev-acceptance-is-a-setting.py: `results(id)` = `loom("show", id).split("## Results", 1)[1].split("\n## ", 1)[0]` → `loom("show", id, "results")`.
- dev-speaks-to-any-project.py: `texts["requirement template (./loom show REQ-1)"] = loom("show", "REQ-1")` → `texts["requirement overview (./loom show REQ-1)"] = loom("show", "REQ-1")` plus `texts["requirement template (./loom show REQ-1 <every section>)"] = loom("show", "REQ-1", "want", "said", "questions", "design", "scenarios", "thoughts", "changes", "results", "left")`.
- framework-stands-on-dev.py: `contains(shown.split("## Results", 1)[1], "scenarios/run")` → `contains(loom("show", "REQ-1", "results"), "scenarios/run")`.
- ledger-offline-replay.py: `contains(B("show", "REQ-1"), "recorded by A while offline")` → `contains(B("show", "REQ-1", "said"), …)`.
- ledger-trailers.py: `out = loom("show", "REQ-2")` (then the two said texts) → `out = loom("show", "REQ-2", "said")`.
- module-answers-by-code.py: `contains(loom("show", "CHORE-1"), "split off")` → `contains(loom("show", "CHORE-1", "context"), "split off")`; `contains(loom("order", "CHORE-1", "--as", "implementer"), "split off")` → `assert re.search(r"^\s*context\s", jget(loom("order", "CHORE-1", "--as", "implementer"), "context"), re.M)` (Q-1: the order's context is the overview, which lists the part).
- order-complete.py: `contains(order["context"], "Bullets bounce off the mirror wall")` → `contains(order["context"], "id: REQ-3")` and `contains(ex("show", "REQ-3", "want"), "Bullets bounce off the mirror wall")` (Q-1).
- order-source-is-initial.py: `loom("show", "REQ-1")` → `loom("show", "REQ-1", "said")` in the checks for "old order remains usable" and "replacement token can post".
- order-workspace.py: `loom("show", "REQ-6")` / `loom("show", "REQ-7")` → `loom("show", "REQ-6", "said")` / `loom("show", "REQ-7", "said")` for "left lane speaks" / "right lane speaks".
- practice-swapped.py: the commands checked free of the old practice's words gain `("show", "PIECE-2", "text", "notes", "questions")` beside `("show", "PIECE-2")`, so the sections' text is still checked.
- requirement-to-done.py: `contains(loom("show", "REQ-1"), "Acceptance passed (`true`")` → `contains(loom("show", "REQ-1", "results"), …)`.
- run-is-retired.py: `for text in ("status: done", "test -f wall.txt"): contains(out, text)` → `contains(out, "status: done")` and `contains(ex("show", "REQ-3", "results"), "test -f wall.txt")`.
- scenarios-listed-by-name.py: `guidance = loom("show", "REQ-1").split("## Scenarios", 1)[1].split("\n## ", 1)[0]` → `guidance = loom("show", "REQ-1", "scenarios")`; `contains(loom("show", "REQ-1"), listed)` → `contains(loom("show", "REQ-1", "scenarios"), listed)`.
- work-record-on-branch.py: `contains(loom("show", "REQ-1"), "render with marked")` → `contains(loom("show", "REQ-1", "thoughts"), …)`; `contains(loom("show", "REQ-1"), "the basis as Markdown")` → `contains(loom("show", "REQ-1", "design"), …)`.
- write-back-what-show-printed.py: `shown = loom("show", "REQ-1#design")` → `shown = loom("show", "REQ-1", "design")` (its first line is still the section's anchored heading, dropped before writing back).

Overlap with REQ-35 (building, scenarios on its branch): it replaces run-is-retired.py with develop-by-taking-orders.py, which keeps the `test -f wall.txt` check on the whole show, and its new feedback-becomes-shared-work.py reads the build's `- FB-` entry lines out of the whole show; whichever lands second moves those reads to `ex("show", "REQ-3", "results")` and to the build's feedback section by name. FIX-22's write-keeps-headings-in-its-section.py likewise moves to named sections if it lands first.

