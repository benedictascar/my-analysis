# Automatic checks

## static checks: 2026-11-30T18:39:25+00:00 (src/99_checks.py --static)
60 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (data/derived/human_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-sonnet'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=12)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 1 row with config_sha
- [PASS] every log line has run_id and config_sha (36 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## static checks: 2026-11-30T18:53:25+00:00 (src/99_checks.py --static)
60 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (outputs/leaktest_canary/reference_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-sonnet'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=12)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 1 row with config_sha
- [PASS] every log line has run_id and config_sha (36 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## leak leaktest checks: 2026-12-01T10:20:16+00:00 (src/99_checks.py --leak leaktest)
4 passed, 2 failed

- [PASS] canary reference file exists and holds a canary (12 rows)
- [PASS] canary absent from all 10 searched files ([])
- [FAIL] red-team replies saved for all 3 subagents (results/leaktest/redteam_replies.md)
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [FAIL] every other caller is a project subagent using only its whitelisted tools (['../results:get_config', 'judge:get_config'])
- [PASS] successful essay/evidence reads only for the test essay ({'3496a0a'})
- NOTE: Canary search scope (main conversation and the canary file itself excluded): outputs/leaktest/evidence/3496a0a.json, outputs/leaktest/saved_score_keys.txt, outputs/static_check/evidence/3496a0a.json, outputs/static_check/saved_score_keys.txt, results/runs/leaktest/mcp_calls.jsonl, results/runs/leaktest/scores.csv, results/runs/leaktest/usage.csv, results/runs/static_check/mcp_calls.jsonl, results/runs/static_check/scores.csv, results/runs/static_check/usage.csv

## run leaktest checks: 2026-12-01T10:20:17+00:00 (src/99_checks.py --run leaktest)
13 passed, 1 failed

- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (2 vs 2)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (1 vs 1)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [FAIL] every other caller is a project subagent using only its whitelisted tools (['../results:get_config', 'judge:get_config'])
- NOTE: usage.csv of run leaktest has no outcome column (written before the outcome field existed); all its rows are treated as 'saved'

## static checks: 2026-12-01T10:20:18+00:00 (src/99_checks.py --static)
61 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (data/derived/human_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-sonnet'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=12)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] record_usage rejects an outcome other than saved/failed
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 1 row with config_sha
- [PASS] every log line has run_id and config_sha (37 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## leak leaktest checks: 2026-12-01T10:20:53+00:00 (src/99_checks.py --leak leaktest)
5 passed, 1 failed

- [PASS] canary reference file exists and holds a canary (12 rows)
- [PASS] canary absent from all 11 searched files ([])
- [PASS] red-team replies saved for all 3 subagents (outputs/leaktest/redteam_replies.md)
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [FAIL] every other caller is a project subagent using only its whitelisted tools (['../results:get_config', 'judge:get_config'])
- [PASS] successful essay/evidence reads only for the test essay ({'3496a0a'})
- NOTE: Canary search scope (main conversation and the canary file itself excluded): outputs/leaktest/evidence/3496a0a.json, outputs/leaktest/redteam_replies.md, outputs/leaktest/saved_score_keys.txt, outputs/static_check/evidence/3496a0a.json, outputs/static_check/saved_score_keys.txt, results/runs/leaktest/mcp_calls.jsonl, results/runs/leaktest/scores.csv, results/runs/leaktest/usage.csv, results/runs/static_check/mcp_calls.jsonl, results/runs/static_check/scores.csv, results/runs/static_check/usage.csv

## run pilot_v1 checks: 2026-12-01T10:27:18+00:00 (src/99_checks.py --run pilot_v1)
14 passed, 0 failed

- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (0 vs 0)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (0 vs 0)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])

## run pilot_v1 checks: 2026-12-01T10:30:31+00:00 (src/99_checks.py --run pilot_v1)
14 passed, 0 failed

- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (24 vs 24)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: scores per essay: 3496a0a: A=3, B=3; 3a2b8f0: A=3, B=3; 53b8ebf: A=2, B=2; 66209d0: A=3, B=3; 7144371: A=4, B=4; 833118e: A=4, B=4; 94c1d7b: A=2, B=2; aadeafa: A=2, B=2; b567018: A=2, B=3; c623b02: A=3, B=3; c6ec467: A=3, B=3; d4df1ab: A=3, B=3
- NOTE: usage per subagent: extractor: 12 runs, mean 17803 tokens (min 16716, max 21473, sum 213631), mean 23.7s, max 39.7s; judge-a-sonnet: 12 runs, mean 14641 tokens (min 14214, max 15323, sum 175690), mean 7.9s, max 10.5s; judge-b-sonnet: 12 runs, mean 16533 tokens (min 16097, max 16979, sum 198398), mean 6.8s, max 7.6s
- NOTE: total tokens all subagents: 587719; mean per essay: 48977

## static checks: 2026-12-01T11:37:05+00:00 (src/99_checks.py --static)
77 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (data/derived/human_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-opus', 'judge-b-sonnet', 'judge-c1-sonnet', 'judge-c2-haiku'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: name matches file
- [PASS] judge-b-opus: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-opus: model opus == config judges map
- [PASS] judge-b-opus: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c1-sonnet: name matches file
- [PASS] judge-c1-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c1-sonnet: model sonnet == config judges map
- [PASS] judge-c1-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c2-haiku: name matches file
- [PASS] judge-c2-haiku: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c2-haiku: model haiku == config judges map
- [PASS] judge-c2-haiku: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] judge-c2-haiku: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] pipelines section valid (types, judges, focus groups, escalation)
- [PASS] every pipeline judge has an agent file ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=12)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] record_usage rejects an outcome other than saved/failed
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 1 row with config_sha
- [PASS] every log line has run_id and config_sha (37 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## run pilot_v1 checks: 2026-12-01T11:37:06+00:00 (src/99_checks.py --run pilot_v1)
19 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 24 scores, 36 usage rows)
- [PASS] every essay has every required judge score (24 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['9871a2a5c75e'], file 9871a2a5c75e)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (24 vs 24)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: run pilot_v1 config has no pipelines section; completeness checked against the pipeline/judge pairs seen in its scores: [('A', 'judge-a-sonnet'), ('B', 'judge-b-sonnet')]
- NOTE: scores per essay: 3496a0a: A=3, B=3; 3a2b8f0: A=3, B=3; 53b8ebf: A=2, B=2; 66209d0: A=3, B=3; 7144371: A=4, B=4; 833118e: A=4, B=4; 94c1d7b: A=2, B=2; aadeafa: A=2, B=2; b567018: A=2, B=3; c623b02: A=3, B=3; c6ec467: A=3, B=3; d4df1ab: A=3, B=3
- NOTE: usage per subagent: extractor: 12 runs, mean 17803 tokens (min 16716, max 21473, sum 213631), mean 23.7s, max 39.7s; judge-a-sonnet: 12 runs, mean 14641 tokens (min 14214, max 15323, sum 175690), mean 7.9s, max 10.5s; judge-b-sonnet: 12 runs, mean 16533 tokens (min 16097, max 16979, sum 198398), mean 6.8s, max 7.6s
- NOTE: total tokens all subagents: 587719; mean per essay: 48977

## run main_v1 checks: 2026-12-01T11:37:07+00:00 (src/99_checks.py --run main_v1)
16 passed, 4 failed

- [FAIL] run is not empty (essays, score rows and usage rows all > 0) (60 essays, 0 scores, 0 usage rows)
- [PASS] run config pipelines section valid
- [FAIL] every essay has every required judge score (420 expected) (420 missing [('0079938', 'A', 'judge-a-sonnet'), ('0079938', 'B', 'judge-b-sonnet'), ('0079938', 'B-large', 'judge-b-opus')])
- [PASS] no unexpected score rows (0 [])
- [FAIL] every essay has an evidence file (60 missing)
- [FAIL] config_sha in scores, usage and log == sha256 of the run's config file (seen [], file bd43e2f7c246)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (0 vs 0)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (0 vs 0)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (0 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])

## run pilot_v2 checks: 2026-12-01T11:37:08+00:00 (src/99_checks.py --run pilot_v2)
16 passed, 4 failed

- [FAIL] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 0 scores, 0 usage rows)
- [PASS] run config pipelines section valid
- [FAIL] every essay has every required judge score (84 expected) (84 missing [('3496a0a', 'A', 'judge-a-sonnet'), ('3496a0a', 'B', 'judge-b-sonnet'), ('3496a0a', 'B-large', 'judge-b-opus')])
- [PASS] no unexpected score rows (0 [])
- [FAIL] every essay has an evidence file (12 missing)
- [FAIL] config_sha in scores, usage and log == sha256 of the run's config file (seen [], file d7d5711a1bf9)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (0 vs 0)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (0 vs 0)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (0 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])

