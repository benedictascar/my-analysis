"""Aggregate judge scores into pipeline scores; shared helpers for the other scripts.

Usage:
  uv run python src/05_aggregate.py <run_id> [--sample FILE] [--print-tables]
  uv run python src/05_aggregate.py --selftest        (escalation rule test, synthetic data)

- Finds the run's config in configs/ by run_id (exactly one file must match).
- Reads results/runs/<run_id>/scores.csv (and decisions.jsonl for escalation in mode 'run').
  Never reads reference scores.
- If the config declares rounds (evaluation.rounds), --sample is required: the run's own final
  sample file from src/12_close_sample.py, verified against its .json sidecar. Only those essays
  are aggregated; score rows of other essays are reported as excluded and never used.
- Writes results/runs/<run_id>/pipeline_scores.csv, or pipeline_scores__<sample stem>.csv with
  --sample: essay_id, pipeline, score, spread, escalated, members.
- Stops without writing if any required judge score or escalation decision is missing.

Pipeline types (config `pipelines` section):
  single    one judge; score row (essay, <name>, judge)
  panel     several judges; median (median_low for an even count) and spread = max - min.
            members: focus_groups -> one row (essay, <name>-<group>, judge) per focus group;
            or an explicit list of [pipeline, judge] rows (reused from other pipelines)
  escalate  base panel; if its spread >= if_spread_at_least, the escalation judge's score
            replaces the median.
            mode reuse: score taken from reuse_pipeline (an escalation policy applied to
            existing scores; no decision log needed).
            mode run: the decision is recorded by src/10_decide_escalation.py in
            results/runs/<run>/decisions.jsonl; a score saved under this pipeline's own name
            must exist exactly for the essays decided 'yes'.

This script aggregates judges' scores; it never estimates a score itself.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = ROOT / ".claude" / "agents"
TYPES = {"single", "panel", "escalate"}
EXTRACTOR = "extractor"
OUT_COLUMNS = ["essay_id", "pipeline", "score", "spread", "escalated", "members"]


# --------------------------------------------------------------------------- config & files

def find_config(run_id: str) -> tuple[dict, Path, str]:
    """The one config in configs/ whose run_id matches; returns (config, path, sha256)."""
    hits = []
    for p in sorted((ROOT / "configs").glob("*.yaml")):
        try:
            c = yaml.safe_load(p.read_text())
        except yaml.YAMLError:
            continue
        if isinstance(c, dict) and c.get("run_id") == run_id:
            hits.append(p)
    if len(hits) != 1:
        raise SystemExit(f"need exactly one config in configs/ with run_id {run_id!r}; "
                         f"found {[str(h.relative_to(ROOT)) for h in hits]}")
    raw = hits[0].read_bytes()
    return yaml.safe_load(raw), hits[0], hashlib.sha256(raw).hexdigest()


def essay_ids(cfg: dict) -> list[str]:
    """Essay ids of the run (id column only; no text)."""
    col = cfg["essays"]["id_column"]
    return pd.read_csv(ROOT / cfg["essays"]["file"], usecols=[col], dtype=str)[col].tolist()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def has_rounds(cfg: dict) -> bool:
    return bool((cfg.get("evaluation") or {}).get("rounds"))


def load_rounds(cfg: dict) -> dict[str, int]:
    """essay_id -> round, for the run's essays. Mandatory when declared: no fallback.
    Reads only the id and round columns (never a score column)."""
    r = cfg["evaluation"]["rounds"]
    path = ROOT / r["file"]
    if not path.exists():
        raise SystemExit(f"rounds file declared but missing: {r['file']}")
    df = pd.read_csv(path, usecols=[r["id_column"], r["round_column"]],
                     dtype={r["id_column"]: str})
    ids = set(essay_ids(cfg))
    df = df[df[r["id_column"]].isin(ids)]
    out = dict(zip(df[r["id_column"]], df[r["round_column"]].astype(int)))
    missing = ids - set(out)
    if missing:
        raise SystemExit(f"rounds file has no round for {len(missing)} essays of the run")
    return out


def load_sample(cfg: dict, run_id: str, config_sha: str, sample: str | None) -> tuple[list[str], dict | None]:
    """Essay ids to use. With rounds, a verified final sample file is required."""
    all_ids = essay_ids(cfg)
    if sample is None:
        if has_rounds(cfg):
            raise SystemExit("this config declares rounds: --sample <final sample file from "
                             "src/12_close_sample.py> is required")
        return all_ids, None
    p = ROOT / sample if not Path(sample).is_absolute() else Path(sample)
    side = p.with_suffix(".json")
    if not p.exists() or not side.exists():
        raise SystemExit(f"sample file or its sidecar is missing: {p.name}, {side.name}")
    meta = json.loads(side.read_text())
    problems = []
    if meta.get("run_id") != run_id:
        problems.append(f"sidecar run_id {meta.get('run_id')!r} != {run_id!r}")
    if meta.get("config_sha") != config_sha:
        problems.append("sidecar config_sha differs from the run's config")
    if meta.get("csv_sha256") != sha256_file(p):
        problems.append("sample file changed after it was written (sha256 mismatch)")
    ids = pd.read_csv(p, dtype=str)["essay_id"].tolist()
    if not set(ids) <= set(all_ids):
        problems.append(f"{len(set(ids) - set(all_ids))} sample ids are not in the run's essays")
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids in the sample file")
    if problems:
        raise SystemExit("final sample file rejected: " + "; ".join(problems))
    return ids, {**meta, "file": str(p.relative_to(ROOT)), "n": len(ids)}


def read_csv_rows(path: Path) -> list[dict]:
    return list(csv.DictReader(path.open())) if path.exists() else []


def load_lookup(run_id: str) -> dict:
    rows = read_csv_rows(ROOT / "results" / "runs" / run_id / "scores.csv")
    return {(r["essay_id"], r["pipeline"], r["judge"]): int(r["score"]) for r in rows}


def load_decisions(run_id: str) -> dict:
    """(essay_id, pipeline) -> latest decision record from decisions.jsonl."""
    p = ROOT / "results" / "runs" / run_id / "decisions.jsonl"
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            d = json.loads(line)
            out[(d["essay_id"], d["pipeline"])] = d
    return out


def uses_evidence(agent: str) -> bool:
    """True if the agent's tool whitelist includes get_evidence (reads .claude/agents/<agent>.md)."""
    p = AGENTS_DIR / f"{agent}.md"
    if not p.exists():
        return False
    front = yaml.safe_load(p.read_text().split("---", 2)[1]) or {}
    return "get_evidence" in str(front.get("tools", ""))


