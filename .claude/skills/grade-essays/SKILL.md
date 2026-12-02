---
name: grade-essays
description: Score essays with the grader MCP server and the project subagents, one block at a time, following config.yaml. Use to start, continue or resume a grading run, including after a usage-limit interruption.
---

# Grade essays (generic; everything dataset-specific comes from config.yaml)

## Rules (from AGENTS.md; restated)
- The main agent never calls get_essay, get_evidence, save_evidence or save_score, never reads
  essay text, evidence, reference scores, sampling files or results/, and never fills in a
  subagent's output. If a subagent fails: record `failed`, report it, rerun the subagent.
- Only the project subagents in `.claude/agents/` score or extract. Never built-in agents.
- Never re-run a subagent whose evidence or score is already saved.
- Judges never see other judges' scores; prompts contain only essay_id, pipeline and focus.

## 1. Start (and resume) checks
1. `grep '^run_id' config.yaml` equals the run being scored, and `config.yaml` is
   byte-identical to that run's file in `configs/` (`cmp`). If config.yaml was changed, the
   user must reconnect `grader` (/mcp) before any subagent runs.
2. `uv run python src/99_checks.py --static` passes.
3. The live server is the one for this run: the main agent's own tool `record_usage` is not
   used for this; instead, after the first subagent of the session, confirm by script that the
   newest line of `results/runs/<run_id>/mcp_calls.jsonl` exists and carries this run's
   config_sha (`99_checks.py --run` does this on a finished block).
4. `uv run python src/11_progress.py <run_id>`, then read `outputs/<run_id>/progress.md`:
   it lists the next block and every item's status.

## 2. One block per session
- With rounds (config `evaluation.rounds`): the block is the next incomplete round, essays in
  the order listed in progress.md (within-round shuffle, seed 42).
- Without rounds: the next N incomplete essays (N given by the user).

## 3. Per essay, in the listed order
1. Extractor first (if any judge reads evidence): `extractor` with the essay_id.
2. Then every required score row from `config.yaml` pipelines, only those not `done`:
   - single judges: `<judge>` with essay_id and pipeline label;
   - panel members: `judge-c1-sonnet` with essay_id, pipeline `C1-<group>` and focus `<group>`;
   - mixed panel rows reused from other pipelines are not run again.
3. At most 4 subagents in parallel; never a judge before its essay's evidence is saved.
4. After every subagent, `mcp__grader__record_usage` with essay_id, pipeline, agent,
   outcome `saved` or `failed`, and total_tokens, duration_ms, tool_uses from the task
   notification.
5. Escalation in `mode: run`: after the base panel is complete, run
   `uv run python src/10_decide_escalation.py <run_id> <essay_id>`; on `yes`, launch the
   escalation judge with pipeline `D`. In `mode: reuse` nothing is launched.

## 4. Resume after an interruption (usage limit, crash, closed session)
1. Do not start new subagents while the limit is active. When quota is back, run
   `11_progress.py <run_id>` and read progress.md.
2. `failed attempt (n)` or `missing`: run that subagent again (failed attempts stay recorded).
3. `saved, usage missing` (output on disk, no usage row): never re-run. If the subagent's task
   notification is still in this session, record its values with `recovered: true`; otherwise
   record `outcome: saved`, `recovered: true`, unknown values blank. Never read transcript files.
4. A subagent interrupted before saving: record it `failed` (values blank if unknown), rerun.
5. Run `11_progress.py` again; the round is complete only when nothing is missing or unresolved.

## 5. After each block
- `uv run python src/11_progress.py <run_id>` and `uv run python src/99_checks.py --run <run_id>`
  (completeness and quote checks are reported; no scores printed).
- Report: essays complete, consecutive complete rounds, failures, recovered usage rows,
  tokens recorded (with denominator), hours to the cutoff. Wait for the user's OK when a
  stopping rule applies.

## 6. End of a run
`12_close_sample.py <run_id>` → `99_checks.py --run <run_id> --sample <file>` →
`05_aggregate.py <run_id> --sample <file>` → only then, and only if the config has reference
scores, `06_evaluate.py <run_id> --sample <file>`. Never run 06 before the sample is closed.
