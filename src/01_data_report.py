"""First data report on data/raw/train.csv.

Read-only on data/raw/. Writes results/01_data_report.txt and prints the same text.
No essay text is printed; only short (<=80 char) values of prompt/topic-like columns.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "train.csv"
OUT_DIR = ROOT / "results"
OUT = OUT_DIR / "01_data_report.txt"

TOPIC_KEYWORDS = ("prompt", "topic", "task", "assignment", "question")

lines: list[str] = []


def out(s: str = "") -> None:
    lines.append(s)


def main() -> None:
    df = pd.read_csv(DATA)

    out("First data report")
    out("Made by: src/01_data_report.py")
    out(f"Source: data/raw/train.csv")
    out("")

    # 1. Rows and columns
    out(f"Number of rows: {len(df)}")
    out(f"Number of columns: {df.shape[1]}")
    out("Columns (name: dtype):")
    for c in df.columns:
        out(f"  {c}: {df[c].dtype}")
    out("")

    # 2. Score column
    score_cols = [c for c in df.columns if "score" in c.lower()]
    if not score_cols:
        out("Score column: NONE FOUND (no column name contains 'score'). Not guessing.")
        score = None
    else:
        score = score_cols[0]
        out(f"Score column used: {score!r}"
            + (f" (other matches: {score_cols[1:]})" if len(score_cols) > 1 else ""))
        out("")
        # 3. Essays per score
        counts = df[score].value_counts(dropna=True).sort_index()
        n_missing = int(df[score].isna().sum())
        out("Essays per score:")
        for k, v in counts.items():
            out(f"  {k}: {v}")
        out(f"  missing: {n_missing}")
        out(f"  check: counts + missing = {int(counts.sum()) + n_missing} (rows = {len(df)})")
    out("")

    # 4. Topic / prompt columns
    topic_cols = [c for c in df.columns if any(k in c.lower() for k in TOPIC_KEYWORDS)]
    if not topic_cols:
        out("Topic/prompt column: none found by name "
            f"(searched for {', '.join(TOPIC_KEYWORDS)}).")
    else:
        out(f"Topic/prompt-like columns found by name: {topic_cols}")
        for c in topic_cols:
            out(f"  {c}: {df[c].nunique(dropna=True)} unique values, "
                f"{int(df[c].isna().sum())} missing")
            top = df[c].astype("string").str.slice(0, 80).value_counts().head(10)
            out("  top values (cut to 80 chars):")
            for k, v in top.items():
                out(f"    {v:>6}  {k}")
    out("")

    # 5. Essay column = non-numeric column with longest mean string length
    text_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    if not text_cols:
        out("Essay column: NONE FOUND (no text columns).")
    else:
        mean_len = {c: df[c].astype("string").str.len().mean() for c in text_cols}
        essay = max(mean_len, key=mean_len.get)
        out(f"Essay column used: {essay!r} (longest mean character length among "
            f"text columns: {', '.join(f'{c}={v:.0f}' for c, v in mean_len.items())})")

        # 6. Word counts (whitespace split)
        s = df[essay].astype("string")
        n_missing = int(s.isna().sum())
        n_empty = int((s.str.strip() == "").sum())
        wc = s.dropna().str.split().str.len()
        out("Essay length in words (whitespace split, missing essays excluded):")
        out(f"  mean:   {wc.mean():.1f}")
        out(f"  median: {wc.median():.1f}")
        out(f"  min:    {int(wc.min())}")
        out(f"  max:    {int(wc.max())}")
        out(f"  missing essays: {n_missing}")
        out(f"  empty essays:   {n_empty}")

    text = "\n".join(lines) + "\n"
    OUT_DIR.mkdir(exist_ok=True)
    OUT.write_text(text)
    print(text)
    print(f"Written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
