---
id: REQ-2
title: The human's page should be comfortable to read
status: building
priority: high
about: [page]
owner: developer
design_by: chilogen
scenarios_by: chilogen
from: []
created: 2026-11-12
updated: 2026-11-12
basis_design: 385b8841543dd14e
basis_scenarios: 1c9c5776ca90dc3c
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

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

- The backend only serves data: `GET /judgments` stays JSON (basis is raw Markdown), new `GET /board.md` returns the board's raw Markdown; `POST /judge` still accepts only JSON. The backend doesn't assemble HTML with any template engine.
- The page is hand-written static files under `web/` in the framework repository: `index.html` (skeleton) + `style.css` (styles, adapting to light/dark) + `app.js` (fetches JSON, binds buttons, calls marked to render) + `marked.min.js` (a vendored Markdown renderer, usable offline).
- Markdown is rendered in the browser: `app.js` gets the raw text of `/judgments` and `/board.md`, renders it to HTML with marked.js and inserts it into the DOM; content is HTML-escaped against injection.
- The HTTP server listens only on `127.0.0.1`, with no authentication (trust first); static file serving has path traversal protection (no access outside the web/ directory); still only the Python standard library (`http.server`), no frontend framework or build step.
- Fix: when `./loom open` starts the background server, the subprocess cwd is set to the framework repository root, so inside a project directory `delegate_to_project` doesn't hand it off to the old engine the lock points to.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/page-renders-markdown.sh: the page returns static HTML (referencing external CSS/JS, loading marked.js), CSS/JS/marked.min.js are reachable with correct MIME types; /judgments returns JSON (basis is raw Markdown), /board.md returns Markdown with table syntax (no &lt;pre&gt;); a human clicking a button still posts; the backend uses only the Python standard library.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
