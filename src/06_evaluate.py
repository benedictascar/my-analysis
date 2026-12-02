"""Evaluate pipeline scores against reference scores.

Usage:
  uv run python src/06_evaluate.py <run_id> [--sample FILE]   (--sample required if the config
                                                               declares rounds)
  uv run python src/06_evaluate.py --selftest      (QWK and bootstrap code on synthetic data)

Order (reference scores are read last, and only here):
  1. src/99_checks.py --run <run_id> must pass.
  2. results/runs/<run_id>/pipeline_scores.csv (from src/05_aggregate.py) must have exactly one
     score per essay x pipeline.
  3. Only then the reference scores named in the run config's `evaluation` section are read.

Writes results/evaluation/<run_id>/: metrics.csv, differences.csv, confusion_<pipeline>.csv,
extremes.csv, spread.csv, cost_time.csv, report.md.
Everything dataset-specific comes from the run config (configs/*.yaml with that run_id).
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
THIS = "src/06_evaluate.py"


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


agg = _load("aggregate", "05_aggregate.py")


# --------------------------------------------------------------------------- metrics

def qwk(pred, ref, lo: int, hi: int) -> float:
    """Quadratic weighted kappa with weights over the full scale lo..hi."""
    pred, ref = np.asarray(pred, int) - lo, np.asarray(ref, int) - lo
    k = hi - lo + 1
    O = np.zeros((k, k))
    np.add.at(O, (pred, ref), 1)
    E = np.outer(O.sum(axis=1), O.sum(axis=0)) / O.sum()
    i, j = np.indices((k, k))
    W = (i - j) ** 2 / (k - 1) ** 2
    den = (W * E).sum()
    return float("nan") if den == 0 else float(1 - (W * O).sum() / den)


def point_metrics(pred, ref, lo, hi) -> dict:
    pred, ref = np.asarray(pred), np.asarray(ref)
    return {"qwk": qwk(pred, ref, lo, hi), "exact": float(np.mean(pred == ref)),
            "within1": float(np.mean(np.abs(pred - ref) <= 1))}


def boot_metrics(pred, ref, idx, lo, hi) -> dict[str, np.ndarray]:
    out = {m: np.empty(len(idx)) for m in ("qwk", "exact", "within1")}
    for b, ix in enumerate(idx):
        r = point_metrics(pred[ix], ref[ix], lo, hi)
        for m in out:
            out[m][b] = r[m]
    return out


def ci(a: np.ndarray) -> tuple[float, float, int]:
    n_nan = int(np.isnan(a).sum())
    if n_nan == len(a):
        return float("nan"), float("nan"), n_nan
    lo, hi = np.nanpercentile(a, [2.5, 97.5])
    return float(lo), float(hi), n_nan


def selftest() -> None:
    ok = True

    def t(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

    a = np.array([1, 2, 3, 4, 5, 6])
    t("perfect agreement -> QWK 1", abs(qwk(a, a, 1, 6) - 1) < 1e-12)
    t("reversed scores -> QWK -1", abs(qwk(a, a[::-1], 1, 6) + 1) < 1e-12)
    # hand-computed: pred [1,2,3], ref [1,2,2], scale 1-3 -> 1 - 0.25/0.75 = 2/3
    t("hand example -> QWK 2/3", abs(qwk([1, 2, 3], [1, 2, 2], 1, 3) - 2 / 3) < 1e-12)
    t("constant prediction and reference -> NaN", np.isnan(qwk([3, 3], [3, 3], 1, 6)))
    m = point_metrics([1, 2, 4], [1, 3, 2], 1, 6)
    t("exact 1/3, within-one 2/3", abs(m["exact"] - 1 / 3) < 1e-12 and abs(m["within1"] - 2 / 3) < 1e-12)
    rng1, rng2 = np.random.default_rng(42), np.random.default_rng(42)
    t("bootstrap indices reproducible with the same seed",
      np.array_equal(rng1.integers(0, 10, (5, 10)), rng2.integers(0, 10, (5, 10))))
    print("Self-test", "passed" if ok else "FAILED")
    if not ok:
        sys.exit(1)


# --------------------------------------------------------------------------- cost

def usage_by_pipeline(cfg, ids, ps, usage) -> pd.DataFrame:
    """Tokens, seconds and approximate cost per essay per pipeline.

    All usage rows of the pipeline's components count (saved and failed attempts). An essay's
    measurement for a pipeline is complete only if every component has a saved usage row and
    every matching row has a value; otherwise that value is NaN and the essay is left out of the
    affected average (the denominator is reported in cost_time.csv)."""
    judges = cfg["judges"]
    prices = yaml.safe_load((ROOT / "configs" / "prices.yaml").read_text())["usd_per_mtok"]
    u = usage.copy()
    u["tok"] = pd.to_numeric(u["total_tokens"], errors="coerce")
    u["dur"] = pd.to_numeric(u["duration_ms"], errors="coerce")
    u["price"] = u["agent"].map(lambda a: prices[judges[a]]["input"])
    u["is_saved"] = u.get("outcome", pd.Series("saved", index=u.index)).fillna("saved") == "saved"
    out = []
    for name, p in cfg["pipelines"].items():
        for e in ids:
            if p["type"] == "escalate":
                keys = agg.members(cfg, p["base"])
                esc = ps[(ps.pipeline == name) & (ps.essay_id == e)]["escalated"].iloc[0] == 1
                if esc:
                    keys = keys + [(p["reuse_pipeline"] if p.get("mode", "run") == "reuse"
                                    else name, p["judge"])]
            else:
                keys = agg.members(cfg, name)
            ue = u[u.essay_id == e]
            parts = [ue[(ue.pipeline == lab) & (ue.agent == j)] for lab, j in keys]
            if any(agg.uses_evidence(j) for _, j in keys):
                parts.append(ue[ue.agent == agg.EXTRACTOR])
            rows = pd.concat(parts) if parts else ue.iloc[0:0]
            all_saved = all(part["is_saved"].any() for part in parts)
            tok_ok = all_saved and rows["tok"].notna().all()
            dur_ok = all_saved and rows["dur"].notna().all()
            out.append(dict(pipeline=name, essay_id=e,
                            tokens=rows["tok"].sum() if tok_ok else np.nan,
                            seconds=rows["dur"].sum() / 1000 if dur_ok else np.nan,
                            usd=(rows["tok"] / 1e6 * rows["price"]).sum() if tok_ok else np.nan))
    return pd.DataFrame(out)


# --------------------------------------------------------------------------- main

def evaluate(run_id: str, sample: str | None = None) -> None:
    cfg, cpath, sha = agg.find_config(run_id)
    rdir = ROOT / "results" / "runs" / run_id
    print(f"Config: {cpath.relative_to(ROOT)} (sha {sha[:12]}...)")
    # 0. essays to evaluate: with rounds declared, only the run's verified final sample
    ids, meta = agg.load_sample(cfg, run_id, sha, sample)
    stem = Path(meta["file"]).stem if meta else None
    out = ROOT / "results" / "evaluation" / (f"{run_id}__{stem}" if meta else run_id)
    all_scores = list(csv.DictReader((rdir / "scores.csv").open()))
    n_excluded = sum(r["essay_id"] not in set(ids) for r in all_scores)
    if meta:
        print(f"Final sample {meta['file']}: {len(ids)} essays (K={meta.get('K')}); "
              f"{n_excluded} judge score rows of other essays excluded, never evaluated")

    # 1. run checks (on the same essays)
    cmd = [sys.executable, str(ROOT / "src" / "99_checks.py"), "--run", run_id]
    if sample:
        cmd += ["--sample", sample]
    r = subprocess.run(cmd, capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if "passed" in l and "failed" in l]
    print(f"src/99_checks.py --run {run_id}: {last[-1].strip() if last else 'no summary'}")
    if r.returncode != 0:
        raise SystemExit("Run checks failed; reference scores NOT read. Fix the run first.")

    # 2. completeness of pipeline scores
    ps_path = rdir / ("pipeline_scores.csv" if not meta else f"pipeline_scores__{stem}.csv")
    if not ps_path.exists():
        raise SystemExit(f"{ps_path.relative_to(ROOT)} missing; run src/05_aggregate.py {run_id}"
                         + (f" --sample {sample}" if sample else "") + ". Reference scores NOT read.")
    ps = pd.read_csv(ps_path, dtype={"essay_id": str})
    pipes = list(cfg["pipelines"])
    counts = ps.groupby(["essay_id", "pipeline"]).size()
    expected = {(e, p) for e in ids for p in pipes}
    if set(counts.index) != expected or (counts != 1).any():
        raise SystemExit("pipeline_scores.csv is not exactly one score per essay x pipeline; "
                         "reference scores NOT read.")
    print(f"pipeline_scores.csv complete: {len(ids)} essays x {len(pipes)} pipelines = {len(ps)} rows")

    # 3. reference scores (first and only read)
    ev = cfg.get("evaluation") or {}
    if not ev.get("reference_scores"):
        raise SystemExit("No reference_scores in the config's evaluation section; nothing to evaluate.")
    idc, scc = ev.get("reference_id_column", "essay_id"), ev.get("reference_score_column", "score")
    ref_all = pd.read_csv(ROOT / ev["reference_scores"], usecols=[idc, scc], dtype={idc: str})
    print(f"Reference file: {len(ref_all)} rows")
    ref = ref_all[ref_all[idc].isin(ids)].drop_duplicates(idc)
    print(f"Reference rows kept: {len(ref)} (dropped {len(ref_all) - len(ref)}: not in this run)")
    if set(ref[idc]) != set(ids):
        raise SystemExit(f"{len(set(ids) - set(ref[idc]))} essays have no reference score; stopping.")
    ref = ref.set_index(idc).loc[ids, scc].astype(int).to_numpy()

    lo, hi = cfg["score_scale"]["min"], cfg["score_scale"]["max"]
    wide = ps.pivot(index="essay_id", columns="pipeline", values="score").loc[ids, pipes].astype(int)
    bcfg = ev.get("bootstrap") or {}
    n_boot, seed = int(bcfg.get("n", 2000)), int(bcfg.get("seed", 42))
    idx = np.random.default_rng(seed).integers(0, len(ids), (n_boot, len(ids)))
    out.mkdir(parents=True, exist_ok=True)

    # metrics with CIs
    point, boots, mrows = {}, {}, []
    for p in pipes:
        pred = wide[p].to_numpy()
        point[p] = point_metrics(pred, ref, lo, hi)
        boots[p] = boot_metrics(pred, ref, idx, lo, hi)
        row = {"pipeline": p, "n": len(ids)}
        for m in ("qwk", "exact", "within1"):
            l, h, nn = ci(boots[p][m])
            row.update({m: point[p][m], f"{m}_ci_low": l, f"{m}_ci_high": h})
            if m == "qwk":
                row["qwk_nan_resamples"] = nn
        mrows.append(row)
    metrics = pd.DataFrame(mrows)
    metrics.to_csv(out / "metrics.csv", index=False)

    # paired differences
    drows = []
    for a, b in ev.get("comparisons") or []:
        if a not in pipes or b not in pipes:
            continue
        for m in ("qwk", "exact", "within1"):
            d = boots[a][m] - boots[b][m]
            l, h, nn = ci(d)
            verdict = "clear" if (l > 0 or h < 0) else "inconclusive"
            drows.append(dict(comparison=f"{a} - {b}", metric=m,
                              difference=point[a][m] - point[b][m], ci_low=l, ci_high=h,
                              nan_resamples=nn, verdict=verdict))
    diffs = pd.DataFrame(drows)
    diffs.to_csv(out / "differences.csv", index=False)

    # confusion tables and extremes
    scale = list(range(lo, hi + 1))
    for p in pipes:
        ct = pd.crosstab(pd.Series(wide[p].to_numpy(), name="predicted"),
                         pd.Series(ref, name="reference")).reindex(index=scale, columns=scale,
                                                                   fill_value=0)
        ct.to_csv(out / f"confusion_{p}.csv")
    ext = [dict(source="reference", n_min=int((ref == lo).sum()), n_max=int((ref == hi).sum()))]
    ext += [dict(source=p, n_min=int((wide[p] == lo).sum()), n_max=int((wide[p] == hi).sum()))
            for p in pipes]
    extremes = pd.DataFrame(ext)
    extremes["share_min"] = extremes.n_min / len(ids)
    extremes["share_max"] = extremes.n_max / len(ids)
    extremes.to_csv(out / "extremes.csv", index=False)

    # spread and escalation
    srows = []
    for name, p in cfg["pipelines"].items():
        sub = ps[ps.pipeline == name]
        if p["type"] == "panel":
            for v, n in sub["spread"].astype(int).value_counts().sort_index().items():
                srows.append(dict(pipeline=name, spread=v, n_essays=n, share=n / len(ids)))
        if p["type"] == "escalate":
            n = int(sub["escalated"].astype(int).sum())
            srows.append(dict(pipeline=name, spread=f">={p['if_spread_at_least']} (escalated)",
                              n_essays=n, share=n / len(ids)))
    spread = pd.DataFrame(srows)
    spread.to_csv(out / "spread.csv", index=False)

    # tokens, time, approximate cost
    usage = pd.DataFrame(list(csv.DictReader((rdir / "usage.csv").open())))
    usage = usage[usage["essay_id"].isin(set(ids))]
    n_recovered = int((usage.get("recovered", pd.Series(dtype=str)) == "true").sum())
    per = usage_by_pipeline(cfg, ids, ps, usage)
    cost = per.groupby("pipeline", sort=False).agg(
        n_essays=("essay_id", "size"),
        n_tokens=("tokens", "count"), tokens_per_essay=("tokens", "mean"),
        n_seconds=("seconds", "count"), seconds_per_essay=("seconds", "mean"),
        est_usd_per_essay=("usd", "mean")).reindex(pipes).reset_index()
    cost.to_csv(out / "cost_time.csv", index=False)

    write_report(out, run_id, cpath, sha, cfg, metrics, diffs, extremes, spread, cost, n_boot, seed,
                 meta, n_excluded, n_recovered)
    print(metrics.round(3).to_string(index=False))
    print(diffs.round(3).to_string(index=False))
    print(f"Written to {out.relative_to(ROOT)}/")


def _md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    fmt = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)


def write_report(out, run_id, cpath, sha, cfg, metrics, diffs, extremes, spread, cost, n_boot, seed,
                 meta=None, n_excluded=0, n_recovered=0):
    esc = [(n, p) for n, p in cfg["pipelines"].items() if p["type"] == "escalate"]
    notes = []
    for n, p in esc:
        if p.get("mode", "run") == "reuse":
            notes.append(f"- **{n}** is an escalation policy applied to existing scores: where the "
                         f"{p['base']} spread is >= {p['if_spread_at_least']}, the score already "
                         f"saved under {p['reuse_pipeline']} ({p['judge']}) replaces the median. "
                         f"No new call was made; its cost counts those {p['judge']} tokens.")
        else:
            notes.append(f"- **{n}** escalated for real: {p['judge']} was called for each "
                         f"escalated essay.")
    prices = yaml.safe_load((ROOT / "configs" / "prices.yaml").read_text())
    sample_line = (f"Essays evaluated: the final sample `{meta['file']}` (sha256 {meta['csv_sha256']}), "
                   f"{meta['n']} essays, K = {meta.get('K')} rounds, cutoff {meta.get('cutoff')}. "
                   f"{n_excluded} judge score rows of essays outside the sample were excluded and "
                   f"never evaluated." if meta else "Essays evaluated: all essays of the run.")
    txt = f"""# Evaluation: run {run_id}

