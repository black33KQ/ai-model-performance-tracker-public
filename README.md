# AI 模型性能追踪

一个用于浏览模型榜单快照和比较跨榜排名的静态看板。这个版本使用 3 个虚构模型、2 个示例榜单和 6 条虚构分数，可用于体验筛选、排序和分析流程。

项目仍处于探索阶段。榜单选择和权重设置仍待验证。

## 使用

用浏览器直接打开 [web/index.html](web/index.html)。看板通过 [data/data.js](data/data.js) 加载示例数据。

Python 3 可运行以下命令：

```bash
# 对同一批示例模型计算两榜的 Spearman 排名相关
python scripts/analyze_correlations.py --min-overlap 3

# 从 JSON 快照生成本地 SQLite 数据库
python scripts/db_manager.py --sync-sqlite
```

[data/leaderboard.json](data/leaderboard.json) 保存结构化快照，[data/benchmark_catalog.json](data/benchmark_catalog.json) 定义榜单的指标方向。