# --------------------------------------------------------------------------- pipelines

def validate_pipelines(cfg: dict) -> list[str]:
    errs = []
    pipes = cfg.get("pipelines")
    if not isinstance(pipes, dict) or not pipes:
        return ["pipelines section missing or empty"]
    judges = set((cfg.get("judges") or {})) - {EXTRACTOR}
    groups = cfg.get("focus_groups") or {}
    for name, p in pipes.items():
        t = p.get("type")
        if t not in TYPES:
            errs.append(f"{name}: type must be one of {sorted(TYPES)}")
            continue
        if t == "single" and p.get("judge") not in judges:
            errs.append(f"{name}: judge {p.get('judge')!r} not in judges map")
        if t == "panel":
            if p.get("aggregate", "median") != "median":
                errs.append(f"{name}: only aggregate: median is supported")
            m = p.get("members")
            if m == "focus_groups":
                if p.get("judge") not in judges:
                    errs.append(f"{name}: judge {p.get('judge')!r} not in judges map")
                if not groups:
                    errs.append(f"{name}: members: focus_groups but config has no focus_groups")
            elif isinstance(m, list) and m:
                for pair in m:
                    if not (isinstance(pair, list) and len(pair) == 2 and pair[1] in judges):
                        errs.append(f"{name}: bad member {pair!r}")
            else:
                errs.append(f"{name}: members must be focus_groups or a list of [pipeline, judge]")
        if t == "escalate":
            base = pipes.get(p.get("base"), {})
            if base.get("type") != "panel":
                errs.append(f"{name}: base must be a panel pipeline")
            if p.get("judge") not in judges:
                errs.append(f"{name}: judge {p.get('judge')!r} not in judges map")
            if not (isinstance(p.get("if_spread_at_least"), int) and p["if_spread_at_least"] >= 1):
                errs.append(f"{name}: if_spread_at_least must be an integer >= 1")
            mode = p.get("mode", "run")
            if mode not in {"reuse", "run"}:
                errs.append(f"{name}: mode must be reuse or run")
            if mode == "reuse":
                rp = pipes.get(p.get("reuse_pipeline"), {})
                if rp.get("type") != "single" or rp.get("judge") != p.get("judge"):
                    errs.append(f"{name}: reuse_pipeline must be a single pipeline with the same judge")
    return errs


