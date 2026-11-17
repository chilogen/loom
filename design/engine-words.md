# One word, one home

Status: confirmed by a human (quantuzo, 2026-11-12).

## Essence

Every word in the engine has only one home, and wherever it's used can reach that home. What you need to read to change one place is the few places reachable from it by following names, no more.

Reading the whole engine before starting was needed because this was broken once at each of three scales. A name is used here, but you can't tell where it's defined without paging through everything upstream. A practice word (requirement, build, feedback) is declared once in a module and hard-coded again in the engine, so changing a practice means reading both. One file holds eight unrelated things, so finding one means paging through the other seven. The three symptoms share one root cause, and the three principles below are the same sentence said at three scales.

This design is about how the engine itself is laid out. What a project consists of is in `design/project.md`, how posting works is in `design/posting.md`; both say "every word in the practice is declared by modules, and the engine doesn't know them", and this one brings that down to the engine's structure.

## Principles

### Ledger words belong to the engine; practice words belong to the module that declares them

The engine knows only ledger words: deliverable, kind, status, entry, destination, chain, dependency, supersedes, blocked, open question, gate, judgment, claim, order, to-do and whose it is, priority, about, role, module. These words hold whatever the ledger is about. Status names all belong to the practice; the engine only needs to know which status of a kind counts as finished, declared by the kind. requirement, build, feedback, defect, snag, loop names, and what some file in the project is called are practice words, appearing only in the module that declares them; the engine sees them only through the registry, seeing "some kind", "some entry", not their names.

There's only one test: swap the whole practice modules declare for another vocabulary, and every engine command works as usual.

Why: when a practice word is written again in the engine, it has two homes; whoever changes it must read both, and it's unclear which one counts. The next piece of work is making the framework repository itself a Loom project with a different practice; if the engine knows one practice's words, that can't be done.

### core has no private channel

core is a module, and the channel it uses to talk to the engine is exactly the same as other modules'. What can be described as a shape uses declarations: kinds, entries, gates, to-dos. What needs computing is answered by the module's own code: the engine asks at its own moments — when a deliverable is about to be created, when it's about to enter a status, when checking, when listing to-dos, when handing it to the next handler — and the module answers with output. Commands meaningful only within one practice are that module's commands.

When core needs something the existing channel can't express, the conclusion is that the channel is missing a piece: add it for all modules, rather than opening a branch in the engine for core. Conversely, the engine doesn't grow a new declaration field for one practice; what declarations can't express is code, without inventing a query language.

Why: `core/module.toml` itself says "the format is exactly the same as other modules'", yet derived to-dos, evidence checks and the basis of derived work were all written in the engine, with a note beside them saying "modules just use declarative rules". When core has capabilities other modules don't, "the engine doesn't know practices" only holds for other modules. Only when the channel suffices for core does it show it suffices for any practice.

### A name points to its home

Every name a file uses shows where it comes from within that file. The names the engine gives module code are listed in one entry point, and modules take them only from there.

Why: wholesale imports mean "where does it come from" can only be answered by reading through upstream. Module code currently gets every name that happens to leak out of the engine's internals, so renaming any function in the engine could break some module without the person changing it noticing.

### One file, one thing, and the file name says what it is

Which command or concept you want to change, you can find its file from the directory; the file you open contains nothing unrelated. When one thing grows long enough to need splitting, split it into several files each with a name that says what it is. Files are layered in the direction of reading: ledger, assembly, commands, importing downward only, so reading a command only needs reading downward.

Why: the cost of reading a file is its full length, not just the part used. Files piled together by "when it was written" or "it's all about deliverables" have names that can't say what's inside, so you have to open them. Laid out flat, a lower layer using an upper one (status transitions closing orders, claims and orders calling each other) can't be seen and can only be dodged with deferred imports inside functions; with layers, the direction reads from the directory, and functions in the wrong layer show themselves.
