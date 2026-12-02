# Results

> Final results for run `main_v1`: 60 essays (10 complete rounds), closed before any comparison with the human scores. Every number below comes from `results/evaluation/main_v1__final_sample_main_v1/` (made by `src/06_evaluate.py`) unless stated otherwise. QWK and exact agreement were also recomputed independently, outside Claude Code, and match to three decimals ([dated log](../mistakes.md)).

## Question

Which architecture for an AI essay grader best reproduces human holistic scores (1–6), and what does each added component (evidence extraction, a panel of judges, capability mix, orchestration) buy in agreement and cost?

## Data and design

The essays come from the Learning Agency Lab Automated Essay Scoring 2.0 dataset, with one human reference score per essay on a 1–6 scale. The 12 pilot essays were set aside for testing and stability checks. The main run uses different essays, sampled in balanced rounds of six, one per human score level. The order within each round is shuffled with seed 42. The stopping rule sets a decision point at 42 essays and a maximum of 60. The final sample consists of consecutive complete rounds finished by the cutoff. The sample is fixed before comparing the AI's scores with the human references. [Project plan](../plan.md) · [Sampling script](../src/02_sample.py)

All six pipelines score the same essays against the [same rubric](../rubric.md). Human reference scores are kept separate from the grading agents.

- **A** is the baseline. A Sonnet judge reads the full essay.
- **B** gives a Sonnet judge a structured evidence summary prepared by a Sonnet extractor.
- **B-large** gives the same evidence summary to an Opus judge.
- **C1** takes the median of three Sonnet judges who read the evidence and focus on argument, organisation and language.
- **C2** takes the median of Haiku, Sonnet and Opus judgments. It shares the evidence summary with C1 and reuses the Sonnet and Opus scores from B and B-large.
- **D** starts with C1. When the highest and lowest panel scores differ by at least two points, D uses the Opus score already saved for B-large. The main experiment evaluates this rule using the recorded scores.

## Analysis method

1. **Fix and validate the sample.** `src/12_close_sample.py` records the final essay IDs. `src/99_checks.py` verifies that the included essays have the required scores and evidence. `src/05_aggregate.py` produces one final score per essay per pipeline. `src/06_evaluate.py` checks that all six pipelines have the same IDs and pairs their scores with the human reference scores by essay ID. All scripts use the same final sample.
2. **Measure agreement and uncertainty.** The primary measure is quadratic weighted kappa (QWK), which gives more weight to larger differences between scores. I also report exact agreement and the share of predictions within one point of the human score. The evaluation uses 2,000 bootstrap resamples of essays, with replacement and seed 42, to obtain 95% percentile intervals. Each comparison uses the same resampled essays for both pipelines. A difference is reported as clear when its interval excludes zero and as inconclusive otherwise. The planned comparisons are B versus A, C1 versus B, C2 versus B, C2 versus C1, D versus C1, and B-large versus C2. [Evaluation script](../src/06_evaluate.py) · [Run configuration](../configs/aes2_main.yaml)
3. **Inspect where scores differ.** Confusion tables show AI scores by row and human scores by column. I use them to inspect errors for essays with human scores of 1 and 6. I also report each pipeline's share of predicted 1s and 6s, the panel score spread, and how often D escalates. The quotation check reports strict and normalised unmatched-quote rates. Flagged examples can be reviewed before interpreting the count. [Quotation check](../src/07_quote_check.py)
4. **Compare resource use.** For each pipeline, I report mean recorded tokens and summed subagent time per essay, including extraction when the pipeline uses evidence. For D, the cost includes Opus only on escalated essays. The estimate applies published input-token rates to the recorded totals. These estimates are lower bounds on equivalent API costs. The reported sample counts for tokens and time exclude essays whose corresponding measurements are incomplete. [Price assumptions](../configs/prices.yaml) · [Evaluation script](../src/06_evaluate.py)

## Agreement with human scores

