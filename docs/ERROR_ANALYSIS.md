# Error analysis

This document is about where my grading agent goes wrong on the essays, how I noticed each problem, how I checked it, and what I did about it. The grading agent is the system I built: an extractor that summarises the evidence in each essay, and judges that score either the essay or that summary, alone or in panels. The full results are in [RESULTS.md](RESULTS.md). The smaller mistakes made by Claude Code while building the system are summarised at the end and logged in full, by date, in [mistakes.md](../mistakes.md).

## How I looked for errors

I wanted every error to be found by a check rather than by chance:

- **A pilot before the main run.** I ran 12 essays first and looked at how the judges behaved, but did not change the prompts afterwards, so that the main run would be a fair test.
- **Human scores kept out of reach.** The judges never saw them, and I compared the agent's scores with them only once, after the sample of 60 essays (10 at each human score from 1 to 6) was closed.
- **Reading errors by score level**, not only the overall agreement, using the confusion tables.
- **Automatic checks** on every run (`src/99_checks.py`), and a server that refuses any malformed output.
- **Targeted tests** for specific doubts: made-up panel scores to test the escalation rule, and a demo essay written on purpose to split the judges.
- **Independent recomputation** of the main figures outside Claude Code, with a second AI assistant, and scripts for every number in the results.


## 1. The judges squeeze the scale and underrate strong essays

**Where.** In the scores. The final scores of every pipeline that reads the summary were always 2, 3 or 4; only the judge reading the full essay gave a 1 and a 5, once each. Out of 420 individual judge scores, only 4 fell outside 2–4.

**How I noticed and checked it.** I first saw it in the pilot, where no judge gave a 1, 5 or 6. In the main run, reading the confusion tables by human score showed a very regular pattern. On essays humans scored 2 or 3, judge B was exactly right 16 times out of 20. On essays scored 4, once in ten. On essays scored 5 or 6, never: they received on average between 3.3 and 3.9. The weakest essays were scored slightly too high. The same happened in the demo, with a different rubric on a 0–4 scale, where no judge used 0 or 1, so the problem is not specific to this rubric.

**Why.** The judges put the essays roughly in the right order, which is why agreement is moderate (QWK around 0.5), but they avoid the ends of the scale.

**What I did.** I deliberately did not rewrite the prompts after the pilot: tuning them on the pilot essays would have made the main run a test of my tuning, not of the agent. Instead I measured the problem precisely, and in the README I warn anyone reusing the agent to check it against trusted scores, especially at the top of the scale. The fix I would test next is calibration, for example giving the judges an example essay for each score, rather than adding more judges.

## 2. The judges make the same mistakes, so panels do not help

**Where.** In the two panels (C1: three Sonnet judges with different focuses; C2: Haiku, Sonnet and Opus) and in the escalation rule (D), which calls Opus when the panel disagrees by two points.

**How I noticed and checked it.** A panel can only correct an error if its members make *different* errors, so I measured how much they disagreed. The three C1 judges gave the same score on 38 of 60 essays and never differed by more than one point. Sonnet and Opus disagreed on only 4 essays, and each time Haiku sided with Sonnet, so C2 ended up identical to B on all 60 essays. This looked like a bug, so I had the medians recomputed independently from the saved scores: they were correct. D never escalated (0 of 60). To check that the rule itself worked, I had it tested with made-up panel scores: with a gap of two it really launched Opus, with a gap of one it did not.

To understand why the focused judges agreed so much, I put one essay into the demo on purpose: a strong argument with very poor spelling and grammar, which a judge focused on reasoning and one focused on conventions should score differently. They gave it the same score. Their reasons show why: the judge focused on clarity and conventions praised the "strong reasoning", and the judge focused on reasoning mentioned the "frequent errors". Each judge still weighed the whole essay.

**Why.** The judges were not independent enough. Each C1 judge was asked to weigh its focus most but still give one score for the whole essay, so each still looked at everything; this was a flaw in my design. The C2 judges are different models, but from the same family and reading the same summary.

