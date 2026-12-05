# Essay-grading agents: comparing architectures

Individual AI Project, 20595 Business Analytics (Bocconi, Fall 2026). Benedicta Scarongella.

This Claude Code system grades essays against a configurable rubric with a single overall score. One configuration file specifies the essay file, rubric, scoring scale, criteria and judges. The main experiment uses student essays with human scores from Kaggle’s *Learning Agency Lab – Automated Essay Scoring 2.0* to ask **which architecture best matches human holistic scores and what each added component contributes to agreement and cost**.

## Main result

On 60 essays with human scores (10 per score from 1 to 6), no pipeline was clearly better than a single Sonnet judge reading the full essay (pipeline A). A had the highest observed QWK (0.543, 95% CI 0.428–0.641) and the lowest cost; B-large (Opus reading the evidence) had the highest share of exact scores (33.3%); all differences between pipelines were inconclusive except one comparison out of 18, which may be chance. An exploratory reweighting to the dataset's real score distribution, where mid-range essays dominate, reverses the ranking (B-large 0.615, A 0.472), so which pipeline is "best" depends on the score distribution it will face. The final scores of the evidence-based pipelines stayed between 2 and 4, individual judges left it only four times in 420 scores (twice judge A, twice C1 panel members), and no essay that humans scored 5 or 6 got that score. Because the judges tended to make the same errors, panels and escalation could not correct them, and the panels cost about 4.6 times as much as A. Details: [results](docs/RESULTS.md), [error analysis](docs/ERROR_ANALYSIS.md).

## Where to find each part

| Deliverable | Where it is |
|---|---|
| Code of the agents | [`.claude/agents/`](.claude/agents/) (extractor and judges), [`src/03_mcp_server.py`](src/03_mcp_server.py) (the MCP server they use), [`.claude/skills/grade-essays/SKILL.md`](.claude/skills/grade-essays/SKILL.md) (the orchestration procedure), [`config.yaml`](config.yaml) and [`configs/`](configs/) |
| README | this file |
| Error analysis | [`docs/ERROR_ANALYSIS.md`](docs/ERROR_ANALYSIS.md), with the raw dated log in [`mistakes.md`](mistakes.md) |
| Reflection | [`docs/REFLECTION.md`](docs/REFLECTION.md) |
| Results | [`docs/RESULTS.md`](docs/RESULTS.md); every number comes from a file in [`results/`](results/) |
| How to reuse the agent | sections *Try it in five minutes: the demo*, *Which pipeline to use on new essays*, *Grade more essays from the same dataset* and *Grade your own essays with a different rubric* below |
| Plan and decisions | [`plan.md`](plan.md): question, design choices, stopping rule, freeze (SHA-256 of every file used in the main run) and a dated log |

## How the system works

```mermaid
flowchart LR
    CFG[config.yaml<br/>essays, rubric, scale,<br/>criteria, judges, pipelines] --> SRV
    subgraph SRV [grader MCP server: the only door to the data]
        T[get_config · get_rubric · get_essay<br/>save_evidence · get_evidence<br/>save_score · record_usage]
    end
    MAIN[Main agent<br/>Claude Code + grade-essays skill<br/>launches subagents, never reads essays] -->|essay id| X[Extractor<br/>Sonnet]
    MAIN -->|essay id| JA[Judge A<br/>Sonnet]
    MAIN -->|essay id| JE[Evidence judges<br/>B Sonnet · B-large Opus<br/>C1 3 × Sonnet · C2 Haiku]
    X <-->|essay in, evidence out| SRV
    JA <-->|essay in, score out| SRV
    JE <-->|evidence in, score out| SRV
    SRV --> LOG[results/runs/RUN/<br/>scores · usage · call log]
    LOG --> AGG[05_aggregate<br/>medians, escalation rule]
    AGG --> EV[06_evaluate<br/>QWK, bootstrap CIs, confusion]
    HUM[human scores<br/>never seen by agents] --> EV
```

**The agents.** The *main agent* is the Claude Code session that follows the [`grade-essays` skill](.claude/skills/grade-essays/SKILL.md): it launches one subagent per task, passing only an essay id (plus a pipeline label and, for C1, a focus), records each subagent's token use, and never reads an essay itself. The *subagents* are defined in [`.claude/agents/`](.claude/agents/), each with a fixed model and a whitelist of server tools and no file or shell access:

- **extractor** (Sonnet): reads one essay and saves structured evidence organised by the rubric's criteria (short exact quotes, counts, error examples). It never scores.
- **judges**: read the rubric and either the essay (judge A) or the evidence (all others) and save one integer score on the rubric's scale with a reason of at most 15 words.

**The pipelines** compared in the experiment:

