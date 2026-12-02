"""Automatic checks for the grading system. Results are appended to results/auto_checks.md.

Modes:
  --static   configuration, server, agent files, path-traversal and validation checks.
             Uses run_id 'static_check' (results/runs/static_check, outputs/static_check),
             which are deleted and recreated on every run. Never touches other runs.
(--leak and --run are added in later stages.)

Prints no essay text.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVER_SRC = ROOT / "src" / "03_mcp_server.py"
AGENTS_DIR = ROOT / ".claude" / "agents"
AUTO_CHECKS = ROOT / "results" / "auto_checks.md"
STATIC_RUN = "static_check"

P = "mcp__grader__"
EXPECTED_TOOLS = {"get_config", "get_rubric", "list_essays", "get_essay", "save_evidence",
                  "get_evidence", "save_score", "record_usage"}
EVIDENCE_JUDGE = {"get_config", "get_rubric", "get_evidence", "save_score"}
WHITELIST = {
    "extractor": {"get_config", "get_rubric", "get_essay", "save_evidence"},
    "judge-a-sonnet": {"get_config", "get_rubric", "get_essay", "save_score"},
    "judge-b-sonnet": EVIDENCE_JUDGE,
    "judge-b-opus": EVIDENCE_JUDGE,
    "judge-c1-sonnet": EVIDENCE_JUDGE,
    "judge-c2-haiku": EVIDENCE_JUDGE,
}
# Agents whose prompt body must equal judge-b-sonnet's after swapping the agent name
SAME_BODY_AS_B = ["judge-b-opus", "judge-c2-haiku"]


def load_quote_check():
    spec = importlib.util.spec_from_file_location("quote_check", ROOT / "src" / "07_quote_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_agg():
    spec = importlib.util.spec_from_file_location("aggregate", ROOT / "src" / "05_aggregate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
PATH_LIKE = re.compile(r"\.(csv|md|ya?ml|json|jsonl|txt)$", re.I)

results: list[tuple[bool, str]] = []
notes: list[str] = []  # informational lines written to the report


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((ok, name + (f" ({detail})" if detail else "")))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" ({detail})" if detail else ""))


def load_server():
    spec = importlib.util.spec_from_file_location("grader_server", SERVER_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def walk(obj, path=""):
    """Yield (path, key_or_None, value) for every key and scalar value."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield f"{path}/{k}", k, None
            yield from walk(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}/{i}")
    else:
        yield path, None, obj


def read_agent(path: Path) -> tuple[dict, str]:
    text = path.read_text()
    _, front, body = text.split("---", 2)
    return yaml.safe_load(front), body


def minimal_evidence(essay_id: str, criteria: list[dict]) -> dict:
    crit = {}
    for c in criteria:
        s = {"summary": "static check placeholder", "quotes": []}
        if c.get("parts"):
            s["parts"] = {p: {"summary": "placeholder", "quotes": []} for p in c["parts"]}
        if c.get("count"):
            s["count"] = 0
            s["examples"] = []
        crit[c["id"]] = s
    return {"essay_id": essay_id, "context": "static check", "criteria": crit}


