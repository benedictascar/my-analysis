"""Decide whether one essay is escalated (pipelines of type escalate, mode 'run').

Usage:
  uv run python src/10_decide_escalation.py <run_id> <essay_id> [--pipeline NAME] [--inject FILE]

Run by the main agent after the essay's base panel (e.g. C1) is complete. Reads the panel's saved
scores, computes spread = max - min, and decides 'yes' if spread >= if_spread_at_least.
Prints one line, `escalate: yes|no (spread s)`, and appends the decision to
results/runs/<run_id>/decisions.jsonl. On 'yes' the main agent launches the pipeline's judge with
pipeline = <NAME>. A decision is recorded once; a repeated call prints the existing decision.

--inject FILE: use panel scores from FILE (SYNTHETIC TEST DATA, label column must be
SYNTHETIC_TEST_DATA) instead of the saved ones. Allowed only for run ids starting with 'test_';
the decision is marked test_injected=true. The decision procedure is otherwise identical.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LABEL = "SYNTHETIC_TEST_DATA"


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def decide(run_id: str, essay_id: str, pipeline: str | None = None,
           inject: str | None = None) -> dict:
    agg = load_agg()
    cfg, _, sha = agg.find_config(run_id)
    if essay_id not in set(agg.essay_ids(cfg)):
        raise SystemExit(f"essay {essay_id} is not in run {run_id}")
    names = agg.escalate_pipelines(cfg, "run")
    if pipeline is None:
        if len(names) != 1:
            raise SystemExit(f"--pipeline required; escalate pipelines in mode run: {names}")
        pipeline = names[0]
    if pipeline not in names:
        raise SystemExit(f"{pipeline} is not an escalate pipeline in mode 'run'")
    p = cfg["pipelines"][pipeline]

    existing = agg.load_decisions(run_id).get((essay_id, pipeline))
    if existing:
        print(f"escalate: {existing['decision']} (spread {existing['spread']}) "
              f"[already recorded {existing['ts']}]")
        return existing

    keys = agg.members(cfg, p["base"])
    if inject:
        if not run_id.startswith("test_"):
            raise SystemExit("--inject is allowed only for run ids starting with 'test_'")
        df = pd.read_csv(ROOT / inject, dtype={"essay_id": str})
        if (df["label"] != LABEL).any():
            raise SystemExit(f"every injected row must be labelled {LABEL}")
        lk = {(r.essay_id, r.pipeline, r.judge): int(r.score) for r in df.itertuples()}
    else:
        lk = agg.load_lookup(run_id)
    vals = [lk.get((essay_id, lab, j)) for lab, j in keys]
    if None in vals:
        missing = [f"{lab}/{j}" for (lab, j), v in zip(keys, vals) if v is None]
        raise SystemExit(f"base panel {p['base']} incomplete for {essay_id}: missing {missing}")
    spread = max(vals) - min(vals)
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "run_id": run_id, "essay_id": essay_id, "pipeline": pipeline, "base": p["base"],
        "members": {f"{lab}/{j}": v for (lab, j), v in zip(keys, vals)},
        "spread": spread, "threshold": p["if_spread_at_least"],
        "decision": "yes" if spread >= p["if_spread_at_least"] else "no",
        "judge": p["judge"], "test_injected": bool(inject), "config_sha": sha,
    }
    if inject:
        rec["inject_file"] = inject
    out = ROOT / "results" / "runs" / run_id / "decisions.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"escalate: {rec['decision']} (spread {spread})"
          + (" [SYNTHETIC TEST DATA injected]" if inject else ""))
    return rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("essay_id")
    ap.add_argument("--pipeline")
    ap.add_argument("--inject")
    a = ap.parse_args()
    decide(a.run_id, a.essay_id, a.pipeline, a.inject)
