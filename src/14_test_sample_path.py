"""Test of the full final-sample path on SYNTHETIC TEST DATA (no model calls, no real data).

Usage: uv run python src/14_test_sample_path.py

Builds run test_sample_path (configs/test_sample_path.yaml; files under outputs/test_sample_path/
and results/runs/test_sample_path/), every file labelled SYNTHETIC_TEST_DATA, by calling the MCP
server's Grader class in-process (same files and checks as the live server):
  rounds 1-7  complete before the cutoff (round 3 has one recovered usage row with blank tokens)
  round 8     complete, but after the cutoff
  round 9     incomplete: one score saved without a usage row ("saved, usage missing") and one
              missing panel score
Escalation (D, mode run) goes through src/10_decide_escalation.py on the synthetic panel scores.
Then runs: 11_progress -> 12_close_sample (with and without cutoff) -> 99_checks --run (with and
without --sample) -> 05_aggregate (with, without, tampered sample) -> 06_evaluate (with and
without --sample), and asserts the expected outcomes. Reads no pilot or main-run data.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RUN = "test_sample_path"
LABEL = "SYNTHETIC_TEST_DATA"
OUT = ROOT / "outputs" / RUN
RES = ROOT / "results" / "runs" / RUN
CFG = ROOT / "configs" / f"{RUN}.yaml"
N_ROUNDS, PER_ROUND = 9, 6
results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((bool(ok), name))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" ({detail})" if detail else ""))


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)


def eid(r: int, k: int) -> str:
    return f"syn-r{r:02d}-e{k}"


def build_fixture() -> str:
    for d in (OUT, RES):
        shutil.rmtree(d, ignore_errors=True)
    for d in (ROOT / "results" / "evaluation").glob(f"{RUN}*"):
        shutil.rmtree(d, ignore_errors=True)
    OUT.mkdir(parents=True)
    ids = [eid(r, k) for r in range(1, N_ROUNDS + 1) for k in range(PER_ROUND)]
    pd.DataFrame({"essay_id": ids, "text": [f"SYNTHETIC TEST ESSAY {i}. Placeholder text ({LABEL})."
                                             for i in ids]}).to_csv(OUT / "essays.csv", index=False)
    pd.DataFrame({"essay_id": ids, "round": [int(i[5:7]) for i in ids]}).to_csv(OUT / "rounds.csv", index=False)
    pd.DataFrame({"essay_id": ids, "score": [int(i[-1]) + 1 for i in ids], "label": LABEL}).to_csv(
        OUT / "reference.csv", index=False)
    (OUT / "rubric.md").write_text(f"# Synthetic rubric ({LABEL})\nScore 1 (low) to 6 (high).\n")
    rel = lambda p: str(p.relative_to(ROOT))
    cfg = {
        "run_id": RUN,
        "essays": {"file": rel(OUT / "essays.csv"), "id_column": "essay_id", "text_column": "text"},
        "rubric_file": rel(OUT / "rubric.md"),
        "score_scale": {"min": 1, "max": 6},
        "criteria": [{"id": "content", "label": "Content", "description": "synthetic"},
                     {"id": "form", "label": "Form", "description": "synthetic"}],
        "focus_groups": {"g1": ["content"], "g2": ["form"]},
        "judges": {"extractor": "sonnet", "judge-a-sonnet": "sonnet", "judge-b-sonnet": "sonnet",
                   "judge-c1-sonnet": "sonnet", "judge-b-opus": "opus"},
        "pipelines": {
            "A": {"type": "single", "judge": "judge-a-sonnet"},
            "B": {"type": "single", "judge": "judge-b-sonnet"},
            "C1": {"type": "panel", "judge": "judge-c1-sonnet", "members": "focus_groups"},
            "D": {"type": "escalate", "base": "C1", "if_spread_at_least": 2, "judge": "judge-b-opus",
                  "mode": "run"},
        },
        "evaluation": {
            "reference_scores": rel(OUT / "reference.csv"), "reference_id_column": "essay_id",
            "reference_score_column": "score",
            "rounds": {"file": rel(OUT / "rounds.csv"), "id_column": "essay_id", "round_column": "round"},
            "comparisons": [["B", "A"], ["C1", "B"], ["D", "C1"]],
            "bootstrap": {"n": 200, "seed": 42},
        },
    }
    CFG.write_text(f"# TEST CONFIG ({LABEL}) written by src/14_test_sample_path.py\n"
                   + yaml.safe_dump(cfg, sort_keys=False))

    srv = load("grader_server", "03_mcp_server.py")
    dec = load("decide", "10_decide_escalation.py")
    g = srv.Grader(CFG)
    rng = np.random.default_rng(42)
    clip = lambda v: int(min(6, max(1, v)))
    ev = lambda e: {"essay_id": e, "context": LABEL, "criteria": {
        c: {"summary": f"{LABEL} placeholder", "quotes": []} for c in ("content", "form")}}

    def usage(e, pipe, agent, recovered=False, skip=False):
        if skip:
            return
        if recovered:
            g.record_usage(e, pipe, agent, "saved", None, None, None, True)
        else:
            g.record_usage(e, pipe, agent, "saved", int(rng.integers(15000, 18000)),
                           int(rng.integers(5000, 30000)), 4)

    def score(e, pipe, judge, s, read="get_evidence", skip_usage=False, recovered=False):
        getattr(g, read)(judge, e)
        r = g.save_score(judge, e, pipe, s, f"synthetic test reason {LABEL}")
        assert r["ok"], r
        usage(e, pipe, judge, recovered=recovered, skip=skip_usage)

    def essay(e, r, k, special=None):
        s = k + 1
        g.get_essay("extractor", e)
        assert g.save_evidence("extractor", e, ev(e))["ok"]
        usage(e, "extract", "extractor")
        score(e, "A", "judge-a-sonnet", clip(s + rng.integers(-1, 2)), read="get_essay",
              skip_usage=(special == "usage_missing"))
        score(e, "B", "judge-b-sonnet", clip(s + rng.integers(-1, 2)),
              recovered=(special == "recovered"))
        score(e, "C1-g1", "judge-c1-sonnet", clip(s))
        if special == "missing_panel":
            return
        score(e, "C1-g2", "judge-c1-sonnet", clip(s + rng.choice([-2, 0, 1, 2])))
        d = dec.decide(RUN, e)
        if d["decision"] == "yes":
            score(e, "D", "judge-b-opus", clip(s))

    cutoff = None
    for r in range(1, N_ROUNDS + 1):
        if r == 8:  # cutoff between round 7 and round 8 (timestamps have 1 s resolution)
            time.sleep(1.2)
            cutoff = datetime.now(timezone.utc).isoformat(timespec="seconds")
            time.sleep(1.2)
        for k in range(PER_ROUND):
            special = {(3, 0): "recovered", (9, 0): "usage_missing", (9, 1): "missing_panel"}.get((r, k))
            essay(eid(r, k), r, k, special)
    return cutoff


def main() -> None:
    print(f"Building SYNTHETIC fixture for run {RUN} ...")
    cutoff = build_fixture()
    print(f"Cutoff between round 7 and round 8: {cutoff}")
    excl_ids = [eid(r, k) for r in (8, 9) for k in range(PER_ROUND)]
    sample = f"outputs/{RUN}/final_sample_{RUN}.csv"

    print("Progress file:")
    p = run("src/11_progress.py", RUN)
    prog = (OUT / "progress.md").read_text() if (OUT / "progress.md").exists() else ""
    check("11_progress runs and writes progress.md", p.returncode == 0 and prog, p.stderr[-300:])
    check("progress: 8 consecutive complete rounds, next block round 9",
          "consecutive complete rounds: 8" in prog and "Next block: round 9" in prog)
    check("progress: the 'saved, usage missing' item is marked", "saved, usage missing" in prog)
    check("progress: within-round order shuffled with seed 42 (stated)", "seed 42" in prog)

    print("Closing the sample:")
    p = run("src/12_close_sample.py", RUN, "--out-dir", f"outputs/{RUN}/nocutoff")
    meta = json.loads((OUT / "nocutoff" / f"final_sample_{RUN}.json").read_text()) if p.returncode == 0 else {}
    check("without cutoff: K = 8 (round 9 incomplete)", meta.get("K") == 8, f"K={meta.get('K')}")
    p = run("src/12_close_sample.py", RUN, "--cutoff", cutoff, "--out-dir", f"outputs/{RUN}")
    meta = json.loads((OUT / f"final_sample_{RUN}.json").read_text()) if p.returncode == 0 else {}
    check("with cutoff: K = 7 (round 8 finished after the cutoff)", meta.get("K") == 7, f"K={meta.get('K')}")
    check("with cutoff: 42 included, 12 excluded started, 0 not started",
          (meta.get("n_included"), meta.get("n_excluded_started"), meta.get("n_not_started")) == (42, 12, 0))
    ids = pd.read_csv(ROOT / sample, dtype=str)["essay_id"].tolist() if meta else []
    check("final sample file holds ids only, rounds 1-7", list(pd.read_csv(ROOT / sample).columns) == ["essay_id"]
          and set(ids) == {eid(r, k) for r in range(1, 8) for k in range(PER_ROUND)})

    print("Run checks:")
    p = run("src/99_checks.py", "--run", RUN)
    check("99 --run refuses a config with rounds without --sample", p.returncode != 0
          and "--sample" in (p.stdout + p.stderr))
    p = run("src/99_checks.py", "--run", RUN, "--sample", sample)
    check("99 --run --sample passes", p.returncode == 0, p.stdout.strip().splitlines()[-1] if p.stdout else p.stderr[-300:])
    check("99 --run --sample reports the excluded rows", "excluded (essays outside the sample" in p.stdout)

    print("Aggregation:")
    p = run("src/05_aggregate.py", RUN)
    check("05 refuses without --sample", p.returncode != 0 and "--sample" in (p.stdout + p.stderr))
    p = run("src/05_aggregate.py", RUN, "--sample", sample, "--print-tables")
    ps_path = RES / f"pipeline_scores__final_sample_{RUN}.csv"
    ps = pd.read_csv(ps_path, dtype={"essay_id": str}) if ps_path.exists() else pd.DataFrame()
    check("05 --sample writes 42 essays x 4 pipelines", p.returncode == 0 and len(ps) == 168, f"{len(ps)} rows")
    check("05 --sample: no essay from rounds 8-9 aggregated", len(ps) and not set(ps.essay_id) & set(excl_ids))
    check("05 --print-tables prints summaries only (no essay ids)",
          "Score distribution per pipeline" in p.stdout and "syn-r" not in p.stdout)
    tdir = OUT / "tampered"
    tdir.mkdir(exist_ok=True)
    pd.DataFrame({"essay_id": ids + [excl_ids[0]]}).to_csv(tdir / f"final_sample_{RUN}.csv", index=False)
    shutil.copy(OUT / f"final_sample_{RUN}.json", tdir / f"final_sample_{RUN}.json")
    p = run("src/05_aggregate.py", RUN, "--sample", f"outputs/{RUN}/tampered/final_sample_{RUN}.csv")
    check("05 rejects a sample file changed after closing (sha mismatch)",
          p.returncode != 0 and "sha256 mismatch" in (p.stdout + p.stderr))

    print("Evaluation:")
    p = run("src/06_evaluate.py", RUN)
    check("06 refuses without --sample", p.returncode != 0 and "--sample" in (p.stdout + p.stderr))
    p = run("src/06_evaluate.py", RUN, "--sample", sample)
    edir = ROOT / "results" / "evaluation" / f"{RUN}__final_sample_{RUN}"
    check("06 --sample runs", p.returncode == 0, (p.stdout + p.stderr)[-300:] if p.returncode else "")
    m = pd.read_csv(edir / "metrics.csv") if (edir / "metrics.csv").exists() else pd.DataFrame()
    check("06 metrics computed on n = 42 for every pipeline", len(m) == 4 and set(m["n"]) == {42})
    text = " ".join(f.read_text() for f in edir.glob("*") if f.is_file()) if edir.exists() else ""
    check("06 outputs contain no essay of rounds 8-9", text and not any(i in text for i in excl_ids))
    rep = (edir / "report.md").read_text() if (edir / "report.md").exists() else ""
    check("06 report states the sample file, its sha and the excluded rows",
          f"final_sample_{RUN}.csv" in rep and meta.get("csv_sha256", "?") in rep and "excluded" in rep)
    ct = pd.read_csv(edir / "cost_time.csv").set_index("pipeline") if (edir / "cost_time.csv").exists() else None
    check("06 cost: the recovered essay is left out of B's token average (denominator 41/42)",
          ct is not None and int(ct.loc["B", "n_tokens"]) == 41 and int(ct.loc["A", "n_tokens"]) == 42
          and int(ct.loc["B", "n_essays"]) == 42)

    n_fail = sum(not ok for ok, _ in results)
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with (ROOT / "results" / "auto_checks.md").open("a") as f:
        f.write(f"\n## sample-path test (SYNTHETIC TEST DATA): {ts} (src/14_test_sample_path.py)\n"
                f"{len(results) - n_fail} passed, {n_fail} failed\n\n"
                + "\n".join(f"- [{'PASS' if ok else 'FAIL'}] {n}" for ok, n in results) + "\n")
    print(f"\n{len(results) - n_fail} passed, {n_fail} failed. Appended to results/auto_checks.md")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