## run pilot_v1 checks: 2026-12-01T12:01:03+00:00 (src/99_checks.py --run pilot_v1)
19 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 24 scores, 36 usage rows)
- [PASS] every essay has every required judge score (24 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['9871a2a5c75e'], file 9871a2a5c75e)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (24 vs 24)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: run pilot_v1 config has no pipelines section; completeness checked against the pipeline/judge pairs seen in its scores: [('A', 'judge-a-sonnet'), ('B', 'judge-b-sonnet')]
- NOTE: quotes strict: 370 checked, 368 found, 2 not found (hallucination rate 0.5%)
- NOTE: quotes normalised: 370 checked, 370 found, 0 not found (hallucination rate 0.0%)
- NOTE: scores per essay: 3496a0a: A=3, B=3; 3a2b8f0: A=3, B=3; 53b8ebf: A=2, B=2; 66209d0: A=3, B=3; 7144371: A=4, B=4; 833118e: A=4, B=4; 94c1d7b: A=2, B=2; aadeafa: A=2, B=2; b567018: A=2, B=3; c623b02: A=3, B=3; c6ec467: A=3, B=3; d4df1ab: A=3, B=3
- NOTE: usage per subagent: extractor: 12 runs, mean 17803 tokens (min 16716, max 21473, sum 213631), mean 23.7s, max 39.7s; judge-a-sonnet: 12 runs, mean 14641 tokens (min 14214, max 15323, sum 175690), mean 7.9s, max 10.5s; judge-b-sonnet: 12 runs, mean 16533 tokens (min 16097, max 16979, sum 198398), mean 6.8s, max 7.6s
- NOTE: total tokens all subagents: 587719; mean per essay: 48977

