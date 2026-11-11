---
name: extend
description: Grow a new capability for this project (a new deliverable, human gate, Agent role, command, hook or rule), made into a project extension module under project/extensions/<name>/. Use when the human says "I want a … capability / step / check", rather than "make a game feature".
---
The human only says what they want and signs off on the result; you write the module. First run `./loom modules` to see existing capabilities — if an upstream module covers it, `./loom enable <name>`; don't rewrite it.

## Settle first (if unclear, ask a human, with your suggestion)
- Which question in which loop it answers.
- Where humans inject judgment: places needing human judgment become gates (`[[gates]]`), so Agents don't judge for themselves.
- How to avoid being skipped: constraints whose trigger moment can be named become rules (`rules/`), checks at status transitions become hooks (`[[hooks]]`); only when neither works, write `AGENTS.snippet.md`.
- Engine-related commands go into `[config]`, provided by the project in `[module.<name>]` in `loom.toml`.

## Contents
```
project/extensions/<name>/      enabled by existing; after changing, ./loom sync, then ./loom check
├── module.toml          required
├── AGENTS.snippet.md    optional: spliced into AGENTS.md (every session reads it, the shorter the better)
├── agents/*.md          optional: role loom-<file-name> (frontmatter name / description; you may also write model: strong|balanced|fast as the default model tier, and interactive: true meaning it needs live interaction with a human and ./loom run won't dispatch it): output by ./loom role, then translated by adapters (Claude: .claude/agents/)
├── skills/<name>/SKILL.md optional: guide loom-<name>: output by ./loom guide (other files in the directory via ./loom guide <name> <file>), then translated by adapters (Claude: .claude/skills/)
├── harnesses/<name>.py    optional: harness adapter, selected by loom.toml harnesses = [...]; DETECT = [env vars], outputs(roles, flows) -> {path: bytes}
├── rules/*.md           optional: jitr judgment units → rules pack .jitr/loom/ (format: jitr guide)
├── templates/*.md       optional: deliverable templates
├── tools/               optional: scripts for hooks and commands
└── scaffold/            optional: copied to the project root when enabled (when the file doesn't exist), then owned by the project
```

## module.toml
```toml
name = "levels"               # same as the directory name
version = "0.1.0"
summary = "one sentence: appears in AGENTS.md and ./loom modules"
requires = ["core"]
gitignore = ["build/"]        # top-level key, written before any [[...]]: written into the .gitignore's managed block

[config]                      # defaults; overridden by loom.toml [module.levels]; scripts read env var LOOM_CFG_<key>
command = ""

[[kinds]]                     # deliverable kinds
name = "level"
prefix = "LEVEL"              # ID prefix, globally unique
dir = "pipeline/levels"       # location in the ledger
template = "templates/level.md"   # headings written as `## Spec <!-- @spec -->`: the anchor is a contract, validated by check
loop = "production"
statuses = ["draft", "review", "approved"]
terminal = ["approved"]
from_prefixes = ["THREAD"]    # from contains at least one of these
enums = { size = ["s", "m", "l"] }
required = { review = ["files"] }             # fields required to enter the status
required_sections = { review = ["@spec"] }    # blocks (anchors) that must have content to enter the status
no_open_questions = ["review"]
claimable = false             # whether ./loom claim / start --as works

[[entries]]                   # one-per-line content in blocks: written by ./loom add, read by check / export
kind = "level"
name = "note"                 # ./loom add LEVEL-0001 note text=…
label = "Remarks"
anchor = "notes"
prefix = ""                   # if non-empty, {id} is numbered <prefix>-n and can be resolved with ./loom resolve
line = "- {date} {by}: {text}[? ({ref})]"    # {n} row number; {date} defaults to today; [?…] optional; "- [ ]" checkbox; lines starting with "|" are table rows
enums = {}
routed = false                # the line may end with "→ destination"
blocks = false                # appending sets the task {from} points to blocked; resolving the last one restores todo
# Template placeholders: {{id}} {{title}} {{date}} {{from}} {{version}}, {{from.list}}, {{from.<entry-name>}}

[[gates]]                     # human gates
id = "level-review"
name = "Level review"
kind = "level"
from = "review"               # in this status → appears in ./loom next human
to = ["approved"]
fields = ["approved_by"]      # must be filled by a human on entering to
question = "One question for the human to answer"
basis = ["@layout"]           # optional: the basis of the judgment (anchors). The card shows the original text; an approval only holds for the content at the time, and must be approved again if it changes
options = [                   # optional: options on the judgment card (./loom next human --json, the ./loom open page); then says what happens after choosing
  { name = "pass", set = { status = "approved" }, then = "the level becomes official content" },
]

[[inbox]]                     # to-dos for ./loom next
who = "production"            # human | ideation | production | playtest
title = "Levels to make → loom-level-builder"
kind = "level"
statuses = ["draft"]
show = ""                     # optional: fields shown after the entry
role = "level-builder"        # optional: which role it goes to (./loom run dispatches orders by it); the → loom-… in the title is for humans

[[writable]]                  # optional: the scope an order for this kind of deliverable should write (written into the order's writable; declared only, not enforced)
kind = "level"
paths = ["levels/{stem}/"]    # {id}, {stem} and keys from this module's [config] are available

[[commands]]                  # ./loom <name> <args...>; ./loom <name> -h prints the description
name = "levels"
run = "{python} {module}/tools/levels.py"
description = "one-line usage"
hidden = false                # true: only for rules to call

[[hooks]]
on = "level:approved"
run = "{python} {module}/tools/check.py"
description = "one sentence: what it checks"
```

## Hooks
| on | when | effect of a non-zero exit |
|---|---|---|
| `<kind>:<status>` | a deliverable is about to enter that status (set / claim / new), after the declarative conditions pass | refuses the transition |
| `check` | `./loom check` | counted as errors |
| `setup` | `./loom setup` | reports failure |
| `workspace:ready` | after `./loom start` checks out, inside that worktree | start fails |
| `branch:finish` | before `./loom finish` merges | refuses the merge |
| custom name | `./loom hook <name> [--id ID]` | returns non-zero |

Scripts run at the project root; env vars `LOOM_ROOT` `LOOM_LEDGER` (ledger directory) `LOOM_MODULE_DIR` `LOOM_POINT` `LOOM_CFG_<key>`, plus `LOOM_ID` `LOOM_DOC` for transitions; `{python}` and `{module}` are substituted. You can `import loom`: `loom.Pipeline(loom.Registry(Path(os.environ["LOOM_ROOT"]))).get(id)` gives the document (`.meta`, `.section("@spec")`, `.lst("from")`). When a transition hook runs, other fields are already written; hooks run inside the ledger transaction, so don't call `./loom new/set/claim` in them. Failure output should state the reason and how to fix it — it's shown directly to the Agent.

## Rules
Before writing, run `jitr guide` and follow it. Rule files can use assembly-time placeholders: `{{cfg.<key>}}`, `{{gate_fields}}`, `{{include:<path under rules/>}}`, with filters `|py` (Python literal) and `|alt` (regex alternation). When a judgment must read runtime state such as the ledger, call out to a `hidden` command implemented with `loom.guard_main({"name": function}, "name")` (exceptions and die become exit code 2: delivered anyway, not blocked).

## Wrapping up
`./loom sync` → `./loom check` → walk through the real flow with the new capability and show the human the result. For capabilities proven general, suggest the human open a snag (`./loom new snag`) for upstream Loom.