def members(cfg: dict, name: str) -> list[tuple[str, str]]:
    """(pipeline_label, judge) score rows that make up a single or panel pipeline."""
    p = cfg["pipelines"][name]
    if p["type"] == "single":
        return [(name, p["judge"])]
    if p["type"] == "panel":
        if p["members"] == "focus_groups":
            return [(f"{name}-{g}", p["judge"]) for g in cfg["focus_groups"]]
        return [(m[0], m[1]) for m in p["members"]]
    return []


def escalate_pipelines(cfg: dict, mode: str | None = None) -> list[str]:
    return [n for n, p in cfg["pipelines"].items() if p["type"] == "escalate"
            and (mode is None or p.get("mode", "run") == mode)]


def base_values(cfg: dict, name: str, essay: str, lookup: dict) -> list[int | None]:
    return [lookup.get((essay, lab, j)) for lab, j in members(cfg, cfg["pipelines"][name]["base"])]


def required_rows(cfg: dict, ids: list[str], lookup: dict,
                  decisions: dict | None = None) -> set[tuple[str, str, str]]:
    """Every (essay, pipeline_label, judge) score row the run must contain for these essays.
    Mode 'run' escalation rows are required exactly where the recorded decision is 'yes'."""
    req = set()
    for name in cfg["pipelines"]:
        for e in ids:
            for lab, j in members(cfg, name):
                req.add((e, lab, j))
    for name in escalate_pipelines(cfg, "run"):
        for e in ids:
            d = (decisions or {}).get((e, name))
            if d and d["decision"] == "yes":
                req.add((e, name, cfg["pipelines"][name]["judge"]))
    return req


def decision_problems(cfg: dict, ids: list[str], lookup: dict, decisions: dict) -> list[str]:
    """Mode 'run': a decision must exist once the base panel is complete, and must agree with the
    real spread unless it is marked test_injected (synthetic test data)."""
    probs = []
    for name in escalate_pipelines(cfg, "run"):
        thr = cfg["pipelines"][name]["if_spread_at_least"]
        for e in ids:
            vals = base_values(cfg, name, e, lookup)
            d = decisions.get((e, name))
            if None in vals:
                if d and not d.get("test_injected"):
                    probs.append(f"{name}: decision for {e} recorded before its base panel was complete")
                continue
            if d is None:
                probs.append(f"{name}: no escalation decision recorded for {e}")
                continue
            should = "yes" if max(vals) - min(vals) >= thr else "no"
            if d["decision"] != should and not d.get("test_injected"):
                probs.append(f"{name}: decision for {e} is {d['decision']} but spread gives {should}")
    return probs


def aggregate(cfg: dict, ids: list[str], lookup: dict,
              decisions: dict | None = None) -> tuple[list[dict], list[str]]:
    rows, problems, panel = [], [], {}
    pipes = cfg["pipelines"]
    decisions = decisions or {}

    def get(e, lab, j):
        v = lookup.get((e, lab, j))
        if v is None:
            problems.append(f"missing score: essay {e}, pipeline {lab}, judge {j}")
        return v

    for name, p in pipes.items():
        if p["type"] == "escalate":
            continue
        for e in ids:
            ms = members(cfg, name)
            vals = [get(e, lab, j) for lab, j in ms]
            if None in vals:
                continue
            desc = "; ".join(f"{j}@{lab}={v}" for (lab, j), v in zip(ms, vals))
            if p["type"] == "single":
                rows.append(dict(essay_id=e, pipeline=name, score=vals[0], spread="",
                                 escalated="", members=desc))
            else:
                score, spread = statistics.median_low(vals), max(vals) - min(vals)
                panel[(name, e)] = (score, spread, desc)
                rows.append(dict(essay_id=e, pipeline=name, score=score, spread=spread,
                                 escalated="", members=desc))

    for name, p in pipes.items():
        if p["type"] != "escalate":
            continue
        mode = p.get("mode", "run")
        for e in ids:
            if (p["base"], e) not in panel:
                problems.append(f"{name}: base {p['base']} incomplete for essay {e}")
                continue
            score, spread, desc = panel[(p["base"], e)]
            if mode == "reuse":
                esc = spread >= p["if_spread_at_least"]
            else:
                d = decisions.get((e, name))
                if d is None:
                    problems.append(f"{name}: no escalation decision recorded for {e}")
                    continue
                esc = d["decision"] == "yes"
                if not esc and (e, name, p["judge"]) in lookup:
                    problems.append(f"{name}: escalation score saved for non-escalated essay {e}")
            if esc:
                lab = p["reuse_pipeline"] if mode == "reuse" else name
                v = get(e, lab, p["judge"])
                if v is None:
                    continue
                desc = f"{desc} | escalated ({mode}): {p['judge']}@{lab}={v}"
                score = v
            rows.append(dict(essay_id=e, pipeline=name, score=score, spread=spread,
                             escalated=int(esc), members=desc))
    if decisions:
        problems += decision_problems(cfg, ids, lookup, decisions)
    return rows, problems


