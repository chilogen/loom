# Loom builds Loom: the framework repository and game repositories share one ledger, only the practice differs

quantuzo, 2026-11-12:

- (selecting "It has no scenarios yet: first write the design or scenarios for a human to approve." in `AGENTS.md`) "开始落地这个需求"

It didn't name which requirement. The first one in `requirements/` is this one, and its "Priority" line says it can start, so I took this one.

- (after I said `./loom` runs the locked copy, computed from a commit and not stored in the repository) "是不是提供一个安装，实际跑的是安装的那个版本也行，两个方案你觉得哪个更简洁"
- (after I changed my recommendation to writing `.loom/` into the repository like game repositories) "你选择第三个的唯一考虑只是和游戏仓库一样吗？如果是这样的话我不同意，我们应该想一个最完美的方案，如果和游戏仓库不一样，那就把游戏仓库改成一样，这个也算是loom build on loom的职责范畴"
- (after I said the engine is found by the lock, fetched if missing, with `./loom upgrade` as the only entry for maintaining versions) "其余部分我都没有异议， 1-high-readable-page.md 那句".loom/ 拷进游戏仓库就能跑改了吧，做完后我将开一下新的会话进行具体实现"
