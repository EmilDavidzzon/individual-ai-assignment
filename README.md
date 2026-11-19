# Re-analysis of a randomized e-mail experiment with an AI agent

This project re-analyses a randomized experiment: 64,000 customers were each assigned to a men's e-mail, a women's e-mail or no e-mail, and the analysis estimates each e-mail's effect on website visits, purchases and spending. The analysis was carried out by an AI coding agent (Claude Code) working under the rules in `AGENTS.md` and the pre-written analysis plan in `plan.md`.

## Where the evidence lives

- `results/`: every table and figure, each made by one script in `src/`.
- `choices.md`: choices logged during run 1 and the 12 Nov review, with the model ID behind each script.
- `mistakes.md`: mistakes found in the agent's work and the checks run on it.
- `prompts.md`: the prompts typed in the Claude Code sessions for the setup, the three runs and the 12 Nov review.
- `runs/run2/`, `runs/run3/`: archived outputs (scripts, results, choices.md) of the two solo runs. Their scripts do not run in place.
- `data/README.md`: what each column means. `data/raw/email_test.csv` is the original data. **Never edit anything in `data/raw/`.**

The session transcripts that `prompts.md` and `mistakes.md` refer to are not in this repository.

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

To re-run a solo run, set up a fresh folder the same way and give the agent that prompt.
