"""Draw the pilot and main samples from data/raw/train.csv (see plan.md, Data).

1. Pilot: N_PILOT_PER_SCORE essays per score, seed PILOT_SEED.
2. Remaining essays shuffled once (seed ORDER_SEED) and ranked within score;
   order saved to data/derived/sample_order.csv (no text).
3. Main: rank 1..N_PER_SCORE per score. Increase N_PER_SCORE to extend main.

Writes data/derived/{pilot_essays,main_essays,human_scores,sample_order}.csv.
Never modifies data/raw/. Prints no essay text.
"""

import hashlib
from pathlib import Path

import pandas as pd

N_PILOT_PER_SCORE = 2
PILOT_SEED = 1
N_PER_SCORE = 10
ORDER_SEED = 42
EXPECTED_SHA256 = "a7dec02404eca96fd056b395b4cfc3edb82b04c84a7e9bd25ed0174fcebe1ee8"
SCORES = [1, 2, 3, 4, 5, 6]

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "train.csv"
DERIVED = ROOT / "data" / "derived"

RESULTS = ROOT / "results" / "02_sample.txt"

failures: list[str] = []
_lines: list[str] = ["Pilot and main samples", "Made by: src/02_sample.py", ""]


def log(s: str = "") -> None:
    """Print and keep the line for results/02_sample.txt."""
    print(s)
    _lines.append(s)


def write_results() -> None:
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text("\n".join(_lines) + "\n")
    print(f"Written to {RESULTS.relative_to(ROOT)}")


def check(name: str, ok: bool) -> None:
    log(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    if not ok:
        failures.append(name)


def per_score(df: pd.DataFrame) -> dict[int, int]:
    return {int(k): int(v) for k, v in df["score"].value_counts().sort_index().items()}


def main() -> None:
    # 1. Integrity
    sha = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if sha != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch for {RAW}: {sha}. Stopping.")
    log(f"SHA-256 of train.csv matches plan.md: {sha}")

    df = pd.read_csv(RAW)
    log(f"Loaded train.csv: {len(df)} rows")
    assert df["essay_id"].is_unique, "essay_id is not unique"
    assert sorted(df["score"].unique().tolist()) == SCORES, "unexpected score values"

    # 2. Pilot
    pilot = df.groupby("score").sample(n=N_PILOT_PER_SCORE, random_state=PILOT_SEED)
    log(f"Pilot: {len(pilot)} rows ({N_PILOT_PER_SCORE} per score, seed {PILOT_SEED}); "
          f"per score {per_score(pilot)}")

    # 3. Remaining
    remaining = df[~df["essay_id"].isin(pilot["essay_id"])]
    log(f"Remaining after removing pilot: {len(remaining)} rows "
          f"(removed {len(df) - len(remaining)} pilot essays)")

    # 4. Order: one global shuffle, then rank within score
    shuffled = remaining.sample(frac=1, random_state=ORDER_SEED).copy()
    shuffled["rank"] = shuffled.groupby("score").cumcount() + 1
    order = shuffled[["essay_id", "score", "rank"]].sort_values(["score", "rank"])
    log(f"Sample order: {len(order)} rows (all non-pilot essays, seed {ORDER_SEED}); "
          f"per score {per_score(order)}")

    # 5. Main
    avail = per_score(order)
    short = {s: n for s, n in avail.items() if n < N_PER_SCORE}
    assert not short, f"not enough essays for N_PER_SCORE={N_PER_SCORE}: {short}"
    main_ids = order.loc[order["rank"] <= N_PER_SCORE, "essay_id"]
    main_df = df[df["essay_id"].isin(main_ids)]
    log(f"Main: {len(main_df)} rows (rank 1-{N_PER_SCORE} per score); "
          f"per score {per_score(main_df)}")

    # 6. Save (sorted by essay_id so row position does not reveal score)
    DERIVED.mkdir(parents=True, exist_ok=True)
    pilot_out = pilot[["essay_id", "full_text"]].sort_values("essay_id")
    main_out = main_df[["essay_id", "full_text"]].sort_values("essay_id")
    human = pd.concat([
        pilot[["essay_id", "score"]].assign(set="pilot"),
        main_df[["essay_id", "score"]].assign(set="main"),
    ]).sort_values("essay_id")

    order.to_csv(DERIVED / "sample_order.csv", index=False)
    pilot_out.to_csv(DERIVED / "pilot_essays.csv", index=False)
    main_out.to_csv(DERIVED / "main_essays.csv", index=False)
    human.to_csv(DERIVED / "human_scores.csv", index=False)
    log("Saved: sample_order.csv, pilot_essays.csv, main_essays.csv, human_scores.csv "
          "in data/derived/")

    # 7. Checks on the saved files
    log("Checks (on files as saved):")
    p = pd.read_csv(DERIVED / "pilot_essays.csv")
    m = pd.read_csv(DERIVED / "main_essays.csv")
    h = pd.read_csv(DERIVED / "human_scores.csv")
    o = pd.read_csv(DERIVED / "sample_order.csv")

    overlap = set(p["essay_id"]) & set(m["essay_id"])
    check(f"no essay_id in both pilot and main (overlap = {len(overlap)})", not overlap)
    check("pilot essay_ids not in sample_order",
          not (set(p["essay_id"]) & set(o["essay_id"])))
    check("human_scores ids == pilot ids + main ids",
          set(h["essay_id"]) == set(p["essay_id"]) | set(m["essay_id"])
          and len(h) == len(p) + len(m))
    check("pilot_essays columns == [essay_id, full_text]",
          list(p.columns) == ["essay_id", "full_text"])
    check("main_essays columns == [essay_id, full_text]",
          list(m.columns) == ["essay_id", "full_text"])
    check("human_scores columns == [essay_id, score, set]",
          list(h.columns) == ["essay_id", "score", "set"])
    check("sample_order columns == [essay_id, score, rank]",
          list(o.columns) == ["essay_id", "score", "rank"])
    hp, hm = h[h["set"] == "pilot"], h[h["set"] == "main"]
    check(f"pilot has {N_PILOT_PER_SCORE} per score",
          per_score(hp) == {s: N_PILOT_PER_SCORE for s in SCORES})
    check(f"main has {N_PER_SCORE} per score",
          per_score(hm) == {s: N_PER_SCORE for s in SCORES})
    check("human_scores scores match train.csv",
          h.merge(df[["essay_id", "score"]], on="essay_id", suffixes=("", "_raw"))
           .pipe(lambda x: (x["score"] == x["score_raw"]).all() and len(x) == len(h)))

    log("Counts per score in human_scores.csv by set:")
    log(pd.crosstab(h["score"], h["set"], margins=True).to_string())
    log(f"Rows: pilot_essays {len(p)}, main_essays {len(m)}, "
          f"human_scores {len(h)}, sample_order {len(o)}")

    if failures:
        log(f"{len(failures)} check(s) failed: {failures}")
        write_results()
        raise SystemExit(1)
    log("All checks passed.")
    write_results()


if __name__ == "__main__":
    main()