| Pipeline | What it does | Subagent calls per essay | Tokens per essay (main run) |
|---|---|---|---|
| A | one Sonnet judge reads the full essay | 1 | 15,173 |
| B | extractor → one Sonnet judge reads the evidence | 2 | 35,188 |
| B-large | extractor → one Opus judge reads the evidence | 2 | 35,242 |
| C1 | extractor → three Sonnet judges, each focused on part of the rubric (argument, organisation, language); median | 4 | 69,578 |
| C2 | extractor → Haiku, Sonnet and Opus judges; median (reuses the B and B-large scores) | 4 | 69,650 |
| D | C1, and if the three C1 scores differ by 2 or more, Opus decides | 4 or 5 | 69,578 (never escalated) |

Token figures: `results/evaluation/main_v1__final_sample_main_v1/cost_time.csv`. In the experiment every component runs once per essay (8 subagent runs, about 136,000 tokens), and C2 and D reuse saved scores.

**The safeguards.** The reference scores are never reachable by an agent: the server drops the configuration's `evaluation` section when it loads it, reads only the id and text columns of the essays, rejects path-like ids, and validates every save (score on the scale, reason length, evidence schema, the extractor cannot score). Every call is logged with the caller and the SHA-256 of the configuration. Because the server cannot verify who is calling, [`src/99_checks.py`](src/99_checks.py) checks afterwards that every saved score and evidence file matches a recorded subagent run, that the main agent only recorded usage, and that each essay has exactly the expected rows. The isolation was tested with a canary (a fake reference file with unique strings that never appeared in any output) and a red-team run in which each subagent tried to find the scores. The results of these tests are logged in [`mistakes.md`](mistakes.md) and [`results/auto_checks.md`](results/auto_checks.md), and summarised in the [error analysis](docs/ERROR_ANALYSIS.md).

**How the experiment was run.** The essays were sampled in balanced rounds of six (one per human score, shuffled), with a stopping rule fixed in advance. Prompts, configuration and scripts were frozen before the main run, with the SHA-256 of every file recorded in [`plan.md`](plan.md); the first git commit was made during scoring and contains exactly those files, before any comparison with the human scores. The judges never received human scores through the server. The sample was closed before the comparison, and the headline agreement figures were recomputed independently outside Claude Code.

## Try it in five minutes: the demo

The demo needs no Kaggle data: three short model-written essays ([`data/demo/`](data/demo/), origin in `SOURCE.md`) and a different rubric on a 0–4 scale.

1. `uv sync --locked`
2. Copy `configs/demo_use.yaml` (pipeline A only) or `configs/demo.yaml` (all pipelines, with D deciding live) to a new file such as `configs/my_demo.yaml` and change its `run_id` to `my_demo` (the saved demo runs already hold scores for these essays, and the server refuses a second score for the same essay and judge). Copy it to `config.yaml` and run `uv run python src/99_checks.py --static`.
3. Open Claude Code in the repository root, run `/mcp` and reconnect `grader`, then ask: *"Follow the grade-essays skill for run my_demo and grade all essays."*
4. Close, check and aggregate as shown in "Grade your own essays" below.

On 2 Dec 2026, both demo configurations completed grading for all three new essays with the separately configured 0–4 rubric. All end-of-run checks passed. Pipeline A alone used 27,685 tokens, compared with 241,908 for all pipelines. The demo verifies that grading runs end to end on these new inputs. Accuracy on the demo essays remains unmeasured because they have no human reference scores.

## Which pipeline to use on new essays

The experiment runs every pipeline so that they can be compared; grading new essays does not need that. Keep only the pipeline you want in the `pipelines` section of your config (as in [`configs/demo_use.yaml`](configs/demo_use.yaml), which keeps only A), and the skill runs only the subagents that pipeline needs.

- **On a budget, start with A** (one Sonnet judge reading the essay, no extractor): about 15,000 tokens per essay instead of about 136,000 for all pipelines, and the highest observed QWK on the balanced sample.
- **If most essays will be mid-range**, as in the Kaggle dataset, **test B-large** (extractor + Opus judge, about 35,000 tokens) alongside A: it had the highest exact agreement and, after reweighting to the dataset's score distribution, the highest QWK.

Either way, the judges underrate strong essays, so grade a handful of essays that already have trusted scores first and compare, especially at the top of the scale, before relying on the scores. The other pipelines stay available in the same code for anyone who wants to repeat the comparison on a different dataset or rubric.

## Grade more essays from the same dataset

To grade AES 2.0 essays that were not in the pilot or the main sample, with the same rubric, and compare them with their human scores:

