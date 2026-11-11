# A game is woven from threads and warps

Status: confirmed by a human (quantuzo, 2026-11-11).

## Essence

A game project has two directions. Horizontally there are threads: a feature goes from idea to closing the thread, with a beginning and an end. Vertically there are warps: something that must always hold, with no end, and every thread must cross it. A thread answers "what was added this time"; a warp answers "what must not change after adding it".

As a project grows, what grows is the number of threads; each thread still has only one session's worth of size. What doesn't fit in one session — shared systems, overall pacing, performance, batch content — is all on warps. Small games don't need warps, because they fit whole; medium-to-large games rot from the warps.

This design is about the practice: what the ledger is about. How posting works is in `design/posting.md`. Every word in the practice (thread, warp, role) is declared by modules, and the engine doesn't know them; the two designs have only one point of contact: warp checks are one source of posting conditions.

## Principles

### Warp: one promise, one territory, one check

A warp has only three things. Promise: one sentence saying what must always hold ("old saves can always be read", "no scene drops below sixty frames", "parry is learned in the first ten minutes"). Territory: which paths belong to it. Check: how to know the promise still holds, run by a program or played by a human. A promise without a check can be written too, but the ledger shows it was only ever said.

Why: when something cross-feature goes wrong, it's always because nobody could see all of it at once. Shrinking it to one promise and one check means nobody has to keep it in their head. Territory makes "whom did this change touch" computable, not dependent on the changer's own account.

### When a thread crosses a warp, the warp's check is posted with it

Which warps' territory a change falls in is computed. On merging, those warps' checks must all pass, treated the same as this thread's own acceptance criteria. Changing a promise itself doesn't count as crossing it: that's a decision, which must be reviewed by an identity other than the one making the change.

Why: features each passing their own acceptance yet breaking when combined is the most common failure of medium-to-large projects. Checks hang on territory rather than on some step of the process, so however the practice changes or however many orders a thread is split into, they get run.

### The game must be playable by a program

A project's first warp: the game can run without a window, replay a stretch of input, and export frames and state. The program checks of other warps and the "how to verify" of every acceptance criterion are all built on it.

Why: most of a game's acceptance criteria are "looks right, plays right". Models can't see the screen, so those criteria can only rest on their own account, and what was checked and what was said become indistinguishable again. This warp turns as much "only humans can play it" as possible into "a program can play it", leaving only the rest to humans.

### Humans only judge what can be found by playing

The human is the creative director, not the technical lead. What can be found by playing — fun, feel, pacing, trade-offs — belongs to the human. Technical judgments belong to Agents, but must land as executable checks reviewed by another identity. Only when a technical choice would change "what this game can become" does it go before the human, translated into consequences you can play ("choosing this rules out online play").

Why: "judgment belongs to humans" means the things humans are qualified to judge. Having someone who doesn't know development approve the architecture only produces a signature; in the ledger such signatures can't be told apart from real judgments, which lowers the credibility of judgment instead.

### Warps only humans can play grow on every build

A warp whose check is "humans play it" brings its questions into every build's playtest focus. At triage, besides becoming a task, a new thread or ignore, feedback can also go to a warp: "the overall pacing is too slow" isn't a defect of any one feature. Feedback accumulated on a warp is the basis for whether that warp's promise should change.

Why: the overall experience only exists in a complete build; it can't be played in any one thread's prototype. With nowhere to catch it, it either gets forced onto some feature or dropped.

### Roles and pipelines are defaults

What's guaranteed are the checks of gates and warps. The six roles, the pipeline from planning to integration, and how big a task is are defaults for the current generation of models: each states which weakness of the model it compensates for, and once it no longer needs to, it can be removed without affecting the guarantees.

Why: scaffolding that prescribes "how to break down work" goes stale fastest, and such practices can't be validated in advance, only changed mid-project. So it must be changeable: written only in text and small independent rules, not in the engine.

## What follows

Batch content isn't a new concept: one sample level goes through a thread and gets finalized, and the sample becomes the promise of the "levels" warp; the fifty after it are just tasks crossing it. Phases aren't a new concept: "only content from now on, no new features" is a warp, checked when a thread is opened. Parallelism needs no new lock: tasks with overlapping territory aren't claimed at the same time, so files the engine can't merge don't collide. The existing performance budget and art direction were always warps, just without the name yet. Before adding a role or gate for a new capability, first ask whether it's a warp.

## What doesn't change

The thread document, the three loops and the two gates stay as they were. Warps add no gates for humans: humans still step in only at finalization and triage, with only one more destination at triage.

## Not validated

- This practice hasn't been used on a medium-to-large project. It comes from how game studios usually work, not from Loom's own experience.
- Running without a window, replaying input and exporting frames — how far this can go in each game engine and at what cost hasn't been tested.
- How big a warp should be, and how many a project should have, is unknown; too fine makes every merge slow, too coarse is as good as none.
