# AI 模型性能追踪

一个用于浏览模型榜单快照和比较跨榜排名的静态看板。当前收录 2026-11-07 的真实采集快照，共 44 款模型、59 个榜单和 1,329 条成绩。

项目仍处于探索阶段。榜单选择和权重设置仍待验证。

> [!IMPORTANT]
>- 近期因为EPOCH的SWE ECI榜部分结果有些离谱（如K3.1 pro得分相比K3大幅倒吸）、Arena改版以及SWE-2.1这玩意在FrontierCode上疑似刷分，对榜单选择又产生疑虑，暂时搁置。
>- 目前的榜单选取、权重设置也尚不合理，数据有段时间没更新，属于探索阶段的半成品，暂不建议参考。

## 使用

用浏览器直接打开 [web/index.html](web/index.html)。看板通过 [data/data.js](data/data.js) 加载采集快照。

Python 3 可运行以下命令：

```bash
# 计算重叠模型不少于 15 款的榜单间 Spearman 排名相关
python scripts/analyze_correlations.py --min-overlap 15

# 从 JSON 快照生成本地 SQLite 数据库
python scripts/db_manager.py --sync-sqlite
```

[data/leaderboard.json](data/leaderboard.json) 保存结构化快照和榜单来源链接，[data/benchmark_catalog.json](data/benchmark_catalog.json) 记录指标方向、评测性质和来源关系。
