---
id: REQ-32
title: A requirement can supersede others, in whole or in part, and loom can list what landed in a path
---
# REQ-32 A requirement can supersede others, in whole or in part, and loom can list what landed in a path: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-32 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-16 developer: 行范围沿用 git log -L 的历史行映射，避免只查最后作者；路径查询包含已删除路径，按 main 的历史顺序合并候选，不自动判断替代关系。

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- 实现 supersedes 的人类判断校验、已完成目标约束、完成后计算的反向关系及 CLI/页面导出；新增 trace，按 main 的 Loom-Id 联结账本，支持多路径及行范围历史。

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-16 替代生效时点、旧记录不变及缺陷仍可引用；人类代理署名、目标存在且完成等两个批准场景已通过。同步 core 引导与模块文档，页面通过共用 export 展示反向替代关系。
- 2026-11-16 trace 批准场景通过：多路径、行范围的全部历史、main 限定、无指针提交、当前状态及替代关系、账本引用不变和缺失路径拒绝均已验证。三个批准场景原样移入 scenarios/。
- 2026-11-16 首轮全量 70/72 通过；engine-by-lock 与 enter-creates-branch 因运行环境 TMPDIR 路径别名和物理路径不一致失败。改用 TMPDIR=/home/a/.cache/loom-acceptance-tmp 后两项原场景均通过，未修改代码或验收场景。
- 2026-11-16 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

