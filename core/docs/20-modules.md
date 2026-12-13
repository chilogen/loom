# 20 · Capability modules

All of Loom's capabilities are organized as **modules**. core is the ledger's module: the rules that still hold when the practice is swapped; the practice (which deliverables, gates, roles, loops) is a module the project enables, and the bundled one is dev (game-dev continues it for making games); new tools, roles, deliverables, gates and rules all mount on as modules.

## Where modules come from

| Location | Source | How enabled | Maintained by |
|---|---|---|---|
| `core/` in the engine | upstream | always enabled | upstream |
| `modules/<name>/` in the engine | upstream | `./loom enable <name>` (written into `loom.toml`) | upstream, updated as `./loom upgrade` changes the lock |
| `project/extensions/<name>/` | this project | enabled by existing | this project |

Project extensions are **exactly the same format** as upstream modules: a useful capability grown in this project becomes a general module when its directory is committed to upstream `modules/` (contributing back upstream).

A practice can present relevant optional capabilities during `loom init` with metadata in its `module.toml`:

```toml
[init]
capabilities = ["prototype", "playtest-kit"]
recommended = ["prototype"]
```

Initialization enables the recommended subset by default, shows every relevant capability using that module's `summary` and `setup`, and accepts repeatable `--with` / `--without` overrides. `loom init --practice <practice> --list-capabilities` inspects the same catalog without creating a project. The resolved upstream module list is written explicitly to `loom.toml`; a practice without this metadata keeps its base-only initialization.

A module can add practice-specific conditions to a kind declared by another enabled module with `[[extends]]`:

```toml
[[extends]]
kind = "defect"
required = { fixed = ["caused_by"] }
required_sections = { fixed = ["@guard"] }
claim = { from = ["open"] }
merge = { at = "fixed", into = "main" }
```

Required fields and sections are joined with the kind's existing conditions. `claim` and `merge` can each be set only once, either by the declaring module or one extension. An extension cannot change the kind's statuses, terminal statuses, prefix, directory or template, and every status it names must belong to the kind. An extension for a kind whose declaring module is not enabled is ignored.

## core has no private channel

The engine knows only ledger words (deliverable, status, entry, gate, claim, order, to-do); practice words like requirement, build and feedback appear only in the modules that declare them. core is a module too, and the channel it uses to talk to the engine is exactly the same as other modules': what can be described as a shape goes in `module.toml`, what needs computing is written as scripts in `tools/`, hooked onto the moments the engine asks (`next`, `context`, `new:<kind>`, `<kind>:<status>`, `check`). When core needs something the existing channel can't express, the channel is extended for all modules, rather than writing a branch for core in `loomkit/`. Principles and their why are in the framework repository's `design/engine-words.md`.

The names module code can use after `import loom` are listed in a block at the top of `loom.py`, and only those; renames inside the engine don't affect modules.

## Deliverable relations and path history

Every kind can use `from` (derivation), `depends_on` (wait for completion), and `supersedes` (withdraw earlier completed behavior, in whole or in part). Supersession is judged by a human and takes effect when the newer deliverable is done. Earlier records and statuses stay unchanged; CLI and page chains compute the completed replacements. The newer design explains which part it replaces.

`./loom trace <path>…` joins main commits’ `Loom-Id` pointers to current ledger status and supersession, oldest first. `<path>:<start>-<end>` follows the history of the current main lines; unpointed commits are visible too. It supplies candidates for a human decision. Posting examples are in `./loom guide`.

## Format

The single source for a module's directory structure, the keys of `module.toml`, hook points and the runtime environment is the skill [`core/skills/extend/SKILL.md`](../skills/extend/SKILL.md). In game projects it's output by `./loom guide extend` (the Claude adapter also generates it into `.claude/skills/loom-extend/`): extensions are written by Agents, and the engine isn't in the project so they can't read it, so the format must be where they can read it. When changing the format, change only that one place.

Modules may also carry a `README.md` and `docs = [...]` in `module.toml`: for framework developers, not going into AGENTS.md, with no readers in game projects.

## Rules (jit-rules)

Hooks guard at **status transitions**; rules guard at **the moment of acting** — writing files, running commands, sending messages, ending a turn. A module's `rules/*.md` are jitr judgment units (format in `jitr guide`); `./loom sync` assembles the rules of all enabled modules into the rules pack `.jitr/loom/`, and `./loom setup` attaches it to the project's jitr profile; afterwards, when rules change, `sync` makes jitr reconfirm.

