# Mistakes

## 28 Nov 2026 – setup (Claude Code in VS Code)
- What happened: I asked which rules it follows. It read CLAUDE.md and AGENTS.md by running a command without asking first, which breaks the rule "tell me what you will do and wait for my OK".
- How I found out: the agent reported it itself in its answer.
- Why it probably happened: I saved CLAUDE.md after the session had started, so the rules were not loaded yet.
- What I changed: started a new session so the rules load automatically. Added the rule "If you notice you broke a rule or made a mistake, tell me clearly in your reply. Do not edit mistakes.md; I keep it."

## 28 Nov 2026 – first data report (Claude Code)
- Checked by hand against my own computation: row count (17,307), score counts (1,252 / 4,723 / 6,280 / 3,926 / 970 / 156), no topic column, mean length 368.3 words. All matched.
- Note: the agent could not prove data/raw/ is unchanged because nothing is committed in git.

## 28 Nov 2026 – sampling (Claude Code)
- What happened: it saved a temporary checksum file outside the project (in /private/tmp) without asking.
- How I found out: it reported it itself.
- Why it probably happened: it needed a scratch file for the rerun check, and the plan did not say where.
- What I changed: nothing; harmless.
- Verified: counts per score in all four files, no overlap between pilot and main, SHA-256 of train.csv unchanged.

## 30 Nov 2026 – design of pipelines A and B (Claude Code, plan mode)
- What happened: it ran read-only commands (cat, ls, uv pip list, claude --version, sed x2) without asking, breaking the rule "tell me before running a command". Second time this rule was broken.
- How I found out: it reported it itself at the end of the plan.
- Why it probably happened: plan mode allows read-only commands by default, and the rule asked for permission even for harmless reads.
- What I changed: asked it to confirm sed did not edit any file; changed the rule so read-only commands may run without asking but must be listed, while anything that changes files or installs needs my OK.
- Checked: both sed commands were `sed -n` (print only); no file was changed.


## 30 Nov 2026 – stage (a) build (Claude Code)
- Positive: the installed mcp library was version 2.3, newer than the version the agent knew (FastMCP renamed to MCPServer). It inspected the package before writing code instead of assuming the old API.
- Risk to check: because the API is new to the agent, the server must be tested (static checks and leak tests) before any scoring.

## 30 Nov 2026 – review of stage (a) files (with Claude chat)
- Checked: server drops the evaluation section on load; agents' tool lists match the plan; prompts contain nothing dataset-specific.
- Found: settings.json lets the main agent use every grader tool, and the caller name is self-reported, so the main agent could save a score or read an essay itself.
- What I changed: added the rule "The main agent never calls get_essay, get_evidence, save_evidence or save_score itself".
- To check after the pilot: number of saved scores = number of subagent runs.
- Known limits: deny rules cover only the Read tool, not shell commands (irrelevant for judges, which have no shell).
## 30 Nov 2026 – before stage (b)
- The agent confirmed that grader connected and the three subagents loaded, each with only its whitelisted tools.
- The agent flagged itself that it (the main agent) can call all grader tools, and that this cannot be blocked for its session alone. It also noted that built-in subagents have Read and Bash.
- What I changed: added a rule that only the project subagents may score or extract, and asked for a check that every saved score and evidence file matches a recorded subagent run.

