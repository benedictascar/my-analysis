"""Sensitivity of QWK to the human score distribution (exploratory; docs/RESULTS.md,
"Sensitivity to the human score distribution").

Usage:
  uv run python src/16_reweight.py

Read-only on its inputs:
  - results/01_data_report.txt (dataset count per human score, from src/01_data_report.py)
  - results/evaluation/main_v1__final_sample_main_v1/confusion_<pipeline>.csv (src/06_evaluate.py)
  - data/derived/final_sample_main_v1.csv (closed sample, verified against its sidecar)
  - results/runs/main_v1/pipeline_scores__final_sample_main_v1.csv (src/05_aggregate.py)
  - the reference scores named in configs/aes2_main.yaml (evaluation section)

Method:
  - Point estimate: each human-score column of a pipeline's confusion matrix (rows: AI score,
    columns: human score) is multiplied by dataset_count[score] / 10; observed and
    chance-expected disagreement are both recomputed from the reweighted matrix (QWK, quadratic
    weights over the full scale).
  - 95% percentile CIs: numpy default_rng(42) initialised once; for each human score from 1 to 6,
    one call rng.choice(indices of its 10 essays sorted by essay id, size=(2000, 10),
    replace=True); the six arrays are concatenated along axis 1 into a (2000, 60) array, each row
    one resample shared by all six pipelines; weights stay fixed.
  - Paired difference B-large minus A from the same resamples.

Writes results/sensitivity/reweighted_qwk.csv and prints the table.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUN_ID = "main_v1"
SAMPLE = "data/derived/final_sample_main_v1.csv"
EVAL_DIR = ROOT / "results" / "evaluation" / "main_v1__final_sample_main_v1"
DATA_REPORT = ROOT / "results" / "01_data_report.txt"
OUT_DIR = ROOT / "results" / "sensitivity"
OUT = OUT_DIR / "reweighted_qwk.csv"
N_BOOT, SEED, PER_SCORE = 2000, 42, 10
DIFF = ("B-large", "A")


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


agg = _load("aggregate", "05_aggregate.py")


def dataset_counts(lo: int, hi: int) -> dict[int, int]:
    """Parse the 'Essays per score:' block of results/01_data_report.txt."""
    counts, inside = {}, False
    for line in DATA_REPORT.read_text().splitlines():
        if line.strip() == "Essays per score:":
            inside = True
            continue
        if inside:
            m = re.fullmatch(r"\s+(\d+)(?:\.0)?:\s+(\d+)", line)
            if not m:
                break
            counts[int(m.group(1))] = int(m.group(2))
    if sorted(counts) != list(range(lo, hi + 1)):
        raise SystemExit(f"could not read counts for scores {lo}-{hi} from {DATA_REPORT.name}: {counts}")
    return counts


def qwk_matrix(O: np.ndarray) -> float:
    """QWK from a (possibly weighted) confusion matrix, rows = AI score, columns = human score."""
    k = O.shape[0]
    E = np.outer(O.sum(axis=1), O.sum(axis=0)) / O.sum()
    i, j = np.indices((k, k))
    W = (i - j) ** 2 / (k - 1) ** 2
    den = (W * E).sum()
    return float("nan") if den == 0 else float(1 - (W * O).sum() / den)


def confusion(pred: np.ndarray, ref: np.ndarray, lo: int, k: int) -> np.ndarray:
    O = np.zeros((k, k))
    np.add.at(O, (pred - lo, ref - lo), 1)
    return O


def ci(a: np.ndarray) -> tuple[float, float, int]:
    n_nan = int(np.isnan(a).sum())
    lo, hi = np.nanpercentile(a, [2.5, 97.5])
    return float(lo), float(hi), n_nan


def main() -> None:
    cfg, cpath, sha = agg.find_config(RUN_ID)
    lo, hi = cfg["score_scale"]["min"], cfg["score_scale"]["max"]
    scale, k = list(range(lo, hi + 1)), hi - lo + 1
    pipes = list(cfg["pipelines"])
    print(f"Config: {cpath.relative_to(ROOT)} (sha {sha[:12]}...); pipelines {pipes}")

    counts = dataset_counts(lo, hi)
    w = np.array([counts[s] / PER_SCORE for s in scale])
    print(f"Dataset counts per human score (results/01_data_report.txt): {counts} "
          f"(total {sum(counts.values())}); column weights = count / {PER_SCORE}")

    # 1. point estimates from the saved confusion matrices
    conf = {}
    for p in pipes:
        ct = pd.read_csv(EVAL_DIR / f"confusion_{p}.csv", index_col=0)
        ct.columns = ct.columns.astype(int)
        conf[p] = ct.reindex(index=scale, columns=scale).to_numpy(float)
    n_per_col = {p: conf[p].sum(axis=0) for p in pipes}
    if any((n_per_col[p] != PER_SCORE).any() for p in pipes):
        raise SystemExit(f"confusion matrices do not have {PER_SCORE} essays per human score: {n_per_col}")
    print(f"Confusion matrices read: {len(pipes)}, each {PER_SCORE} essays per human score "
          f"({int(conf[pipes[0]].sum())} essays)")

    # 2. essay-level data: closed sample, pipeline predictions, reference scores
    ids, meta = agg.load_sample(cfg, RUN_ID, sha, SAMPLE)
    print(f"Closed sample {meta['file']}: {len(ids)} essays (sidecar verified)")
    ps = pd.read_csv(ROOT / "results" / "runs" / RUN_ID / f"pipeline_scores__{Path(SAMPLE).stem}.csv",
                     dtype={"essay_id": str})
    n_all = len(ps)
    ps = ps[ps.essay_id.isin(ids) & ps.pipeline.isin(pipes)]
    print(f"Pipeline score rows: {n_all} read, {len(ps)} kept (reason: essays in the closed sample, "
          f"configured pipelines)")
    wide = ps.pivot(index="essay_id", columns="pipeline", values="score")
    if set(wide.index) != set(ids) or wide[pipes].isna().any().any():
        raise SystemExit("pipeline scores are not complete for every sample essay x pipeline")
    ev = cfg["evaluation"]
    idc, scc = ev.get("reference_id_column", "essay_id"), ev.get("reference_score_column", "score")
    ref_all = pd.read_csv(ROOT / ev["reference_scores"], usecols=[idc, scc], dtype={idc: str})
    ref = ref_all[ref_all[idc].isin(ids)].drop_duplicates(idc).set_index(idc)[scc].astype(int)
    print(f"Reference rows: {len(ref_all)} read, {len(ref)} kept (reason: essays in the closed sample)")
    if set(ref.index) != set(ids):
        raise SystemExit("some sample essays have no reference score")
    df = wide[pipes].astype(int).join(ref.rename("human"), how="inner")
    print(f"Joined by essay id: {len(df)} essays (reason: inner join of predictions and reference)")

    # the essay-level data must reproduce the saved confusion matrices exactly
    for p in pipes:
        if not np.array_equal(confusion(df[p].to_numpy(), df["human"].to_numpy(), lo, k), conf[p]):
            raise SystemExit(f"essay-level data do not match confusion_{p}.csv")
    print("Essay-level data reproduce all saved confusion matrices: yes")

    point_bal = {p: qwk_matrix(conf[p]) for p in pipes}
    point_rw = {p: qwk_matrix(conf[p] * w) for p in pipes}

    # 3. stratified bootstrap: one generator; for each human score in ascending order, one call
    #    rng.choice(indices sorted by essay id, size=(N_BOOT, 10), replace=True); the six blocks
    #    are concatenated along axis 1 -> (N_BOOT, 60); each row is one resample for all pipelines.
    df = df.sort_index()
    pos = {s: np.flatnonzero(df.human.to_numpy() == s) for s in scale}  # positions sorted by essay id
    rng = np.random.default_rng(SEED)
    idx = np.concatenate([rng.choice(pos[s], size=(N_BOOT, PER_SCORE), replace=True) for s in scale],
                         axis=1)
    print(f"Bootstrap index array: {idx.shape} (resamples x essays), {PER_SCORE} per human score")
    h_all = df["human"].to_numpy()
    pred = {p: df[p].to_numpy() for p in pipes}
    boot = {p: np.empty(N_BOOT) for p in pipes}
    for b in range(N_BOOT):
        ix = idx[b]
        for p in pipes:
            boot[p][b] = qwk_matrix(confusion(pred[p][ix], h_all[ix], lo, k) * w)

    rows = []
    for p in pipes:
        l, u, nn = ci(boot[p])
        rows.append(dict(estimate=p, qwk_balanced=point_bal[p], qwk_reweighted=point_rw[p],
                         ci_low=l, ci_high=u, nan_resamples=nn))
    a, b_ = DIFF
    l, u, nn = ci(boot[a] - boot[b_])
    rows.append(dict(estimate=f"{a} - {b_}", qwk_balanced=point_bal[a] - point_bal[b_],
                     qwk_reweighted=point_rw[a] - point_rw[b_], ci_low=l, ci_high=u, nan_resamples=nn))
    res = pd.DataFrame(rows)
    res["n_boot"], res["seed"] = N_BOOT, SEED

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT, index=False)
    print()
    print(res.round(3).to_string(index=False))
    print(f"\nWritten: {OUT.relative_to(ROOT)} (made by src/16_reweight.py)")


if __name__ == "__main__":
    main()