1. Using the included `data/raw/train.csv`, write the new essays and their human scores to two separate files (here 30 essays chosen at random; change the number and the seed as you like):

   ```sh
   uv run python -c "
   import pandas as pd
   df = pd.read_csv('data/raw/train.csv')
   used = set(pd.read_csv('data/derived/main_essays.csv').essay_id) | set(pd.read_csv('data/derived/pilot_essays.csv').essay_id)
   new = df[~df.essay_id.isin(used)].sample(30, random_state=7)
   new[['essay_id', 'full_text']].to_csv('data/derived/new_essays.csv', index=False)
   new[['essay_id', 'score']].to_csv('data/derived/new_human_scores.csv', index=False)
   "
   ```

2. Copy [`configs/aes2_main.yaml`](configs/aes2_main.yaml) to `configs/aes2_new.yaml`. Set `run_id: aes2_new` and `essays.file: data/derived/new_essays.csv`. In `pipelines`, keep only the pipelines you want (see the previous section). In `evaluation`, set `reference_scores: data/derived/new_human_scores.csv` and delete `rounds` and `stop_rule`.
3. Add `"Read(./data/derived/new_human_scores.csv)"` to the `deny` list in [`.claude/settings.json`](.claude/settings.json), so that the new human scores get the same protection as the original ones.
4. Copy the config to `config.yaml`, run `uv run python src/99_checks.py --static`, reconnect `grader` with `/mcp` in Claude Code, and ask it to follow the [`grade-essays` skill](.claude/skills/grade-essays/SKILL.md) for run `aes2_new`.
5. When grading is done, close the sample and evaluate:

   ```sh
   uv run python src/12_close_sample.py aes2_new
   uv run python src/99_checks.py --run aes2_new --sample data/derived/final_sample_aes2_new.csv
   uv run python src/05_aggregate.py aes2_new --sample data/derived/final_sample_aes2_new.csv
   uv run python src/06_evaluate.py aes2_new --sample data/derived/final_sample_aes2_new.csv
   ```

This uses exactly the same code, agents and rubric as the main run; only the essays and the run id change.

## Grade your own essays with a different rubric

Use a separate copy of the repository for a new grading run. Install the locked dependencies with `uv sync --locked` and prepare a CSV with a unique ID and the full text for each essay. Use at least two essays for the setup checks. IDs can contain letters, numbers, underscores and hyphens, with a maximum length of 64 characters. Save your rubric as a Markdown file that describes the criteria and what earns each overall score.

1. Copy [`configs/aes2_main.yaml`](configs/aes2_main.yaml) to `configs/my_essays.yaml` and set `run_id: my_essays`. In `essays`, set the CSV path, ID column and text column. Set `rubric_file` to the new rubric and `score_scale` to its minimum and maximum integer scores. Paths are relative to the repository root.
2. Replace `criteria` with the criteria from the new rubric. Each needs a unique `id`, a `label` and a `description`. Update `focus_groups` so they refer to the new criterion IDs. Keep the existing judge names and pipeline definitions to run the same grading setups.
3. Remove the experiment's `evaluation` section for a grading-only run. If you have human reference scores, configure `evaluation.reference_scores`, `reference_id_column` and `reference_score_column` for the new dataset and remove the experiment's `rounds` and `stop_rule`. Store the human scores in a separate CSV and use the same essay IDs.
4. Copy the completed `configs/my_essays.yaml` to `config.yaml` and run `uv run python src/99_checks.py --static` to validate the setup. Open Claude Code from the repository root, then use `/mcp` to reconnect `grader` after switching configurations.
5. Ask Claude Code to follow the [`grade-essays` skill](.claude/skills/grade-essays/SKILL.md) for run `my_essays` and specify how many essays to grade in the next block. After an interruption, give it the same run ID so it resumes from the progress file and keeps the saved scores.

When grading is done, close the sample and use that same file for checks and aggregation.

```sh
uv run python src/12_close_sample.py my_essays
uv run python src/99_checks.py --run my_essays --sample data/derived/final_sample_my_essays.csv
uv run python src/05_aggregate.py my_essays --sample data/derived/final_sample_my_essays.csv
```

Evidence and progress are saved under `outputs/my_essays/`, and scores and usage under `results/runs/my_essays/`. If you configured human scores, run `uv run python src/06_evaluate.py my_essays --sample data/derived/final_sample_my_essays.csv` after aggregation.

## Reproduce the main analysis

Run these commands from the repository root in a terminal. The analysis uses the saved grading run `main_v1` and runs locally with Python.

