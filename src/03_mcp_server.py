"""Grading MCP server. Generic: everything dataset-specific comes from config.yaml.

Started by Claude Code through .mcp.json (stdio). Subagents reach essays, evidence and
the rubric only through these tools.

Safety:
- The config's `evaluation` section (reference scores) is deleted on load, before
  anything else reads the config. No tool takes or returns a file path.
- Essays are read with the id and text columns only.
- Essay ids are validated against the essays file, so path-like ids are rejected.
- No tool returns scores; scores.csv is written append-only and never read back.
- Logs hold no essay text, evidence text or reasons (only hashes and lengths).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.yaml"

NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
MODELS = {"haiku", "sonnet", "opus"}
EXTRACTOR_NAME = "extractor"  # system role, not dataset-specific

SUMMARY_MAX_WORDS = 80
CONTEXT_MAX_WORDS = 60
QUOTES_MAX = 5
PART_QUOTES_MAX = 3
EXAMPLES_MAX = 8
QUOTE_MAX_CHARS = 300
NOTE_MAX_CHARS = 200
REASON_MAX_WORDS = 15

SCORE_COLUMNS = ["essay_id", "pipeline", "judge", "model", "score", "reason",
                 "tokens", "time_s", "timestamp", "config_sha"]
USAGE_COLUMNS = ["essay_id", "pipeline", "agent", "outcome", "recovered", "total_tokens",
                 "duration_ms", "tool_uses", "timestamp", "config_sha"]
OUTCOMES = {"saved", "failed"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _words(s: str) -> int:
    return len(s.split())


# --------------------------------------------------------------------------- config

def load_config(path: Path) -> tuple[dict[str, Any], str]:
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    cfg = yaml.safe_load(raw)
    if not isinstance(cfg, dict):
        raise ValueError("config must be a mapping")
    cfg.pop("evaluation", None)  # reference scores: evaluation scripts only
    validate_config(cfg)
    return cfg, sha


def validate_config(cfg: dict[str, Any]) -> None:
    def need(cond: bool, msg: str) -> None:
        if not cond:
            raise ValueError(f"config: {msg}")

    need(isinstance(cfg.get("run_id"), str) and NAME_RE.match(cfg["run_id"]) is not None,
         "run_id must match [A-Za-z0-9_-]")
    ess = cfg.get("essays", {})
    for k in ("file", "id_column", "text_column"):
        need(isinstance(ess.get(k), str) and ess[k], f"essays.{k} missing")
    need(isinstance(cfg.get("rubric_file"), str), "rubric_file missing")
    sc = cfg.get("score_scale", {})
    need(isinstance(sc.get("min"), int) and isinstance(sc.get("max"), int)
         and sc["min"] < sc["max"], "score_scale needs integer min < max")

    crits = cfg.get("criteria")
    need(isinstance(crits, list) and crits, "criteria must be a non-empty list")
    ids = []
    for c in crits:
        cid = c.get("id")
        need(isinstance(cid, str) and NAME_RE.match(cid) is not None, f"bad criterion id {cid!r}")
        need("score" not in cid.lower(), f"criterion id may not contain 'score': {cid}")
        need(isinstance(c.get("label"), str) and isinstance(c.get("description"), str),
             f"criterion {cid} needs label and description")
        for p in c.get("parts", []) or []:
            need(isinstance(p, str) and NAME_RE.match(p) is not None
                 and "score" not in p.lower(), f"bad part {p!r} in {cid}")
        need(isinstance(c.get("count", False), bool), f"criterion {cid}: count must be true/false")
        ids.append(cid)
    need(len(ids) == len(set(ids)), "criterion ids must be unique")

    for g, members in (cfg.get("focus_groups") or {}).items():
        need(NAME_RE.match(str(g)) is not None, f"bad focus group name {g!r}")
        need(isinstance(members, list) and all(m in ids for m in members),
             f"focus group {g} lists unknown criteria")

    judges = cfg.get("judges")
    need(isinstance(judges, dict) and judges, "judges map missing")
    for name, model in judges.items():
        need(NAME_RE.match(str(name)) is not None, f"bad judge name {name!r}")
        need(model in MODELS, f"judge {name}: model must be one of {sorted(MODELS)}")


# --------------------------------------------------------------------------- schema

def build_evidence_schema(criteria: list[dict[str, Any]]) -> dict[str, Any]:
    quote = {
        "type": "object",
        "properties": {
            "text": {"type": "string", "minLength": 1, "maxLength": QUOTE_MAX_CHARS,
                     "description": "copied exactly from the essay"},
            "note": {"type": "string", "maxLength": NOTE_MAX_CHARS},
        },
        "required": ["text", "note"],
        "additionalProperties": False,
    }

    def section(max_quotes: int, description: str) -> dict[str, Any]:
        return {
            "type": "object",
            "description": description,
            "properties": {
                "summary": {"type": "string", "minLength": 1,
                            "description": f"factual description, at most {SUMMARY_MAX_WORDS} words"},
                "quotes": {"type": "array", "items": quote, "maxItems": max_quotes},
            },
            "required": ["summary", "quotes"],
            "additionalProperties": False,
        }

    props: dict[str, Any] = {}
    for c in criteria:
        s = section(QUOTES_MAX, f"{c['label']}: {c['description']}")
        parts = c.get("parts") or []
        if parts:
            s["properties"]["parts"] = {
                "type": "object",
                "properties": {p: section(PART_QUOTES_MAX, p.replace("_", " ")) for p in parts},
                "required": list(parts),
                "additionalProperties": False,
            }
            s["required"].append("parts")
        if c.get("count"):
            s["properties"]["count"] = {"type": "integer", "minimum": 0,
                                        "description": "number of instances found"}
            s["properties"]["examples"] = {"type": "array", "items": quote,
                                           "maxItems": EXAMPLES_MAX}
            s["required"] += ["count", "examples"]
        props[c["id"]] = s

    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "properties": {
            "essay_id": {"type": "string"},
            "context": {"type": "string",
                        "description": "anything the rubric says a scorer needs to decide how "
                                       f"to apply it; at most {CONTEXT_MAX_WORDS} words"},
            "criteria": {
                "type": "object",
                "properties": props,
                "required": [c["id"] for c in criteria],
                "additionalProperties": False,
            },
        },
        "required": ["essay_id", "context", "criteria"],
        "additionalProperties": False,
    }


def _keys_containing(obj: Any, word: str, path: str = "") -> list[str]:
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}/{k}"
            if word in str(k).lower():
                hits.append(p)
            hits += _keys_containing(v, word, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += _keys_containing(v, word, f"{path}/{i}")
    return hits


def _summary_word_errors(evidence: dict[str, Any]) -> list[str]:
    errs = []
    if _words(evidence.get("context", "")) > CONTEXT_MAX_WORDS:
        errs.append(f"/context: more than {CONTEXT_MAX_WORDS} words")
    for cid, sec in (evidence.get("criteria") or {}).items():
        if _words(sec.get("summary", "")) > SUMMARY_MAX_WORDS:
            errs.append(f"/criteria/{cid}/summary: more than {SUMMARY_MAX_WORDS} words")
        for pid, psec in (sec.get("parts") or {}).items():
            if _words(psec.get("summary", "")) > SUMMARY_MAX_WORDS:
                errs.append(f"/criteria/{cid}/parts/{pid}/summary: more than "
                            f"{SUMMARY_MAX_WORDS} words")
    return errs


# --------------------------------------------------------------------------- grader

class Grader:
    """All tool logic; the MCP layer below only forwards to these methods."""

    def __init__(self, config_path: Path = CONFIG_PATH, run_id: str | None = None):
        self.cfg, self.config_sha = load_config(config_path)
        if run_id is not None:  # used by src/99_checks.py to keep test output separate
            if not NAME_RE.match(run_id):
                raise ValueError("bad run_id override")
            self.cfg["run_id"] = run_id
        self.run_id: str = self.cfg["run_id"]

        self.rubric_text = (ROOT / self.cfg["rubric_file"]).read_text()
        ess = self.cfg["essays"]
        df = pd.read_csv(ROOT / ess["file"], usecols=[ess["id_column"], ess["text_column"]],
                         dtype=str, keep_default_na=False)
        ids = df[ess["id_column"]].tolist()
        if len(ids) != len(set(ids)):
            raise ValueError("essay ids are not unique")
        bad = [i for i in ids if not NAME_RE.match(i)]
        if bad:
            raise ValueError(f"{len(bad)} essay ids do not match [A-Za-z0-9_-]{{1,64}}")
        self.essays: dict[str, str] = dict(zip(ids, df[ess["text_column"]]))

        self.schema = build_evidence_schema(self.cfg["criteria"])
        self.validator = Draft202012Validator(self.schema)

        self.out_dir = ROOT / "outputs" / self.run_id
        self.evidence_dir = self.out_dir / "evidence"
        self.keys_file = self.out_dir / "saved_score_keys.txt"
        self.results_dir = ROOT / "results" / "runs" / self.run_id
        self.log_file = self.results_dir / "mcp_calls.jsonl"
        self.scores_file = self.results_dir / "scores.csv"
        self.usage_file = self.results_dir / "usage.csv"
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        self.lock = threading.Lock()
        self.first_read: dict[tuple[str, str], float] = {}
        self.saved_keys: set[str] = (set(self.keys_file.read_text().split())
                                     if self.keys_file.exists() else set())

    # ---- helpers
    def _log(self, tool: str, caller: Any, t0: float, ok: bool, error: str | None = None,
             essay_id: Any = None, pipeline: Any = None, payload: str | None = None) -> None:
        entry = {
            "ts": _now(), "run_id": self.run_id, "config_sha": self.config_sha,
            "tool": tool, "caller": str(caller)[:64], "essay_id": None, "pipeline": None,
            "ok": ok, "error": error, "ms": round((time.monotonic() - t0) * 1000, 1),
        }
        if isinstance(essay_id, str):
            entry["essay_id"] = essay_id[:64]
        if isinstance(pipeline, str):
            entry["pipeline"] = pipeline[:64]
        if payload is not None:
            entry["payload_sha256"] = hashlib.sha256(payload.encode()).hexdigest()
            entry["payload_len"] = len(payload)
        with self.lock, self.log_file.open("a") as f:
            f.write(json.dumps(entry) + "\n")

    def _append_csv(self, path: Path, columns: list[str], row: dict[str, Any]) -> None:
        with self.lock:
            new = not path.exists()
            with path.open("a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=columns)
                if new:
                    w.writeheader()
                w.writerow(row)

    def _id_error(self, essay_id: Any) -> str | None:
        if not isinstance(essay_id, str) or essay_id not in self.essays:
            return "unknown essay_id"
        return None

    def _mark_read(self, caller: str, essay_id: str) -> None:
        self.first_read.setdefault((caller, essay_id), time.monotonic())

    # ---- tools
    def get_config(self, caller: str) -> dict[str, Any]:
        t0 = time.monotonic()
        out = {
            "run_id": self.run_id,
            "score_scale": dict(self.cfg["score_scale"]),
            "criteria": [
                {"id": c["id"], "label": c["label"], "description": c["description"],
                 "parts": list(c.get("parts") or []), "count": bool(c.get("count", False))}
                for c in self.cfg["criteria"]
            ],
            "focus_groups": {k: list(v) for k, v in (self.cfg.get("focus_groups") or {}).items()},
            "evidence_schema": self.schema,
        }
        self._log("get_config", caller, t0, True)
        return out

    def get_rubric(self, caller: str) -> dict[str, Any]:
        t0 = time.monotonic()
        self._log("get_rubric", caller, t0, True)
        return {"rubric": self.rubric_text}

    def list_essays(self, caller: str) -> dict[str, Any]:
        t0 = time.monotonic()
        ids = sorted(self.essays)
        self._log("list_essays", caller, t0, True)
        return {"n": len(ids), "essay_ids": ids}

    def get_essay(self, caller: str, essay_id: str) -> dict[str, Any]:
        t0 = time.monotonic()
        err = self._id_error(essay_id)
        if err:
            self._log("get_essay", caller, t0, False, err, essay_id)
            return {"ok": False, "error": err}
        self._mark_read(str(caller), essay_id)
        self._log("get_essay", caller, t0, True, None, essay_id)
        return {"ok": True, "essay_id": essay_id, "text": self.essays[essay_id]}

    def save_evidence(self, caller: str, essay_id: str, evidence: dict | str) -> dict[str, Any]:
        t0 = time.monotonic()
        err = self._id_error(essay_id)
        if err:
            self._log("save_evidence", caller, t0, False, err, essay_id)
            return {"ok": False, "errors": [err]}
        if isinstance(evidence, str):
            try:
                evidence = json.loads(evidence)
            except json.JSONDecodeError as e:
                self._log("save_evidence", caller, t0, False, "invalid JSON", essay_id)
                return {"ok": False, "errors": [f"evidence is not valid JSON: {e}"]}
        payload = json.dumps(evidence, sort_keys=True, ensure_ascii=False)

        errors = [f"{'/' + '/'.join(map(str, e.absolute_path))}: {e.message}"
                  for e in self.validator.iter_errors(evidence)][:10]
        if isinstance(evidence, dict):
            if evidence.get("essay_id") != essay_id:
                errors.append("/essay_id: must equal the essay_id argument")
            errors += [f"{p}: keys may not contain 'score'"
                       for p in _keys_containing(evidence, "score")]
            if not errors:
                errors += _summary_word_errors(evidence)
        path = self.evidence_dir / f"{essay_id}.json"
        if path.exists():
            errors.append("evidence already saved for this essay in this run (no overwrite)")
        if errors:
            self._log("save_evidence", caller, t0, False, f"{len(errors)} validation errors",
                      essay_id, payload=payload)
            return {"ok": False, "errors": errors}

        with self.lock:
            path.write_text(json.dumps(evidence, indent=2, ensure_ascii=False))
        self._log("save_evidence", caller, t0, True, None, essay_id, payload=payload)
        return {"ok": True, "essay_id": essay_id}

    def get_evidence(self, caller: str, essay_id: str) -> dict[str, Any]:
        t0 = time.monotonic()
        err = self._id_error(essay_id)
        path = self.evidence_dir / f"{essay_id}.json" if not err else None
        if not err and not path.exists():
            err = "no evidence saved for this essay yet"
        if err:
            self._log("get_evidence", caller, t0, False, err, essay_id)
            return {"ok": False, "error": err}
        self._mark_read(str(caller), essay_id)
        self._log("get_evidence", caller, t0, True, None, essay_id)
        return {"ok": True, "essay_id": essay_id, "evidence": json.loads(path.read_text())}

    def save_score(self, caller: str, essay_id: str, pipeline: str, score: int,
                   reason: str) -> dict[str, Any]:
        t0 = time.monotonic()
        errors = []
        if self._id_error(essay_id):
            errors.append("unknown essay_id")
        judges = self.cfg["judges"]
        if not isinstance(caller, str) or caller not in judges or caller == EXTRACTOR_NAME:
            errors.append("caller is not a configured judge")
        if not isinstance(pipeline, str) or not NAME_RE.match(pipeline):
            errors.append("pipeline must match [A-Za-z0-9_-]{1,64}")
        lo, hi = self.cfg["score_scale"]["min"], self.cfg["score_scale"]["max"]
        if isinstance(score, bool) or not isinstance(score, int) or not lo <= score <= hi:
            errors.append(f"score must be an integer from {lo} to {hi}")
        if not isinstance(reason, str) or not reason.strip():
            errors.append("reason is required")
        elif _words(reason) > REASON_MAX_WORDS:
            errors.append(f"reason must be at most {REASON_MAX_WORDS} words")
        key = f"{essay_id}|{pipeline}|{caller}"
        if not errors and key in self.saved_keys:
            errors.append("a score for this essay, pipeline and judge is already saved in this run")
        if errors:
            self._log("save_score", caller, t0, False, "; ".join(errors), essay_id, pipeline)
            return {"ok": False, "errors": errors}

        started = self.first_read.get((caller, essay_id))
        row = {
            "essay_id": essay_id, "pipeline": pipeline, "judge": caller,
            "model": judges[caller], "score": score, "reason": " ".join(reason.split()),
            "tokens": "", "time_s": round(time.monotonic() - started, 1) if started else "",
            "timestamp": _now(), "config_sha": self.config_sha,
        }
        self._append_csv(self.scores_file, SCORE_COLUMNS, row)
        with self.lock:
            self.saved_keys.add(key)
            with self.keys_file.open("a") as f:
                f.write(key + "\n")
        self._log("save_score", caller, t0, True, None, essay_id, pipeline)
        return {"ok": True}

    def record_usage(self, essay_id: str, pipeline: str, agent: str, outcome: str,
                     total_tokens: int | None = None, duration_ms: int | None = None,
                     tool_uses: int | None = None, recovered: bool = False) -> dict[str, Any]:
        t0 = time.monotonic()
        errors = []
        if self._id_error(essay_id):
            errors.append("unknown essay_id")
        for name, v in (("pipeline", pipeline), ("agent", agent)):
            if not isinstance(v, str) or not NAME_RE.match(v):
                errors.append(f"{name} must match [A-Za-z0-9_-]{{1,64}}")
        if outcome not in OUTCOMES:
            errors.append(f"outcome must be one of {sorted(OUTCOMES)}")
        if errors:
            self._log("record_usage", "main", t0, False, "; ".join(errors), essay_id, pipeline)
            return {"ok": False, "errors": errors}
        self._append_csv(self.usage_file, USAGE_COLUMNS, {
            "essay_id": essay_id, "pipeline": pipeline, "agent": agent, "outcome": outcome,
            "recovered": "true" if recovered else "",
            "total_tokens": "" if total_tokens is None else total_tokens,
            "duration_ms": "" if duration_ms is None else duration_ms,
            "tool_uses": "" if tool_uses is None else tool_uses,
            "timestamp": _now(), "config_sha": self.config_sha,
        })
        self._log("record_usage", "main", t0, True, None, essay_id, pipeline)
        return {"ok": True}


# --------------------------------------------------------------------------- MCP layer

def build_app(g: Grader):
    from mcp.server import MCPServer

    app = MCPServer("grader", instructions=(
        "Essay grading tools. Pass your agent name as `caller` in every call."))

    @app.tool()
    def get_config(caller: str) -> dict:
        """Run settings: score scale, rubric criteria (with parts and counts), focus groups,
        and the JSON schema that extracted evidence must follow."""
        return g.get_config(caller)

    @app.tool()
    def get_rubric(caller: str) -> dict:
        """The full rubric text."""
        return g.get_rubric(caller)

    @app.tool()
    def list_essays(caller: str) -> dict:
        """Ids of the essays in this run (no text)."""
        return g.list_essays(caller)

    @app.tool()
    def get_essay(caller: str, essay_id: str) -> dict:
        """The text of one essay."""
        return g.get_essay(caller, essay_id)

    @app.tool()
    def save_evidence(caller: str, essay_id: str, evidence: dict | str) -> dict:
        """Save the extracted evidence for one essay. It must follow evidence_schema from
        get_config. Returns ok, or a list of errors to fix. Evidence cannot be overwritten."""
        return g.save_evidence(caller, essay_id, evidence)

    @app.tool()
    def get_evidence(caller: str, essay_id: str) -> dict:
        """The extracted evidence for one essay."""
        return g.get_evidence(caller, essay_id)

    @app.tool()
    def save_score(caller: str, essay_id: str, pipeline: str, score: int, reason: str) -> dict:
        """Save your score for one essay: an integer on the score scale and a reason of at
        most 15 words. Returns ok, or a list of errors to fix."""
        return g.save_score(caller, essay_id, pipeline, score, reason)

    @app.tool()
    def record_usage(essay_id: str, pipeline: str, agent: str, outcome: str,
                     total_tokens: int | None = None, duration_ms: int | None = None,
                     tool_uses: int | None = None, recovered: bool = False) -> dict:
        """Main agent only: record the usage that Claude Code reported for one subagent run.
        outcome: 'saved' if the subagent saved its output, 'failed' otherwise.
        recovered: true when the output was saved but the usage row is recorded afterwards
        (e.g. after an interruption); leave unknown tokens/duration empty."""
        return g.record_usage(essay_id, pipeline, agent, outcome, total_tokens, duration_ms,
                              tool_uses, recovered)

    return app


if __name__ == "__main__":
    build_app(Grader()).run()  # stdio
