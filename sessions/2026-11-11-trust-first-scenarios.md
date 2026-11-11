---
status: done
date: 2026-11-11
---
# Approve the posting scenarios on the trust principle and register them in the roadmap

## Requirements

> 当前的loom可以用来开发游戏了吗，还是还有需要做的

> 这6个入账场景是什么

> 我不知道我应该以什么标准来审核

> by hand这个问题我觉得不需要做这么重，我们这个是一个初步的开发协同环境，暂时还是要用信任原则来管理的，就像是一家公司刚刚成立，不应该有太多的流程。我们的流程只是为了让AI做得更好，而不是防止它干坏事，如果剩下几条也和我这个原则违背的话再看看

> 可以的，执行吧

## Thoughts

While reviewing the scenarios I pointed out that requests `by_hand` sends to the local page carry no credentials, so an Agent could send them with curl too, and suggested the page identify people. The human rejected this: for now it runs on trust; the process is there to help AI do well, not to stop it doing wrong.

Went through the six scenarios again asking "guarding against mistakes or against misconduct?". Five only guard against mistakes or only deliver context, and were approved as-is. The first check of `by-hand` required an Agent approving on a human's behalf to be refused, which is distrust of acting on someone's behalf, and heavier than the status quo (a human says approved in conversation, and an Agent acts with `LOOM_GATE_BY`), so it was changed: both paths can settle the finalization card, and the ledger records "by hand" and "by proxy" respectively. The design text already named both kinds of provenance; only half a sentence said "can't post on a human's behalf".

Split into two scenarios rather than one: the example project has only one thread awaiting finalization, so testing the other path after one approval would depend on "what status the thread is in after the spec changes", which is another scenario's business.

Approaches dropped:
- Adding one-time credentials to the page, or blocking curl with a rule. The human rejected this, for the reasons above.
- Adding the converse "can't take over before the timeout" to `stale-order-rejected`, and a separate scenario to `order-complete` checking out-of-scope writes are blocked. Both are extras, withdrawn on the same principle.

The trust principle holds for a different developer and a different harness alike, so it's written into the design, not just left in harness memory. It's the first principle because it decides "how far to block", and the sentence "block the paths around posting" in the essence section points to it.

Judgment not made: "A ladder" is the only principle in this design purely about going around; under the trust principle it can go last, so no scenarios were written for it this time and its text wasn't changed.

## Changes

- `design/posting.md`: new principle "Trust first" with its why; "Doing and judging each have their own entry" used to say Agents can't post for humans, now it says that when a human states a decision in conversation an Agent can post it by proxy, two paths settling the same judgment; the corresponding sentence in "Shape" synced.
- `scenarios/todo/by-hand.sh`: used to assert that an Agent approving on someone's behalf is refused and told where to approve; now it only asserts the finalization card appears, a human approving on the page counts, the ledger records "by hand", and the card disappears after approval.
- New `scenarios/todo/said-in-chat.sh`: an Agent holding an order can approve finalization on a human's behalf, the ledger records "by proxy" rather than "by hand", and the card disappears.
- The approvals of the seven scenarios in `scenarios/todo/` are all written as quantuzo.
- `ROADMAP.md`: used to say "none yet", now has three items: orders, the entry point for judgments, the driver, each pointing to design sections and scenarios.

## Results

- `scenarios/run`: `adapters-know-nothing`, `fresh-game`, `one-task-one-commit` all pass.
- The seven scenarios in `scenarios/todo/` pass the `sh -n` syntax check; the features they check aren't implemented yet, so they weren't run.
- No features implemented; all three items are on the roadmap waiting to be implemented.
- No commits.
- Noticed in passing that `scenarios/adapters-know-nothing.sh` is already running while its header still says "Approved: awaiting human confirmation"; not part of this work, left alone.
- The warp design (`design/weave.md`) still has no scenarios and isn't on the roadmap.
