"""Compare the scores of the same judges on the same essays in two runs (stability check).

Usage: uv run python src/08_stability.py <run_a> <run_b>

Compares every (pipeline, judge) pair present in both runs' scores.csv, essay by essay.
Writes results/stability/<run_a>_vs_<run_b>.txt and prints the same text.
Reads judge scores only (no reference scores, no essay text).
"""

import argparse
import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(run_id: str) -> pd.DataFrame:
    path = ROOT / "results" / "runs" / run_id / "scores.csv"
    df = pd.DataFrame(list(csv.DictReader(path.open())))
    df["score"] = df["score"].astype(int)
    return df[["essay_id", "pipeline", "judge", "score"]]


def main(a: str, b: str) -> None:
    da, db = load(a), load(b)
    m = da.merge(db, on=["essay_id", "pipeline", "judge"], suffixes=(f"_{a}", f"_{b}"))
    lines = [f"Stability: {a} vs {b}", "Made by: src/08_stability.py", "",
             f"Score rows: {a} {len(da)}, {b} {len(db)}; matched on essay, pipeline and judge: "
             f"{len(m)} (rows only in one run are not compared)", ""]
    for (p, j), g in m.groupby(["pipeline", "judge"]):
        d = g[f"score_{b}"] - g[f"score_{a}"]
        lines += [
            f"Pipeline {p} ({j}): {len(g)} essays",
            f"  identical: {(d == 0).sum()} ({(d == 0).mean():.0%}); differ by 1: {(d.abs() == 1).sum()}; "
            f"differ by 2+: {(d.abs() >= 2).sum()}; mean difference ({b} - {a}): {d.mean():+.2f}",
        ]
        for _, r in g[d != 0].iterrows():
            lines.append(f"  changed: {r['essay_id']}: {r[f'score_{a}']} -> {r[f'score_{b}']}")
        lines.append("")
    text = "\n".join(lines)
    out = ROOT / "results" / "stability" / f"{a}_vs_{b}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n")
    print(text)
    print(f"Written to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    args = ap.parse_args()
    main(args.run_a, args.run_b)
