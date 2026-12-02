"""Estimate tokens for a future run from the actual usage of a finished run.

Usage: uv run python src/09_token_estimate.py <measured_run_id> <target_run_id>

- Mean tokens and seconds per subagent run come from results/runs/<measured>/usage.csv
  ('saved' runs only).
- Runs per essay come from the target run's config: every (pipeline label, judge) score row
  required by its pipelines (escalation in mode 'run' is not counted: it depends on the data),
  plus one extractor run per essay if any judge reads evidence.
- Essay count comes from the target config's essays file.
Writes results/token_estimate/<measured>_to_<target>.txt and prints the same text.
Excludes the main agent's own orchestration tokens, which are not measured.
"""

import argparse
import csv
import importlib.util
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(measured: str, target: str) -> None:
    agg = load_agg()
    u = pd.DataFrame(list(csv.DictReader((ROOT / "results" / "runs" / measured / "usage.csv").open())))
    n_failed = int((u.get("outcome", "saved") == "failed").sum())
    u = u[u.get("outcome", "saved") == "saved"].copy()
    for c in ("total_tokens", "duration_ms"):
        u[c] = pd.to_numeric(u[c], errors="coerce")
    n_recovered = int((u.get("recovered", pd.Series("", index=u.index)) == "true").sum())
    per_agent = u.groupby("agent").agg(runs=("essay_id", "size"), tokens=("total_tokens", "mean"),
                                       n_tok=("total_tokens", "count"),
                                       secs=("duration_ms", lambda s: s.mean() / 1000),
                                       n_dur=("duration_ms", "count"))

    cfg, cpath, _ = agg.find_config(target)
    ids = agg.essay_ids(cfg)
    rows = {(lab, j) for name in cfg["pipelines"] for lab, j in agg.members(cfg, name)}
    runs_per_essay = Counter(j for _, j in rows)
    if any(agg.uses_evidence(j) for j in runs_per_essay):
        runs_per_essay[agg.EXTRACTOR] += 1

    lines = [f"Token estimate for run {target} ({len(ids)} essays, config "
             f"{cpath.relative_to(ROOT)}) from measured run {measured}",
             "Made by: src/09_token_estimate.py", "",
             f"Measured: {len(u)} saved subagent runs in {measured} "
             f"({n_failed} failed runs excluded; {n_recovered} recovered rows, whose blank values "
             f"are excluded from the means).",
             "Means are over runs with a value: " + "; ".join(
                 f"{a} tokens {int(r.n_tok)}/{int(r.runs)}, seconds {int(r.n_dur)}/{int(r.runs)}"
                 for a, r in per_agent.iterrows()), "",
             f"{'agent':<18}{'runs/essay':>11}{'mean tokens':>13}{'runs':>7}{'est. tokens':>14}"
             f"{'mean s':>8}{'est. s':>10}"]
    tot_t = tot_s = tot_r = 0
    for agent, k in sorted(runs_per_essay.items()):
        if agent not in per_agent.index:
            lines.append(f"{agent:<18}{k:>11}   (no measurement in {measured})")
            continue
        r = per_agent.loc[agent]
        n = k * len(ids)
        t, s = n * r.tokens, n * r.secs
        tot_t, tot_s, tot_r = tot_t + t, tot_s + s, tot_r + n
        lines.append(f"{agent:<18}{k:>11}{r.tokens:>13,.0f}{n:>7}{t:>14,.0f}{r.secs:>8.1f}{s:>10,.0f}")
    lines += ["", f"Total: {tot_r} subagent runs, {tot_t:,.0f} tokens, {tot_s:,.0f} subagent-seconds "
                  f"(~{tot_s / 4 / 60:,.0f} min wall time at 4 in parallel), plus retries and the "
                  "main agent's orchestration tokens (not measured)."]
    text = "\n".join(lines)
    out = ROOT / "results" / "token_estimate" / f"{measured}_to_{target}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n")
    print(text)
    print(f"Written to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("measured_run")
    ap.add_argument("target_run")
    a = ap.parse_args()
    main(a.measured_run, a.target_run)
