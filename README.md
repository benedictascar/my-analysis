# Essay-grading agents: comparing architectures

Individual AI Project, 20595 Business Analytics (Bocconi, Fall 2026). Benedicta Scarongella.

A reusable system of AI agents that grades **any essays against any rubric**. Here it is evaluated on student essays with human scores (Kaggle *Learning Agency Lab – Automated Essay Scoring 2.0*), to answer one question: **which architecture reproduces human holistic scores best, and what does each added component buy in agreement and cost?**

## Where to find each part

| What the brief asks for | Where it is |
|---|---|
| Code of the agents | [`.claude/agents/`](.claude/agents/) (subagents), [`src/03_mcp_server.py`](src/03_mcp_server.py) (MCP server), [`config.yaml`](config.yaml) |
| Error analysis | [`docs/ERROR_ANALYSIS.md`](docs/ERROR_ANALYSIS.md), with the raw dated log in [`mistakes.md`](mistakes.md) |
| Reflection | [`docs/REFLECTION.md`](docs/REFLECTION.md) |
| Results | [`docs/RESULTS.md`](docs/RESULTS.md), numbers in [`results/`](results/) |

## How the system works

*(Diagram or short description of the pipelines A, B, B-large, C1, C2, D, to be finalised once all pipelines are built.)*

- **Extractor** (subagent): reads one essay and saves structured evidence, organised by the rubric's criteria. It never scores.
- **Judges** (subagents): score one essay on the rubric's scale, either from the essay (zero-shot) or from the evidence only.
- **MCP server** `grader`: the only way agents reach essays, evidence and the rubric. It never holds the reference scores and logs every call.
- **Configuration**: everything dataset-specific (essays file, rubric, scale, criteria, judges) is in `config.yaml`; the code and prompts contain nothing specific to this dataset.

## Repository structure

```
├── AGENTS.md, CLAUDE.md   standing rules for the coding agent (CLAUDE.md imports AGENTS.md)
├── plan.md                question, theory, design choices, log
├── mistakes.md            raw log of agent errors and checks, by date
├── config.yaml            active configuration; named configs in configs/
├── rubric.md              official holistic rubrics (source-based and independent writing)
├── .claude/agents/        the extractor and judge subagents
├── .mcp.json              registers the grader MCP server with Claude Code
├── src/                   numbered scripts: data report, sample, MCP server, checks
├── results/               reports, automatic checks, scores, usage and call logs
├── outputs/               extracted evidence per run
└── docs/                  error analysis, reflection, results
```

## Reproduce the main analysis

Run these commands from the repository root in a terminal. The analysis uses the saved grading run `main_v1` and runs locally with Python.

1. Install the locked dependencies with `uv sync --locked`.
2. Download `train.csv` from the [AES 2.0 competition data page](https://www.kaggle.com/competitions/learning-agency-lab-automated-essay-scoring-2/data) and place it in `data/raw/`. Run `uv run python src/02_sample.py` to recreate the essay files, round order and human reference scores in `data/derived/`. The script verifies the dataset's SHA-256 against [the project plan](plan.md).
3. Use the archived `main_v1` files from the original run. The full checks require `scores.csv`, `usage.csv` and `mcp_calls.jsonl` in `results/runs/main_v1/`, plus the evidence files in `outputs/main_v1/evidence/`. The evidence can contain essay excerpts, so use an authorised copy for these checks. Keep [the original run configuration](configs/aes2_main.yaml) byte-for-byte unchanged.
4. Use the archived `data/derived/final_sample_main_v1.csv` and its matching `.json` file. If you have the original run files and need to regenerate that pair, run `uv run python src/12_close_sample.py main_v1` and confirm that the regenerated sample matches the one identified in the report.

```sh
uv run python src/99_checks.py --run main_v1 --sample data/derived/final_sample_main_v1.csv
uv run python src/05_aggregate.py main_v1 --sample data/derived/final_sample_main_v1.csv
uv run python src/06_evaluate.py main_v1 --sample data/derived/final_sample_main_v1.csv
```

Continue to the next command only after the previous one succeeds. The evaluation writes `report.md`, `metrics.csv`, `differences.csv` and the confusion tables under `results/evaluation/main_v1__final_sample_main_v1/`. The report identifies the sample and its SHA-256. Check that the essay count in `metrics.csv` matches the sample size for every pipeline. The report and aggregate tables can also be inspected on their own when you only have the shared results.

## Main result in one paragraph

On 60 essays with human scores (10 per score from 1 to 6), no architecture agreed better with the human scores than a single Sonnet judge reading the full essay (pipeline A, QWK 0.543), and the panels cost about 4.6 times as much. All judges compressed the 1–6 scale into 2–4 and underrated strong essays, and because they made this error together, medians and escalation could not correct it. Details: [results](docs/RESULTS.md), [error analysis](docs/ERROR_ANALYSIS.md).

## Which pipeline to use on new essays

The experiment runs every pipeline so that they can be compared; grading new essays does not need that. Based on the evaluation, the recommended setup is **pipeline A only**: in your config, keep only `A` in the `pipelines` section and only `judge-a-sonnet` (no extractor) is run, at about 15,000 tokens per essay instead of about 136,000 for all pipelines. Because the judges underrate strong essays, grade a handful of essays that already have trusted scores first and compare, especially at the top of the scale, before relying on the scores. The other pipelines stay available in the same code for anyone who wants to repeat the comparison on a different dataset or rubric.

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

**Out-of-dataset demo.** `configs/demo.yaml` runs all pipelines (with D deciding live) on three short model-written essays ([`data/demo/`](data/demo/), origin in `SOURCE.md`) with a different rubric on a 0–4 scale; `configs/demo_use.yaml` runs pipeline A only. Both were run on 2 Dec 2026 in a fresh Claude Code session using only this README and the skill: all essays completed, every run check passed (20/20 and 18/18), and the A-only run used about 9 times fewer tokens. There are no reference scores for these essays, so the demo shows that the system runs on new essays and a new rubric, not how accurately it grades them. It needs no Kaggle data, so it is the quickest way to try the system.

## Requirements

Python 3.14 or newer and `uv` for local checks and analysis. For live grading, use Claude Code with access to the Haiku, Sonnet and Opus models. The Python dependencies are listed in [`pyproject.toml`](pyproject.toml) and pinned in [`uv.lock`](uv.lock).