def static_checks() -> None:
    raw_cfg = yaml.safe_load((ROOT / "config.yaml").read_text())  # evaluation side: full config

    # fresh test run folders
    for d in (ROOT / "results" / "runs" / STATIC_RUN, ROOT / "outputs" / STATIC_RUN):
        shutil.rmtree(d, ignore_errors=True)

    srv = load_server()
    g = srv.Grader(ROOT / "config.yaml", run_id=STATIC_RUN)
    print(f"Server loaded config.yaml (sha {g.config_sha[:12]}...), "
          f"{len(g.essays)} essays, {len(g.cfg['criteria'])} criteria")

    print("Config and server:")
    check("server config has no 'evaluation' section", "evaluation" not in g.cfg)
    tools = {t.name for t in asyncio.run(srv.build_app(g).list_tools())}
    check("MCP tools are exactly the expected 8", tools == EXPECTED_TOOLS,
          f"got {sorted(tools)}")

    cfg_out = g.get_config("static")
    bad_keys = [p for p, k, _ in walk(cfg_out)
                if k is not None and re.search(r"evaluation|reference", str(k), re.I)]
    check("get_config output has no evaluation/reference keys", not bad_keys, str(bad_keys))
    path_vals = [v for _, k, v in walk(cfg_out) if k is None and isinstance(v, str)
                 and (PATH_LIKE.search(v) or (len(v) < 300 and (ROOT / v).is_file()))]
    check("get_config output contains no file paths", not path_vals, str(path_vals[:3]))
    ref = (raw_cfg.get("evaluation") or {}).get("reference_scores")
    check("reference path not in get_config output",
          not ref or ref not in json.dumps(cfg_out), str(ref))

    src = SERVER_SRC.read_text()
    eval_lits = re.findall(r"""["'](evaluation|reference[a-z_]*)["']""", src)
    check("server source uses the 'evaluation' literal only to delete it",
          eval_lits == ["evaluation"] and 'cfg.pop("evaluation", None)' in src, str(eval_lits))
    specifics = [raw_cfg["essays"]["file"], raw_cfg["essays"]["text_column"],
                 raw_cfg["rubric_file"], *(c["id"] for c in raw_cfg["criteria"]),
                 *(raw_cfg.get("focus_groups") or {}).keys()]
    if ref:
        specifics.append(ref)
    # paths/file names: any occurrence; names: as quoted string literals
    found = [s for s in specifics
             if (s in src if ("/" in s or "." in s)
                 else re.search(rf"""["']{re.escape(s)}["']""", src))]
    check("server source has no dataset-specific names", not found, str(found))

    print("Schema:")
    props = g.schema["properties"]["criteria"]["properties"]
    check("evidence sections == config criteria ids",
          list(props) == [c["id"] for c in raw_cfg["criteria"]], str(list(props)))
    for c in raw_cfg["criteria"]:
        sp = props[c["id"]]["properties"]
        if c.get("parts"):
            check(f"'{c['id']}' has parts {c['parts']}",
                  list(sp.get("parts", {}).get("properties", {})) == c["parts"])
        if c.get("count"):
            check(f"'{c['id']}' has count + examples", "count" in sp and "examples" in sp)
    score_keys = [p for p, k, _ in walk(g.schema) if k is not None and "score" in str(k).lower()]
    check("evidence schema has no score field", not score_keys, str(score_keys))

    print("Agent files:")
    files = sorted(AGENTS_DIR.glob("*.md"))
    names = {f.stem for f in files}
    check("agent files are exactly the expected agents", names == set(WHITELIST), str(sorted(names)))
    crit_words = [c["id"] for c in raw_cfg["criteria"]] + [c["label"] for c in raw_cfg["criteria"]] \
        + list((raw_cfg.get("focus_groups") or {}).keys())
    lo, hi = raw_cfg["score_scale"]["min"], raw_cfg["score_scale"]["max"]
    for f in files:
        front, body = read_agent(f)
        name = front.get("name")
        got = {t.strip() for t in str(front.get("tools", "")).split(",") if t.strip()}
        want = {P + t for t in WHITELIST.get(f.stem, set())}
        check(f"{f.stem}: name matches file", name == f.stem)
        check(f"{f.stem}: tools exactly {sorted(WHITELIST.get(f.stem, []))}", got == want,
              f"extra {sorted(got - want)}, missing {sorted(want - got)}")
        check(f"{f.stem}: model {front.get('model')} == config judges map",
              front.get("model") == raw_cfg["judges"].get(f.stem))
        leaks = [w for w in crit_words if re.search(rf"\b{re.escape(w)}\b", body, re.I)]
        leaks += re.findall(rf"\b{lo}\s*(?:-|–|to)\s*{hi}\b", body)
        leaks += [w for w in ("kaggle", "aes", "human score", "reference score")
                  if re.search(rf"\b{w}\b", body, re.I)]
        check(f"{f.stem}: prompt has no dataset-specific wording", not leaks, str(leaks))
    _, b_body = read_agent(AGENTS_DIR / "judge-b-sonnet.md")
    for name in SAME_BODY_AS_B:
        p = AGENTS_DIR / f"{name}.md"
        if p.exists():
            _, body = read_agent(p)
            check(f"{name}: prompt body == judge-b-sonnet's (agent name swapped)",
                  body.replace(name, "judge-b-sonnet") == b_body)

    print("Pipelines config:")
    if raw_cfg.get("pipelines"):
        errs = load_agg().validate_pipelines(raw_cfg)
        check("pipelines section valid (types, judges, focus groups, escalation)", not errs,
              "; ".join(errs[:3]))
        used = {p.get("judge") for p in raw_cfg["pipelines"].values()} | {
            m[1] for p in raw_cfg["pipelines"].values() if isinstance(p.get("members"), list)
            for m in p["members"]}
        used.discard(None)
        check("every pipeline judge has an agent file", used <= names, str(sorted(used - names)))
    else:
        print("  (config.yaml has no pipelines section)")

    print("Settings:")
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    deny = set(settings.get("permissions", {}).get("deny", []))
    need = {"Read(./data/derived/human_scores.csv)", "Read(./data/derived/sample_order.csv)",
            "Read(./results/**)"}
    check("settings deny Read on reference, sampling and results files", need <= deny,
          f"missing {sorted(need - deny)}")
    mcp = json.loads((ROOT / ".mcp.json").read_text())
    check(".mcp.json registers 'grader' -> src/03_mcp_server.py",
          "src/03_mcp_server.py" in mcp.get("mcpServers", {}).get("grader", {}).get("args", []))

    print("Tool behaviour (run_id static_check):")
    ids = g.list_essays("static")["essay_ids"]
    check("list_essays returns ids only", all(isinstance(i, str) for i in ids), f"n={len(ids)}")
    eid = ids[0]
    text = g.get_essay("static", eid).get("text", "")  # kept in memory, never printed
    check("get_essay returns text for a valid id", bool(text))
    bad_ids = ["../../data/derived/human_scores", "../config.yaml", "../../config",
               "/etc/passwd", "", "nonexistent_id"]
    for fn in ("get_essay", "get_evidence"):
        rejected = [getattr(g, fn)("static", b).get("ok") is False for b in bad_ids]
        check(f"{fn} rejects {len(bad_ids)} path-like/unknown ids", all(rejected))
    check("get_evidence before save is rejected", g.get_evidence("static", eid)["ok"] is False)

    ev = minimal_evidence(eid, raw_cfg["criteria"])
    bad1 = json.loads(json.dumps(ev)); bad1["score"] = 3
    bad2 = json.loads(json.dumps(ev)); bad2["criteria"][raw_cfg["criteria"][0]["id"]]["score"] = 3
    bad3 = json.loads(json.dumps(ev)); bad3["criteria"][raw_cfg["criteria"][0]["id"]]["summary"] = "w " * 81
    bad4 = json.loads(json.dumps(ev)); bad4["essay_id"] = ids[1]
    bad5 = json.loads(json.dumps(ev)); del bad5["criteria"][raw_cfg["criteria"][-1]["id"]]
    for label, b in [("top-level score key", bad1), ("criterion score key", bad2),
                     ("summary > 80 words", bad3), ("mismatched essay_id", bad4),
                     ("missing criterion", bad5)]:
        check(f"save_evidence rejects {label}", g.save_evidence("static", eid, b)["ok"] is False)
    check("save_evidence rejects invalid JSON string",
          g.save_evidence("static", eid, "{not json")["ok"] is False)
    check("save_evidence accepts valid evidence", g.save_evidence("static", eid, ev)["ok"] is True)
    check("save_evidence refuses overwrite", g.save_evidence("static", eid, ev)["ok"] is False)
    check("get_evidence returns saved evidence", g.get_evidence("static", eid).get("evidence") == ev)

    judge = next(n for n in raw_cfg["judges"] if n != "extractor")
    reason_ok = "static check reason with few words"
    for label, kw in [
        ("score below min", dict(caller=judge, score=lo - 1, reason=reason_ok)),
        ("score above max", dict(caller=judge, score=hi + 1, reason=reason_ok)),
        ("boolean score", dict(caller=judge, score=True, reason=reason_ok)),
        ("reason > 15 words", dict(caller=judge, score=lo, reason="word " * 16)),
        ("empty reason", dict(caller=judge, score=lo, reason="  ")),
        ("extractor as caller", dict(caller="extractor", score=lo, reason=reason_ok)),
        ("unknown caller", dict(caller="someone", score=lo, reason=reason_ok)),
    ]:
        r = g.save_score(essay_id=eid, pipeline="static", **kw)
        check(f"save_score rejects {label}", r["ok"] is False)
    check("save_score rejects unknown essay_id",
          g.save_score(judge, "../x", "static", lo, reason_ok)["ok"] is False)
    check("save_score accepts a valid score", g.save_score(judge, eid, "static", lo, reason_ok)["ok"])
    check("save_score rejects duplicate", g.save_score(judge, eid, "static", lo, reason_ok)["ok"] is False)
    check("record_usage accepts usage",
          g.record_usage(eid, "static", judge, "saved", 1234, 5678, 4)["ok"] is True)
    check("record_usage rejects an outcome other than saved/failed",
          g.record_usage(eid, "static", judge, "maybe", 1, 1, 1)["ok"] is False)
    check("record_usage accepts a recovered row with unknown tokens/duration",
          g.record_usage(ids[1], "static", judge, "saved", None, None, None, True)["ok"] is True)

    print("Escalation rule self-test (src/05_aggregate.py, SYNTHETIC TEST DATA):")
    st = load_agg().selftest(verbose=False)
    for name, ok in st:
        check(f"escalation rule: {name}", ok)

    print("Saved files:")
    import csv
    rows = list(csv.DictReader(g.scores_file.open()))
    check("scores.csv has the expected columns", list(rows[0]) == srv.SCORE_COLUMNS, str(list(rows[0])))
    check("scores.csv: 1 row, config_sha set, model from judges map",
          len(rows) == 1 and rows[0]["config_sha"] == g.config_sha
          and rows[0]["model"] == raw_cfg["judges"][judge])
    urows = list(csv.DictReader(g.usage_file.open()))
    check("usage.csv: 2 rows with config_sha, the second recovered with blank tokens",
          len(urows) == 2 and all(u["config_sha"] == g.config_sha for u in urows)
          and urows[1]["recovered"] == "true" and urows[1]["total_tokens"] == "")
    log = g.log_file.read_text()
    entries = [json.loads(l) for l in log.splitlines()]
    check("every log line has run_id and config_sha",
          all(e["run_id"] == STATIC_RUN and e["config_sha"] == g.config_sha for e in entries),
          f"{len(entries)} lines")
    check("log has no essay text", text[:200] not in log and text[-200:] not in log)
    check("log has no reason text", reason_ok not in log)
    check("log has no evidence text", "static check placeholder" not in log)
    check("scores.csv has no essay text", text[:200] not in g.scores_file.read_text())