# --------------------------------------------------------------------------- run state

def parse_ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def run_state(cfg: dict, run_id: str) -> dict:
    """Everything the progress and closing scripts need about a run (no reference scores)."""
    rdir, odir = ROOT / "results" / "runs" / run_id, ROOT / "outputs" / run_id
    scores = read_csv_rows(rdir / "scores.csv")
    usage = read_csv_rows(rdir / "usage.csv")
    log = [json.loads(l) for l in (rdir / "mcp_calls.jsonl").read_text().splitlines()] \
        if (rdir / "mcp_calls.jsonl").exists() else []
    ev_files = {f.stem for f in (odir / "evidence").glob("*.json")}
    ev_ts = {}
    for e in log:
        if e["tool"] == "save_evidence" and e["ok"] and e.get("essay_id"):
            ev_ts[e["essay_id"]] = max(ev_ts.get(e["essay_id"], e["ts"]), e["ts"])
    saved_usage, failed_usage = set(), Counter()
    extractor_saved = set()
    for u in usage:
        outcome = u.get("outcome", "saved")
        if outcome == "saved":
            saved_usage.add((u["essay_id"], u["pipeline"], u["agent"]))
            if u["agent"] == EXTRACTOR:
                extractor_saved.add(u["essay_id"])
        elif outcome == "failed":
            failed_usage[(u["essay_id"], u["pipeline"], u["agent"])] += 1
    return dict(
        lookup={(r["essay_id"], r["pipeline"], r["judge"]): int(r["score"]) for r in scores},
        score_ts={(r["essay_id"], r["pipeline"], r["judge"]): r["timestamp"] for r in scores},
        saved_usage=saved_usage, failed_usage=failed_usage, extractor_saved=extractor_saved,
        ev_files=ev_files, ev_ts=ev_ts, decisions=load_decisions(run_id), usage=usage,
        failed_extract=Counter(u["essay_id"] for u in usage
                               if u["agent"] == EXTRACTOR and u.get("outcome") == "failed"),
    )


def essay_status(cfg: dict, essay: str, st: dict) -> dict:
    """Per required item: done | saved, usage missing | failed attempt (n) | missing |
    decision pending. complete=True only if every item is done; completion_ts = latest save
    time of its scores and evidence (not of usage rows)."""
    req = sorted(required_rows(cfg, [essay], st["lookup"], st["decisions"]))
    items, times = [], []
    if any(uses_evidence(j) for _, _, j in req):
        if essay in st["ev_files"]:
            s = "done" if essay in st["extractor_saved"] else "saved, usage missing"
            if essay in st["ev_ts"]:
                times.append(st["ev_ts"][essay])
        else:
            n = st["failed_extract"][essay]
            s = f"failed attempt ({n})" if n else "missing"
        items.append((f"evidence/{EXTRACTOR}", s))
    for e, lab, j in req:
        if (e, lab, j) in st["lookup"]:
            s = "done" if (e, lab, j) in st["saved_usage"] else "saved, usage missing"
            times.append(st["score_ts"][(e, lab, j)])
        else:
            n = st["failed_usage"][(e, lab, j)]
            s = f"failed attempt ({n})" if n else "missing"
        items.append((f"{lab}/{j}", s))
    for name in escalate_pipelines(cfg, "run"):
        vals = base_values(cfg, name, essay, st["lookup"])
        if None not in vals and (essay, name) not in st["decisions"]:
            items.append((f"{name}/decision", "decision pending"))
    complete = bool(items) and all(s == "done" for _, s in items)
    return dict(items=items, complete=complete,
                completion_ts=max(times, key=parse_ts) if complete and times else None,
                started=any(s != "missing" for _, s in items))


