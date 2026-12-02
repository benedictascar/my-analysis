# Evaluation: run main_v1

Made by `src/06_evaluate.py` on 2026-12-02T19:31:26+00:00.
Config `configs/aes2_main.yaml` (sha256 9c53f19eba5a95e26024cccaa67d60c4fa592ea4202a05e3233b4f05b7017fac). Run checks (`src/99_checks.py --run main_v1`)
passed before the reference scores were read. Bootstrap: 2000 resamples of essays, seed 42,
percentile 95% intervals; differences use paired resamples.
Essays evaluated: the final sample `data/derived/final_sample_main_v1.csv` (sha256 bf309b7632496b1525397a3c9f6820dacb020701a2ee1e526f6c17195e209c25), 60 essays, K = 10 rounds, cutoff 2026-12-03T19:00:00Z. 0 judge score rows of essays outside the sample were excluded and never evaluated.

## Agreement with reference scores
| pipeline | n | qwk | qwk_ci_low | qwk_ci_high | qwk_nan_resamples | exact | exact_ci_low | exact_ci_high | within1 | within1_ci_low | within1_ci_high |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 60 | 0.543 | 0.428 | 0.641 | 0 | 0.233 | 0.133 | 0.334 | 0.717 | 0.600 | 0.833 |
| B | 60 | 0.487 | 0.374 | 0.587 | 0 | 0.283 | 0.167 | 0.400 | 0.683 | 0.566 | 0.800 |
| B-large | 60 | 0.527 | 0.418 | 0.617 | 0 | 0.333 | 0.217 | 0.450 | 0.683 | 0.566 | 0.800 |
| C1 | 60 | 0.504 | 0.397 | 0.595 | 0 | 0.267 | 0.167 | 0.383 | 0.683 | 0.550 | 0.800 |
| C2 | 60 | 0.487 | 0.374 | 0.587 | 0 | 0.283 | 0.167 | 0.400 | 0.683 | 0.566 | 0.800 |
| D | 60 | 0.504 | 0.397 | 0.595 | 0 | 0.267 | 0.167 | 0.383 | 0.683 | 0.550 | 0.800 |

## Differences between pipelines (first minus second)
A difference is "clear" only if its 95% interval excludes 0; otherwise "inconclusive".
| comparison | metric | difference | ci_low | ci_high | nan_resamples | verdict |
|---|---|---|---|---|---|---|
| B - A | qwk | -0.056 | -0.135 | 0.023 | 0 | inconclusive |
| B - A | exact | 0.050 | -0.050 | 0.150 | 0 | inconclusive |
| B - A | within1 | -0.033 | -0.100 | 0.033 | 0 | inconclusive |
| C1 - B | qwk | 0.018 | -0.041 | 0.080 | 0 | inconclusive |
| C1 - B | exact | -0.017 | -0.050 | 0.000 | 0 | inconclusive |
| C1 - B | within1 | 0.000 | -0.050 | 0.050 | 0 | inconclusive |
| C2 - B | qwk | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| C2 - B | exact | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| C2 - B | within1 | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| C2 - C1 | qwk | -0.018 | -0.080 | 0.041 | 0 | inconclusive |
| C2 - C1 | exact | 0.017 | 0.000 | 0.050 | 0 | inconclusive |
| C2 - C1 | within1 | 0.000 | -0.050 | 0.050 | 0 | inconclusive |
| D - C1 | qwk | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| D - C1 | exact | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| D - C1 | within1 | 0.000 | 0.000 | 0.000 | 0 | inconclusive |
| B-large - C2 | qwk | 0.040 | 0.004 | 0.093 | 0 | clear |
| B-large - C2 | exact | 0.050 | 0.000 | 0.100 | 0 | inconclusive |
| B-large - C2 | within1 | 0.000 | 0.000 | 0.000 | 0 | inconclusive |

## Scale extremes (min = 1, max = 6)
| source | n_min | n_max | share_min | share_max |
|---|---|---|---|---|
| reference | 10 | 10 | 0.167 | 0.167 |
| A | 1 | 0 | 0.017 | 0.000 |
| B | 0 | 0 | 0.000 | 0.000 |
| B-large | 0 | 0 | 0.000 | 0.000 |
| C1 | 0 | 0 | 0.000 | 0.000 |
| C2 | 0 | 0 | 0.000 | 0.000 |
| D | 0 | 0 | 0.000 | 0.000 |

## Panel spread and escalation
| pipeline | spread | n_essays | share |
|---|---|---|---|
| C1 | 0 | 38 | 0.633 |
| C1 | 1 | 22 | 0.367 |
| C2 | 0 | 42 | 0.700 |
| C2 | 1 | 18 | 0.300 |
| D | >=2 (escalated) | 0 | 0.000 |

## Tokens, time and approximate cost
| pipeline | n_essays | n_tokens | tokens_per_essay | n_seconds | seconds_per_essay | est_usd_per_essay |
|---|---|---|---|---|---|---|
| A | 60 | 60 | 15172.567 | 60 | 9.133 | 0.030 |
| B | 60 | 60 | 35188.233 | 60 | 31.748 | 0.070 |
| B-large | 60 | 60 | 35242.450 | 60 | 31.766 | 0.105 |
| C1 | 60 | 60 | 69577.550 | 60 | 47.738 | 0.139 |
| C2 | 60 | 60 | 69650.417 | 60 | 47.485 | 0.140 |
| D | 60 | 60 | 69577.550 | 60 | 47.738 | 0.139 |

Cost is approximate: Claude Code reports one token total per subagent run, so every token is priced
at the model's input price (claude-api skill model table (cached 2026-11-03), Anthropic first-party API list prices). Output tokens cost more, so the true cost is higher.
Claude Code's subagent model aliases haiku / sonnet / opus are assumed to be Claude Haiku 5.5 / Sonnet 5.5 / Opus 5.5. Not verified. Seconds are summed subagent durations (Claude Code duration_ms, as if run one
after another). An essay is left out of a pipeline's token or time average when any of its component
runs lacks that measurement (failed attempts or recovered rows without a value); n_tokens and
n_seconds are the denominators. Recovered usage rows among the essays used: 0.

## Notes
- **D** is an escalation policy applied to existing scores: where the C1 spread is >= 2, the score already saved under B-large (judge-b-opus) replaces the median. No new call was made; its cost counts those judge-b-opus tokens.
- These are agreement measures on this sample; they do not by themselves show why one pipeline
  agrees more than another.
