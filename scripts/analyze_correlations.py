#!/usr/bin/env python3
"""Compute cross-benchmark Spearman rank correlations from leaderboard.json."""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def average_ranks(values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(values.items(), key=lambda item: item[1], reverse=True)
    ranks: dict[str, float] = {}
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1
        avg = ((i + 1) + j) / 2
        for k in range(i, j):
            ranks[ordered[k][0]] = avg
        i = j
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if not vx or not vy:
        return float("nan")
    return cov / math.sqrt(vx * vy)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-overlap", type=int, default=15)
    parser.add_argument("--top", type=int, default=12)
    args = parser.parse_args()

    data = json.loads((ROOT / "data/leaderboard.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "data/benchmark_catalog.json").read_text(encoding="utf-8"))
    directions = {x["bench_id"]: x.get("metric_direction", "higher_is_better") for x in catalog["entries"]}
    names = {x["bench_id"]: x["name"] for x in data["benchmarks"]}

    groups: dict[str, dict[str, float]] = defaultdict(dict)
    for row in data["records"]:
        value = float(row["metric_value"])
        if directions.get(row["bench_id"], "higher_is_better") == "lower_is_better":
            value = -value
        model_id = row["model_id"]
        old = groups[row["bench_id"]].get(model_id)
        if old is None or value > old:
            groups[row["bench_id"]][model_id] = value

    pairs = []
    ids = sorted(groups)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            shared = sorted(set(groups[a]) & set(groups[b]))
            if len(shared) < args.min_overlap:
                continue
            # Spearman must rank within the same overlapping model set.
            ra = average_ranks({m: groups[a][m] for m in shared})
            rb = average_ranks({m: groups[b][m] for m in shared})
            rho = spearman([ra[m] for m in shared], [rb[m] for m in shared])
            if math.isnan(rho):
                continue
            pairs.append((rho, len(shared), a, b))

    pairs.sort(reverse=True)
    print(f"Spearman rank correlations (minimum overlap={args.min_overlap})")
    print("High correlation does not prove benchmark validity; check shared source/parent and task-domain overlap.")
    print("\nTop positive:")
    for rho, n, a, b in pairs[:args.top]:
        print(f"{rho: .3f}  n={n:>2}  {names.get(a, a)}  <->  {names.get(b, b)}")
    print("\nLowest:")
    for rho, n, a, b in sorted(pairs)[:args.top]:
        print(f"{rho: .3f}  n={n:>2}  {names.get(a, a)}  <->  {names.get(b, b)}")


if __name__ == "__main__":
    main()