**What I did.** I traced the problem to its cause instead of reporting only that the panels did not help. Panels cost about 4.6 times as much as a single judge for no clear gain, so for reuse I recommend a single judge. Truly independent judges, each scoring only its own criterion, or models from different families, are the change I would make next.

## 3. The summary helps in the middle and hurts at the extremes

**Where.** In the difference between the judge that reads the full essay (A) and the judges that read the extractor's summary.

**How I noticed and checked it.** On the balanced sample, A had the highest QWK (0.543), but the lowest share of exactly right scores (23%). By score level, the summary-based judges were more often exactly right on essays scored 2 and 3 (B: 16 of 20, against 12 of 20 for A), while A was the only pipeline whose final scores ever left the 2–4 range. Because in the real dataset most essays are scored 2 to 4, I added an exploratory check, after seeing the results, that reweights the 60 essays to the dataset's score distribution. The ranking reversed: the Opus judge reading the summary came first (QWK 0.615) and A last (0.472).

**Why.** A summary of short quotes and counts seems to make judging the typical essay easier, but may leave out what separates an excellent essay from a good one.

**What I did.** I report both views and label the reweighting as exploratory. The practical consequence is that the best pipeline depends on the essays it will face: a single judge reading the full essay on a budget, the Opus judge reading the summary when most essays are mid-range.

## 4. The extractor does not always copy exactly

**Where.** In the evidence files, where the extractor must copy short quotes exactly as written.

**How I noticed and checked it.** A script searches for every quote, word for word, in its essay. In the first pilot, 2 of 370 quotes were "not found", but they looked identical on screen. Looking at the characters, I found the essay contained broken encoding (curly quotes and dashes stored as invisible control characters), which the extractor had dropped: a data problem, not an invented quote. In the second pilot, 6 of 363 quotes were still not found. I read all six: none was invented, but the extractor had quietly removed words or changed capital letters, mostly in examples of spelling mistakes, where exact copying matters most. In the main run, 5 of 1,768 quotes (0.3%) were not found; I did not review those one by one.

**What I did.** I asked for a second version of the check that ignores encoding differences, and made it the headline measure. The evidence proved reliable enough, but I learned to read what a check flags before trusting its count: "2 invented quotes" would have been the wrong conclusion.

## 5. Format errors, caught before they mattered

**Where.** When the agents saved their work.

**How I noticed and checked it.** The server checks every save and refuses anything malformed. Counting the refusals in its log with a script (`src/15_rejected_saves.py`) showed 26 in the main run: 9 evidence files with a format error and 17 reasons over the 15-word limit, 14 of them from Haiku (on 14 of 60 essays, against 3 of 180 for the Sonnet panel judges). Every refusal was followed by a correct save.

**What I did.** Nothing needed fixing: the system was designed so that a wrong output cannot be saved. The pattern still matters: the smallest model follows format instructions least reliably.

## 6. Smaller limitations

- **Repeated runs give slightly different scores.** Between the two pilots, the full-essay judge changed 1 of 12 scores by one point; in the two demo runs, 1 of 3. Small next to the bias in section 1, but a single run's score is not a fixed property of the essay.
- **The rubric choice.** The rubric asks the judge to choose between a source-based and an independent version depending on the essay. One judge explained its choice in its reason; a wrong choice could explain some errors, but I did not check this essay by essay.

## The coding agent

Claude Code, which built and ran the system, made smaller mistakes of a different kind, all logged in [mistakes.md](../mistakes.md). The ones that taught me most: an early check passed on an empty run (zero scores matched zero records), so I had the checks rewritten to fail when anything is missing; at one point it reported 2 refused saves where the server log showed 21, because it only knew what its subagents told it, so I used the log and scripts as the source of truth; and once a step I had cancelled came back in its next plan, so I wrote every decision into `plan.md` before approving a plan. It tried five times to read the results folder, which my permission settings blocked every time.

## What these errors have in common

Almost every check confirmed that the agents did what they were told: no human score reached the judges, no score was lost, every output was well formed. Yet the scores were systematically wrong at the top of the scale. The agent's main limitations, the squeezed scale and judges that share their mistakes, were invisible to every process check and appeared only when the scores were compared with human ones, by score level.
