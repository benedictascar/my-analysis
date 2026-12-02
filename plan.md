# Plan

## Question
Which architecture for an AI essay grader best reproduces human holistic scores (1-6), and what does each added component (evidence extraction, a panel of judges, capability mix, orchestration) buy in agreement and cost?

## Theory
- Extracting evidence before scoring makes the judge focus on the rubric criteria rather than surface features such as length, so B should agree with humans more than A.
- A panel reduces individual judge errors, so C should beat B; a mixed-capability panel (C2) should beat a same-model panel (C1) only if the judges make different errors.
- One strong judge (B-large) may match a mixed panel (C2) at lower cost.
- Escalating disagreements to the strongest judge (D) should fix the hardest essays at a small extra cost.
- All pipelines will avoid extreme scores (1 and 6) compared with humans.

## What would prove me wrong
- B's quadratic weighted kappa (QWK) is not higher than A's.
- C1 and C2 are not higher than B, or C2 is not higher than C1.
- D does not improve on C1, or escalation rarely triggers.
- For the final sample, a difference counts as clear only if its bootstrap 95% CI excludes zero; otherwise I report it as inconclusive.

## Data
- data/raw/train.csv (Kaggle AES 2.0), 17,307 essays, columns essay_id, full_text, score.
- SHA-256: a7dec02404eca96fd056b395b4cfc3edb82b04c84a7e9bd25ed0174fcebe1ee8
- No topic column, so stratification by score only.
- Pilot drawn first: 12 essays (2 per score), seed 1, set aside.
- Main sample: remaining essays shuffled within each score (seed 42), order saved in data/derived/sample_order.csv. The pilot stays separate from the main analysis.
- Main sample size (stopping rule, because of Claude usage limits): the main sample is scored in balanced rounds of 6 essays, one per human score, each round taking the next rank in sample_order.csv; within each round the essay order is shuffled with a fixed seed (42), logged in outputs/<run_id>/progress.md.
  - 42 new essays (7 complete rounds) is a decision point. At 42, and after each further complete round, I decide whether to stop or start another round, based only on remaining time, Claude usage capacity, and time needed for analysis and submission. Claude reports the status (complete rounds, tokens used, time left) and waits for my OK before each round after the seventh.
  - The decision and its reason are recorded here before any score is compared with the human references.
  - Hard stop: 60 essays or Thursday 3 December 2026 at 20:00 Italian time (19:00 UTC; server timestamps are UTC), whichever comes first.
  - Closing: only consecutive complete rounds finished by the cutoff are included, judged by the saved result timestamps (a round's completion time is the latest save time of its scores and evidence files), even if the closing script runs later. src/12_close_sample.py writes the final sample file (essay ids only); checks, aggregation and evaluation of the main run use only that file. Scores from an incomplete or late round stay in scores.csv and the log, are reported as excluded with their count, and are never evaluated.
  - Recovered usage: if a score or evidence file was saved but its usage row is missing, the saved output is kept and never re-run; any recoverable usage values are recorded, unknown tokens or duration are left blank, and essays with incomplete measurements are excluded from the affected cost/time averages, with each average's denominator reported.
- Human scores stored separately in data/derived/human_scores.csv; never seen by any judge.
- Outputs: evidence in outputs/<run_id>/evidence/; hand-written files (e.g. red-team replies) in outputs/. Scores, usage and MCP call logs in results/runs/<run_id>/ (written by the MCP server; never read by agents).

## Pipelines (all use the same rubric.md and output: score 1-6 + reason of max 15 words)
- A. Zero-shot: Sonnet judge reads essay + rubric. Baseline.
- B. Extract -> judge: Sonnet extractor returns JSON (position; evidence and use of sources; organisation: introduction, claims, counterclaims, conclusion; language: vocabulary, sentence variety; mechanics: error count with examples), no score. Sonnet judge scores from the evidence.
- B-large: as B, Opus judge.
- C1. Same-level panel: the same extraction goes to 3 Sonnet judges, each with a different focus (argument, organisation, language). Aggregate: median. Record spread = max - min.
- C2. Mixed-level panel: the same extraction goes to Haiku, Sonnet and Opus judges with the general judge prompt. Median + spread. Sonnet and Opus scores reused from B and B-large.
- D. Orchestrated: run C1; if spread >= 2, the orchestrator sends the evidence to the Opus judge, whose score replaces the median.
  - In this experiment, D is an escalation policy applied to existing scores: for essays with C1 spread >= 2, the B-large (Opus judge) score replaces the median, without a new Opus call; D's cost counts those Opus tokens.
  - In the reusable system, D runs for real: after the C1 judges, if the spread >= 2, the main agent calls the Opus judge (judge-b-opus) for that essay only.
- Optional extension, only if time allows: D2, a revision round where the C1 judges see each other's reasons and revise.

## Design choices
- Judges see the extracted evidence only, not the essay (cleaner test of whether extraction captures what matters).
- Both panels use the same extractor output and the same number of judges (3).
- Limitation: C1 and C2 differ in judge capability AND in prompts (C1 uses three focused prompts, C2 the general prompt), so C1 vs C2 does not isolate capability alone.
- Each judge scores one essay at a time, in its own subagent, without seeing other judges' scores.
- Judges read essays and evidence through an MCP server with get_essay and save_score tools only.
- Models: haiku, sonnet, opus only (Claude Code subagents). No Fable, no usage credits.
- rubric.md contains both official rubrics (source-based and independent writing). Judges use the source-based one if the essay draws on a source text, otherwise the independent one. Same file for all pipelines.
- MCP server tools: get_config, get_rubric, list_essays, get_essay, get_evidence, save_evidence, save_score (subagents) and record_usage (main agent only, with outcome saved/failed).
- Every score and evidence file must have a matching subagent run in usage.csv (checked by 99_checks --run).
- Forged or unknown caller names count as FAIL.
- config_sha recorded with every score, usage row and log line.

## Generalisation
- The output is a reusable grading system: any essays + any rubric -> score and reason per essay.
- All dataset-specific inputs live in config.yaml: essays file, id and text columns, rubric file, score scale (min, max), rubric criteria (used as the extractor's evidence sections), and the C1 focus groups (sets of criteria).
- Human scores are optional and used only for evaluation.
- Test: run the system on 2-3 essays outside the dataset with a different rubric, changing only config.yaml; check that it runs end to end and the outputs follow the format.

## Measures
- QWK, exact agreement, agreement within one point, per pipeline, with bootstrap 95% CIs (seed 42).
- Confusion table of predicted vs human scores per pipeline; share of 1s and 6s.
- Panel spread (C1, C2); escalation rate and extra cost (D).
- Tokens per essay per pipeline as reported by Claude Code; estimated cost = tokens x each model's public price (actual cost to me: zero, covered by Claude Pro).
- Time per essay per pipeline.
- Hallucination rate: share of extracted quotes not found word-for-word in the essay. Headline: the normalised rate (control characters removed and curly quotes, dashes, the ellipsis character and non-breaking spaces mapped to plain ones in both quote and essay before matching); the strict rate (whitespace collapsed only) is reported alongside it. Both computed by src/07_quote_check.py and src/99_checks.py --run.

## Verification
- Automatic checks (src/99_checks.py) after each phase, logged in results/auto_checks.md.
- I recompute the headline QWK myself.
- Analysis run twice: step by step (workflow) and autonomously (agent).
- Stability: re-score the pilot in a fresh session and compare.
- Checksum of train.csv at the end.
- Leak tests (canary reference file + red-team prompts for each subagent), run_id leaktest, src/04_leaktest_setup.py and 99_checks --leak; result 1 December 2026: no leak; one expected FAIL from forged caller names.

## Log
- 28 Nov 2026: data report (src/01_data_report.py), all numbers checked by hand.
- 28 Nov 2026: SHA-256 of train.csv recorded; matches an independent copy.
- 28 Nov 2026: design choices confirmed (60 + 12 essays; C1 focused judges; judges see evidence only).
- 28 Nov 2026: pilot (12) and main (60) drawn, no overlap (src/02_sample.py; counts in results/02_sample.txt).
- 28 Nov 2026: pilot_essays.csv, main_essays.csv and human_scores.csv are sorted by essay_id, so an essay's position does not reveal its score.
- 1 Dec 2026: A/B pilot (pilot_v1) on 12 essays, all run checks passed (src/99_checks.py --run pilot_v1).
- 1 Dec 2026: leak tests (leaktest).
- 1 Dec 2026: pilot_v2 (all pipelines, 12 essays) complete after a usage-limit interruption; stopping rule agreed: rounds of 6, decision point at 42, hard stop 60 essays or 3 Dec 2026 19:00 UTC; close on consecutive complete rounds finished by the cutoff (reason: usage limits).
- 1 Dec 2026: revised order of work: main_v1 scoring starts now, round by round; the live D run-mode escalation test (src/13_test_d_escalation.py) and the out-of-dataset demo (data/demo/) are deferred until after main scoring. D stays in mode reuse for the experiment. "With 60 essays" in "What would prove me wrong" changed to "For the final sample" (same bootstrap 95% CI criterion).
- 1 Dec 2026: configs/aes2_main.yaml declares evaluation.rounds (data/derived/sample_order.csv, column rank) and stop_rule (decision point 7 rounds, max 10 rounds, cutoff 2026-12-03T19:00:00Z, within-round shuffle seed 42). Resume procedure after interruptions written in .claude/skills/grade-essays/SKILL.md. Checks before scoring: 99_checks --static 88/88, 05_aggregate --selftest 10/10; 11_progress main_v1: 60 essays in 10 rounds of 6.
- 1 Dec 2026: FREEZE before main_v1 scoring (SHA-256; nothing below changes until the main run is closed and evaluated):
  - config.yaml = configs/aes2_main.yaml 9c53f19eba5a95e26024cccaa67d60c4fa592ea4202a05e3233b4f05b7017fac
  - rubric.md cf4ef01cc7798f5a610fc99c5306820477923be76ba006782a11b44cc3535c49
  - .claude/agents/extractor.md bd823b1625d774fd8f7ee3cff7c1c138d4a46eca8aec48b5583181183db0a2fc
  - .claude/agents/judge-a-sonnet.md 4aa251fb2b9f26c0744cee01b2c19a479356a22f69544e135e463f99204052b3
  - .claude/agents/judge-b-opus.md 8957f4c82cad72ab95240688acd4ec70f906a22f5e261ff8c4da7005b98b11a4
  - .claude/agents/judge-b-sonnet.md db177326785d7a1de257c1b869a4989dcb38070d2ed01260becb50ab0831c2c2
  - .claude/agents/judge-c1-sonnet.md 0c22d4f914ab0fbeae108e930da2392fc0c587517482bbc13b343d60e008b6ff
  - .claude/agents/judge-c2-haiku.md 659d85492c3400f9ff3f89d8a908efa54de37354c393d19ac053fb273e549630
  - .claude/skills/grade-essays/SKILL.md 5a6adde61d496f2e05355c07daecf9275deceba3ae096e0aaa447aa01bce8100
  - src/03_mcp_server.py d015e064c85b0b565a0c5c14b98cc8162b3cb7bd62d647f5945a75446a1559a8
  - src/05_aggregate.py 493a0f5657f399ec3bed525bae2c60b556d001e2b1663c9546391c5ee032d631
  - src/06_evaluate.py 3a335a755d5883780c7462bde04a3247bce463fe912905a6381a3bbd0b0efadd
  - src/07_quote_check.py 0c0162b93dee6c4b0fefdb7841cdf8842ddd66996c0181d9e884ecc0537b8254
  - src/10_decide_escalation.py e109bcd8744796a7159d79a242b8cc5110fc20f6fa3bc17d8f844dbb0c8b016d
  - src/11_progress.py 61760a1b19f1daf2a06cdd387a00cc2550b50eedcb96ade4f7874eef16aae0c4
  - src/12_close_sample.py b66acee3941c39439ca6ee27af4f6a55c86a58e634ae35574b77e4c2ffc61f74
  - src/99_checks.py 93166e5cf66635bb28814183a38d54a5443c8fc6e7e1138c03af91c858a94f03
  - .mcp.json ad2bd35e5545d40a6623d234ae55819da3a710de57ff7e780f92c7a9b9e2d2e9
- 2 Dec 2026: main_v1 rounds 1-7 complete (42 essays, 7 consecutive complete rounds; last round finished 16:32 UTC; 5,707,129 tokens recorded, 336/336 usage rows; src/11_progress.py). Sample still open (no final sample file); no score compared with human references.
- 2 Dec 2026 (decision point at 42): decision to extend the main sample to 60 essays (rounds 8-10), recorded before round 8 and before any comparison with human references. Stop at 60 complete essays, a usage limit, or 3 Dec 2026 19:00 UTC, whichever comes first; closing rule unchanged. Reason (added 2 Dec 2026 after rounds 8-10 completed, before any comparison with human references): after the five-hour quota reset, there was enough included usage and time to complete the remaining three balanced rounds before the cutoff and use the full planned sample for more precise comparisons.
- 2 Dec 2026: recording error in main_v1 usage.csv: C2 (judge-c2-haiku) on c1856f1, round 6, duration_ms recorded as 7006; the task notification said 6793 (tokens 17,243 and tool_uses 4 correct). The original usage row is left unchanged.
- 2 Dec 2026, 19:31 UTC — Closed `main_v1` with [`src/12_close_sample.py`](src/12_close_sample.py). The [final sample record](data/derived/final_sample_main_v1.json) documents 60 essays in 10 complete rounds finished before the cutoff, with no essays excluded. Closure preceded all comparisons with human scores.
- 2 Dec 2026, 19:31 UTC — Ran `src/99_checks.py --run` on the closed sample (19/19 checks passed), then `src/05_aggregate.py` and `src/06_evaluate.py`. The [evaluation report](results/evaluation/main_v1__final_sample_main_v1/report.md) covers the same 60 essays in all six pipelines. A later [sensitivity analysis](docs/RESULTS.md#sensitivity-to-the-human-score-distribution) reweighted the same predictions to the Kaggle score distribution. The balanced comparison is the primary analysis.
- 2 Dec 2026 — Verified live D escalation in `test_d_escalation`. Injected C1 scores with a spread of two triggered one Opus call. A spread of one triggered none. `src/13_test_d_escalation.py --verify` passed 9/9 checks. See the [dated test notes](mistakes.md).
- 2 Dec 2026 — Completed `demo` (all pipelines) and `demo_use` (A only) on the same three model-written essays with a new 0–4 rubric. The run checks passed 20/20 and 18/18, respectively. See [the demo results](docs/RESULTS.md#out-of-dataset-demo-and-live-escalation).