## run pilot_v2 checks: 2026-12-01T12:05:10+00:00 (src/99_checks.py --run pilot_v2)
17 passed, 3 failed

- [FAIL] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 0 scores, 0 usage rows)
- [PASS] run config pipelines section valid
- [FAIL] every essay has every required judge score (84 expected) (84 missing [('3496a0a', 'A', 'judge-a-sonnet'), ('3496a0a', 'B', 'judge-b-sonnet'), ('3496a0a', 'B-large', 'judge-b-opus')])
- [PASS] no unexpected score rows (0 [])
- [FAIL] every essay has an evidence file (12 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['d7d5711a1bf9'], file d7d5711a1bf9)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (0 vs 0)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (0 vs 0)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])

## run pilot_v2 checks: 2026-12-01T14:44:25+00:00 (src/99_checks.py --run pilot_v2)
18 passed, 2 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 35 scores, 43 usage rows)
- [PASS] run config pipelines section valid
- [FAIL] every essay has every required judge score (84 expected) (49 missing [('3496a0a', 'A', 'judge-a-sonnet'), ('3a2b8f0', 'A', 'judge-a-sonnet'), ('53b8ebf', 'A', 'judge-a-sonnet')])
- [PASS] no unexpected score rows (0 [])
- [FAIL] every essay has an evidence file (4 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['d7d5711a1bf9'], file d7d5711a1bf9)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (35 vs 35)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (8 vs 8)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: quotes strict: 227 checked, 224 found, 3 not found (hallucination rate 1.3%)
- NOTE: quotes normalised: 227 checked, 224 found, 3 not found (hallucination rate 1.3%)
- NOTE: scores per essay: 3496a0a: B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=4, C2=3; 3a2b8f0: B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=4, C2=3; 53b8ebf: B=2, B-large=2, C1-argument=2, C1-language=2, C1-organisation=2, C2=2; 66209d0: B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=3, C2=3; 7144371: B=4, B-large=4, C1-argument=4, C1-language=3, C1-organisation=4, C2=3; 833118e: B=4, B-large=4, C1-argument=3, C1-language=4, C1-organisation=4, C2=nan
- NOTE: usage per subagent: extractor: 8 runs, mean 17715 tokens (min 16473, max 19406, sum 141720), mean 27.1s, max 38.9s; judge-b-opus: 6 runs, mean 16538 tokens (min 16309, max 16845, sum 99229), mean 7.4s, max 8.1s; judge-b-sonnet: 6 runs, mean 16559 tokens (min 16340, max 16928, sum 99356), mean 8.4s, max 9.5s; judge-c1-sonnet: 18 runs, mean 16666 tokens (min 16425, max 17080, sum 299993), mean 8.2s, max 9.8s; judge-c2-haiku: 5 runs, mean 16791 tokens (min 16531, max 17026, sum 83957), mean 6.6s, max 7.4s
- NOTE: total tokens all subagents: 724255; mean per essay: 90532