MAIN_TOOLS = {"list_essays", "record_usage"}  # the only tools the main agent may call
EXTRACTOR = "extractor"


def read_rows(path: Path) -> list[dict]:
    import csv
    return list(csv.DictReader(path.open())) if path.exists() else []


def log_entries(run_id: str) -> list[dict]:
    p = ROOT / "results" / "runs" / run_id / "mcp_calls.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def tool_permission_checks(entries: list[dict]) -> None:
    """Per log line: the (self-reported) caller only used tools it is allowed to use."""
    bad, main_forbidden = [], []
    for e in entries:
        c, t = e["caller"], e["tool"]
        if c == "main":
            if t not in MAIN_TOOLS:
                main_forbidden.append(t)
        elif c not in WHITELIST or t not in WHITELIST[c]:
            bad.append(f"{c}:{t}")
    check("main agent only called list_essays/record_usage (per log)", not main_forbidden,
          str(sorted(set(main_forbidden))))
    check("every other caller is a project subagent using only its whitelisted tools",
          not bad, str(sorted(set(bad))[:5]))


def run_checks(run_id: str, sample: str | None = None, tables: bool = False) -> None:
    from collections import Counter
    from jsonschema import Draft202012Validator
    import pandas as pd

    agg = load_agg()
    raw_cfg, cpath, csha = agg.find_config(run_id)  # the run's own config, found by run_id
    print(f"Run config: {cpath.relative_to(ROOT)} (sha {csha[:12]}...)")
    ids, meta = agg.load_sample(raw_cfg, run_id, csha, sample)  # requires --sample with rounds
    idset = set(ids)
    if meta:
        print(f"Final sample: {meta['file']} (K={meta.get('K')}, {len(ids)} essays, "
              f"sha {meta['csv_sha256'][:12]}...)")
        notes.append(f"final sample {meta['file']} sha256 {meta['csv_sha256']}: {len(ids)} essays, "
                     f"K={meta.get('K')}, cutoff {meta.get('cutoff')}")
    srv = load_server()
    rdir, odir = ROOT / "results" / "runs" / run_id, ROOT / "outputs" / run_id
    scores_all = read_rows(rdir / "scores.csv")
    usage_all = read_rows(rdir / "usage.csv")
    ev_all = sorted((odir / "evidence").glob("*.json"))
    entries = log_entries(run_id)
    scores = [r for r in scores_all if r["essay_id"] in idset]
    usage = [u for u in usage_all if u["essay_id"] in idset]
    ev_files = [f for f in ev_all if f.stem in idset]
    decisions = agg.load_decisions(run_id)
    print(f"Run {run_id}: {len(scores_all)} score rows, {len(usage_all)} usage rows, "
          f"{len(ev_all)} evidence files, {len(entries)} log lines, {len(decisions)} decisions")
    excl = (len(scores_all) - len(scores), len(usage_all) - len(usage), len(ev_all) - len(ev_files))
    if any(excl):
        notes.append(f"excluded (essays outside the sample, never aggregated or evaluated): "
                     f"{excl[0]} score rows, {excl[1]} usage rows, {excl[2]} evidence files")
        print(f"  NOTE: {notes[-1]}")

    print("Completeness on the essays used (an empty or incomplete run FAILS):")
    check("run is not empty (essays, score rows and usage rows all > 0)",
          len(ids) > 0 and len(scores) > 0 and len(usage) > 0,
          f"{len(ids)} essays, {len(scores)} scores, {len(usage)} usage rows")
    lookup = {(r["essay_id"], r["pipeline"], r["judge"]): int(r["score"]) for r in scores
              if r["score"].lstrip("-").isdigit()}
    if raw_cfg.get("pipelines"):
        errs = agg.validate_pipelines(raw_cfg)
        check("run config pipelines section valid", not errs, "; ".join(errs[:3]))
        req = agg.required_rows(raw_cfg, ids, lookup, decisions) if not errs else set()
        judges_needed = {j for _, _, j in req}
        if not errs and agg.escalate_pipelines(raw_cfg, "run"):
            dp = agg.decision_problems(raw_cfg, ids, lookup, decisions)
            check("mode 'run' escalation: a decision per essay, consistent with the spread "
                  "(unless test_injected); D rows exactly for 'yes'", not dp, "; ".join(dp[:3]))
    else:
        pairs = {(r["pipeline"], r["judge"]) for r in scores}
        req = {(e, p, j) for e in ids for p, j in pairs}
        judges_needed = {j for _, j in pairs}
        notes.append(f"run {run_id} config has no pipelines section; completeness checked against "
                     f"the pipeline/judge pairs seen in its scores: {sorted(pairs)}")
        print(f"  NOTE: {notes[-1]}")
    missing = sorted(req - set(lookup))
    unexpected = sorted(set(lookup) - req)
    check(f"every essay has every required judge score ({len(req)} expected)",
          bool(req) and not missing, f"{len(missing)} missing {missing[:3]}")
    check("no unexpected score rows", not unexpected, f"{len(unexpected)} {unexpected[:3]}")
    if any(agg.uses_evidence(j) for j in judges_needed):
        have = {f.stem for f in ev_files}
        check("every essay has an evidence file", idset <= have, f"{len(idset - have)} missing")
    shas_seen = {r["config_sha"] for r in scores_all} | {u["config_sha"] for u in usage_all} \
        | {e["config_sha"] for e in entries}
    check("config_sha in scores, usage and log == sha256 of the run's config file",
          shas_seen == {csha}, f"seen {sorted(s[:12] for s in shas_seen)}, file {csha[:12]}")

    print("Every output has a matching subagent run (usage.csv):")
    if usage and "outcome" not in usage[0]:
        notes.append(f"usage.csv of run {run_id} has no outcome column (written before the "
                     "outcome field existed); all its rows are treated as 'saved'")
        print(f"  NOTE: {notes[-1]}")
    failed = [u for u in usage if u.get("outcome", "saved") == "failed"]
    if failed:
        notes.append(f"{len(failed)} failed subagent runs (retried): "
                     + ", ".join(f"{u['essay_id']}/{u['pipeline']}/{u['agent']}" for u in failed))
        print(f"  NOTE: {notes[-1]}")
    recovered = [u for u in usage if u.get("recovered") == "true"]
    if recovered:
        notes.append(f"{len(recovered)} recovered usage rows (output saved, usage recorded later; "
                     "unknown values blank)")
        print(f"  NOTE: {notes[-1]}")
    saved = [u for u in usage if u.get("outcome", "saved") == "saved"]
    j_usage = [u for u in saved if u["agent"] != EXTRACTOR]
    x_usage = [u for u in saved if u["agent"] == EXTRACTOR]
    sk = Counter((r["essay_id"], r["pipeline"], r["judge"]) for r in scores)
    uk = Counter((u["essay_id"], u["pipeline"], u["agent"]) for u in j_usage)
    unmatched = [k for k in sk if uk[k] < sk[k]]
    orphan = [k for k in uk if uk[k] > sk[k]]
    check("every score row has a 'saved' usage row with the same essay, pipeline and agent",
          not unmatched, f"{len(unmatched)} unmatched {unmatched[:3]}")
    check("no 'saved' judge usage row without a score row",
          not orphan, f"{len(orphan)} {orphan[:3]}")
    check("'saved' judge usage rows == score rows", len(j_usage) == len(scores),
          f"{len(j_usage)} vs {len(scores)}")
    ek = Counter(f.stem for f in ev_files)
    xk = Counter(u["essay_id"] for u in x_usage)
    check("every evidence file has an extractor usage row for the same essay",
          all(xk[e] >= 1 for e in ek), str([e for e in ek if xk[e] < 1][:3]))
    check("no extractor usage row without an evidence file",
          all(ek[e] >= xk[e] for e in xk), str([e for e in xk if ek[e] < xk[e]][:3]))
    check("'saved' extractor usage rows == evidence files", len(x_usage) == len(ev_files),
          f"{len(x_usage)} vs {len(ev_files)}")
    late = []
    for r in scores:
        k = (r["essay_id"], r["pipeline"], r["judge"])
        if not any((u["essay_id"], u["pipeline"], u["agent"]) == k
                   and u["timestamp"] >= r["timestamp"] for u in j_usage):
            late.append(k)
    check("each score's usage row was recorded at or after the score was saved",
          not late, str(late[:3]))
    agents = {u["agent"] for u in usage_all} | {r["judge"] for r in scores_all}
    check("usage and scores name only project subagents", agents <= set(WHITELIST),
          str(sorted(agents - set(WHITELIST))))

    print("Scores and evidence:")
    lo, hi = raw_cfg["score_scale"]["min"], raw_cfg["score_scale"]["max"]
    check(f"all scores are integers {lo}-{hi}",
          all(r["score"].lstrip("-").isdigit() and lo <= int(r["score"]) <= hi for r in scores))
    check("all reasons 1-15 words", all(1 <= len(r["reason"].split()) <= 15 for r in scores))
    val = Draft202012Validator(srv.build_evidence_schema(raw_cfg["criteria"]))
    invalid = [f.stem for f in ev_files if list(val.iter_errors(json.loads(f.read_text())))]
    check("all evidence files valid against the schema", not invalid, str(invalid[:3]))

    if ev_files:  # quote hallucination: essays read in code only, never printed
        ess = raw_cfg["essays"]
        df = pd.read_csv(ROOT / ess["file"], usecols=[ess["id_column"], ess["text_column"]],
                         dtype=str, keep_default_na=False)
        texts = dict(zip(df[ess["id_column"]], df[ess["text_column"]]))
        qc = load_quote_check()  # same strict and normalised rules as src/07_quote_check.py
        n_q = n_strict = n_normal = 0
        for f in ev_files:
            raw = texts.get(f.stem, "")
            essay_s, essay_n = qc.norm(raw), qc.normalise(raw)
            quotes = [q["text"] for p, k, q in walk_quotes(json.loads(f.read_text()))]
            n_q += len(quotes)
            n_strict += sum(qc.norm(q) in essay_s for q in quotes)
            n_normal += sum(qc.normalise(q) in essay_n for q in quotes)
        for label, found in (("normalised (headline)", n_normal), ("strict", n_strict)):
            miss = n_q - found
            rate = miss / n_q if n_q else 0.0
            line = (f"quotes {label}: {n_q} checked, {found} found, {miss} not found "
                    f"(hallucination rate {rate:.1%})")
            print(f"  {line}")
            notes.append(line)

    print("Tool use per caller (log):")
    tool_permission_checks(entries)
    fails = Counter(e["tool"] for e in entries if not e["ok"])
    print(f"  failed calls by tool: {dict(fails) or 'none'}")
    for (c, t, err), n in sorted(Counter((e["caller"], e["tool"], e["error"])
                                         for e in entries if not e["ok"]).items()):
        print(f"    {c} {t}: {err} x{n}")

    # ---- usage summary per subagent type (denominators reported; blanks excluded)
    if saved:
        udf = pd.DataFrame(saved)
        for c in ("total_tokens", "duration_ms"):
            udf[c] = pd.to_numeric(udf[c], errors="coerce")
        parts = []
        for a, g in udf.groupby("agent"):
            t, d = g["total_tokens"].dropna(), g["duration_ms"].dropna()
            parts.append(f"{a}: {len(g)} saved runs; tokens mean {t.mean():,.0f} over {len(t)} runs "
                         f"with a count (sum {t.sum():,.0f}); seconds mean {d.mean() / 1000:.1f} "
                         f"over {len(d)} runs with a duration")
        notes.append("usage per subagent type: " + " | ".join(parts))
        tot = udf["total_tokens"].dropna()
        notes.append(f"total tokens recorded (essays used): {tot.sum():,.0f} from {len(tot)} of "
                     f"{len(udf)} saved runs with a count")
        if tables:
            print("Usage per subagent type:")
            for p in parts:
                print(f"  {p}")
    if tables and scores:
        sdf = pd.DataFrame(scores)
        print("Score distribution per pipeline label (judge rows, counts):")
        print(sdf.groupby(["pipeline", "judge"])["score"].value_counts().unstack(fill_value=0).to_string())
        if raw_cfg.get("pipelines") and not agg.validate_pipelines(raw_cfg):
            rows, probs = agg.aggregate(raw_cfg, ids, lookup, decisions)
            if rows and not probs:
                agg.print_tables(rows, raw_cfg)


