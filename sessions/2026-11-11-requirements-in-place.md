---
status: done
date: 2026-11-11
---
# Replace the roadmap with requirements/: the location says how far it has got, and the first few lines are the way to find it

## Requirements

quantuzo, 2026-11-11, in order:

- "这个result中还有这么多需要人决定的东西，状态是已完成对吗？一般情况下，是不是得把这些result.md中的内容集成设计决策，或者是需求列表"
- "我设想的完美状态下，仓库结构是一个符合直觉的结构，仅仅看目录结构，就明白东西该放哪，而不需要一个md来解释每一个文件夹，每一个文件是干什么的。比如简单的一条原则，一次任务完成没有尾巴才能认为是完成，该有的需求决策需要放到合适的位置或者要求人类确认，然后天然有一个requirement文件夹或者文件，AI自然就知道要往requirement里写。当然你的建议也有可取之处，要结合"
- "你还记得不要写枚举那句话吗，仓库的规则中有吗？我不希望你加到claude的记忆中，而是内化到这个仓库中，这样后续与我协作的人也能有一样的判断力和标准"
- "批准署名用 quantuzo，不取系统账户名这个明显是我的个人记忆，就不要进仓库中了。剩下的按照你说的做"
- "我对requirements中的结构有点疑问，当前这个结构合理吗，后面可能会叠加很多需求，但是我们是来不及做的，AI去阅读一个庞大的目录也非常困难"
- "优先级听你的。规则措辞我确认，启用吧。但是关于需求文件，关于一节指向文件我觉得很不靠谱，文件是会随时变化重组的"
- "原先result.md中的内容还没有清除。我们这个session中聊的想法，需不需要转换为loom的特性？另外提一点，loom的开发指南和loom给游戏的开发指南，现在好像已经是两套了，你觉得这个情况合理吗，是不是本来就应该是一套，然后自举，只有特殊的部分才需要变成场景profile"
- "是的优先级定位高，在'改引擎的一处不用先读完整个引擎'之后做"
- "有一个想法，requiremnts中的优先级，放到文件名中，这样的话在文件夹中也能直观看到排序"
- (after I first used Chinese prefixes like `1高-`) "用英文，不要用中文，或者只是数字也是可以的"
- (before "优先级听你的", after I proposed adding an `ideas/` directory) "你还是在多加目录，而不是建一个精妙的索引结构，我给你举一些例子，但是你不要被我这些例子局限住。比如session很多，但是我们不需要每次都看，有一个git blame的反向查询入口，比如需求可以有优先级"

## Thoughts

When the previous piece of work (orders, the entry point for judgments, the driver) was handed back, `result.md` held seven items waiting on a human decision while its status said "done". Nobody reads a session after it's committed, so these would be lost. The fix at the time was adding two sections to `ROADMAP.md`, but each needed a sentence explaining "these here can't be started directly" — exactly the kind of structure that needs explaining to be understood.

There's only one principle: at any moment a thing is in only one place, and which directory it's in is how far it has got. `requirements/` holds things wanted that aren't scenarios yet; `design/` holds principles humans confirmed; `scenarios/todo/` holds what humans approved but isn't implemented yet; `scenarios/` holds what's implemented. From this:

- `ROADMAP.md` can be computed, so it's deleted. "To implement" is just the files in `scenarios/todo/`, each scenario's header saying which section of which design it checks.
- "Done only with no loose ends" needs no separate explanation of where things go: what's left undone or undecided goes to a human, or becomes a file in `requirements/`.