| Pipeline | QWK (95% CI) | Exact agreement | Within one point |
|---|---|---|---|
| A (Sonnet, full essay) | 0.543 (0.428–0.641) | 0.233 | 0.717 |
| B (Sonnet, evidence) | 0.487 (0.374–0.587) | 0.283 | 0.683 |
| B-large (Opus, evidence) | 0.527 (0.418–0.617) | 0.333 | 0.683 |
| C1 (3 focused Sonnet, median) | 0.504 (0.397–0.595) | 0.267 | 0.683 |
| C2 (Haiku + Sonnet + Opus, median) | 0.487 (0.374–0.587) | 0.283 | 0.683 |
| D (C1, Opus if spread ≥ 2) | 0.504 (0.397–0.595) | 0.267 | 0.683 |

Source: `metrics.csv`. All six pipelines reach moderate agreement (QWK about 0.5), and their intervals overlap almost completely. The single judge reading the full essay (A) has the highest QWK but the lowest exact agreement: it is less often exactly right, but it uses a slightly wider range of scores, which QWK rewards.

## The comparisons

| Comparison | QWK difference (95% CI) | Verdict |
|---|---|---|
| B − A (evidence instead of full essay) | −0.056 (−0.135 to 0.023) | inconclusive |
| C1 − B (three focused judges instead of one) | +0.018 (−0.041 to 0.080) | inconclusive |
| C2 − B (mixed-model panel instead of one judge) | 0.000 (0.000 to 0.000) | inconclusive |
| C2 − C1 | −0.018 (−0.080 to 0.041) | inconclusive |
| D − C1 (escalation) | 0.000 (0.000 to 0.000) | inconclusive |
| B-large − C2 | +0.040 (0.004 to 0.093) | clear |

Source: `differences.csv` (paired bootstrap, 2,000 resamples, seed 42). Exact and within-one differences are all inconclusive. Only one of the 18 comparisons (6 comparisons × 3 metrics) is "clear", and with 18 tests at the 95% level about one would be expected by chance, so I do not treat it as a real difference.

Two differences are exactly zero, and both have a mechanical explanation:
- **C2 equals B on all 60 essays.** C2 is the median of the Sonnet (B), Opus (B-large) and Haiku judges. Sonnet and Opus gave different scores on only 4 of 60 essays, and on all 4 Haiku sided with Sonnet, so the median was always Sonnet's score (my independent recomputation, [dated log](../mistakes.md)).
- **D equals C1.** No C1 panel ever disagreed by 2 or more points, so D never escalated (see below).

So the answer to the question is negative: **no added component (evidence extraction, a stronger model, a panel, a mix of models or escalation) measurably improved agreement over one Sonnet judge reading the essay.**

## Where the judges go wrong

**Compression of the scale.** The sample has 10 essays at each human score from 1 to 6. The five evidence-based pipelines gave only 2, 3 and 4; judge A gave one 1, one 5 and no 6 (`extremes.csv`, confusion tables).

**Strong essays are systematically underrated.** Reading the confusion tables by human score:

| Human score | A: mean AI score (exact) | B: mean (exact) | B-large: mean (exact) | C1: mean (exact) |
|---|---|---|---|---|
| 1 | 2.0 (1/10) | 2.2 (0/10) | 2.2 (0/10) | 2.3 (0/10) |
| 2 | 2.4 (6/10) | 2.2 (8/10) | 2.1 (9/10) | 2.2 (8/10) |
| 3 | 2.8 (6/10) | 3.0 (8/10) | 3.0 (8/10) | 2.9 (7/10) |
| 4 | 3.0 (1/10) | 3.1 (1/10) | 3.3 (3/10) | 3.1 (1/10) |
| 5 | 3.4 (0/10) | 3.3 (0/10) | 3.3 (0/10) | 3.4 (0/10) |
| 6 | 3.9 (0/10) | 3.7 (0/10) | 3.8 (0/10) | 3.8 (0/10) |