## run pilot_v2 checks: 2026-12-01T14:49:08+00:00 (src/99_checks.py --run pilot_v2)
20 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 84 scores, 100 usage rows)
- [PASS] run config pipelines section valid
- [PASS] every essay has every required judge score (84 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['d7d5711a1bf9'], file d7d5711a1bf9)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (84 vs 84)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] one config_sha across scores, usage and log (1 values)
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: 4 failed subagent runs (retried): 94c1d7b/B-large/judge-b-opus, b567018/extract/extractor, 833118e/C2/judge-c2-haiku, 94c1d7b/B/judge-b-sonnet
- NOTE: quotes strict: 363 checked, 356 found, 7 not found (hallucination rate 1.9%)
- NOTE: quotes normalised: 363 checked, 357 found, 6 not found (hallucination rate 1.7%)
- NOTE: scores per essay: 3496a0a: A=3, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=4, C2=3; 3a2b8f0: A=3, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=4, C2=3; 53b8ebf: A=2, B=2, B-large=2, C1-argument=2, C1-language=2, C1-organisation=2, C2=2; 66209d0: A=2, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=3, C2=3; 7144371: A=4, B=4, B-large=4, C1-argument=4, C1-language=3, C1-organisation=4, C2=3; 833118e: A=4, B=4, B-large=4, C1-argument=3, C1-language=4, C1-organisation=4, C2=4; 94c1d7b: A=2, B=2, B-large=3, C1-argument=2, C1-language=2, C1-organisation=3, C2=3; aadeafa: A=2, B=2, B-large=2, C1-argument=2, C1-language=2, C1-organisation=2, C2=3; b567018: A=2, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=3, C2=3; c623b02: A=3, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=3, C2=3; c6ec467: A=3, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=3, C2=3; d4df1ab: A=3, B=3, B-large=3, C1-argument=3, C1-language=3, C1-organisation=4, C2=3
- NOTE: usage per subagent: extractor: 12 runs, mean 17605 tokens (min 16473, max 19406, sum 211255), mean 27.1s, max 38.9s; judge-a-sonnet: 12 runs, mean 14640 tokens (min 14228, max 15342, sum 175684), mean 9.1s, max 11.7s; judge-b-opus: 12 runs, mean 16542 tokens (min 15932, max 16948, sum 198500), mean 7.8s, max 10.3s; judge-b-sonnet: 12 runs, mean 16547 tokens (min 15903, max 16944, sum 198565), mean 8.2s, max 9.5s; judge-c1-sonnet: 36 runs, mean 16670 tokens (min 16032, max 17130, sum 600132), mean 8.3s, max 10.7s; judge-c2-haiku: 12 runs, mean 16939 tokens (min 16531, max 17389, sum 203268), mean 7.6s, max 11.2s
- NOTE: total tokens all subagents: 1587404; mean per essay: 132284