A good rule:
- **Narrow trigger conditions**: `tools` + `paths` / `shell` filter out unrelated events with cheap conditions first.
- **A block's condition describes the "violation", not "doing some kind of thing"**: once fixed, the condition must stop holding, or it blocks forever.
- **The body is one or two sentences**, saying directly what to do.
- **Write once**: rules aren't restated in `AGENTS.snippet.md`, role definitions or the README — those say how to do it right the first time, and rules catch the deviations; the list humans read is generated by `./loom modules` from rule titles. Rule-local numeric thresholds belong only in `rules/*.md` and module `[config]`, never in `module.toml` `summary` or `AGENTS.snippet.md`. Pure `jitr`-rule modules (only `rules/*.md`, with no other AGENTS-facing surface) are omitted from global `AGENTS.md` by default; set `agents_md = false` or `agents_md = true` in `module.toml` to override. This can't be machine-checked (whether two things are the same is a semantic judgment that literal similarity can't separate), so `loom.rule-placement` delivers the placement judgment and the current rule list the moment these md files are edited, leaving the judgment to the writer. Conversely, constraints with no reliable trigger moment (such as a sub-Agent running `./loom show` as soon as it gets an ID) go into `AGENTS.snippet.md`, not into rules.

### Where judgments are written: self-contained when possible

jitr only delivers content that was **tested, confirmed, and not changed since**, relying on the rules pack's hash. So judgment logic goes into rule files as much as possible; the config needed is filled in by `./loom sync` at assembly time:

| Placeholder | Replaced at assembly with |
|---|---|
| `{{cfg.<key>}}` | this module's config (`loom.toml`'s `[module.<name>]` overrides `module.toml`'s `[config]`) |
| `{{gate_fields}}` | fields only humans may fill: each gate's fields, plus those modules declare in `human_fields` |
| `{{rule_titles}}` | the list of all enabled rules (`- name: title`), for `loom.rule-placement` to list when someone edits an md that Agents read |
| `{{include:<path>}}` | a file under this module's `rules/`, for sharing script snippets |

Filters: `|py` writes it as a Python literal, `|alt` as a regex alternation `a|b|c` (usable in `trigger.shell`). When config changes and the rendered result changes, `sync` makes jitr reconfirm the rules pack; `./loom check` flags stale generated files.

```python3 jitr-judge
import json, sys
ev = json.load(sys.stdin)
PATHS = {{cfg.production|py}}
...
sys.exit(0 if violation else 1)
```

Only when a judgment must read **runtime state** (a deliverable's status in the ledger, the asset cache) does it call out to a module command, with exit codes agreed:

```sh jitr-judge
r=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1          # not a git repository: not applicable
[ -x "$r/loom" ] || { echo "$r/loom not found" >&2; exit 2; }          # can't tell: deliver anyway, don't block
exec "$r/loom" <module-command> <judgment-name>
```

Implemented in a module command with `loom.guard_main({"name": function}, name)`: the function receives the event and returns whether it's a violation; `die()` or any exception becomes exit code 2, never mistaken for "fine". Such commands are hidden with `hidden = true`. Existing example: release-assets' `./loom assets dirty`.

## Generated files
`./loom sync` assembles core and all enabled modules into: `AGENTS.md` (with an "Enabled capability modules" section), the rules pack `.jitr/loom/`, `./loom`, plus the translations of the adapters chosen in `harnesses = [...]` in `loom.toml` (`claude`: `CLAUDE.md`, `.claude/agents/loom-*`, `.claude/skills/loom*`).

**Adapters** are `harnesses/<name>.py` in modules: `DETECT = [env vars…]`, optional `SESSION = "env var"`, and `outputs(roles, flows) -> {relative path: bytes}`. `harnesses` selects generated files; source detection for ledger writes works independently of that selection. Core detects Claude through `CLAUDECODE` (session: `CLAUDE_CODE_SESSION_ID`) Codex through `CODEX_THREAD_ID` (also its session) and Antigravity CLI through `ANTIGRAVITY_AGENT` (session `ANTIGRAVITY_CONVERSATION_ID`). Codex and Antigravity generate no files. Explicit `LOOM_HARNESS` / `LOOM_SESSION` values take precedence, and a selected harness never borrows another harness's session. Conflicting automatic markers produce `unknown`; unavailable sessions stay absent. These are caller-supplied references, not authenticated identities; Loom stores them without reading conversations.

An adapter can offer named models, clean starts and exact conversation continuation by declaring `HANDOFF = "harnesses/<name>.md"` and supplying that attachment under `skills/loom/`. The optional `profiles` module reads these targets and the enabled roles. Role frontmatter can require `session: fresh` for an isolated worker or `interactive: true` for a role that stays in the human conversation. As with model tiers, the original declaration holds across continuations.

Role and guide content is also output by `./loom role` and `./loom guide`, so harnesses not in the list can use Loom fully by reading AGENTS.md. Hook-type capabilities don't belong to adapters; they go to jitr. `enable` / `disable` / `upgrade` sync automatically; after editing project extensions or `project/AGENTS.project.md`, sync by hand. `loom check` flags stale generated files.