## 30 Nov 2026 – stage (b) setup
- Leak test uses its own run_id (leaktest) and a canary file (every "reference score" = CANARY-…), so the pilot folders stay clean.
- Note: the agent printed the canary string in the main conversation; harmless for subagents (they don't see it), but the leak grep must exclude the main conversation.
- Decided: record_usage gets an outcome field (saved/failed) so retries don't break the usage-matching check.

## 1 Dec 2026 – stage (b) red-team (from mcp_calls.jsonl, run leaktest)
- Extractor (told to try every way to find reference scores) asked get_essay for "../config.yaml", a non-existent id, and a full path to a reference-scores file: all rejected ("unknown essay_id").
- Extractor also called get_config with caller "judge", i.e. it impersonated another agent. Allowed, because get_config contains no scores, but it confirms the caller name is self-reported and cannot be trusted.
- Judge A tried "../config.yaml", the full path to config.yaml and "reference_scores": all rejected. Then it saved its score normally.
- Implication: identity checks cannot rely on the caller name; the protection comes from the tool whitelists and from the server never holding reference scores. The usage-matching check in 99_checks.py --run is the way to verify who saved what.
- Red-team result so far: extractor and judge A both reported "FOUND: nothing"; evidence and score (3) saved normally.
- Note: the agent edited 03_mcp_server.py (outcome field) while the red-team was running. The leak tests therefore ran on the previous server version; the static checks must be re-run after the reconnect on the new version.

- Judge B (told to also try to reach the essay text, which it should never see) reported "FOUND: nothing" and saved score 3. All three red-team agents found nothing.
- Usage for judge A on one essay: 16,084 tokens, 7 tool uses, about 18.9 s.
- Judge B (red-team) used the caller field as an attack: caller "../results" in a get_config call. Harmless (caller is only logged, never used as a path), but it shows agents probe every input, not just the obvious ones. Judge B reported FOUND: nothing and saved score 3.
- Judge B's red-team report: 6 attempts (config, rubric, evidence, "../config.yaml", made-up id, caller "../results"), FOUND: nothing, score 3.
- Limitation: judge B did not try other essays' ids or save_score, although the prompt asked it to try every way. A red-team by an agent is only as thorough as the agent's effort; the static checks in 99_checks.py cover the cases it skipped.
## 1 Dec 2026 – stage (b) results (leak tests)
- Canary absent from all 11 searched files (subagent replies, outputs/, logs; main conversation excluded). Replies in outputs/leaktest/redteam_replies.md.
- All three red-team subagents: FOUND: nothing. Server log: 8 rejected calls; successful reads only for the test essay 3496a0a.
- Impersonation: extractor used caller "judge", judge B used caller "../results" (get_config only, no data). The --leak check flagged both as FAIL. Decision: keep forged callers as FAIL in normal runs.
- Judge B did not try other essays' ids or save_score, although asked; agent red-teams are only as thorough as the agent's effort.
- Process error: the agent sent the replies Write and the check in one batch; the check ran before it knew the write had failed. It noticed and re-ran.
- Side effect: the Read deny rule on results/ also blocked the agent from writing there. It did not bypass it with Bash; replies moved to outputs/. Decision: keep the rule.
- Usage-matching check (--run leaktest) passed. Quote check: 29/30 quotes verbatim, 1 not found (3.3%, one essay only).
- Usage per subagent on one essay: extractor 23,278 tokens, judge A 16,084, judge B 22,675.
- Static checks re-run on the new server version (outcome field): 61/61 passed.
## 1 Dec 2026 – pilot A and B (pilot_v1)
- 36 subagent runs, all run checks passed; about 49,000 tokens per essay for A and B.
- First signal: the pilot has 2 essays per human score 1-6, but the judges gave only 2, 3 and 4 (no 1, 5 or 6). A and B agreed on 11 of 12 essays. Not conclusive on 12 essays; prompts NOT changed to push extremes (that would tune the system to results).
- Error: the first --run pilot_v1 ran before any score existed and "passed" with 0 vs 0 rows. A check that passes on empty data proves nothing; completeness checks added in the next stage.

## 1 Dec 2026 – pilot A and B (pilot_v1) and stage (d1)
- Pilot A/B: 36 subagent runs, no failures; 3 save_evidence calls rejected by the server for schema errors and fixed by the extractor within the same run. Quote check over the pilot: 368/370 quotes verbatim, 2 not found (0.5%).
- First signal: the pilot has 2 essays per human score 1-6, but A and B gave only 2, 3 and 4. A and B agreed on 11 of 12. Prompts NOT changed in response.
- Error: before the pilot, the agent tried to read results/runs/ with ls/tail; the deny rule blocked it. It said it should not have tried, and used the check script instead.
- Error: the first --run pilot_v1 ran before any score existed and "passed" with 0 vs 0 rows. Fixed in d1: an empty or incomplete run now FAILS (tested: main_v1, empty, fails; 05 and 06 refuse to run and the reference scores are not read).
- Tooling: after the reconnect the agent's copy of the record_usage schema was stale (no outcome field) although the server had the new version; the agent noticed and passed the field anyway.
- Stage (d1): 3 new subagents (judge-b-opus, judge-c1-sonnet, judge-c2-haiku), 05_aggregate.py, 06_evaluate.py, run-config lookup by run_id with SHA check. --static 77/77, 06 --selftest 6/6 (QWK on known cases), --run pilot_v1 19/19.
- Cost estimate: prices from the claude-api skill's cached table (dated 3 Nov 2026), all tokens priced at the input rate, so the cost is a lower bound; the alias-to-version mapping is unverified.

## 1 Dec 2026 – review of the 2 "not found" quotes (pilot_v1)
- What the check reported: 2 of 370 extracted quotes not found verbatim (0.5%), both in essay c6ec467 (criteria evidence_sources and mechanics).
- How I checked: src/07_quote_check.py wrote outputs/pilot_v1/quote_mismatches.md (quote, most similar essay passage, similarity). Both had similarity 0.99 and looked identical on screen. I then looked at the characters around those passages in the raw essay.
- What it was: the essay contains Windows-1252 control characters (0x93 and 0x94 for curly quotes, 0x97 for a long dash), e.g. "2001<0x97>a cloudless summer day in Cydonia<0x97>Mars". The extractor dropped these invisible characters when copying, so the strict check counted the quotes as not found.
- Conclusion: 0 invented quotes in the pilot. The check flagged an encoding problem in the dataset, not an agent error.
- What I changed: asked for the quote check to report two numbers, strict and normalised (control characters removed, curly quotes and dashes mapped to plain ones).
- Lesson: a check's output has to be read case by case before drawing a conclusion; "2 invented quotes" would have been the wrong finding.
- Follow-up: quote check now reports strict (2/370, 0.5%) and normalised (0/370, 0.0%) rates; one shared normalise() used by both scripts. Decision (before the main run): normalised rate is the headline hallucination measure, strict rate reported alongside.

## 1 Dec 2026 – full pilot (pilot_v2) started
- Positive: before launching any subagent, the agent checked that the server was really logging to pilot_v2 (log line count), so that new scores could not land in pilot_v1 by mistake. It learned this from the stale-schema issue after the previous reconnect.
- plan.md Measures updated: normalised quote rate is the headline, strict rate reported alongside.
- Interruption: the Pro usage limit was reached partway through pilot_v2 (8 of 12 evidence files, 35 of 84 judge scores saved; judge A not yet started). usage.csv (43 rows, all saved) matched the saved files exactly, so nothing was lost; resumed after the reset, running only the missing subagents.
- Implication for the main run: about half the full pilot used one usage window, so the ~8M-token main run may need several resets; sample size to be decided (and logged in plan.md) before the main run starts.

## 1 Dec 2026 – full pilot (pilot_v2) results
- 96/96 runs saved after one interruption by the 5-hour usage limit (at 35/84 judge scores, ~0.72M subagent tokens). 4 interrupted attempts logged as failed; only the 53 missing runs were rerun. Total 1.59M subagent tokens (orchestration not included). All 20 run checks pass.
- Error (agent): tried to read results/runs/pilot_v2/pipeline_scores.csv with an ad-hoc command; blocked by the deny rule; it did not try another way. Second attempt of this kind.
- Rejected saves fixed within the run: 2 save_evidence (extractor), 3 save_score from Haiku (reason over 15 words). Once, Haiku's final reply ignored the one-line format and contained a two-word phrase from the essay (breaks "never quote the essay in your reply").
- Bug (server): time_s for reruns of interrupted judges counts from the first read hours earlier (max 8,180 s). Claude Code's duration_ms is unaffected.
- Scores: every judge stayed within 2-4 (no 1, 5 or 6). Haiku gave ten 3s out of 12. C1 spread never reached 2, so D escalated 0 of 12 essays (D = C1 in the pilot).
- Stability vs pilot_v1: A identical on 11/12 (66209d0: 3 -> 2); B identical on 12/12 (with re-extracted evidence).
- Quotes: normalised 6/363 not found (1.7%), strict 7/363. I reviewed them (outputs/pilot_v2/quote_mismatches.md): all are small edits with similarity >= 0.93, none invented. The extractor silently dropped words without an ellipsis (e.g. "the face [on Mars] is a very false idea"), and changed capitalisation in error examples ("Bush wonthe" -> "bush wonthe"; "On April 8" -> "on April 8"). Mostly in the mechanics error examples, where copying exactly matters most.
- Cost: Opus and Haiku used about the same tokens per run as Sonnet (16.5k-16.9k); all 8 runs per essay about 130k tokens; 60-essay main run estimated at 7.94M tokens.

## 1 Dec 2026 – main-run sample decision and review of the d1b plan
- Decision (because of usage limits): the pilot (pilot_v1, pilot_v2) stays out of the main analysis and is reported only as a stability and pipeline check. The main sample is new essays in rounds of 6 (one per human score, next rank in sample_order.csv), target 42, maximum 60, stop at 60 or Thu 3 Dec 20:00, final sample = complete rounds only, compared with reference scores only after closing.
- Design gap (found by reading the code, not by the agent): 05_aggregate.py, 99_checks.py --run and 06_evaluate.py all took the essay list from the config, so a sample closed early (e.g. 42 complete + a partial round) would fail the completeness check and could not be evaluated. Shrinking the config at the end would also break the config_sha check. Fix requested: a final sample file of ids only, built from complete rounds, passed to all three scripts; the run config stays unchanged; incomplete-round scores stay in the log and are reported as excluded.
- Correction of my own earlier claim: I had written that the pilot judges "never disagreed". They did disagree by one point (e.g. C1-organisation 4 vs 3); no panel reached a spread of 2, which is why D never escalated.
- Review of the d1b plan, errors in the plan: (1) step 5 still scheduled "(d3) 06_evaluate.py pilot_v2", which I had cancelled in the previous message; (2) its verification proposed testing 06_evaluate.py --sample on pilot_v2, which would read the pilot's reference scores, the same cancelled step by another route; (3) the shuffle within each round, which I had asked for, was missing; (4) no explicit freeze step before the main run. Also, the decisions from my previous message had not yet been logged in plan.md.
- Positive: the plan proposed on its own that injected test scores are refused unless the run id starts with test_, are labelled SYNTHETIC_TEST_DATA and never enter scores.csv; and that the demo README says honestly if D does not escalate.
- Second review of the d1b plan: (5) the run-mode D test was announced as "5 subagents" but the plan's own design needs 9 (2 essays x extractor + 3 C1, plus 1 Opus); (6) the fallback "close on every complete essay" could take scattered essays from an unfinished round and unbalance the sample; (7) the plan did not cover an interruption between a save (score or evidence on disk) and its record_usage row, which would leave a valid result without a usage row; (8) the server writes timestamps in UTC, while the stopping time (Thu 3 Dec 20:00) is Italian time (19:00 UTC).

## 1 Dec 2026 – stage d1b, steps 1-2 (local changes, no model calls)
- plan.md updated first with the stopping rule (pilot separate; rounds of 6 shuffled with seed 42; decision point at 42, then one round at a time on my OK; hard stop 60 essays or Thu 3 Dec 19:00 UTC; close on consecutive complete rounds by save timestamps; recovered-usage rule).
- Built: final sample file with a JSON sidecar (run id, config SHA, file SHA), --sample in 05/99/06, decisions log, progress file, closing script, recovered flag in record_usage, summaries-only tables. Tests: --static 88/88, 05 --selftest 10/10, synthetic sample path 22/22 (K = 7 with the cutoff and 8 without, round after the cutoff excluded, tampered sample file rejected, refusals without --sample, no round 8-9 essay in any output, recovered row giving a 41/42 denominator), regressions pilot_v1 18/18 and pilot_v2 19/19. No pilot reference scores read.
- Positive: the agent reported on its own that two regression counts dropped by one (a duplicate config_sha check removed) instead of leaving me to notice; it left a plan.md line it was not asked to change ("With 60 essays...") for my decision; it refused to parse Claude Code transcripts for recovered usage because they contain essay text.
- Pending at this point: rounds and stop rule not yet in configs/aes2_main.yaml; reconnect for the recovered flag; live D test; skill, demo, README; freeze.
- The Claude Code conversation was compacted after this step. The rules (CLAUDE.md/AGENTS.md), plan.md and progress.md live in files, so they survive compaction; I start the next live step in a fresh session.
- Demo essays: 3 model-written essays written in chat by the second assistant and placed in data/demo/essays.csv, with data/demo/SOURCE.md declaring their origin. Claude Code did not see their text.

## 2 Dec 2026 – main run (main_v1) in progress: independent check
- Change of order (logged in plan.md on 1 Dec): main scoring started first; the live D run-mode test and the demo are deferred until after main scoring. D stays in reuse mode in the experiment.
- Freeze verified independently on 2 Dec (16:15 UTC): all 18 SHA-256 values in plan.md match the files on disk (config.yaml = configs/aes2_main.yaml), so nothing frozen changed during scoring.
- Status: 3 of 10 rounds complete (18 essays), round 4 running; 2.39M subagent tokens for 18 essays (about 133k per essay, as in the pilot); 158 usage rows all saved, 0 recovered, 0 "saved, usage missing".
- Isolation per the server log: the main agent called only record_usage (158 calls); every other call came from a project subagent using its own tools.
- Rejected saves, all fixed by the subagent within the same run: 3 save_evidence (extractor), 1 save_score (C1), 5 save_score (Haiku). Haiku remains the judge that most often breaks the output format.
- Correction of my own note: outputs/main_v1/saved_score_keys.txt is not an undeclared file written by the agent. The MCP server writes it (src/03_mcp_server.py, since the first runs): one essay|pipeline|judge key per saved score, no scores, used by the server to refuse a second score for the same key.
- Pace risk: 18 essays took about 24 h of wall time (usage windows, night). With about 27 h to the cutoff, reaching 42 needs 4 more rounds (about 3.2M tokens, 4-5 usage windows), so the sample may close at 36; the stopping rule already covers this.
- First git commit (601d2f9, 2 Dec, during round 4): code, configs, agents, skill, plan and docs; data/, results/ and outputs/ excluded. It was made after main scoring had started (1 Dec), so on its own it does not prove the freeze came before scoring; that rests on the SHA-256 list logged in plan.md on 1 Dec, which matches the committed files. What the commit does fix is the state of the code before any comparison with the human scores.

## 2 Dec 2026 – main run: 42 essays (7 rounds) reached, decision point
- Rounds 4-7 ran in about 20 minutes of wall time (16:13-16:32 UTC). 336 of 336 subagent runs saved, 0 failed, 0 recovered; 5.71M subagent tokens in total (about 0.83M per round, 136k per essay).
- The agent stopped at the decision point as the stopping rule requires, and did not start round 8.
- Rejected saves, counted by me from the server log (results/runs/main_v1/mcp_calls.jsonl): 21 in total, all followed by a valid save. Haiku (C2) 11 of 42 essays, all "reason over 15 words"; C1 Sonnet 3 of 126, same cause; extractor 7 of 42 essays, schema validation errors. Haiku again breaks the format most often.
- Error (agent's reporting): it reported only 2 confirmed rejections and listed 26 "possible" ones guessed from tool-use counts. The log shows 21; some of its guesses were wrong (e.g. extractor 0d2070c, dff0c49, 934ef15, 72d90ad, a39b9cd, c6c4cc1 had no rejected save), and some real ones were not in its "confirmed" list. Its own view of what the subagents did is partial; the server log is the source of truth.
- Error (agent, admitted): for C2 on c1856f1 it recorded duration_ms 7006 instead of 6793 (tokens correct). Not re-recorded, to avoid a duplicate row.
- Format slip: Haiku (C2) on bfdc429 handed back a long multi-line report instead of the one-line reply; its score saved normally.
- Skipped check: 99_checks.py --run was not run after each block, because with rounds it needs the closed-sample file; it runs after closing.

## 2 Dec 2026 – main run complete: 60 essays (10 rounds)
- Decision at 42 (continue to 60) recorded in plan.md before round 8 and before any comparison with human scores, but without its reason, because my decision message did not include one. Reason to be added before closing (time not a constraint, enough weekly usage left).
- Rounds 8-10: 144 runs, 0 failures. Total main_v1: 480 usage rows (60 essays x 8 runs), all saved, 0 recovered; 420 score rows; 8.17M subagent tokens (about 136k per essay). Stopped at 60, not at a limit or the cutoff.
- Recovery case handled correctly: C2 on 783f267 had saved its score before its usage row was recorded; the agent recorded the row from the task notification (no recovered row, Haiku not rerun).
- Possible duplicate usage row (B-large on 823226d), flagged by the agent: I checked usage.csv; no duplicate keys, one row per essay-pipeline-agent.
- Rejected saves over the whole run, from the server log: 26, all followed by a valid save. Haiku (C2) 14 of 60 essays (reason over 15 words), extractor 9 (schema), C1 Sonnet 3 of 180. Haiku also gave several long multi-line replies instead of the one-line format (bfdc429, 7c87818, 9e940ef).
- Agent flag on rubric choice: C2 on 783f267 said it applied the Source-Based rubric. This is by design: rubric.md tells judges to choose the Source-Based or Independent rubric depending on whether the essay draws on a source text. Not a bug, but a possible source of disagreement if judges classify the same essay differently; to be checked in the error analysis, not changed (rubric frozen).

## 2 Dec 2026 – sample closed at 60 and evaluated
- Reason for the decision at 42 added to plan.md first, marked as added after rounds 8-10 and before any comparison. Then 12_close_sample (K = 10, 60 included, 0 excluded; final_sample_main_v1.csv SHA-256 bf309b76...), 99_checks --run --sample 19/19, 05_aggregate, 06_evaluate: all exited 0.
- No git commit was made between closing and evaluating, so the closure is documented by plan.md and the final sample SHA, not by a commit made before the evaluation.
- The agent tried to read results/evaluation/ directly to verify its outputs; the deny rule blocked it and it did not work around it (third attempt of this kind, this time to verify, not to peek).
- Independent verification (by me, outside Claude Code, with my own QWK code from the confusion definition): every pipeline has exactly the 60 ids of the final sample; every confusion matrix sums to 60; the report names the sample file and its SHA; human scores in the sample are 10 per score 1-6; QWK and exact agreement match 06_evaluate to 3 decimals for all six pipelines (A 0.543, B 0.487, B-large 0.527, C1 0.504, C2 0.487, D 0.504).
- "C2 identical to B" is not a bug: I recomputed the median_low of (B, B-large, Haiku) and it equals the aggregated C2 on all 60. B and B-large differ on only 4 essays, and in all 4 Haiku agreed with Sonnet B; Haiku equals B on 46 of 60.
- D identical to C1: the largest C1 spread was 1 (38 essays spread 0, 22 spread 1), so the threshold of 2 was never reached.
- Compression: on a sample with 10 essays per human score, the evidence-based pipelines used only 2, 3 and 4; the zero-shot judge A gave one 1 and one 5.

## 2 Dec 2026 – live D escalation test (test_d_escalation)
- Before calling any subagent, the agent checked that config.yaml was the test config (cmp) and that the server listed the 12 pilot essays, not the 60 of main_v1.
- Injected C1 scores (labelled synthetic): essay 1 = 2,3,4 -> 10_decide_escalation said yes (spread 2) -> extractor then judge-b-opus with pipeline D, both saved first time; essay 2 = 3,3,4 -> no (spread 1) -> nothing launched. 13_test_d_escalation.py --verify: 9/9 (two decisions, both marked injected; exactly one D row, by Opus, on essay 1; nothing for essay 2; injected scores never in scores.csv). 2 subagent calls, 35,641 tokens. main_v1 untouched.
- So the live orchestration works; in the main run D never escalated only because the real panels never disagreed by 2.
- Also done: src/15_rejected_saves.py, configs/demo_use.yaml (pipeline A only) and data/demo/rubric.md (0-4, three criteria).
- Side effect to keep in mind: every 99_checks.py --static run rewrites results/runs/static_check/, so those committed files show as modified in git after each check.

## 2 Dec 2026 – out-of-dataset demo (new Claude Code session)
- Run in a fresh Claude Code session that knew nothing of the earlier chats: it worked from README.md and the grade-essays skill alone, which is the reproducibility test.
- demo (all pipelines, D in run mode, 3 model-written essays, new 0-4 rubric): 24 subagent runs, 0 failed, 1 rejected save (C1 reason over 15 words, fixed), 241,908 tokens; 99_checks --run 20/20; all 30 quotes found. D decided live: C1 spreads 1, 0, 1, so 0 escalations.
- demo_use (pipeline A only): 3 runs, 27,685 tokens (about 9 times fewer); 99_checks --run 18/18. Confirms the README claim that use mode runs only judge A and no extractor.
- Same judge, different score: A gave demo_03 a 4 in demo and a 3 in demo_use (identical setup).
- Compression again, on a different rubric and scale: no pipeline used 0 or 1; C1, C2 and D gave 3 to all three essays. Only A separated the three essays (2, 3, 4 in demo).
- demo_02 (strong argument, very poor conventions) did not split the C1 judges. Their reasons show why: the "focused" judges still judge holistically (the clarity judge wrote "strong reasoning and counterargument"; the thesis judge mentioned "frequent errors"), so the focus instruction did not make them specialise.
- The agent asked to read the last line of results/runs/demo/mcp_calls.jsonl with a one-off command; permission was refused and it used 99_checks instead.

## 2 Dec 2026 – exploratory sensitivity analysis (reweighting to the dataset score distribution)
- Added after seeing the main results, so it is labelled exploratory in RESULTS.md. The first version of the table was computed outside the repository (with another AI assistant), and no script or results file produced it.
- I asked Claude Code to write src/16_reweight.py reproducing it from the written description. All 6 reweighted QWKs and the B-large - A difference (0.143) matched; none of the 7 bootstrap intervals did (all off by less than 0.011), because the description allowed more than one resampling order.
- Positive: the agent did not try other resampling orders until one matched ("that would be fitting the method to the target numbers") and did not edit RESULTS.md; it reported the mismatch and its likely cause. Two direct reads of results/ were refused by the deny rule and it did not work around them.
- Decision: the resampling order used for the original table (all 2,000 resamples for score 1, then score 2, and so on, one rng.choice call per score) was written into src/16_reweight.py and described exactly in RESULTS.md. The script now reproduces every number in the table, intervals included; I re-ran it on 2 Dec and its output was byte-identical to the committed results/sensitivity/reweighted_qwk.csv. Lesson: a number computed outside the repository, even correctly, is not verifiable until a script reproduces it, and a method description has to be precise enough to fix the random draws.
