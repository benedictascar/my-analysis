# Results

> The question, design and analysis method are specified below. Result tables and conclusions are pending until the final sample is closed and evaluated.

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

*(Table: pipeline × QWK with bootstrap 95% CI, exact agreement, within-one agreement.)*

## The comparisons

*(Pending paired comparison estimates and their confidence intervals.)*

## Where the judges go wrong

*(Confusion tables, extreme scores, length bias, panel spread, escalation rate.)*

## Cost

*(Tokens and time per essay per pipeline; estimated cost at public prices.)*

## Limitations

*(Pending interpretation in light of the final sample size, the human reference scores, differences in both models and prompts between C1 and C2, and the separate reuse test.)*

## Conclusions

*(Pending final analysis.)*
