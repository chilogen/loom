---
name: loom-extend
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
├── AGENTS.snippet.md    optional: spliced into AGENTS.md (every session reads it, the shorter the better; never put rule-local numeric thresholds or coding constraints here)
├── agents/*.md          optional: role loom-<file-name> (frontmatter name / description; you may also write model: strong|balanced|fast as the default model tier, and either interactive: true to stay with the human or session: fresh for an isolated worker): output by ./loom role, then translated by adapters (Claude: .claude/agents/). A role of the same name as one an earlier module declares continues it: its body is appended, the earlier frontmatter holds
├── skills/<name>/SKILL.md optional: guide loom-<name>: output by ./loom guide (other files in the directory via ./loom guide <name> <file>), then translated by adapters (Claude: .claude/skills/)
├── harnesses/<name>.py    optional: harness adapter; DETECT = [env vars], SESSION = "env var", optional HANDOFF = "harnesses/<name>.md" pointing to model, fresh start and resume help in skills/loom/, outputs(roles, flows) -> {path: bytes}; loom.toml harnesses = [...] selects generated files, not source detection
├── rules/*.md           optional: jitr judgment units → rules pack .jitr/loom/ (format: jitr guide)
├── templates/*.md       optional: deliverable templates
├── tools/               optional: scripts for hooks and commands
└── scaffold/            optional: copied to the project root when enabled (when the file doesn't exist), then owned by the project
```

## module.toml
```toml
name = "levels"               # same as the directory name
version = "0.1.0"
summary = "one sentence: appears in AGENTS.md and ./loom modules (never include rule-local numeric thresholds or coding constraints)"
requires = ["core"]
agents_md = false             # optional, top-level boolean: omit this module from AGENTS.md (pure jitr-rule modules with only rules/*.md are omitted automatically unless agents_md = true)
gitignore = ["build/"]        # top-level key, written before any [...]: written into the .gitignore's managed block
human_fields = ["signed_by"]  # optional, top-level key: fields only humans may fill, beyond gates
reconcile = """
  Settled how a level is accepted                    → ./loom add <LEVEL> note text="…" by=<human>
"""                           # optional, top-level key: in ./loom checkpoint's reconciliation list, where each of this module's decisions is written back

[config]                      # defaults; overridden by loom.toml [module.levels]; scripts read env var LOOM_CFG_<key>
command = ""

[who]                         # optional: declare a loop (whose to-do it is). Used by ./loom next <name> and the who of [[inbox]]; human needs no declaration
levels = "level loop"

[[capabilities]]              # define a stable seam independently of its implementation
name = "level-renderer"
cardinality = "one"           # one or many; one never chooses implicitly between providers
contract = ["format"]         # fields every provider contract must supply

[[consumes]]                  # depend on the seam, not a concrete module or module order
capability = "level-renderer"
required = true               # missing required providers wait and make check fail

[[provides]]
capability = "level-renderer"
contract = { format = "svg" }

[[hook_points]]               # optional custom runtime anchor; non-core names are namespaced
name = "levels:preview"
mode = "condition"            # condition: non-zero refuses; answer: stdout contributes an answer
description = "validate a rendered level preview"

[[kinds]]                     # deliverable kinds
name = "level"
prefix = "LEVEL"              # ID prefix, globally unique
dir = "pipeline/levels"       # location in the ledger
template = "templates/level.md"   # headings written as `## Spec <!-- @spec -->`: the anchor is a contract, validated by check
loop = "levels"
statuses = ["draft", "review", "approved"]
terminal = ["approved"]
from_prefixes = ["REQ"]       # from contains at least one of these
enums = { size = ["s", "m", "l"] }
required = { review = ["files"] }             # fields required to enter the status
required_sections = { review = ["@spec"] }    # blocks (anchors) that must have content to enter the status
no_open_questions = ["review"]
claim = { from = "draft", to = "review", log = "note" }   # optional: claimable (./loom claim, taking an order). from: the status (or list) it can be claimed in; to (optional): the status claiming moves it to — leave it out and claiming only records who (owner); log: the entry name logged when taken over (optional)
done = "approved"             # optional, default "done": those depending on it (depends_on) wait for it to enter this status
parts = "asset"               # optional: which kind of deliverable composes it (those with it in from). Timelines and {{from.list}} include them
fixed = { review = ["files"] }   # optional: fields that can't change once the deliverable has reached that status (it and the statuses after it in statuses)
merge = { at = "done", into = "main" }   # optional: on entering at, the executor's branch is squashed into one commit on into with pointers (Loom-Id/Loom-Ledger/Loom-Session), the branch is deleted, and the ledger records it

[[extends]]                 # add practice-specific conditions or branch behavior to a kind another enabled module declares
kind = "defect"
required = { fixed = ["caused_by"] }       # joined with the kind's own required fields for this status
required_sections = { fixed = ["@guard"] } # joined with the kind's own required sections for this status
claim = { from = ["open"] }                # only if the declaring module and no other extension set claim
merge = { at = "fixed", into = "main" }   # only if the declaring module and no other extension set merge

[[entries]]                   # one-per-line content in blocks: written by ./loom add, read by check / export
kind = "level"
name = "note"                 # ./loom add LEVEL-1 note text=…
label = "Remarks"
anchor = "notes"
prefix = ""                   # if non-empty, {id} is numbered <prefix>-n and can be resolved with ./loom resolve
line = "- {date} {by}: {text}[? ({ref})]"    # {n} row number; {date} defaults to today; [?…] optional; "- [ ]" checkbox; lines starting with "|" are table rows
enums = {}
routed = false                # the line may end with "→ destination"
blocks = { status = "blocked", restore = "todo" }   # optional: the deliverable {from} points to is set to status when appending, and restored to restore when the last one is resolved
human = false                 # true: the destination is a human's judgment. ./loom resolve and new --from <ID>#<entry> need a human present (LOOM_GATE_BY), and the destination records who
record = "ledger"             # ledger (default): what others need to see right away goes into the ledger; work: how it was made goes into the work record in the executor's workspace (records/<ID>.md, travelling with the branch)
# Template placeholders: {{id}} {{title}} {{date}} {{from}} {{version}}, {{from.list}}, {{from.<entry-name>}}

[[gates]]                     # human gates
id = "level-review"
name = "Level review"
kind = "level"
from = "review"               # in this status → appears in ./loom next human
to = ["approved"]             # a gate guards the moment work starts
after = ["published"]         # optional: statuses past the gate, entered only from to (or after) and not while the judgment is stale
fields = ["approved_by"]      # must be filled by a human on entering to
question = "One question for the human to answer"
basis = ["@layout"]           # optional: the basis of the judgment (anchors). The card shows the original text; an approval only holds for the content at the time, and must be approved again if it changes
options = [                   # optional: options on the judgment card (./loom next human --json, the ./loom open page); then says what happens after choosing
  { name = "pass", set = { status = "approved" }, then = "the level becomes official content" },
]

[[inbox]]                     # to-dos for ./loom next
who = "levels"                # human, or a loop some module's [who] declares (dev: dev)
title = "Levels to make → loom-level-builder"
kind = "level"
statuses = ["draft"]
show = ""                     # optional: fields shown after the entry
unclaimed = false             # optional: true lists only those nobody has claimed (no owner)
role = "level-builder"        # optional: which role it goes to (./loom next names it; its order is taken with ./loom order <ID> --as <role>); the → loom-… in the title is for humans

[[writable]]                  # optional: the scope an order for this kind of deliverable should write (written into the order's writable; declared only, not enforced)
kind = "level"
paths = ["levels/{stem}/"]    # {id}, {stem} and keys from this module's [config] are available

[[commands]]                  # ./loom <name> <args...>; ./loom <name> -h prints the description
name = "levels"
run = "{python} {module}/tools/levels.py"
description = "one-line usage"
hidden = false                # true: only for rules to call

[[hooks]]
on = "level:approved"         # new:<kind> and <kind>:<status> are declared by [[kinds]]; custom names need [[hook_points]]
run = "{python} {module}/tools/check.py"
description = "one sentence: what it checks"
```

## Hooks
What declarations can express uses the declarations above; what needs computing uses hooks: `./loom` asks at its own moments, and your script answers. core itself uses these too.

| on | when | how the script answers |
|---|---|---|
| `<kind>:<status>` | a deliverable is about to enter that status (set / claim), checked together with the declarative conditions | non-zero exit = refuse the transition, with the output as the reason. With `quiet = true`, nothing is printed on pass |
| `new:<kind>` | this kind of deliverable is about to be created. `LOOM_FROM` is the raw `--from` argument (space-separated) | non-zero exit = creation not allowed |
| `next` | when `./loom next` or the human's page want to-dos | stdout is a JSON array: `[{"who", "title", "items": [[ID, "one line for humans"], …], "role", "takeover"}]`. `role` and `takeover` may be omitted |
| `context` | `./loom show <ID>` and an order's overview list it as the part `context` when there is an answer; `./loom show <ID> context` prints it. `LOOM_ID` is that deliverable | stdout: what someone taking it over needs to see besides the deliverable itself (no output for unrelated kinds); it must not carry section anchors (`<!-- @x -->`) |
| `check` | `./loom check` | lines starting with `WARN ` count as warnings; with a non-zero exit, the rest of the output counts as errors |
| `setup` | `./loom setup` | non-zero = report failure |
| `release` | `./loom release <version> [<commit>]` (and `./loom upgrade` cutting the framework's own version): before tagging the commit. `LOOM_RELEASE_VERSION`, `LOOM_RELEASE_COMMIT` | non-zero = don't tag, with the output as the reason; `description` is recorded in the version's basis. Modules add conditions here, never a release command of their own |
| `workspace:ready` | when a deliverable's workspace becomes ready (`./loom order`, `./loom enter`), inside that workspace | non-zero = the order is refused and nothing is claimed |
| custom name | `./loom hook <name> [--id ID]` | returns non-zero |

Scripts run at the project root; env vars `LOOM_ROOT` `LOOM_LEDGER` (ledger directory) `LOOM_MODULE_DIR` `LOOM_POINT` `LOOM_CFG_<key>`, plus `LOOM_ID` `LOOM_DOC` when targeting a deliverable; `{python}` and `{module}` are substituted. When a transition hook runs, other fields are already written; hooks run inside the ledger transaction, so don't call `./loom new/set/claim` in them. Failure output should state the reason and how to fix it — it's shown directly to the Agent.

In scripts, after `import loom`, only these can be used:

- `reg = loom.project()` the current project; `pl = loom.Pipeline(reg)` all deliverables: `pl.get(id)`, `pl.of(kind, *statuses)`, `pl.docs`, `pl.downstream(id)`, `pl.parts(doc)`, `pl.pending_deps(doc)`, `pl.entry_problems(doc, status)`, `pl.transition(doc, {…})`, `pl.rel(path)`.
- Documents: `.id` `.kind` `.status` `.meta` `.lst("from")` `.section("@spec")` `.block("spec")` `.open_questions()`; `loom.load_doc` `loom.save_doc` `loom.strip_comments` `loom.has_content` `loom.parse_blocks` `loom.template_blocks`.
- Entries: `reg.entries_of(kind)` `reg.entry(kind, name)`; `loom.entry_items(doc, entry)` `loom.entry_add` `loom.entry_resolve` `loom.ID_LIKE_RE`.
- Writing: `reg.ledger.write(function, "commit message")` opens a ledger transaction; `loom.create(reg, kind, title, from_=…, sets=…, gate_by=…)` creates a deliverable (called inside the transaction).
- A to-do line: `loom.row(doc, note)` `loom.fmt(doc, note)`; claim activity: `loom.last_activity(pl, doc)` `loom.stale_after(reg)` `loom.idle_text(seconds)`.
- Others: `loom.die` `loom.git` `loom.is_git` `loom.read_lock` `loom.today` `loom.actor` `loom.write_gitignore_block` `loom.guard_main` `loom.trunk_of(reg)` (the branch work lands on) `loom.filled` `loom.outdated` (a gate's judgment made / gone stale).

## Rules
Before writing, run `jitr guide` and follow it. Rule files can use assembly-time placeholders: `{{cfg.<key>}}`, `{{gate_fields}}`, `{{include:<path under rules/>}}`, with filters `|py` (Python literal) and `|alt` (regex alternation). Pure `jitr`-rule modules (only `rules/*.md`, with no other AGENTS-facing surface) are omitted from global `AGENTS.md` by default so local thresholds never leak to every session; set `agents_md = true` or `agents_md = false` in `module.toml` to override. Keep rule-local numeric thresholds in `rules/*.md` and `[config]`, never in `module.toml` `summary` or `AGENTS.snippet.md`. When a judgment must read runtime state such as the ledger, call out to a `hidden` command implemented with `loom.guard_main({"name": function}, "name")` (exceptions and die become exit code 2: delivered anyway, not blocked).

## Wrapping up
`./loom sync` → `./loom check` → walk through the real flow with the new capability and show the human the result. For capabilities proven general, suggest the human open a snag (`./loom new snag`) for upstream Loom.