Computed from `confusion_*.csv` (rows: AI score, columns: human score). The judges are accurate on essays humans scored 2 or 3, slightly generous on 1s, and increasingly harsh from 4 upwards: no essay scored 5 or 6 by a human got that score from any judge. The AI scores still rise with the human scores (which is why QWK is moderate rather than near zero), so the judges partly rank the essays correctly but squeeze them into the middle of the scale. This is a systematic error, not noise: repeating it or averaging judges cannot remove it.

**The judges rarely disagree.** C1's three focused judges gave identical scores on 38 of 60 essays and differed by one point on the other 22; C2's members agreed on 42 and differed by one on 18 (`spread.csv`). No panel reached the escalation threshold of 2, so D escalated 0 of 60 essays. All judges come from the same model family and read the same evidence, and they tend to make the same error together.

**Evidence quality.** 5 of 1,768 extracted quotes could not be found in their essays (0.3%), and every one of the 26 saves rejected by the server during the run was followed by a valid save (`results/auto_checks.md`, server log).

## Cost

| Pipeline | Tokens per essay | Subagent seconds per essay | Lower-bound cost per essay (USD) |
|---|---|---|---|
| A | 15,173 | 9.1 | 0.030 |
| B | 35,188 | 31.7 | 0.070 |
| B-large | 35,242 | 31.8 | 0.105 |
| C1 | 69,578 | 47.7 | 0.139 |
| C2 | 69,650 | 47.5 | 0.140 |
| D | 69,578 | 47.7 | 0.139 |

Source: `cost_time.csv`; costs apply input-token prices to all tokens (`configs/prices.yaml`), so they are lower bounds. Pipelines that use evidence include the extractor. D costs the same as C1 because it never escalated. The whole experiment used 8.17M subagent tokens for 60 essays (`outputs/main_v1/progress.md`). **The cheapest pipeline, A, is also the one with the highest QWK; the panels cost about 4.6 times as much without improving agreement.**

## Limitations

- **Sample size.** With 60 essays the QWK intervals are about ±0.1 wide, so differences smaller than that cannot be detected.
- **Balanced sample.** Each human score has 10 essays, while in the full dataset scores 1, 5 and 6 are rare (7.2%, 5.6% and 0.9% of 17,307 essays, `results/01_data_report.txt`). The balanced design makes the extremes, where the judges fail, weigh much more than in real use. Agreement on a sample drawn in the dataset's proportions would probably be higher; I have not estimated it.
- **One human score per essay.** I cannot compare the judges with the agreement between two human raters.
- **One model family.** All judges are Claude models, so their errors are correlated; a panel of different model families might disagree more.
- **C1 vs C2 confound.** C1 and C2 differ in both the models and the prompts (focused vs general), so their difference cannot be attributed to the models alone.
- **D in reuse mode.** In the experiment D reused the saved Opus score instead of calling Opus; the live escalation was tested separately.
- **Rubric variant.** The rubric asks judges to choose between the source-based and the independent rubric; a judge choosing the wrong one could explain some errors. I have not checked this essay by essay.
- **Untuned prompts.** Prompts were frozen before the main run and never adjusted to the scores, so the results describe an untuned system.

## Conclusions

1. On 60 essays, no architecture agreed better with human scores than a single Sonnet judge reading the essay (QWK 0.543), and the more complex ones cost 2 to 4.6 times as much.
2. The main source of error is shared by every pipeline: the judges compress the 1–6 scale into 2–4 and underrate strong essays. Because the judges make this error together, medians and escalation cannot correct it; this is the course point that pooling similar closed models does not cancel their bias.
3. For reuse on new essays, the evaluation supports running only pipeline A. Before trusting its scores, the system should be checked on a few human-scored essays from the new setting, looking specifically at the top of the scale.
4. The next improvement to test is calibration (anchor essays in the rubric, or a mapping from AI to human scores learned on held-out essays), not more judges.
