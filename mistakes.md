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
