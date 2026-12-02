# Results

> To be completed after the main scoring run. Every number here comes from a file in `results/`, with the script that produced it named next to it.

## Question
Which architecture for an AI essay grader best reproduces human holistic scores (1–6), and what does each added component (evidence extraction, a panel of judges, capability mix, orchestration) buy in agreement and cost?

## Data and design
*(Sample, pipelines, models, measures: short, with a link to `plan.md`.)*

## Agreement with human scores
*(Table: pipeline × QWK with bootstrap 95% CI, exact agreement, within-one agreement.)*

## The comparisons
*(A vs B, B vs C1, C1 vs C2, C2 vs B-large, C1 vs D: what each one shows, and whether the difference is clear or inconclusive.)*

## Where the judges go wrong
*(Confusion tables, extreme scores, length bias, panel spread, escalation rate.)*

## Cost
*(Tokens and time per essay per pipeline; estimated cost at public prices.)*

## Limitations
*(60 essays; human scores are one rater's judgement; C1 and C2 differ in both prompts and models; all judges are Claude models from one family; generalisation tested on only a few outside essays.)*
