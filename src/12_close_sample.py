"""Close the sample of a run: write the final sample file (essay ids only).

Usage: uv run python src/12_close_sample.py <run_id> [--cutoff ISO_UTC] [--out-dir DIR]

- With rounds declared in the config (evaluation.rounds; the rounds file is mandatory):
  K = the number of consecutive rounds, starting from the first, that are complete AND whose
  completion time is at or before the cutoff. A round is complete when every essay in it has every
  required judge score, its evidence file, a saved usage row for each (recovered rows count), and
  every escalation decision (mode 'run'); a "saved, usage missing" item makes the round
  incomplete. A round's completion time is the latest save time of its scores (scores.csv) and
  evidence files (save_evidence in the server log) -- not the time a usage row was recorded.
  The final sample is the essays of rounds 1..K (capped by stop_rule.max_rounds if set).
- Without rounds (generic use): every complete essay finished by the cutoff.
- Cutoff: --cutoff, else evaluation.stop_rule.cutoff_utc, else none.

Writes <out-dir>/final_sample_<run_id>.csv (column essay_id) and a sidecar .json
(run_id, config_sha, K, cutoff, csv_sha256, counts, created). Default out-dir: data/derived.
Reads no reference scores and no essay text.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def close(run_id: str, cutoff: str | None = None, out_dir: str = "data/derived") -> dict:
    agg = load_agg()
    cfg, cpath, sha = agg.find_config(run_id)
    errs = agg.validate_pipelines(cfg)
    if errs:
        raise SystemExit("pipelines config invalid: " + "; ".join(errs))
    stop = (cfg.get("evaluation") or {}).get("stop_rule") or {}
    cutoff = cutoff or stop.get("cutoff_utc")
    cut = agg.parse_ts(cutoff) if cutoff else None
    st = agg.run_state(cfg, run_id)
    ids = agg.essay_ids(cfg)
    status = {e: agg.essay_status(cfg, e, st) for e in ids}

    def in_time(ts):
        return ts is not None and (cut is None or agg.parse_ts(ts) <= cut)

    rounds_info = []
    if agg.has_rounds(cfg):
        rounds = agg.load_rounds(cfg)  # mandatory: raises if missing
        K, included = 0, []
        for r in sorted(set(rounds.values())):
            members = [e for e in ids if rounds[e] == r]
            complete = all(status[e]["complete"] for e in members)
            done_ts = max((status[e]["completion_ts"] for e in members), key=agg.parse_ts) if complete else None
            ok = complete and in_time(done_ts)
            rounds_info.append(dict(round=r, n=len(members), complete=complete,
                                    completion_ts=done_ts, by_cutoff=ok))
            if ok and len(rounds_info) == K + 1 and (not stop.get("max_rounds") or K < stop["max_rounds"]):
                K += 1
                included += members
        mode = "rounds"
    else:
        included = [e for e in ids if status[e]["complete"] and in_time(status[e]["completion_ts"])]
        K, mode = None, "complete essays (no rounds declared)"

    inc = set(included)
    started_excluded = [e for e in ids if e not in inc and status[e]["started"]]
    not_started = [e for e in ids if e not in inc and not status[e]["started"]]
    out = ROOT / out_dir / f"final_sample_{run_id}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"essay_id": included}).to_csv(out, index=False)
    csv_sha = hashlib.sha256(out.read_bytes()).hexdigest()
    meta = dict(run_id=run_id, config=str(cpath.relative_to(ROOT)), config_sha=sha, mode=mode, K=K,
                cutoff=cutoff, csv_sha256=csv_sha, n_included=len(included),
                n_excluded_started=len(started_excluded), n_not_started=len(not_started),
                rounds=rounds_info,
                created=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                made_by="src/12_close_sample.py")
    out.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Run {run_id}: closing by {mode}; cutoff {cutoff or 'none'}")
    if rounds_info:
        for ri in rounds_info:
            print(f"  round {ri['round']}: {ri['n']} essays, complete={ri['complete']}, "
                  f"completed {ri['completion_ts'] or '-'}, by cutoff={ri['by_cutoff']}")
        print(f"K = {K} consecutive complete rounds by the cutoff")
    print(f"Included: {len(included)}; excluded (started, not in sample): {len(started_excluded)}; "
          f"not started: {len(not_started)}")
    print(f"Written: {out.relative_to(ROOT)} (sha256 {csv_sha[:12]}...) and {out.with_suffix('.json').name}")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("--cutoff")
    ap.add_argument("--out-dir", default="data/derived")
    a = ap.parse_args()
    close(a.run_id, a.cutoff, a.out_dir)