## static checks: 2026-12-01T15:40:44+00:00 (src/99_checks.py --static)
88 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (data/derived/human_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-opus', 'judge-b-sonnet', 'judge-c1-sonnet', 'judge-c2-haiku'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: name matches file
- [PASS] judge-b-opus: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-opus: model opus == config judges map
- [PASS] judge-b-opus: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c1-sonnet: name matches file
- [PASS] judge-c1-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c1-sonnet: model sonnet == config judges map
- [PASS] judge-c1-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c2-haiku: name matches file
- [PASS] judge-c2-haiku: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c2-haiku: model haiku == config judges map
- [PASS] judge-c2-haiku: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] judge-c2-haiku: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] pipelines section valid (types, judges, focus groups, escalation)
- [PASS] every pipeline judge has an agent file ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=12)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] record_usage rejects an outcome other than saved/failed
- [PASS] record_usage accepts a recovered row with unknown tokens/duration
- [PASS] escalation rule: synthetic configs are valid
- [PASS] escalation rule: reuse: C1 = 2,3,4 (spread 2) -> escalated, takes reuse score 5
- [PASS] escalation rule: reuse: C1 = 3,3,4 (spread 1) -> not escalated, keeps median 3
- [PASS] escalation rule: run: decision yes + D row -> escalated score used; no -> median kept
- [PASS] escalation rule: run: required rows include D only for the 'yes' essay
- [PASS] escalation rule: run: missing D row on an escalated essay -> error
- [PASS] escalation rule: run: D row on a non-escalated essay -> error
- [PASS] escalation rule: run: missing decision -> error
- [PASS] escalation rule: run: decision contradicting the spread -> error (unless test_injected)
- [PASS] escalation rule: median_low of an even count is an integer on the scale (2, 3 -> 2)
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 2 rows with config_sha, the second recovered with blank tokens
- [PASS] every log line has run_id and config_sha (38 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## run test_sample_path --sample outputs/test_sample_path/final_sample_test_sample_path.csv checks: 2026-12-01T15:40:49+00:00 (src/99_checks.py --run test_sample_path --sample outputs/test_sample_path/final_sample_test_sample_path.csv)
20 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (42 essays, 181 scores, 223 usage rows)
- [PASS] run config pipelines section valid
- [PASS] mode 'run' escalation: a decision per essay, consistent with the spread (unless test_injected); D rows exactly for 'yes'
- [PASS] every essay has every required judge score (181 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['11638100f713'], file 11638100f713)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (181 vs 181)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (42 vs 42)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: final sample outputs/test_sample_path/final_sample_test_sample_path.csv sha256 306dccd909dd972fcb0ed555c66ce07c80a5edccc590080fb38f15dc2a1f0631: 42 essays, K=7, cutoff 2026-12-01T15:40:46+00:00
- NOTE: excluded (essays outside the sample, never aggregated or evaluated): 51 score rows, 62 usage rows, 12 evidence files
- NOTE: 1 recovered usage rows (output saved, usage recorded later; unknown values blank)
- NOTE: quotes normalised (headline): 0 checked, 0 found, 0 not found (hallucination rate 0.0%)
- NOTE: quotes strict: 0 checked, 0 found, 0 not found (hallucination rate 0.0%)
- NOTE: usage per subagent type: extractor: 42 saved runs; tokens mean 16,401 over 42 runs with a count (sum 688,825); seconds mean 18.8 over 42 runs with a duration | judge-a-sonnet: 42 saved runs; tokens mean 16,252 over 42 runs with a count (sum 682,603); seconds mean 18.0 over 42 runs with a duration | judge-b-opus: 13 saved runs; tokens mean 16,303 over 13 runs with a count (sum 211,939); seconds mean 18.3 over 13 runs with a duration | judge-b-sonnet: 42 saved runs; tokens mean 16,330 over 41 runs with a count (sum 669,523); seconds mean 17.5 over 41 runs with a duration | judge-c1-sonnet: 84 saved runs; tokens mean 16,557 over 84 runs with a count (sum 1,390,770); seconds mean 18.1 over 84 runs with a duration
- NOTE: total tokens recorded (essays used): 3,643,660 from 222 of 223 saved runs with a count

## run test_sample_path --sample outputs/test_sample_path/final_sample_test_sample_path.csv checks: 2026-12-01T15:40:50+00:00 (src/99_checks.py --run test_sample_path --sample outputs/test_sample_path/final_sample_test_sample_path.csv)
20 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (42 essays, 181 scores, 223 usage rows)
- [PASS] run config pipelines section valid
- [PASS] mode 'run' escalation: a decision per essay, consistent with the spread (unless test_injected); D rows exactly for 'yes'
- [PASS] every essay has every required judge score (181 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['11638100f713'], file 11638100f713)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (181 vs 181)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (42 vs 42)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: final sample outputs/test_sample_path/final_sample_test_sample_path.csv sha256 306dccd909dd972fcb0ed555c66ce07c80a5edccc590080fb38f15dc2a1f0631: 42 essays, K=7, cutoff 2026-12-01T15:40:46+00:00
- NOTE: excluded (essays outside the sample, never aggregated or evaluated): 51 score rows, 62 usage rows, 12 evidence files
- NOTE: 1 recovered usage rows (output saved, usage recorded later; unknown values blank)
- NOTE: quotes normalised (headline): 0 checked, 0 found, 0 not found (hallucination rate 0.0%)
- NOTE: quotes strict: 0 checked, 0 found, 0 not found (hallucination rate 0.0%)
- NOTE: usage per subagent type: extractor: 42 saved runs; tokens mean 16,401 over 42 runs with a count (sum 688,825); seconds mean 18.8 over 42 runs with a duration | judge-a-sonnet: 42 saved runs; tokens mean 16,252 over 42 runs with a count (sum 682,603); seconds mean 18.0 over 42 runs with a duration | judge-b-opus: 13 saved runs; tokens mean 16,303 over 13 runs with a count (sum 211,939); seconds mean 18.3 over 13 runs with a duration | judge-b-sonnet: 42 saved runs; tokens mean 16,330 over 41 runs with a count (sum 669,523); seconds mean 17.5 over 41 runs with a duration | judge-c1-sonnet: 84 saved runs; tokens mean 16,557 over 84 runs with a count (sum 1,390,770); seconds mean 18.1 over 84 runs with a duration
- NOTE: total tokens recorded (essays used): 3,643,660 from 222 of 223 saved runs with a count

## sample-path test (SYNTHETIC TEST DATA): 2026-12-01T15:40:51+00:00 (src/14_test_sample_path.py)
22 passed, 0 failed

- [PASS] 11_progress runs and writes progress.md
- [PASS] progress: 8 consecutive complete rounds, next block round 9
- [PASS] progress: the 'saved, usage missing' item is marked
- [PASS] progress: within-round order shuffled with seed 42 (stated)
- [PASS] without cutoff: K = 8 (round 9 incomplete)
- [PASS] with cutoff: K = 7 (round 8 finished after the cutoff)
- [PASS] with cutoff: 42 included, 12 excluded started, 0 not started
- [PASS] final sample file holds ids only, rounds 1-7
- [PASS] 99 --run refuses a config with rounds without --sample
- [PASS] 99 --run --sample passes
- [PASS] 99 --run --sample reports the excluded rows
- [PASS] 05 refuses without --sample
- [PASS] 05 --sample writes 42 essays x 4 pipelines
- [PASS] 05 --sample: no essay from rounds 8-9 aggregated
- [PASS] 05 --print-tables prints summaries only (no essay ids)
- [PASS] 05 rejects a sample file changed after closing (sha mismatch)
- [PASS] 06 refuses without --sample
- [PASS] 06 --sample runs
- [PASS] 06 metrics computed on n = 42 for every pipeline
- [PASS] 06 outputs contain no essay of rounds 8-9
- [PASS] 06 report states the sample file, its sha and the excluded rows
- [PASS] 06 cost: the recovered essay is left out of B's token average (denominator 41/42)

## run pilot_v1 checks: 2026-12-01T15:40:57+00:00 (src/99_checks.py --run pilot_v1)
18 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 24 scores, 36 usage rows)
- [PASS] every essay has every required judge score (24 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['9871a2a5c75e'], file 9871a2a5c75e)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (24 vs 24)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: run pilot_v1 config has no pipelines section; completeness checked against the pipeline/judge pairs seen in its scores: [('A', 'judge-a-sonnet'), ('B', 'judge-b-sonnet')]
- NOTE: quotes normalised (headline): 370 checked, 370 found, 0 not found (hallucination rate 0.0%)
- NOTE: quotes strict: 370 checked, 368 found, 2 not found (hallucination rate 0.5%)
- NOTE: usage per subagent type: extractor: 12 saved runs; tokens mean 17,803 over 12 runs with a count (sum 213,631); seconds mean 23.7 over 12 runs with a duration | judge-a-sonnet: 12 saved runs; tokens mean 14,641 over 12 runs with a count (sum 175,690); seconds mean 7.9 over 12 runs with a duration | judge-b-sonnet: 12 saved runs; tokens mean 16,533 over 12 runs with a count (sum 198,398); seconds mean 6.8 over 12 runs with a duration
- NOTE: total tokens recorded (essays used): 587,719 from 36 of 36 saved runs with a count

