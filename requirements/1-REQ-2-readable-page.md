---
id: REQ-2
title: The human's page should be comfortable to read
status: building
priority: high
about: [page]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-13
basis_design: 51818a69a6d3bab5
basis_scenarios: d2284175a89e8994
---

# REQ-2 The human's page should be comfortable to read

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

Currently the basis of judgment cards and the board on the page are raw text in `<pre>`: Markdown isn't rendered, and headings, lists, tables and anchor comments show as-is. quantuzo looked at it and said it's too bare.

Suggested direction: the backend only serves JSON (`GET /judgments` already exists), the page splits into hand-written static files, Markdown renders in the browser; no frontend framework or build step, keeping "depends only on the Python standard library and runs once the engine is fetched".

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 REQ002状态也回滚吧，分支也删掉，后面我们从头实现 (quantuzo)
- 2026-11-13 要不要加前后端分离架构，还是当前也能通过html+css做得很漂亮 (quantuzo)
- 2026-11-13 只做这些简单的展示吗？其实我们的loom命令可以看到非常多的内容，比如loom next啊之类的，要不要把它们一次性都做成可视化的好了？ (quantuzo)
- 2026-11-13 还有一个风险是之后没干一件事的修改，都需要同时改后端逻辑和前端展示对吧？ (quantuzo)
- 2026-11-13 或者你建议等之后更稳定了再加页面，因为现在的接口结构可能还是不够稳定，甚至我们还没有拿来开发游戏，这个马上就会做了。但是后面再加页面的成本，和现在先做页面，有需求就改那个成本更高 (quantuzo)
- 2026-11-13 合理的，就这么做吧 (quantuzo)
- 2026-11-13 我确认设计 (quantuzo)
- 2026-11-13 首先批准需求2的几个场景。 (quantuzo)
- 2026-11-13 或者并到需求2中一起做呢，不要新开需求了 (quantuzo)
- 2026-11-13 确认需求2的设计和批准场景。 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
The page becomes a thin client: the server answers with data, the page draws it. Data has one source: the function a command already prints from, also served as JSON.

- **Server.** `./loom open` stays one stateless process on 127.0.0.1 that re-reads the ledger on every request. `GET /` the page; `GET /page/<file>` its static files, shipped in the engine; `GET /judgments` (= `./loom next human --json`); `GET /board`; `GET /doc/<ID>` (= `./loom export <ID>`); `GET /schema` (= `./loom export --schema`); `POST /judge` unchanged. An unknown ID gets 404 with `{"error": …}`.
- **One source for data.** `board` gets a data function: every kind with its statuses and counts, every deliverable with id, kind, status, title, owner, priority. `./loom board` prints from it with unchanged text; the page server returns it as JSON. Judgment cards and export are already data functions.
- **Static front end.** Hand-written `index.html`, one stylesheet, one script, in the engine. No framework, no build step, nothing loaded from the network. Hash routes: home, board, one deliverable.
- **The page knows engine words only**: deliverable, kind, status, gate, judgment card, block, entry. Kind names, prefixes, statuses, section titles and gate names all arrive as data; the page's files name no practice (no REQ, requirement, THREAD). A kind or section added by any module shows with no page change. Text matching a known prefix + number links to that deliverable.
- **Markdown** renders in the browser through a small hand-written renderer for the subset the ledger uses: headings, paragraphs, nested lists with checkboxes, emphasis, inline code, fenced code, links, tables, blockquotes. HTML comments are hidden, everything is escaped, anything else shows as plain text.
- **Views.** Home: judgment cards with the basis rendered and the ID linking to its page, then the rest waiting on a human. Board: per kind, active deliverables grouped by status, terminal ones collapsed. Deliverable: header (id, title, status, meta), linked deliverables, sections rendered in order.
- **Work record on the page.** Since REQ-22, entries a practice declares `record = "work"` (loom-dev: thoughts, changes, results, left undone; weave: approach, evidence) live in `records/<ID>.md`, but the ledger copy still gets their empty sections from the template, which reads as "nothing was recorded". A deliverable's ledger copy is created without those sections; this repository's existing ledger copies drop them in one ledger write during this requirement (no migration command kept in the engine). `./loom export` carries the work record found the way `read_work` finds it (this workspace, else the deliverable's branch), as its own part beside `blocks`; the deliverable page renders it after the sections.
- **Look.** One stylesheet with color, type and spacing tokens; light and dark; readable line length; works at phone width.
- **Not in this requirement:** new write actions on the page, opening the files a basis points to (`design/*.md`, scenario scripts), history and project views. Those wait for REQ-19 and what building the game shows humans actually look at.

Why: the HTML assembled in Python mixes presentation into the engine and can only be tested by parsing HTML; data endpoints can be asserted against the commands, so the page and the CLI can't drift. Page code is generic because practices are pluggable: the page can't know what a project's kinds are. Considered and dropped: a frontend framework with a build step (breaks "fetch the engine and it runs"); a vendored third-party Markdown library (third-party code in the engine for a narrow subset; revisit if the subset proves too small); every read-only command as a view now (guessing needs before the game project shows what humans look at; chosen by quantuzo, 2026-11-13).

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/page-offline.sh — `./loom open` serves the page and every file it references from the engine itself; nothing is loaded from the network
- scenarios/todo/page-data-is-cli-data.sh — what the page server returns is what the commands show, in a project of another practice (weave): cards = `next human --json`, a deliverable = `export <ID>`, schema = `export --schema`, the board has the same deliverables and statuses as `./loom board` (whose text is unchanged); an unknown ID gets 404 with a reason
- scenarios/todo/page-knows-engine-words-only.sh — the page's own files name no kind, prefix or gate name of any practice; practice words reach the page only as data
- scenarios/todo/page-work-record.sh — a new deliverable's ledger copy has no work-record sections; an entry added to the work record stays out of the ledger and shows in `./loom export`
- scenarios/by-hand.sh (unchanged) — judging by hand on the page still posts and is recorded as by hand
- Not covered by a script: whether the page reads comfortably. A human looks at it before done.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

