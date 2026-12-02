# Evaluation: run test_sample_path

Made by `src/06_evaluate.py` on 2026-12-01T15:40:51+00:00.
Config `configs/test_sample_path.yaml` (sha256 11638100f713d175a49ed63e2cd7b378a7d3a2cbc84f18a30010100309f2f9ac). Run checks (`src/99_checks.py --run test_sample_path`)
passed before the reference scores were read. Bootstrap: 200 resamples of essays, seed 42,
percentile 95% intervals; differences use paired resamples.
Essays evaluated: the final sample `outputs/test_sample_path/final_sample_test_sample_path.csv` (sha256 306dccd909dd972fcb0ed555c66ce07c80a5edccc590080fb38f15dc2a1f0631), 42 essays, K = 7 rounds, cutoff 2026-12-01T15:40:46+00:00. 51 judge score rows of essays outside the sample were excluded and never evaluated.

## Agreement with reference scores
| pipeline | n | qwk | qwk_ci_low | qwk_ci_high | qwk_nan_resamples | exact | exact_ci_low | exact_ci_high | within1 | within1_ci_low | within1_ci_high |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 42 | 0.929 | 0.888 | 0.955 | 0 | 0.571 | 0.429 | 0.714 | 1.000 | 1.000 | 1.000 |
| B | 42 | 0.908 | 0.865 | 0.942 | 0 | 0.476 | 0.333 | 0.643 | 1.000 | 1.000 | 1.000 |
| C1 | 42 | 0.861 | 0.780 | 0.935 | 0 | 0.762 | 0.643 | 0.881 | 0.786 | 0.667 | 0.905 |
| D | 42 | 0.996 | 0.985 | 1.000 | 0 | 0.976 | 0.929 | 1.000 | 1.000 | 1.000 | 1.000 |

## Differences between pipelines (first minus second)
A difference is "clear" only if its 95% interval excludes 0; otherwise "inconclusive".
| comparison | metric | difference | ci_low | ci_high | nan_resamples | verdict |
|---|---|---|---|---|---|---|
| B - A | qwk | -0.021 | -0.057 | 0.021 | 0 | inconclusive |
| B - A | exact | -0.095 | -0.263 | 0.120 | 0 | inconclusive |
| B - A | within1 | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| C1 - B | qwk | -0.047 | -0.123 | 0.028 | 0 | inconclusive |
| C1 - B | exact | 0.286 | 0.095 | 0.476 | 0 | clear |
| C1 - B | within1 | -0.214 | -0.333 | -0.095 | 0 | clear |
| D - C1 | qwk | 0.135 | 0.065 | 0.220 | 0 | clear |
| D - C1 | exact | 0.214 | 0.095 | 0.333 | 0 | clear |
| D - C1 | within1 | 0.214 | 0.095 | 0.333 | 0 | clear |

## Scale extremes (min = 1, max = 6)
| source | n_min | n_max | share_min | share_max |
|---|---|---|---|---|
| reference | 7 | 7 | 0.167 | 0.167 |
| A | 8 | 8 | 0.190 | 0.190 |
| B | 6 | 8 | 0.143 | 0.190 |
| C1 | 12 | 6 | 0.286 | 0.143 |
| D | 8 | 7 | 0.190 | 0.167 |

## Panel spread and escalation
| pipeline | spread | n_essays | share |
|---|---|---|---|
| C1 | 0 | 19 | 0.452 |
| C1 | 1 | 10 | 0.238 |
| C1 | 2 | 13 | 0.310 |
| D | >=2 (escalated) | 13 | 0.310 |

## Tokens, time and approximate cost
| pipeline | n_essays | n_tokens | tokens_per_essay | n_seconds | seconds_per_essay | est_usd_per_essay |
|---|---|---|---|---|---|---|
| A | 42 | 42 | 16252.452 | 42 | 18.012 | 0.033 |
| B | 42 | 41 | 32734.024 | 41 | 36.189 | 0.065 |
| C1 | 42 | 42 | 49514.167 | 42 | 55.063 | 0.099 |
| D | 42 | 42 | 54560.333 | 42 | 60.731 | 0.119 |

Cost is approximate: Claude Code reports one token total per subagent run, so every token is priced
at the model's input price (claude-api skill model table (cached 2026-11-03), Anthropic first-party API list prices). Output tokens cost more, so the true cost is higher.
Claude Code's subagent model aliases haiku / sonnet / opus are assumed to be Claude Haiku 5.5 / Sonnet 5.5 / Opus 5.5. Not verified. Seconds are summed subagent durations (Claude Code duration_ms, as if run one
after another). An essay is left out of a pipeline's token or time average when any of its component
runs lacks that measurement (failed attempts or recovered rows without a value); n_tokens and
n_seconds are the denominators. Recovered usage rows among the essays used: 1.

## Notes
- **D** escalated for real: judge-b-opus was called for each escalated essay.
- These are agreement measures on this sample; they do not by themselves show why one pipeline
  agrees more than another.
