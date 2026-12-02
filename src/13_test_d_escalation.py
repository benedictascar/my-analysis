"""Live test of D escalation in mode 'run' (run id test_d_escalation; never part of any sample).

Usage:
  uv run python src/13_test_d_escalation.py --setup     writes the test config and injected scores
  uv run python src/13_test_d_escalation.py --verify    checks the outcome after the live steps

What the test checks: the system launches the escalation judge on a 'yes' decision and skips it on
a 'no'. The decisions go through the same src/10_decide_escalation.py procedure as any real run;
only the panel scores are injected (SYNTHETIC_TEST_DATA, outputs/test_d_escalation/), so no panel
judges are run. Injected scores never enter scores.csv.

Live steps (main agent, after --setup and a reconnect of the grader server to the test config):
  1. uv run python src/10_decide_escalation.py test_d_escalation <E1> --inject outputs/test_d_escalation/injected_c1_scores.csv
     -> expected 'yes' -> run the extractor on E1, then judge-b-opus with pipeline D on E1
  2. uv run python src/10_decide_escalation.py test_d_escalation <E2> --inject outputs/test_d_escalation/injected_c1_scores.csv
     -> expected 'no' -> launch nothing
  3. record_usage after each subagent; then --verify.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RUN = "test_d_escalation"
LABEL = "SYNTHETIC_TEST_DATA"
CFG_PATH = ROOT / "configs" / f"{RUN}.yaml"
INJ = ROOT / "outputs" / RUN / "injected_c1_scores.csv"
BASE_CFG = ROOT / "configs" / "aes2_pilot_v2.yaml"


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_essays() -> tuple[str, str]:
    cfg = yaml.safe_load(CFG_PATH.read_text())
    ids = sorted(load_agg().essay_ids(cfg))
    return ids[0], ids[1]


def setup() -> None:
    base = yaml.safe_load(BASE_CFG.read_text())
    cfg = {
        "run_id": RUN,
        "essays": base["essays"], "rubric_file": base["rubric_file"],
        "score_scale": base["score_scale"], "criteria": base["criteria"],
        "focus_groups": base["focus_groups"],
        "judges": {"extractor": "sonnet", "judge-c1-sonnet": "sonnet", "judge-b-opus": "opus"},
        "pipelines": {
            "C1": {"type": "panel", "judge": "judge-c1-sonnet", "members": "focus_groups",
                   "aggregate": "median"},
            "D": {"type": "escalate", "base": "C1", "if_spread_at_least": 2,
                  "judge": "judge-b-opus", "mode": "run"},
        },
    }
    CFG_PATH.write_text("# TEST CONFIG (src/13_test_d_escalation.py): D escalation in mode run.\n"
                        "# Panel scores are injected SYNTHETIC_TEST_DATA; never part of any sample.\n"
                        + yaml.safe_dump(cfg, sort_keys=False))
    e1, e2 = test_essays()
    groups = list(cfg["focus_groups"])
    rows = []
    for e, vals in ((e1, (2, 3, 4)), (e2, (3, 3, 4))):  # SYNTHETIC TEST DATA
        for g, v in zip(groups, vals):
            rows.append(dict(essay_id=e, pipeline=f"C1-{g}", judge="judge-c1-sonnet", score=v,
                             label=LABEL))
    INJ.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(INJ, index=False)
    print(f"Written: {CFG_PATH.relative_to(ROOT)} and {INJ.relative_to(ROOT)} "
          f"({len(rows)} injected rows, label {LABEL})")
    print(f"Test essays: E1 = {e1} (injected C1 2,3,4 -> expect yes), "
          f"E2 = {e2} (injected C1 3,3,4 -> expect no)")


def verify() -> None:
    agg = load_agg()
    e1, e2 = test_essays()
    rdir = ROOT / "results" / "runs" / RUN
    dec = [json.loads(l) for l in (rdir / "decisions.jsonl").read_text().splitlines()] \
        if (rdir / "decisions.jsonl").exists() else []
    scores = list(csv.DictReader((rdir / "scores.csv").open())) if (rdir / "scores.csv").exists() else []
    usage = list(csv.DictReader((rdir / "usage.csv").open())) if (rdir / "usage.csv").exists() else []
    res = []

    def t(name, ok):
        res.append(ok)
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")

    by = {(d["essay_id"], d["pipeline"]): d for d in dec}
    t("exactly two decisions recorded", len(dec) == 2)
    t(f"E1 {e1}: decision yes, test_injected", by.get((e1, "D"), {}).get("decision") == "yes"
      and by[(e1, "D")].get("test_injected") is True)
    t(f"E2 {e2}: decision no, test_injected", by.get((e2, "D"), {}).get("decision") == "no"
      and by[(e2, "D")].get("test_injected") is True)
    t("scores.csv has exactly one row: pipeline D by judge-b-opus on E1",
      len(scores) == 1 and (scores[0]["essay_id"], scores[0]["pipeline"], scores[0]["judge"])
      == (e1, "D", "judge-b-opus"))
    t("no D row for E2", not any(r["essay_id"] == e2 for r in scores))
    saved = {(u["essay_id"], u["agent"]) for u in usage if u.get("outcome") == "saved"}
    t("saved usage rows for the extractor and judge-b-opus on E1",
      {(e1, "extractor"), (e1, "judge-b-opus")} <= saved)
    t("no subagent usage for E2", not any(u["essay_id"] == e2 for u in usage))
    t("evidence file exists for E1 only",
      (ROOT / "outputs" / RUN / "evidence" / f"{e1}.json").exists()
      and not (ROOT / "outputs" / RUN / "evidence" / f"{e2}.json").exists())
    t("injected scores did not enter scores.csv",
      not any(r["pipeline"].startswith("C1-") for r in scores))
    print(f"{sum(res)} passed, {len(res) - sum(res)} failed")
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--setup", action="store_true")
    g.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    setup() if a.setup else verify()