# --------------------------------------------------------------------------- tables

def print_tables(rows: list[dict], cfg: dict) -> None:
    """Per-pipeline summaries only: no per-essay rows, no reference scores."""
    df = pd.DataFrame(rows)
    print("Score distribution per pipeline (counts):")
    print(df.groupby("pipeline", sort=False)["score"].value_counts().unstack(fill_value=0).to_string())
    for name, p in cfg["pipelines"].items():
        sub = df[df.pipeline == name]
        if p["type"] == "panel":
            print(f"{name} spread counts: {sub['spread'].astype(int).value_counts().sort_index().to_dict()}")
        if p["type"] == "escalate":
            print(f"{name} escalated: {int(sub['escalated'].astype(int).sum())} of {len(sub)}")


# --------------------------------------------------------------------------- self-test

def selftest(verbose: bool = True) -> list[tuple[str, bool]]:
    """Escalation rule test on SYNTHETIC TEST DATA declared in code; no model calls."""
    res = []

    def t(name, ok):
        res.append((name, bool(ok)))
        if verbose:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name}")

    base = {"focus_groups": {"g1": [], "g2": [], "g3": []},
            "judges": {"j-panel": "sonnet", "j-big": "opus"}}
    cfg_reuse = {**base, "pipelines": {
        "C1": {"type": "panel", "judge": "j-panel", "members": "focus_groups"},
        "BL": {"type": "single", "judge": "j-big"},
        "D": {"type": "escalate", "base": "C1", "if_spread_at_least": 2, "judge": "j-big",
              "mode": "reuse", "reuse_pipeline": "BL"}}}
    cfg_run = {**base, "pipelines": {
        "C1": {"type": "panel", "judge": "j-panel", "members": "focus_groups"},
        "D": {"type": "escalate", "base": "C1", "if_spread_at_least": 2, "judge": "j-big",
              "mode": "run"}}}
    t("synthetic configs are valid", not validate_pipelines(cfg_reuse) and not validate_pipelines(cfg_run))

    def c1(e, a, b, c):  # SYNTHETIC TEST DATA
        return {(e, "C1-g1", "j-panel"): a, (e, "C1-g2", "j-panel"): b, (e, "C1-g3", "j-panel"): c}

    lk = {**c1("TEST-1", 2, 3, 4), **c1("TEST-2", 3, 3, 4),
          ("TEST-1", "BL", "j-big"): 5, ("TEST-2", "BL", "j-big"): 5}
    rows, probs = aggregate(cfg_reuse, ["TEST-1", "TEST-2"], lk)
    d = {r["essay_id"]: r for r in rows if r["pipeline"] == "D"}
    t("reuse: C1 = 2,3,4 (spread 2) -> escalated, takes reuse score 5",
      not probs and d["TEST-1"]["escalated"] == 1 and d["TEST-1"]["score"] == 5)
    t("reuse: C1 = 3,3,4 (spread 1) -> not escalated, keeps median 3",
      d["TEST-2"]["escalated"] == 0 and d["TEST-2"]["score"] == 3)

    lk_run = {**c1("TEST-1", 2, 3, 4), **c1("TEST-2", 3, 3, 4), ("TEST-1", "D", "j-big"): 5}
    dec = {("TEST-1", "D"): {"decision": "yes"}, ("TEST-2", "D"): {"decision": "no"}}
    rows, probs = aggregate(cfg_run, ["TEST-1", "TEST-2"], lk_run, dec)
    d = {r["essay_id"]: r for r in rows if r["pipeline"] == "D"}
    t("run: decision yes + D row -> escalated score used; no -> median kept",
      not probs and d["TEST-1"]["score"] == 5 and d["TEST-2"]["score"] == 3)
    t("run: required rows include D only for the 'yes' essay",
      required_rows(cfg_run, ["TEST-1", "TEST-2"], lk_run, dec) >= {("TEST-1", "D", "j-big")}
      and ("TEST-2", "D", "j-big") not in required_rows(cfg_run, ["TEST-1", "TEST-2"], lk_run, dec))
    lk_missing = {k: v for k, v in lk_run.items() if k[1] != "D"}
    _, probs = aggregate(cfg_run, ["TEST-1", "TEST-2"], lk_missing, dec)
    t("run: missing D row on an escalated essay -> error", any("missing score" in p for p in probs))
    lk_extra = {**lk_run, ("TEST-2", "D", "j-big"): 4}
    _, probs = aggregate(cfg_run, ["TEST-1", "TEST-2"], lk_extra, dec)
    t("run: D row on a non-escalated essay -> error", any("non-escalated" in p for p in probs))
    _, probs = aggregate(cfg_run, ["TEST-1", "TEST-2"], lk_run, {("TEST-1", "D"): {"decision": "yes"}})
    t("run: missing decision -> error", any("no escalation decision" in p for p in probs))
    bad = {("TEST-1", "D"): {"decision": "yes"}, ("TEST-2", "D"): {"decision": "yes"}}
    t("run: decision contradicting the spread -> error (unless test_injected)",
      any("spread gives no" in p for p in decision_problems(cfg_run, ["TEST-2"], lk_run, bad))
      and not decision_problems(cfg_run, ["TEST-2"], lk_run,
                                {("TEST-2", "D"): {"decision": "yes", "test_injected": True}}))
    cfg_even = {"focus_groups": {"g1": [], "g2": []}, "judges": {"j-panel": "sonnet"},
                "pipelines": {"C": {"type": "panel", "judge": "j-panel", "members": "focus_groups"}}}
    rows, probs = aggregate(cfg_even, ["TEST-3"], {("TEST-3", "C-g1", "j-panel"): 2,
                                                   ("TEST-3", "C-g2", "j-panel"): 3})
    t("median_low of an even count is an integer on the scale (2, 3 -> 2)",
      not probs and rows[0]["score"] == 2 and isinstance(rows[0]["score"], int))
    if verbose:
        n_fail = sum(not ok for _, ok in res)
        print(f"Escalation rule self-test (SYNTHETIC TEST DATA): {len(res) - n_fail} passed, {n_fail} failed")
    return res