Requirements keep piling up, and most won't get done in time. Other things in the repository that pile up don't rely on reading through: rules are delivered at the moment of acting, scenarios by failing, sessions by tracing back with `git blame`. Requirements lacked exactly such an entry point, so each file has two places to search by: the priority at the start of the file name (set by humans, answering "what next", with the directory sorting itself by it) and the `About:` in the header (which concepts it's about, answering "has anyone raised something related", searched before taking work and writing new requirements).

Approaches dropped:

- Add an `ideas/` directory to separate "nobody has decided whether to do it" from "a human said to do it". The human rejected this: it's adding a directory, not an index. That distinction is now the `4-undecided` at the start of the file name.
- A master file sorted by priority. Dropped: it and each file's own priority would be two copies and drift apart; listing the directory gives the same table.
- Subdirectories by domain. Dropped: the classification itself needs explaining, and it changes with the project.
- `About:` would list the files it touches, plus a rule reminding when that file is changed. The human rejected this: files change and get reorganized at any time. It became concept names, and that rule was deleted; the cost is no automatic reminder when changing code, only looking up by concept when taking work and writing new requirements.

- Items with a confirmed design but no scenarios computed by a program from "which design sections no scenario references", without writing files. Dropped: some are part of a section (judgments that must be by hand, opening the human's conversation) and can't be computed; one file per thing is simpler.
- Use a regex at commit time to check whether `result.md` has a section like "needs a human decision" and block it. Dropped: wording matching misses any rephrasing, and also blocks compliant writing by mistake. Instead the template no longer leaves room for loose ends, plus a wrap-up rule reminds at the end of a turn.
- Write "approvals are signed as quantuzo" into a rule. The human rejected this: it's a personal matter, not a repository standard.

The four standards of the human's that existed only in personal harness memory and would be gone with a different collaborator (give structure, not mechanism; write the complete end state; resolve conflicts yourself; names must be distinctive) were folded into `loom-dev.design-doc`, delivered the moment a design is written.

Unverified assumption: whether `requirements/` will need subdirectories as files pile up. Twelve now, so no.

## Changes

- Taking work used to mean looking at `ROADMAP.md`; now that file is gone, taking work means looking at `scenarios/todo/`, and things wanted but without scenarios are in `requirements/`, one file each. The old roadmap's twelve items each became a file with self-contained content, no longer pointing to sessions.
- The session template's results column used to say "what wasn't finished; what awaits human confirmation", effectively leaving room for loose ends; now it says what's left undone or undecided doesn't stay here — ask a human or write it into `requirements/`.
- Rule `loom-dev.wrap-up`: used to remind to run scenarios and clear the roadmap; now it reminds to run scenarios, move implemented scenarios out of `todo/` and delete the corresponding requirement files, and leave no loose ends. It also reminds when only the session changed.
- Rule `loom-dev.design-doc`: used to cover only how design documents are written and the roadmap's format; now the roadmap paragraph is gone, with four design standards added, plus "once confirmed, a design becomes scenarios, and the parts without scenarios leave a file in `requirements/`".
- New rule `loom-dev.requirement`: when writing `requirements/*.md`, delivers how to write it (priority at the start of the file name; Raised by, Design, About in the header) and when it leaves here.
- Priority used to be a `Priority:` line in the file header; now it's in the file name (`1-high-`, `2-mid-`, `3-low-`, `4-undecided-`), no longer in the header, and changing priority means renaming the file.
- The priority of the twelve requirements was set by the human ("优先级听你的"): the page and engine structure high, four mid, six low.
- The directory and flow chart in `AGENTS.md` and `README.md`, and a comment line in `loomkit/base.py`, synced.
- The previous piece of work's `result.md`: still had three "Handed over to the roadmap" subsections pointing to the deleted `ROADMAP.md`; now it only lists which requirement files things went to.
- New requirement `loom-builds-loom`: the framework repository and game repositories now have two ways of developing; what's wanted is one ledger with a practice module each, and the framework repository itself being a Loom project. The human set the priority to high, after `engine-readable-in-parts`.

## Results

`scenarios/run`: all twelve scenarios pass (no change to engine behavior). The examples of the three rules all pass `jitr unit test`, and they were enabled after the human confirmed the wording; `jitr unit check` reports possible conflicts between `loom-dev.requirement`, `loom-dev.design-doc` and `loom-dev.concept-names`, an overlap caused by the latter firing on all Markdown, which existed before this change; the two sides' requirements don't contradict.

Not verified: the three rules being delivered in a real session.

Places in earlier sessions that mention `ROADMAP.md` weren't changed; they record how things were then.