1. Install the locked dependencies with `uv sync --locked`.
2. The dataset (`data/raw/train.csv`) and the files derived from it (`data/derived/`: essay samples, round order, human reference scores) are included, so no download is needed. To check that the sampling is reproducible, run `uv run python src/02_sample.py`: it verifies the dataset's SHA-256 against [the project plan](plan.md) and regenerates the files in `data/derived/` with the same seeds.
3. The saved run is included: `scores.csv`, `usage.csv` and `mcp_calls.jsonl` in `results/runs/main_v1/`, and the extracted evidence in `outputs/main_v1/evidence/` (short excerpts of the Kaggle essays, shared under the dataset's licence; see Data below). Keep [the original run configuration](configs/aes2_main.yaml) byte-for-byte unchanged: every saved row carries its SHA-256.
4. The closed sample `data/derived/final_sample_main_v1.csv` (essay ids only) and its `.json` sidecar are included. If you have the original run files and need to regenerate that pair, run `uv run python src/12_close_sample.py main_v1` and confirm that the regenerated sample matches the one identified in the report.

```sh
uv run python src/99_checks.py --run main_v1 --sample data/derived/final_sample_main_v1.csv
uv run python src/05_aggregate.py main_v1 --sample data/derived/final_sample_main_v1.csv
uv run python src/06_evaluate.py main_v1 --sample data/derived/final_sample_main_v1.csv
```

Continue to the next command only after the previous one succeeds. The evaluation writes `report.md`, `metrics.csv`, `differences.csv` and the confusion tables under `results/evaluation/main_v1__final_sample_main_v1/`. The report identifies the sample and its SHA-256. Check that the essay count in `metrics.csv` matches the sample size for every pipeline. The report and aggregate tables can also be inspected on their own when you only have the shared results.

## Repository structure

```
├── AGENTS.md, CLAUDE.md     standing rules for the coding agent (CLAUDE.md imports AGENTS.md)
├── plan.md                  question, design choices, stopping rule, freeze, dated log
├── mistakes.md              raw dated log of agent errors and checks
├── config.yaml              active configuration (the only one the server reads)
├── configs/                 named configurations: main run, pilots, tests, demo, prices
├── rubric.md                rubric of the main run (source-based and independent holistic rubrics)
├── .claude/agents/          extractor and judge subagents
├── .claude/skills/          grade-essays: the orchestration procedure
├── .claude/settings.json    tool permissions (deny rules on reference scores and results/)
├── .mcp.json                registers the grader MCP server with Claude Code
├── src/                     numbered scripts, in the order they run (see below)
├── data/raw/                the AES 2.0 dataset (train.csv), unchanged
├── data/derived/            samples, round order, human reference scores, closed samples
├── data/demo/               demo essays, rubric and their origin (model-written, not from the dataset)
├── results/                 data report, run logs and scores, evaluation, stability, checks
├── outputs/                 extracted evidence and progress files per run
└── docs/                    results, error analysis, reflection
```

Scripts in `src/`: `01` data report · `02` sampling · `03` MCP server · `04` leak-test setup · `05` aggregation (medians, escalation) · `06` evaluation (the only script that reads human scores) · `07` quote check · `08` stability · `09` token estimate · `10` live escalation decision · `11` progress file · `12` sample closing · `13` live escalation test · `14` synthetic test of the closing path · `15` rejected saves · `16` reweighting to the dataset's score distribution · `99` checks (`--static`, `--leak`, `--run`).

## Data and licence

The essays and human scores come from the *Learning Agency Lab – Automated Essay Scoring 2.0* dataset ([competition data page](https://www.kaggle.com/competitions/learning-agency-lab-automated-essay-scoring-2/data)), released by The Learning Agency Lab under the [Creative Commons Attribution-NonCommercial 4.0 International licence (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). This project uses it for non-commercial academic work. The licensor does not endorse this project.

The dataset is redistributed here under that licence: `data/raw/train.csv` is the original file, unchanged (its SHA-256 is recorded in [`plan.md`](plan.md)). **Changes made to the material:** the other files are derived from it by this project: the essay samples, their order and the human reference scores in `data/derived/` (made by `src/02_sample.py`), score tables computed from the human scores (`results/evaluation/`), and evidence files in `outputs/` with short quotations extracted from the essays by the extractor agent (occasionally shortened or with altered capitalisation, as documented in the error analysis). The demo essays in `data/demo/` were written by a model for this project and are not part of the dataset.

## Requirements

Python 3.14 and [`uv`](https://docs.astral.sh/uv/) for the scripts and the analysis (dependencies pinned in [`uv.lock`](uv.lock)). For live grading, Claude Code with access to the Haiku, Sonnet and Opus models (the project was run on a Claude Pro plan, without the API).

## Use of AI

The code, agents and scripts were written by Claude Code under my direction: I set the rules (`AGENTS.md`), reviewed and approved every plan, and decided the design, the sampling, the stopping rule and every change. Other AI assistants (Claude in chat, outside the project, and ChatGPT) helped me review plans and code, wrote the three demo essays, and helped draft the documentation, which I reviewed and edited. 
