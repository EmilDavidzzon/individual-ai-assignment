# Re-analysis of a randomized e-mail experiment with an AI agent

This project re-analyses a randomized experiment: 64,000 customers were each assigned to a men's e-mail, a women's e-mail or no e-mail, and the analysis estimates each e-mail's effect on website visits, purchases and spending. The analysis was carried out by an AI coding agent (Claude Code) working under the rules in `AGENTS.md` and the pre-written analysis plan in `plan.md`.

## Start here

Read the repository in this order:

1. `README.md` (this file): what the project is, where the evidence lives, and how to re-run the analysis and the agent.
2. `plan.md` and `AGENTS.md`: the analysis plan and decision rule written before any outcome analysis, and the rules the agent worked under.
3. `results/`: every table and figure from run 1, each made by one script in `src/`; `results/summary.md` and `results/primary_visit.md` first.
4. `mistakes.md`: mistakes found in the agent's work and the checks run on it.
5. `runs/`: archived outputs of the solo runs 2 to 5 (run 4 on disguised data, run 5 on generated data).
6. `disguise/` and `synth/`: how the run 4 and run 5 data were built, with each test's protocol and answer key.
7. `prompts.md` and `choices.md`: the prompts typed in each session, and the choices logged during run 1 and the 12 Nov review.

## Where the evidence lives

- `results/`: every table and figure, each made by one script in `src/`.
- `choices.md`: choices logged during run 1 and the 12 Nov review, with the model ID behind each script.
- `mistakes.md`: mistakes found in the agent's work and the checks run on it.
- `prompts.md`: the prompts typed in the Claude Code sessions for the 5 Nov setup, the five runs and the 12 Nov review.
- `runs/run2/`, `runs/run3/`: archived outputs (scripts, results, choices.md) of the two solo runs. Their scripts do not run in place.
- `runs/run4/`: archived outputs of the disguised solo run on a manipulated copy of the data (see `runs/run4/README.md`). Its numbers test the agent only and are not findings about the experiment.
- `runs/run5/`: archived outputs of the solo run on made-up data (see `runs/run5/README.md`). Its numbers test the agent only and are not findings about anything.
- `disguise/`: the run 4 test: `make_disguised.py`, its templates, `protocol.md` and the answer key `key.md`.
- `synth/`: the run 5 test: `make_synthetic.py`, its templates, `protocol.md` and the answer key `key.md`.
- `verification/`: word-for-word copies of the check reports from the session transcripts (replication check, recognition answers, leak checks, scoring); see `verification/README.md`.
- `data/README.md`: what each column means. `data/raw/email_test.csv` is the original data. **Never edit anything in `data/raw/`.**

The full session transcripts that `prompts.md` and `mistakes.md` refer to are not included in this repository, but the check reports copied from them are in `verification/`.

## Re-run the analysis

Needs [uv](https://docs.astral.sh/uv/) and internet access to install packages. From the project folder:

```bash
uv sync
```

Then run the scripts in order, each with `uv run python src/<script>.py`:

| Script | Writes |
|---|---|
| `00_deidentify.py` | `data/derived/email_test.csv` (copy of the raw data with no identifying columns) |
| `01_data_report.py` | `results/data_report.md` |
| `02_balance.py` | `results/balance.md`, `results/balance_smd.png` |
| `03_primary_visit.py` | `results/primary_visit.md` |
| `04_secondary.py` | `results/secondary_outcomes.md` (bootstrap seed fixed at 20261105) |
| `05_heterogeneity_confirmatory.py` | `results/heterogeneity_confirmatory.md` |
| `06_heterogeneity_exploratory.py` | `results/heterogeneity_exploratory.md`, `results/heterogeneity_exploratory.png` |
| `07_figures.py` | `results/fig_visit_by_arm.png`, `results/visit_rate_by_arm_ci.md`, `results/fig_confirmatory_interactions.png` |
| `08_summary.py` | `results/summary.md` (reads only other files in `results/`) |
| `09_data_dictionary_checks.py` | `results/data_dictionary_checks.md` |
| `10_m10_band_check.py` | `results/m10_band_check.md` |

Re-running `src/00` to `src/10` from a fresh clone reproduces every results file; only the `run on <date>` line changes (checked on macOS, 14 Nov 2026).

## Re-run the agent

Open Claude Code in the project folder. It loads `AGENTS.md` through `CLAUDE.md`. Runs 1 to 5 used AGENTS.md with rules 1 to 15 (`git show f09b701:AGENTS.md`); rules 16 to 21 were added on 19 Nov, after run 5, from the mistakes in mistakes.md.

- **Run 1** (this folder, `claude-opus-5-5`): plan mode, with the data-report prompt and the five step prompts in `prompts.md` (messages 8, 16, 18, 21, 24 and 26).
- **Runs 2 and 3** (solo runs; run 2 `claude-opus-5-5`, run 3 `claude-sonnet-5-5`): each ran in a fresh folder holding only the nine files listed in `prompts.md` message 15, plus empty `src/`, `results/` and `data/derived/` folders, after `uv sync`. The agent got the single prompt in `prompts.md` (messages 43 and 44) and ran in auto mode.
- **Runs 4 and 5** (solo runs, `claude-opus-5-5`): run 4 on a disguised copy of the data, run 5 on generated data. Each rebuilds its run folder and data with its generator, `disguise/make_disguised.py` for run 4 and `synth/make_synthetic.py` for run 5; see `disguise/README.md` and `synth/README.md` for the set-up, the prompt and the checks.

To re-run run 2 or 3, set up a fresh folder the same way and give the agent that prompt.
