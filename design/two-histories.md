# Two histories, each recording one thing

Status: confirmed by a human (quantuzo, 2026-11-12, including the later additions "A ledger commit can say what it did" and "IDs not zero-padded").

## Essence

A Loom project has two histories. The ledger's history records the facts everyone needs to see right away: who is doing what, how far it has got, what humans judged. The code's history records what only makes sense alongside the code: what changed and why. Each fact lives in only one of them, and the two point at each other at the moment a deliverable merges into main and when the engine releases.

It's messy now because this fails in three places. The work process (thoughts, changes, results) was written into the ledger, everyone's drafts interleaved in one shared log, while code commits lack their own why. The ledger looks like a branch, so it gets checked out, edited by hand and rewritten like one. The lock is recorded in the code's history yet must point to a point in that history, and a commit can't contain its own hash, so changing the lock always takes one more commit, and forgetting to change it leaves the lock pointing at a commit nobody can fetch.

This design is about what the ledger and the code each record, and how they point at each other. How posting works is in `design/posting.md`, and what a project consists of is in `design/project.md`.

## Principles

### The ledger records only facts others need to see right away

The ledger holds: deliverable status, claims and orders, priority, about, human input (wanted, said, open questions), and gates and their basis. Judgments are made on a basis, so the basis (design, scenarios) is in the ledger too. Others act on all of these: claims are locks, judgments let things through, priority sets the order.

How it was made (thoughts, changes, results, left undone) is the work record. While a deliverable is active, its work record lives in a per-deliverable git ref `refs/loom/work/<ID>` (outside `refs/heads/` and outside `refs/loom/ledger`, so writing it never dirties the code worktree and never contends with the shared ledger). When the deliverable lands on main, the engine materializes it into `<work_records>/<ID>.md` in the single squash commit on main and deletes the active ref (on drop, it archives to `refs/loom/archive/work/<ID>`). Entries are declared by the practice, and whether an entry kind goes into the ledger or the work record is also written in the practice's declaration; the engine writes it where the declaration says, without knowing entry names.

Test: once something is written down, does someone else need to act on it before it merges into main? If so, it goes into the ledger; if not, into the work record.

Why: someone taking over to carry on needs the code and its why, and half-written code only exists on the executor's branch anyway; with the work record travelling with it, taking over means checking out that branch, with nothing missing. Written into the ledger, it would be interleaved with everyone's claims and judgments while separated from the code it explains, so tracing back from the code would only find how the deliverable looks now.

### The ledger is nobody's branch, written only by `./loom`

The ledger is a history under `refs/loom/` in git, not under `refs/heads/`: no checked-out worktree, invisible in the branch list, out of reach of git's everyday commands. `./loom` is the only path that writes it. A write means running this command on the ledger's latest state to produce a commit, and both local and remote accept only commits whose parent is the latest state; a rejection means someone wrote first, so re-run on the new latest state. So the ledger's history is a straight line, with no conflicts for humans to resolve and no merge commits, and a re-run sees the claim someone just made.

The local ledger may temporarily run ahead of the remote (offline, or not yet synced), and the remote doesn't diverge. To that end every ledger commit records the command that produced it; on sync, local commits not yet pushed are re-run in order by their recorded commands on the remote's latest state, keeping the original author and time. Those that fail to re-run (the claim already taken by someone else, the basis of a judgment already changed) aren't posted, and the person who made that write is told.

Humans can still browse it in a directory: `./loom` exports the ledger as a read-only snapshot in the worktree, exporting only changed files when the ledger changes, and the snapshot states which commit it was exported from and when. The snapshot isn't in git, `./loom` never reads it, edits aren't posted, and the next export overwrites them.

Why: with the ledger sitting where a branch would be, humans and Agents applied branch habits to it: checking out, editing by hand, committing, `filter-branch`. Hand edits in turn forced "manual edit" commits with unclear authorship, turning one path for posting into two. In another place, these habits can't reach it; this is the "Trust first" way — not blocking, just making it impossible to walk into by accident. Re-running the command on the latest state, rather than applying a patch or merging with git, because what a write means depends on the state at the time: two people claiming the same thing offline may write two different files, and git would merge both claims in; claiming something already claimed by someone else should fail, not merge.

