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

## Data

The essays are not included in this repository. *(To confirm against the Kaggle competition rules.)* To reproduce:

1. Download `train.csv` from the Kaggle competition page and put it in `data/raw/`. Its SHA-256 is recorded in `plan.md`.
2. Run `uv run python src/02_sample.py` to draw the same pilot (12) and main (60) samples. The seeds are fixed.

## Using the system on other essays

*(To be completed after the out-of-dataset test: write a config for the new essays and rubric, copy it to `config.yaml`, reconnect the `grader` server, and run the subagents. No code or prompt changes are needed.)*

## Requirements

Claude Code (models: haiku, sonnet, opus only), `uv`, Python packages in `pyproject.toml` (`mcp`, `pyyaml`, `jsonschema`, `pandas`).