# --------------------------------------------------------------------------- main

def main(run_id: str, sample: str | None, tables: bool) -> None:
    cfg, cpath, sha = find_config(run_id)
    print(f"Config: {cpath.relative_to(ROOT)} (sha {sha[:12]}...)")
    errs = validate_pipelines(cfg)
    if errs:
        raise SystemExit("pipelines config invalid:\n  " + "\n  ".join(errs))
    ids, meta = load_sample(cfg, run_id, sha, sample)
    lookup_all = load_lookup(run_id)
    idset = set(ids)
    lookup = {k: v for k, v in lookup_all.items() if k[0] in idset}
    excluded = len(lookup_all) - len(lookup)
    print(f"Essays used: {len(ids)}" + (f" (final sample {meta['file']}, K={meta.get('K')})" if meta else "")
          + f"; judge score rows used: {len(lookup)}; excluded (essays outside the sample): {excluded}")
    if not ids or not lookup:
        raise SystemExit("run is empty; nothing written")
    rows, problems = aggregate(cfg, ids, lookup, load_decisions(run_id))
    if problems:
        print(f"{len(problems)} problems; pipeline scores NOT written:")
        for p in problems[:20]:
            print(f"  {p}")
        sys.exit(1)
    name = "pipeline_scores.csv" if meta is None else f"pipeline_scores__{Path(meta['file']).stem}.csv"
    out = ROOT / "results" / "runs" / run_id / name
    pd.DataFrame(rows, columns=OUT_COLUMNS).to_csv(out, index=False)
    df = pd.DataFrame(rows)
    print("Rows per pipeline (one per essay):")
    print(df.groupby("pipeline", sort=False).size().to_string())
    for n in escalate_pipelines(cfg):
        p = cfg["pipelines"][n]
        print(f"{n}: escalated {int(df.loc[df.pipeline == n, 'escalated'].sum())} of {len(ids)} essays "
              f"(base {p['base']} spread >= {p['if_spread_at_least']}, mode {p.get('mode', 'run')})")
    if tables:
        print_tables(rows, cfg)
    print(f"Written: {out.relative_to(ROOT)} ({len(rows)} rows)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id", nargs="?")
    ap.add_argument("--sample")
    ap.add_argument("--print-tables", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if all(ok for _, ok in selftest()) else 1)
    if not a.run_id:
        ap.error("run_id required")
    main(a.run_id, a.sample, a.print_tables)