### A ledger commit can say what it did

The ledger is meant to be queried, and the unit of querying is a fact, not a line. Every ledger commit states in trailers what it did: `Loom-Id` is the deliverable it wrote (one line per deliverable written), `Loom-Event` is which kind of event it is, in the ledger's own words — new, status, claim, release, order, gate, entry, field, merge — plus the details of that kind of event (status from what to what, which gate and its basis at the time, which commit on main was merged). An entry event's detail is the entry's `name` declared in the practice (`Loom-Entry: said`), not its display name, so it stays queryable if the practice changes the display name. The existing trailers stay: who judged (`Loom-Gate-By`), by hand or by proxy (`Loom-Source: by-hand | by-proxy`), session, harness, and the command that produced it. Queries look only at trailers.

Commit messages use only English and identifiers: titles consist of the engine's event words, deliverable IDs, identifiers from practice declarations (an entry's `name`, a gate's `id`, statuses, field names) and people's names, such as `REQ-21 add said (quantuzo)`, `REQ-21 gate design (quantuzo, by-proxy)`, `new requirement REQ-21`; no display names, and no copied free-text values (titles, bodies, said words) — the values are in the commit's diff. So the ledger's commit history has no Chinese, and no titles that grow with the content.

One command can write several entries of the same kind (`./loom add <ID> said text=… text=…`), one write one commit: several sentences a human said in one turn are recorded at once. When viewed, `./loom history` folds consecutive entry events of the same kind on the same deliverable into one line stating the count, listing them one by one only when expanded; the history itself isn't merged — pushed commits aren't rewritten, and offline replay needs one commit per command.

So however long the ledger gets, there's no need to read it through: the current state is read from the latest; how one thing got here is taken by `Loom-Id`, depending only on how long that thing is; questions across items (who let what through last month, which claims were released) are filtered by `Loom-Event` and `Loom-Gate-By`. `./loom history` can filter by event and by person, and people not using Loom can find it with `git log --format='%(trailers)'`.

Test: a program that looks only at trailers, without reading titles or file content, can list every gate judgment in any time period: which deliverable, which gate, who, on what basis; not a single Chinese character can be found in the ledger's commit messages.

Why: at the moment of writing, `./loom` knows exactly what it did; guessing afterwards from free-text titles misses things as soon as wording changes. A separate index would drift from the history, while trailers are in the history itself. The event vocabulary belongs to the engine, and the entries, statuses and gates practices declare all fall into these categories, so the engine needn't know practice words.

### When merging into main, the two histories point at each other

Merging a deliverable's branch into main is one commit on main, starting with the deliverable's ID. Commit as often as you like on the branch, and nobody's history is rewritten; squashing into one commit happens only at the moment of merging, after which the branch is deleted. This commit carries pointers back to the ledger: the deliverable's ID, the ledger's commit at the moment of merging, and every session the ledger records as having handled the deliverable. The ledger in turn records the commit on main after the merge.

When to merge and into where is decided by the practice; how the pointers are computed is given by the engine, the same for every practice when merging. The ledger commit a pointer points to must be fetchable by everyone: first record this merge in the ledger and push it successfully, then generate the commit on main from that commit. `./loom check` verifies every pointer on main is in the ledger's history; the ledger is append-only, so once a pointer is valid it stays valid, and it can only become invalid if someone rewrote the ledger, which check will call out.

Test: blaming any line of code on main reaches a commit in one step, whose diff has the work record of the time, and whose pointers give the deliverable's text of the time and every session.

Why: commits on main are for people reading code, and the unit of reading is one thing, not every save an Agent made. Squashing at merge time rather than fixing up on the branch, because merging is the only moment that belongs only to this thing and doesn't rewrite history others already have. Deliverables in the ledger update in place, so only by pointing to a particular ledger commit can you see how one looked then.

### Versions are tags, the lock doesn't write itself

An engine version is an annotated tag named with the version number, recording the date, who and the basis. The engine's version number is the name of the tag it was fetched by; the repository doesn't store another copy.

