# Tech stack and commands

> Everything related to the engine, language and platform. Written by an Agent at the start per the option the human chose (see the corresponding ADR); Agents get commands only from here.

## Choices
| Item | Choice | Related ADR |
|---|---|---|
| Engine / framework | | |
| Language | | |
| Target platform | | |
| Recommended prototyping tech | <!-- may differ from the production stack; go for iteration speed --> | |

## Directory conventions
| Path | Content |
|---|---|
| `game/` | |
| `tools/` | |
| `assets/` | <!-- how source files and exports are kept apart --> |

## Commands <!-- @commands -->
<!-- Agents run these commands verbatim; make sure they can be copied, pasted and run. -->
```bash
# Installing dependencies: not here; put it in [module.branching] prepare in loom.toml (./loom start runs it automatically in every worktree)
# Run the game
# Run all tests
# Run a single test
# Build / package
# Static checks / formatting
```

## Code conventions
<!-- Naming, structure, comments, error handling, performance budget, etc. -->

## Test strategy
<!-- What must have automated tests; how to test gameplay logic deterministically; how to capture screenshots/recordings as evidence. -->

## Branches and integration
<!-- Trunk strategy, branch/worktree naming for parallel Agent development, who merges. -->

## Asset pipeline
<!-- Source asset formats, export rules, naming, origin records and license requirements for AI-generated assets. -->