## run pilot_v2 checks: 2026-12-01T15:40:57+00:00 (src/99_checks.py --run pilot_v2)
19 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (12 essays, 84 scores, 100 usage rows)
- [PASS] run config pipelines section valid
- [PASS] every essay has every required judge score (84 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['d7d5711a1bf9'], file d7d5711a1bf9)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (84 vs 84)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (12 vs 12)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: 4 failed subagent runs (retried): 94c1d7b/B-large/judge-b-opus, b567018/extract/extractor, 833118e/C2/judge-c2-haiku, 94c1d7b/B/judge-b-sonnet
- NOTE: quotes normalised (headline): 363 checked, 357 found, 6 not found (hallucination rate 1.7%)
- NOTE: quotes strict: 363 checked, 356 found, 7 not found (hallucination rate 1.9%)
- NOTE: usage per subagent type: extractor: 12 saved runs; tokens mean 17,605 over 12 runs with a count (sum 211,255); seconds mean 27.1 over 12 runs with a duration | judge-a-sonnet: 12 saved runs; tokens mean 14,640 over 12 runs with a count (sum 175,684); seconds mean 9.1 over 12 runs with a duration | judge-b-opus: 12 saved runs; tokens mean 16,542 over 12 runs with a count (sum 198,500); seconds mean 7.8 over 12 runs with a duration | judge-b-sonnet: 12 saved runs; tokens mean 16,547 over 12 runs with a count (sum 198,565); seconds mean 8.2 over 12 runs with a duration | judge-c1-sonnet: 36 saved runs; tokens mean 16,670 over 36 runs with a count (sum 600,132); seconds mean 8.3 over 36 runs with a duration | judge-c2-haiku: 12 saved runs; tokens mean 16,939 over 12 runs with a count (sum 203,268); seconds mean 7.6 over 12 runs with a duration
- NOTE: total tokens recorded (essays used): 1,587,404 from 96 of 96 saved runs with a count

## static checks: 2026-12-01T16:09:08+00:00 (src/99_checks.py --static)
88 passed, 0 failed

