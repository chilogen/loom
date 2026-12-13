# Independent playable acceptance

## The approved requirement is the only acceptance basis

Every requirement already has a human-confirmed Design and human-approved Scenarios before implementation begins. Together they say what the product must do and what counts as done. Playable acceptance consumes that same basis; it introduces no play guide, test plan or second approval artifact.

The acceptance Agent may form a temporary plan for how to exercise the candidate, but that plan is execution strategy, not product judgment. It is neither approved nor stored as another source of truth. The durable record is which approved scenario was assessed, what the Agent observed and its conclusion.

Why: asking people or developers to restate the scenarios as a guide creates two acceptance specifications that can drift. Humans decide the criteria once; Agents decide how to evaluate them.

## An optional module changes who may complete a requirement

`playable-acceptance` is an optional module on `dev`. When absent, `dev` keeps its current completion path. When enabled, it automatically adds an independent playable-acceptance review before a requirement can enter `done`; the project does not configure the same flow again.

The developer produces a candidate and asks to complete the requirement. The module pins that candidate, opens a separate acceptance run and makes it the play-acceptor's work. The requirement remains with the developer and cannot land while the current candidate lacks a passing run.

Why: module activation is the decision to use this collaboration policy. A half-enabled module or a second per-project workflow choice is invalid.

## The acceptance Agent derives and performs the play

The play-acceptor receives a fresh context containing the confirmed Design, approved Scenarios, exact candidate identity, the candidate workspace or artifact locators already available from the project, and observations from a prior failed attempt when this is a retry. It does not inherit the developer's long implementation conversation and does not modify the product.

For each approved scenario, the Agent decides whether and how it can be assessed by actually using the product. It discovers and uses the project's existing environment and tools just as another capable Agent would: project instructions, an already available game window, computer use, a local CLI or other connected capabilities. The module contains no Unity/Godot launch recipe, coordinates, engine driver or generated automation script.

The Agent may keep playing continuously, restart, reset or take another route according to the product and the scenarios. Those are execution decisions, not lifecycle concepts Loom attempts to prescribe. If the candidate cannot be made playable or a scenario cannot be assessed in the available environment, the run reports that it could not reach a verdict and does not pass.

Why: the value of a strong independent Agent is its ability to understand the approved behavior and adapt to the real project. Pre-scripting its actions recreates brittle UI automation and removes the judgment the role exists to provide.

## A verdict is structured evidence, not a claim of mechanical proof

The run records one result for every approved scenario: pass, fail or unable to assess; a concise account of the actions and observations supporting it; and references to screenshots, recordings, logs or other evidence when the Agent used them. The overall run passes only when every required scenario passes. `unable to assess` keeps the requirement from landing without pretending the product failed.

The verdict records Agent provenance. It is not labelled as a program-produced fact or a human judgment. Human-only judgments remain human-only where the approved requirement explicitly requires them; ordinary program acceptance (`[module.dev] verify`) continues to provide deterministic checks alongside playable acceptance. When configured, Loom executes `verify` at `./loom acceptance submit` on the clean candidate before creating `ACCEPT-`, refusing failing or dirty candidates and recording a fixed ledger attestation that `dev` may reuse at landing only for the exact same clean commit, exact same command, and passing `ACCEPT-`.

Why: Loom can enforce that an independent order assessed the exact candidate against every approved scenario and posted a complete verdict. It cannot honestly turn model judgment into mathematical proof, and it must not disguise who made the judgment.

## Failure returns to development; change invalidates acceptance

A failed run posts its observations back to the requirement and returns work to the developer. It does not open a defect for code that has not landed and the play-acceptor does not fix it. Once the developer presents another candidate, a new independent run assesses it.

A passing run is valid only for the exact candidate it assessed. Any product change makes that pass stale. The module's completion condition checks the candidate identity and complete passing verdict before permitting `done` and the merge to main.

Why: acceptance feedback belongs to the work still being developed, and evidence about one tree cannot approve another.

## Conformance review is not exploratory playtesting

Playable acceptance is a bounded pre-merge review: does this candidate satisfy the requirement and scenarios already approved? It produces a verdict about the current work.

`playtest-kit` is post-merge human exploration: what did players experience, and what should happen next? It produces observations and feedback that humans triage into future requirements, defects or an explicit ignore decision, and it constrains release. Passing conformance does not mean the experience needs no improvement; new playtest ideas do not retroactively fail the earlier requirement.

Why: both involve playing, but one evaluates settled criteria and the other discovers new criteria.

## Repository boundary

This repository implements and accepts only the collaboration behavior: optional activation, candidate pinning, independent order and bounded context, per-scenario verdict completeness and provenance, failure return, stale-pass detection and the merge condition.

Framework scenarios use an engine-neutral candidate and simulate the postings made by the independent role. They do not pretend to verify how well a model plays, initialize an engine project or supply engine automation. Real play happens when a downstream Agent uses the module in the consuming project.
