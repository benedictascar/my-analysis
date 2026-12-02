"""Count rejected save_score / save_evidence calls in a run's MCP log (read-only).

Usage: uv run python src/15_rejected_saves.py <run_id>

Reads only results/runs/<run_id>/mcp_calls.jsonl (tool, caller, essay_id, pipeline,
ok, error, ts; the log holds no essay text, evidence or scores). Prints:
  1. rejected calls per tool, caller and error reason;
  2. for each rejected call, whether a later successful call of the same tool by the
     same caller for the same essay exists (and, for save_score, also the same pipeline);
  3. any rejected call without a later success.
Writes nothing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ["save_score", "save_evidence"]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    run_id = sys.argv[1]
    log = ROOT / "results" / "runs" / run_id / "mcp_calls.jsonl"
    if not log.exists():
        print(f"ERROR: {log.relative_to(ROOT)} not found")
        return 1

    rows = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
    df = pd.DataFrame(rows)
    print(f"Log: {log.relative_to(ROOT)}: {len(df)} entries")
    other_run = df["run_id"] != run_id
    if other_run.any():
        print(f"  dropped {int(other_run.sum())} entries with a different run_id")
    df = df[~other_run]
    df = df[df["tool"].isin(TOOLS)].copy()
    print(f"  kept {len(df)} save_score/save_evidence entries "
          f"(reason: only these two tools are saves)")
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    df["error"] = df["error"].fillna("")

    ok = df[df["ok"]]
    bad = df[~df["ok"]].copy()
    print(f"  successful saves: {len(ok)}; rejected saves: {len(bad)}")
    for t in TOOLS:
        print(f"    {t}: {int((ok['tool'] == t).sum())} ok, {int((bad['tool'] == t).sum())} rejected")
    if bad.empty:
        print("No rejected saves.")
        return 0

    def later_success(r: pd.Series, same_pipeline: bool) -> bool:
        m = ((ok["tool"] == r["tool"]) & (ok["caller"] == r["caller"])
             & (ok["essay_id"] == r["essay_id"]) & (ok["ts"] > r["ts"]))
        if same_pipeline and r["tool"] == "save_score":
            m &= ok["pipeline"] == r["pipeline"]
        return bool(m.any())

    bad["later_ok"] = bad.apply(later_success, axis=1, same_pipeline=False)
    bad["later_ok_same_pipeline"] = bad.apply(later_success, axis=1, same_pipeline=True)

    print("\n1. Rejected saves per tool, caller and error reason")
    t1 = (bad.groupby(["tool", "caller", "error"])
             .agg(rejected=("ok", "size"), essays=("essay_id", "nunique"),
                  later_ok=("later_ok", "sum"))
             .reset_index())
    print(t1.to_string(index=False))

    print("\n2. Totals per tool and caller")
    t2 = (bad.groupby(["tool", "caller"])
             .agg(rejected=("ok", "size"), essays=("essay_id", "nunique"),
                  later_ok=("later_ok", "sum"),
                  later_ok_same_pipeline=("later_ok_same_pipeline", "sum"))
             .reset_index())
    print(t2.to_string(index=False))
    n_essays_multi = int((bad.groupby(["tool", "caller", "essay_id", "pipeline"],
                                      dropna=False).size() > 1).sum())
    print(f"   (essay/pipeline/caller combinations with more than one rejection: {n_essays_multi})")

    print("\n3. Rejected saves without a later success")
    missing = bad[~bad["later_ok_same_pipeline"]]
    if missing.empty:
        print("   none: every rejected save has a later successful save "
              "(same essay, tool and caller; same pipeline for save_score)")
    else:
        print(missing[["ts", "tool", "caller", "essay_id", "pipeline", "error"]]
              .to_string(index=False))
    return 0 if missing.empty else 1


if __name__ == "__main__":
    sys.exit(main())
