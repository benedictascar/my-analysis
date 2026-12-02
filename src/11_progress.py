"""Write the progress file of a run: what is done, what is missing, what comes next.

Usage: uv run python src/11_progress.py <run_id> [--block N]

Writes outputs/<run_id>/progress.md and prints a short summary. The file contains essay ids,
pipeline labels and statuses only: no judge scores, no reference scores, no essay text.

- With rounds declared in the config (evaluation.rounds): essays are listed round by round;
  within each round the order is shuffled with a fixed seed (SEED below). The next block is the
  first round that is not complete.
- Without rounds: essays in config order; the next block is the next N incomplete essays.
- Status per required item: done | saved, usage missing | failed attempt (n) | missing |
  decision pending. "saved, usage missing" means a score or evidence file exists without a
  usage row: never re-run it; record its usage (recovered=true, unknown values blank).
- Tokens used so far: sum over usage rows with a token count; rows without one are counted
  separately (the denominator is reported).
"""

from __future__ import annotations

import argparse
import importlib.util
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 42


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ordered_rounds(agg, cfg) -> list[tuple[int, list[str]]]:
    """[(round, ids in shuffled order)], deterministic for SEED."""
    ids = agg.essay_ids(cfg)
    if not agg.has_rounds(cfg):
        return [(0, ids)]
    rounds = agg.load_rounds(cfg)
    rng = np.random.default_rng(SEED)
    out = []
    for r in sorted(set(rounds.values())):
        members = sorted(e for e in ids if rounds[e] == r)
        out.append((r, [members[i] for i in rng.permutation(len(members))]))
    return out


def main(run_id: str, block: int) -> None:
    agg = load_agg()
    cfg, cpath, sha = agg.find_config(run_id)
    st = agg.run_state(cfg, run_id)
    rounds = ordered_rounds(agg, cfg)
    with_rounds = agg.has_rounds(cfg)
    status = {e: agg.essay_status(cfg, e, st) for _, ids in rounds for e in ids}

    complete_rounds = 0
    if with_rounds:
        for _, ids in rounds:
            if all(status[e]["complete"] for e in ids):
                complete_rounds += 1
            else:
                break
    n_complete = sum(s["complete"] for s in status.values())
    unresolved = [(e, it) for e, s in status.items() for it, v in s["items"]
                  if v == "saved, usage missing"]

    usage = pd.DataFrame(st["usage"]) if st["usage"] else pd.DataFrame(columns=["total_tokens"])
    tok = pd.to_numeric(usage.get("total_tokens"), errors="coerce") if len(usage) else pd.Series(dtype=float)
    tokens_sum, n_tok, n_rows = int(tok.sum()) if len(tok) else 0, int(tok.notna().sum()), len(usage)

    if with_rounds:
        nxt = next(((r, ids) for r, ids in rounds if not all(status[e]["complete"] for e in ids)), None)
        next_ids = nxt[1] if nxt else []
        next_label = f"round {nxt[0]}" if nxt else "none (all rounds complete)"
    else:
        next_ids = [e for e in rounds[0][1] if not status[e]["complete"]][:block]
        next_label = f"next {len(next_ids)} incomplete essays"

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    stop = (cfg.get("evaluation") or {}).get("stop_rule") or {}
    lines = [f"# Progress: run {run_id}", "",
             f"Made by `src/11_progress.py` at {now} (UTC). Config `{cpath.relative_to(ROOT)}` "
             f"(sha {sha[:12]}...). Within-round order shuffled with seed {SEED}.",
             "No judge scores, reference scores or essay text appear in this file.", "",
             "## Status",
             f"- Essays complete: {n_complete} of {len(status)}"
             + (f"; consecutive complete rounds: {complete_rounds} of {len(rounds)}" if with_rounds else ""),
             f"- Tokens recorded so far: {tokens_sum:,} (from {n_tok} of {n_rows} usage rows; "
             f"{n_rows - n_tok} rows without a token count)",
             f"- Unresolved 'saved, usage missing' items: {len(unresolved)}"
             + (" (record usage with recovered=true; never re-run)" if unresolved else "")]
    if stop.get("cutoff_utc"):
        left = agg.parse_ts(stop["cutoff_utc"]) - datetime.now(timezone.utc)
        lines.append(f"- Cutoff {stop['cutoff_utc']}: {left.total_seconds() / 3600:,.1f} h left")
    lines += ["", f"## Next block: {next_label}"]
    for e in next_ids:
        todo = [f"{it} ({v})" for it, v in status[e]["items"] if v != "done"]
        lines.append(f"- {e}: " + ("; ".join(todo) if todo else "complete"))
    lines += ["", "## All essays (listed in working order)"]
    for r, ids in rounds:
        if with_rounds:
            lines.append(f"### Round {r}" + (" (complete)" if all(status[e]["complete"] for e in ids) else ""))
        for e in ids:
            s = status[e]
            todo = [f"{it} ({v})" for it, v in s["items"] if v != "done"]
            lines.append(f"- {e}: " + ("complete" if s["complete"] else "; ".join(todo)))
    out = ROOT / "outputs" / run_id / "progress.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"Essays complete: {n_complete} of {len(status)}"
          + (f"; consecutive complete rounds: {complete_rounds}" if with_rounds else ""))
    print(f"Tokens recorded: {tokens_sum:,} ({n_tok} of {n_rows} usage rows with a count)")
    print(f"Unresolved 'saved, usage missing' items: {len(unresolved)}")
    print(f"Next block: {next_label} ({len(next_ids)} essays)")
    print(f"Written: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("--block", type=int, default=6)
    a = ap.parse_args()
    main(a.run_id, a.block)