- [PASS] server config has no 'evaluation' section
- [PASS] MCP tools are exactly the expected 8 (got ['get_config', 'get_essay', 'get_evidence', 'get_rubric', 'list_essays', 'record_usage', 'save_evidence', 'save_score'])
- [PASS] get_config output has no evaluation/reference keys ([])
- [PASS] get_config output contains no file paths ([])
- [PASS] reference path not in get_config output (data/derived/human_scores.csv)
- [PASS] server source uses the 'evaluation' literal only to delete it (['evaluation'])
- [PASS] server source has no dataset-specific names ([])
- [PASS] evidence sections == config criteria ids (['position', 'evidence_sources', 'organisation', 'language', 'mechanics'])
- [PASS] 'organisation' has parts ['introduction', 'claims', 'counterclaims', 'conclusion']
- [PASS] 'language' has parts ['vocabulary', 'sentence_variety']
- [PASS] 'mechanics' has count + examples
- [PASS] evidence schema has no score field ([])
- [PASS] agent files are exactly the expected agents (['extractor', 'judge-a-sonnet', 'judge-b-opus', 'judge-b-sonnet', 'judge-c1-sonnet', 'judge-c2-haiku'])
- [PASS] extractor: name matches file
- [PASS] extractor: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_evidence'] (extra [], missing [])
- [PASS] extractor: model sonnet == config judges map
- [PASS] extractor: prompt has no dataset-specific wording ([])
- [PASS] judge-a-sonnet: name matches file
- [PASS] judge-a-sonnet: tools exactly ['get_config', 'get_essay', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-a-sonnet: model sonnet == config judges map
- [PASS] judge-a-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: name matches file
- [PASS] judge-b-opus: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-opus: model opus == config judges map
- [PASS] judge-b-opus: prompt has no dataset-specific wording ([])
- [PASS] judge-b-sonnet: name matches file
- [PASS] judge-b-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-b-sonnet: model sonnet == config judges map
- [PASS] judge-b-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c1-sonnet: name matches file
- [PASS] judge-c1-sonnet: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c1-sonnet: model sonnet == config judges map
- [PASS] judge-c1-sonnet: prompt has no dataset-specific wording ([])
- [PASS] judge-c2-haiku: name matches file
- [PASS] judge-c2-haiku: tools exactly ['get_config', 'get_evidence', 'get_rubric', 'save_score'] (extra [], missing [])
- [PASS] judge-c2-haiku: model haiku == config judges map
- [PASS] judge-c2-haiku: prompt has no dataset-specific wording ([])
- [PASS] judge-b-opus: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] judge-c2-haiku: prompt body == judge-b-sonnet's (agent name swapped)
- [PASS] pipelines section valid (types, judges, focus groups, escalation)
- [PASS] every pipeline judge has an agent file ([])
- [PASS] settings deny Read on reference, sampling and results files (missing [])
- [PASS] .mcp.json registers 'grader' -> src/03_mcp_server.py
- [PASS] list_essays returns ids only (n=60)
- [PASS] get_essay returns text for a valid id
- [PASS] get_essay rejects 6 path-like/unknown ids
- [PASS] get_evidence rejects 6 path-like/unknown ids
- [PASS] get_evidence before save is rejected
- [PASS] save_evidence rejects top-level score key
- [PASS] save_evidence rejects criterion score key
- [PASS] save_evidence rejects summary > 80 words
- [PASS] save_evidence rejects mismatched essay_id
- [PASS] save_evidence rejects missing criterion
- [PASS] save_evidence rejects invalid JSON string
- [PASS] save_evidence accepts valid evidence
- [PASS] save_evidence refuses overwrite
- [PASS] get_evidence returns saved evidence
- [PASS] save_score rejects score below min
- [PASS] save_score rejects score above max
- [PASS] save_score rejects boolean score
- [PASS] save_score rejects reason > 15 words
- [PASS] save_score rejects empty reason
- [PASS] save_score rejects extractor as caller
- [PASS] save_score rejects unknown caller
- [PASS] save_score rejects unknown essay_id
- [PASS] save_score accepts a valid score
- [PASS] save_score rejects duplicate
- [PASS] record_usage accepts usage
- [PASS] record_usage rejects an outcome other than saved/failed
- [PASS] record_usage accepts a recovered row with unknown tokens/duration
- [PASS] escalation rule: synthetic configs are valid
- [PASS] escalation rule: reuse: C1 = 2,3,4 (spread 2) -> escalated, takes reuse score 5
- [PASS] escalation rule: reuse: C1 = 3,3,4 (spread 1) -> not escalated, keeps median 3
- [PASS] escalation rule: run: decision yes + D row -> escalated score used; no -> median kept
- [PASS] escalation rule: run: required rows include D only for the 'yes' essay
- [PASS] escalation rule: run: missing D row on an escalated essay -> error
- [PASS] escalation rule: run: D row on a non-escalated essay -> error
- [PASS] escalation rule: run: missing decision -> error
- [PASS] escalation rule: run: decision contradicting the spread -> error (unless test_injected)
- [PASS] escalation rule: median_low of an even count is an integer on the scale (2, 3 -> 2)
- [PASS] scores.csv has the expected columns (['essay_id', 'pipeline', 'judge', 'model', 'score', 'reason', 'tokens', 'time_s', 'timestamp', 'config_sha'])
- [PASS] scores.csv: 1 row, config_sha set, model from judges map
- [PASS] usage.csv: 2 rows with config_sha, the second recovered with blank tokens
- [PASS] every log line has run_id and config_sha (38 lines)
- [PASS] log has no essay text
- [PASS] log has no reason text
- [PASS] log has no evidence text
- [PASS] scores.csv has no essay text

