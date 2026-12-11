# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![make.fun rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Frepinn/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![make.fun reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Frepinn/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

参赛作品：make.fun 悬赏「Shortest Path Blitz: Fastest Solver Wins」

- 悬赏链接：https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6
- 奖金：$2（第 1 名 $1.30 / 第 2 名 $0.40 / 第 3 名 $0.30）
- 参赛费：$0（免费参加）
- 截止：2026-12-12 23:00 UTC（北京时间 2026-12-13 07:00）

## 题目

写一个 Python 3.13 程序（只用标准库，不能联网），回答有向图上的单源最短路查询。
输入一个 case：第一行 `N M Q`，之后 M 行 `u v w`（从 u 到 v、权重 w 的有向边，0 ≤ w ≤ 10¹²），再 Q 行 `s t`（查询）。
每个查询输出一行：从 s 到 t 的最小总权重，不可达输出 -1；s == t 时答案是 0。
答案必须是精确整数（路径总权重可超过 2⁵³）。

按悬赏规则，评分时程序从 `/input/<id>.in` 读一个 case、把答案写到 `/output/<id>.out`，不走标准输入输出。

## 做法（main.py）

每个查询源只跑一次 Dijkstra（二叉堆），并在该源被问到的所有目标都确定后立刻停下：

1. **按源分组**：把 Q 个查询按源点分组，每个不同源点只搜索一次；重复查询直接复用答案。
2. **早停**：堆里弹出节点时，若该节点是本源待查的目标，记下答案；全部目标确定后立即结束，不搜完整张图。
3. **精确整数**：全程 Python 整数运算，不用浮点数；`INF = 2**62`，远大于任何可能的路径总权重（最多约 2.5×10¹⁶）。
4. **边界情况都覆盖**：权重为 0 的边和零权重环、平行边（取最轻的一条自然由 Dijkstra 处理）、自环、s == t（直接答 0，不受自环影响）、不可达（-1）。

## 运行

```sh
python3 main.py
```

本地测试：

```sh
python3 tests/test_solver.py
```

测试内容：4 个官方公开示例（与参考答案逐行一致）；300 个随机小图对 Floyd-Warshall；30 个随机中图对无早停的普通 Dijkstra；手工边界 case（无边、零权重环、平行边、超 2⁵³ 答案、重复查询等）；另有两组模拟隐藏测试形状的性能测试（多源小图、边图）。

性能（本机）：公开 practice 测试（13003 节点、27207 边、10000 查询）0.148s；模拟最大规模（25000 节点、60000 边、50000 查询、3 个源）0.397s；模拟隐藏「多源」测试（约 18000 节点、1054 查询、约 291 个源）0.164s；模拟「边图」测试（约 6400 节点、1545 查询、约 458 个源）0.062s。隐藏测试时限为 1.65s（边图 1.2s、无边 0.6s），留有充足余量。

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