Made by `{THIS}` on {datetime.now(timezone.utc).isoformat(timespec='seconds')}.
Config `{cpath.relative_to(ROOT)}` (sha256 {sha}). Run checks (`src/99_checks.py --run {run_id}`)
passed before the reference scores were read. Bootstrap: {n_boot} resamples of essays, seed {seed},
percentile 95% intervals; differences use paired resamples.
{sample_line}

## Agreement with reference scores
{_md(metrics)}

## Differences between pipelines (first minus second)
A difference is "clear" only if its 95% interval excludes 0; otherwise "inconclusive".
{_md(diffs) if len(diffs) else "(no comparisons configured)"}

## Scale extremes (min = {cfg['score_scale']['min']}, max = {cfg['score_scale']['max']})
{_md(extremes)}

## Panel spread and escalation
{_md(spread) if len(spread) else "(no panel pipelines)"}

## Tokens, time and approximate cost
{_md(cost)}

Cost is approximate: Claude Code reports one token total per subagent run, so every token is priced
at the model's input price ({prices['source']}). Output tokens cost more, so the true cost is higher.
{prices['assumption']} Seconds are summed subagent durations (Claude Code duration_ms, as if run one
after another). An essay is left out of a pipeline's token or time average when any of its component
runs lacks that measurement (failed attempts or recovered rows without a value); n_tokens and
n_seconds are the denominators. Recovered usage rows among the essays used: {n_recovered}.

## Notes
{chr(10).join(notes) if notes else "- (none)"}
- These are agreement measures on this sample; they do not by themselves show why one pipeline
  agrees more than another.
"""
    (out / "report.md").write_text(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("run_id", nargs="?")
    g.add_argument("--selftest", action="store_true")
    ap.add_argument("--sample", help="final sample file from src/12_close_sample.py")
    a = ap.parse_args()
    selftest() if a.selftest else evaluate(a.run_id, a.sample)