The framework repository's lock is written once: use the latest version in this repository. Upgrading is cutting a new tag on a commit that landed (its scenarios passed when it landed, and don't run again) and whose generated files are assembled by that version, and every machine uses it on its next run; rolling back is also cutting a new tag. A game repository's lock names a specific upstream version and its commit, erroring if the fetched commit doesn't match the lock; upgrading is changing that line.

Why: the framework repository's lock points into its own history, so writing a specific commit is self-referential, and a commit can't contain its own hash. A tag lives outside commits, so choosing a version no longer needs a commit; and a tag is a point that doesn't move like a branch, so you can see which points were chosen and when. Game repositories can't say "latest": every upstream release would switch the engine of every game repository without anyone deciding.

## What follows

Once a requirement is done, what's left in the repository is: one commit on main, perhaps one more version in the tag list, and a handful of status changes on the ledger. No other branches, no lock commits for humans to maintain, no `VERSION` file. The repository's refs are only main, version tags, the ledger under `refs/loom/`, and branches of deliverables in progress.

The existing ledger is migrated once, rewriting its history per this design during migration: replay the old history in order, keeping only what the ledger should record in each commit, dropping commits whose remaining content didn't change, and folding "manual edits" into the write after them; remaining commits keep their original author, time and trailers, so the provenance of each judgment at the time stays; missing `Loom-Id` and `Loom-Event` are added during replay per the command of the time, and titles are rewritten into English and identifiers under the new rules, queryable by event from the first commit. The result is what the ledger would look like had the new rules been there from the start. The intermediate steps aren't kept separately: what's worth keeping is status and judgments, and they're all in the rewritten history. Entries in deliverables that belong to the work record move to their branch (finished ones to main), and the old `ledger` branch, `.ledger/` worktree and `refs/original` are deleted. The migration itself is a deliverable, merged into main like any other.

IDs not zero-padded: `REQ-18`, not `REQ-0018`. Zero-padding only existed so file names sort as strings, and sorting is now decided by the priority at the front of the file name; order within a tier isn't worth a digit count that will run out; hard-coding IDs to four digits means the ten-thousandth gets mixed up with the thousandth. The migration is the only time rewriting the ledger and main is allowed, so IDs are changed uniformly in it: during ledger replay, in commit titles on main as main is rewritten, and by renaming in-progress branches, after which the repository has only one form. No compatibility kept: `./loom` doesn't accept the padded form, and the code keeps no branch normalizing it; the goal is that after the migration it's entirely clean, as if the new rules had been there from the start.

The ledger's history can still be viewed like code: it's an ordinary commit history, viewable with tools like `git log --graph refs/loom/ledger`, tig or gitk given the ref name; it isn't visible on GitHub's web UI, but is on Loom's page. The timeline by deliverable is `./loom history`, with ledger and code commits side by side; filtering across deliverables by event and by person is also done there.

Whether a session ID can be recorded depends on whether the harness puts it where `./loom` can see it: in Claude Code it's detectable; REQ-2's ledger commits don't have one because that session's environment had no Claude Code environment variables. Pointers faithfully gather what's in the ledger; if it's not there, it's not there.

## What doesn't change

Posting only through `./loom`, claiming as the only lock, gates bound to the version of the basis seen at the time, the rules engine, orders. The ledger is still in git, travelling with the repository and readable offline. Humans still judge through their own entry, and the page reads the ledger, not the snapshot.

## Not verified

- Whether GitHub's protection rules can cover `refs/loom/*` (block force-push, block deletion). Only tested: custom refs can be pushed and pulled, non-fast-forward pushes are rejected, force-pushes go through.
- Resolved (REQ-53, superseding REQ-51): active work records live under per-deliverable refs `refs/loom/work/<ID>` (never creating or dirtying worktrees), sync across machines on `loom ledger sync` and `loom enter`/`order`, materialize into `<work_records>/<ID>.md` on merge to main, archive to `refs/loom/archive/work/<ID>` on drop, and refuse further writes once finished.
- Resolving the latest version by tag has to go into the `./loom` wrapper script in the repository; it must be small enough to almost never change, and how long it gets with this added hasn't been written out.
