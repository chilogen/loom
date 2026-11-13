---
id: REQ-2
title: The human's page should be comfortable to read
---
# REQ-2 The human's page should be comfortable to read: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-2 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-13 developer: Kept export's block tree as one function (block_tree) used for both the ledger copy and the work record, so the page renders both with the same code; export gains a 'work' part (path + blocks, or null) beside 'blocks'.
- 2026-11-13 developer: Work-record sections are dropped from a new ledger copy only when the project has a ledger; without one, entries are still written into the deliverable, so its template keeps them. ./loom check stops asking for sections the practice keeps in the work record.
- 2026-11-13 developer: The one-time ledger cleanup dropped only work-record sections with no content; all 24 copies were empty, so nothing was lost. Done as a single ledger write (event migrate) with the workspace engine; no migration command stays in the engine.
- 2026-11-13 developer: Empty sections on the deliverable page are folded into one muted 'Empty: …' line at the end instead of a heading each, to keep the page short to read.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- ./loom open: the server now answers only with data plus the page's static files (loomkit/page/: index.html, page.css, page.js). GET /judgments, /board, /doc/<ID>, /schema return what next human --json, board, export <ID>, export --schema return; an unknown ID or path gets 404 with {error}. POST /judge unchanged. Before: one HTML string assembled in Python with the basis and board in <pre>.
- The page renders Markdown in the browser with a small hand-written renderer (headings, paragraphs, nested lists with checkboxes, emphasis, inline/fenced code, links, tables, blockquotes; comments hidden, everything escaped). Views: home (judgment cards with rendered basis and option buttons, then the rest waiting on a human), board (per kind, active grouped by status, terminal collapsed), one deliverable (header with status strip and meta, linked deliverables, sections, then its work record). Light and dark, phone width.
- ./loom board prints from a new data function board_data (same text as before); the page server returns that data as JSON.
- A new deliverable's ledger copy no longer carries the sections its practice keeps in the work record; ./loom export carries the work record (found as read_work finds it) as 'work'. This repository's 24 ledger copies dropped their empty work-record sections in one ledger write.
- scenarios/page-knows-engine-words-only.sh: the word loop's check is now 'if …; then fail; fi', so an absent word no longer makes the loop exit 1 (approved by quantuzo); moved up from scenarios/todo/.
- The page got interaction: a summary strip (judgments waiting, others, active per kind); tabs for judgments vs. the rest, for each section of a basis (titled without its anchor), for kinds on the board, and for the document vs. its work record; a confirm step before an option posts; long bases fold with 'show all'; board filter by text and status chips; a table of contents and collapsible sections on a deliverable; its own judgment cards shown on it; linked deliverables with their status; a search box ('/') that jumps to any deliverable; the ledger is read again when the tab regains focus or on ↻.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-13 scenarios/run: all 34 existing scenarios pass, plus page-offline, page-data-is-cli-data, page-work-record (moved up from scenarios/todo/). page-knows-engine-words-only fails because of a defect in the script itself (see Left undone).
- 2026-11-13 Against this repository's ledger: GET / /page/page.css /page/page.js /board /schema /judgments /doc/REQ-2 all 200; /doc/NOPE-1, /x and /page/../ traversal attempts 404. Workspace-engine ./loom check: 24 deliverables, 0 errors. Renderer checked under node: escapes raw HTML, hides comments, nests lists, links known-prefix IDs, renders non-http links as plain references.
- 2026-11-13 After the interaction pass: scenarios/run, all 38 pass. Driven in jsdom against this repository's ledger: home tabs, confirm then cancel, board, deliverable tabs, table of contents, search all render; no literal anchor comment on the page.
- 2026-11-13 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
- [x] L-1 scenarios/todo/page-knows-engine-words-only.sh can't pass as written: its while loop's status is the last word's 'grep … && fail', which is 1 when that word is (correctly) absent, so 'done || exit 1' exits 1 silently. Needs the human's decision on fixing the script (e.g. 'if grep …; then fail …; fi').
- [x] L-2 A human looks at the page (./loom open) before done: whether it reads comfortably isn't covered by a script. → looked at by quantuzo, 2026-11-13: accepted