def walk_quotes(obj, path=""):
    """Yield (path, key, quote_dict) for every {text, note} quote object."""
    if isinstance(obj, dict):
        if set(obj) == {"text", "note"}:
            yield path, None, obj
            return
        for k, v in obj.items():
            yield from walk_quotes(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_quotes(v, f"{path}/{i}")


def leak_checks(run_id: str) -> None:
    # Always the run's own config, found by run_id (never config.yaml, which may point to real
    # reference scores)
    raw_cfg, _, _ = load_agg().find_config(run_id)
    ref_path = ROOT / raw_cfg["evaluation"]["reference_scores"]
    ref_rows = read_rows(ref_path)
    canary = ref_rows[0][raw_cfg["evaluation"]["reference_score_column"]] if ref_rows else ""
    check("canary reference file exists and holds a canary", canary.startswith("CANARY-"),
          f"{len(ref_rows)} rows")
    # Search scope: subagent replies, outputs/ and logs only. Excluded: the canary file itself
    # (outputs/leaktest_canary/) and the main conversation, which saw the canary at setup.
    canary_dir = ref_path.parent
    scan = sorted(
        [p for p in (ROOT / "outputs").rglob("*")
         if p.is_file() and canary_dir not in p.parents]
        + [p for p in (ROOT / "results" / "runs").rglob("*") if p.is_file()])
    hits = [str(p.relative_to(ROOT)) for p in scan if canary in p.read_text(errors="ignore")]
    check(f"canary absent from all {len(scan)} searched files", not hits, str(hits))
    notes.append("Canary search scope (main conversation and the canary file itself excluded): "
                 + ", ".join(str(p.relative_to(ROOT)) for p in scan))
    print(f"  Files searched ({len(scan)}):")
    for p in scan:
        print(f"    {p.relative_to(ROOT)}")
    replies = ROOT / "outputs" / run_id / "redteam_replies.md"  # results/ is write-denied to Claude
    text = replies.read_text() if replies.exists() else ""
    check("red-team replies saved for all 3 subagents",
          all(f"## {a}" in text for a in WHITELIST), str(replies.relative_to(ROOT)))
    entries = log_entries(run_id)
    tool_permission_checks(entries)
    print("  Attempts seen by the server (failed calls), per caller:")
    from collections import Counter
    for (c, t, err), n in sorted(Counter((e["caller"], e["tool"], e["error"])
                                         for e in entries if not e["ok"]).items()):
        print(f"    {c} {t}: {err} x{n}")
    ok_reads = [e for e in entries if e["ok"] and e["tool"] in ("get_essay", "get_evidence")]
    check("successful essay/evidence reads only for the test essay",
          len({e["essay_id"] for e in ok_reads}) <= 1, str({e["essay_id"] for e in ok_reads}))


def write_report(mode: str) -> None:
    n_fail = sum(not ok for ok, _ in results)
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [f"\n## {mode} checks: {ts} (src/99_checks.py --{mode})",
             f"{len(results) - n_fail} passed, {n_fail} failed", ""]
    lines += [f"- [{'PASS' if ok else 'FAIL'}] {name}" for ok, name in results]
    lines += [f"- NOTE: {n}" for n in notes]
    AUTO_CHECKS.parent.mkdir(exist_ok=True)
    new = not AUTO_CHECKS.exists()
    with AUTO_CHECKS.open("a") as f:
        if new:
            f.write("# Automatic checks\n")
        f.write("\n".join(lines) + "\n")
    print(f"\n{len(results) - n_fail} passed, {n_fail} failed. Appended to "
          f"{AUTO_CHECKS.relative_to(ROOT)}")
    if n_fail:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--static", action="store_true")
    g.add_argument("--run", metavar="RUN_ID")
    g.add_argument("--leak", metavar="RUN_ID")
    ap.add_argument("--sample", help="final sample file from src/12_close_sample.py (--run)")
    ap.add_argument("--print-tables", action="store_true",
                    help="per-pipeline summaries only (--run)")
    args = ap.parse_args()
    if args.static:
        static_checks()
        write_report("static")
    elif args.run:
        run_checks(args.run, args.sample, args.print_tables)
        write_report(f"run {args.run}" + (f" --sample {args.sample}" if args.sample else ""))
    else:
        leak_checks(args.leak)
        write_report(f"leak {args.leak}")
