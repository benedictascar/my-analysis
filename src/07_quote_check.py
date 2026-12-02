"""Report extracted quotes that are not found verbatim in their essay.

Usage: uv run python src/07_quote_check.py <run_id>

For every quote in outputs/<run_id>/evidence/*.json that is not in its essay (exact match after
collapsing whitespace, the same rule as src/99_checks.py), find the most similar passage in the
essay with difflib and write outputs/<run_id>/quote_mismatches.md with: essay_id, criterion,
quote, most similar passage, similarity (0-1) and a one-line guess of the kind of difference.

Reads essays and evidence in code only. Prints only the number of mismatches and the report path.
Generic: the run's config (configs/*.yaml with that run_id) gives the essays file and columns.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import re
import string
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Thresholds for the guess (choices, not from plan.md)
SMALL_EDIT = 0.90     # similarity >= this: small edit
PARAPHRASE = 0.60     # similarity >= this (and < SMALL_EDIT): paraphrase or heavier edit
ELLIPSIS = re.compile(r"\s*(?:\.\.\.|…|\[\s*\.\.\.\s*\])\s*")


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def norm(s: str) -> str:
    """Strict rule: collapse whitespace only."""
    return " ".join(s.split())


# Normalised rule: typographic quotes/dashes -> plain, then control characters removed.
# (Windows-1252 bytes such as 0x93/0x94/0x97 arrive as C1 control characters U+0093 etc.)
TYPO_MAP = str.maketrans({
    "‘": "'", "’": "'", "‚": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "″": '"',
    "–": "-", "—": "-", "‒": "-", "―": "-", "−": "-",
    "…": "...", " ": " ",
})


def normalise(s: str) -> str:
    """Normalised rule: map curly quotes/dashes to plain ones, drop control characters
    (Unicode category Cc, except whitespace), then collapse whitespace."""
    import unicodedata
    s = s.translate(TYPO_MAP)
    s = "".join(ch for ch in s if ch.isspace() or unicodedata.category(ch) != "Cc")
    return norm(s)


def loose(s: str) -> str:
    """Lower case, no punctuation, single spaces."""
    s = s.lower().translate(str.maketrans("", "", string.punctuation + "“”‘’…"))
    return " ".join(s.split())


def quotes_with_criterion(ev: dict):
    """Yield (criterion label, quote text) for every quote in an evidence file."""
    for cid, sec in (ev.get("criteria") or {}).items():
        for q in sec.get("quotes", []):
            yield cid, q["text"]
        for q in sec.get("examples", []):
            yield f"{cid} (count example)", q["text"]
        for pid, psec in (sec.get("parts") or {}).items():
            for q in psec.get("quotes", []):
                yield f"{cid} / {pid}", q["text"]


def best_passage(quote: str, essay: str) -> tuple[str, float]:
    """Most similar run of essay words (window lengths around the quote's length)."""
    words = essay.split()
    n = len(quote.split())
    best, best_r = "", 0.0
    for size in range(max(1, n - 3), n + 4):
        for i in range(0, max(1, len(words) - size + 1)):
            cand = " ".join(words[i:i + size])
            sm = difflib.SequenceMatcher(None, quote, cand, autojunk=False)
            if sm.real_quick_ratio() < best_r or sm.quick_ratio() < best_r:
                continue
            r = sm.ratio()
            if r > best_r:
                best, best_r = cand, r
    return best, best_r


def guess(quote: str, essay: str, passage: str, ratio: float, found_normalised: bool) -> str:
    if found_normalised:
        return ("encoding: found after removing control characters and mapping curly "
                "quotes/dashes to plain ones")
    parts = [p for p in ELLIPSIS.split(quote) if p.strip()]
    if len(parts) > 1 and all(norm(p) in essay for p in parts):
        return "elision: joins parts of the essay that are each verbatim, with an ellipsis"
    if loose(quote) == loose(passage):
        return "small edit: punctuation or capitalisation only"
    if ratio >= SMALL_EDIT:
        return "small edit: e.g. a corrected typo or a changed word"
    if ratio >= PARAPHRASE:
        return "paraphrase or heavier edit"
    return "no similar passage found"


def main(run_id: str) -> None:
    agg = load_agg()
    cfg, cpath, sha = agg.find_config(run_id)
    ess = cfg["essays"]
    df = pd.read_csv(ROOT / ess["file"], usecols=[ess["id_column"], ess["text_column"]],
                     dtype=str, keep_default_na=False)
    raw = dict(zip(df[ess["id_column"]], df[ess["text_column"]]))
    ev_dir = ROOT / "outputs" / run_id / "evidence"
    files = sorted(ev_dir.glob("*.json"))

    n_quotes, n_norm_miss, rows = 0, 0, []
    for f in files:
        essay, essay_n = norm(raw.get(f.stem, "")), normalise(raw.get(f.stem, ""))
        for crit, q in quotes_with_criterion(json.loads(f.read_text())):
            n_quotes += 1
            found_n = normalise(q) in essay_n
            n_norm_miss += not found_n
            if norm(q) in essay:
                continue
            passage, r = best_passage(norm(q), essay)
            rows.append(dict(essay_id=f.stem, criterion=crit, quote=q, passage=passage,
                             similarity=r, found_normalised=found_n,
                             guess=guess(norm(q), essay, passage, r, found_n)))

    out = ROOT / "outputs" / run_id / "quote_mismatches.md"
    lines = [
        f"# Quote mismatches: run {run_id}",
        "",
        f"Made by `src/07_quote_check.py` on {datetime.now(timezone.utc).isoformat(timespec='seconds')}.",
        f"Config `{cpath.relative_to(ROOT)}` (sha256 {sha[:12]}...). Evidence files: {len(files)}; "
        f"quotes checked: {n_quotes}.",
        "",
        f"- **Strict** (whitespace collapsed only): not found {len(rows)} of {n_quotes}.",
        f"- **Normalised** (also control characters removed, curly quotes/dashes mapped to plain "
        f"ones): not found {n_norm_miss} of {n_quotes}.",
        "",
        "Every strict mismatch is listed below; 'Found after normalisation' says whether it "
        "matches under the normalised rule. "
        "Strict rule: a quote counts as verbatim if it appears in the essay after collapsing whitespace. "
        "Similarity is difflib's SequenceMatcher ratio (0-1) against the most similar run of essay "
        f"words. Guess rules: ellipsis joining verbatim parts -> elision; same text ignoring case "
        f"and punctuation -> punctuation/capitalisation; similarity >= {SMALL_EDIT} -> small edit; "
        f">= {PARAPHRASE} -> paraphrase or heavier edit; below -> no similar passage found.",
        "",
    ]
    for k, r in enumerate(rows, 1):
        lines += [
            f"## {k}. Essay {r['essay_id']}, criterion {r['criterion']}",
            "",
            f"- **Found after normalisation:** {'yes' if r['found_normalised'] else 'no'}",
            f"- **Similarity:** {r['similarity']:.3f}",
            f"- **Guess:** {r['guess']}",
            "",
            "Quote:",
            "",
            "> " + r["quote"].replace("\n", " "),
            "",
            "Most similar passage in the essay:",
            "",
            "> " + (r["passage"] or "(none)"),
            "",
        ]
    if not rows:
        lines.append("No mismatches.")
    out.write_text("\n".join(lines) + "\n")
    print(f"Quotes checked: {n_quotes}")
    print(f"Mismatches, strict: {len(rows)}")
    print(f"Mismatches, normalised: {n_norm_miss}")
    print(f"Report: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    main(ap.parse_args().run_id)