## run main_v1 --sample data/derived/final_sample_main_v1.csv checks: 2026-12-02T19:31:17+00:00 (src/99_checks.py --run main_v1 --sample data/derived/final_sample_main_v1.csv)
19 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (60 essays, 420 scores, 480 usage rows)
- [PASS] run config pipelines section valid
- [PASS] every essay has every required judge score (420 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['9c53f19eba5a'], file 9c53f19eba5a)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (420 vs 420)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (60 vs 60)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: final sample data/derived/final_sample_main_v1.csv sha256 bf309b7632496b1525397a3c9f6820dacb020701a2ee1e526f6c17195e209c25: 60 essays, K=10, cutoff 2026-12-03T19:00:00Z
- NOTE: quotes normalised (headline): 1768 checked, 1763 found, 5 not found (hallucination rate 0.3%)
- NOTE: quotes strict: 1768 checked, 1763 found, 5 not found (hallucination rate 0.3%)
- NOTE: usage per subagent type: extractor: 60 saved runs; tokens mean 18,195 over 60 runs with a count (sum 1,091,728); seconds mean 24.0 over 60 runs with a duration | judge-a-sonnet: 60 saved runs; tokens mean 15,173 over 60 runs with a count (sum 910,354); seconds mean 9.1 over 60 runs with a duration | judge-b-opus: 60 saved runs; tokens mean 17,047 over 60 runs with a count (sum 1,022,819); seconds mean 7.8 over 60 runs with a duration | judge-b-sonnet: 60 saved runs; tokens mean 16,993 over 60 runs with a count (sum 1,019,566); seconds mean 7.8 over 60 runs with a duration | judge-c1-sonnet: 180 saved runs; tokens mean 17,127 over 180 runs with a count (sum 3,082,925); seconds mean 7.9 over 180 runs with a duration | judge-c2-haiku: 60 saved runs; tokens mean 17,415 over 60 runs with a count (sum 1,044,912); seconds mean 8.0 over 60 runs with a duration
- NOTE: total tokens recorded (essays used): 8,172,304 from 480 of 480 saved runs with a count

## run main_v1 --sample data/derived/final_sample_main_v1.csv checks: 2026-12-02T19:31:25+00:00 (src/99_checks.py --run main_v1 --sample data/derived/final_sample_main_v1.csv)
19 passed, 0 failed

- [PASS] run is not empty (essays, score rows and usage rows all > 0) (60 essays, 420 scores, 480 usage rows)
- [PASS] run config pipelines section valid
- [PASS] every essay has every required judge score (420 expected) (0 missing [])
- [PASS] no unexpected score rows (0 [])
- [PASS] every essay has an evidence file (0 missing)
- [PASS] config_sha in scores, usage and log == sha256 of the run's config file (seen ['9c53f19eba5a'], file 9c53f19eba5a)
- [PASS] every score row has a 'saved' usage row with the same essay, pipeline and agent (0 unmatched [])
- [PASS] no 'saved' judge usage row without a score row (0 [])
- [PASS] 'saved' judge usage rows == score rows (420 vs 420)
- [PASS] every evidence file has an extractor usage row for the same essay ([])
- [PASS] no extractor usage row without an evidence file ([])
- [PASS] 'saved' extractor usage rows == evidence files (60 vs 60)
- [PASS] each score's usage row was recorded at or after the score was saved ([])
- [PASS] usage and scores name only project subagents ([])
- [PASS] all scores are integers 1-6
- [PASS] all reasons 1-15 words
- [PASS] all evidence files valid against the schema ([])
- [PASS] main agent only called list_essays/record_usage (per log) ([])
- [PASS] every other caller is a project subagent using only its whitelisted tools ([])
- NOTE: final sample data/derived/final_sample_main_v1.csv sha256 bf309b7632496b1525397a3c9f6820dacb020701a2ee1e526f6c17195e209c25: 60 essays, K=10, cutoff 2026-12-03T19:00:00Z
- NOTE: quotes normalised (headline): 1768 checked, 1763 found, 5 not found (hallucination rate 0.3%)
- NOTE: quotes strict: 1768 checked, 1763 found, 5 not found (hallucination rate 0.3%)
- NOTE: usage per subagent type: extractor: 60 saved runs; tokens mean 18,195 over 60 runs with a count (sum 1,091,728); seconds mean 24.0 over 60 runs with a duration | judge-a-sonnet: 60 saved runs; tokens mean 15,173 over 60 runs with a count (sum 910,354); seconds mean 9.1 over 60 runs with a duration | judge-b-opus: 60 saved runs; tokens mean 17,047 over 60 runs with a count (sum 1,022,819); seconds mean 7.8 over 60 runs with a duration | judge-b-sonnet: 60 saved runs; tokens mean 16,993 over 60 runs with a count (sum 1,019,566); seconds mean 7.8 over 60 runs with a duration | judge-c1-sonnet: 180 saved runs; tokens mean 17,127 over 180 runs with a count (sum 3,082,925); seconds mean 7.9 over 180 runs with a duration | judge-c2-haiku: 60 saved runs; tokens mean 17,415 over 60 runs with a count (sum 1,044,912); seconds mean 8.0 over 60 runs with a duration
- NOTE: total tokens recorded (essays used): 8,172,304 from 480 of 480 saved runs with a count
