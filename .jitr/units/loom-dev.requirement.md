---
title: One thing per file in requirements/ — things wanted that nobody has started
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['requirements/*.md']
deliver:
  as: inject
topic: loom-dev.requirement
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [requirements/4-undecided-readable-page.md], content: "# The human's page should be comfortable to read\n\nRaised by: quantuzo, 2026-11-11\nDesign: none yet\nAbout: page\n"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [design/posting.md], content: "### Trust first"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [sessions/2026-11-11-x/result.md], content: "# Results"}
---
`requirements/` holds things wanted that nobody has started, one file each. No need to read the pile through; find one by its file name and its first few lines:

- The file name is `<priority>-<short name of this thing>.md`, priority being one of `1-high`, `2-mid`, `3-low`, `4-undecided`, so the directory sorts by it. What goes first is a human's judgment: anything you write new is always `4-undecided`, changed only when a human says so; changing priority means renaming the file (`git mv`), not writing it again inside.

- After `# ` on the first line, one sentence saying what's wanted (what humans can see, not how it's done).
- `Raised by: <who>, <date>`
- `Design: <which section of which design>`; if there's no design yet, write "none yet". Point to the section: giving only the file name means whoever takes over reads the whole thing; the sections it points to are all that needs reading when writing the design and implementing.
- `About:` which concepts it's about, using words already in the design and deliverables (order, page, gate, warp), separated by 、. No file paths: files get reorganized, concept names don't. Before writing a new one, look up by concept whether the same thing exists, and when taking the next thing, look for related ones the same way: `grep -l '^About:.*page' requirements/*.md`.

A few sentences of body on the current state and what's wanted, self-contained, understandable without other files.

It leaves here the moment work on it starts: `git mv` it into this work's session as `sessions/<date>-<short-name>/requirement.md`. That is the claim — whatever remains in `requirements/` is unstarted, and once done it's archived with the session. If dropped halfway, move it back; if a human says it's not wanted, delete it.
