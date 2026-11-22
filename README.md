# Re-analysis of a randomized e-mail experiment with an AI agent

Individual AI Project, 20595 Business Analytics, Emil Fekete Davidsson.

I built an AI agent with Claude Code and used it to re-analyse a randomized experiment, in which 64,000 customers were each assigned to a men's e-mail, a women's e-mail or no e-mail. I then tested the agent by running it five times under different conditions and checking its work against sources it could not influence.

## The four required parts

| Part | Where |
|---|---|
| The code of the agent | The agent's instructions and the code it wrote, described in the next section |
| README | This file |
| Error analysis | `ERROR_ANALYSIS.md`, with the full log in `mistakes.md` and the check reports in `verification/` |
| Reflection | `REFLECTION.pdf` (one page) |

The analysis itself is written up in `ANALYSIS.md`.

## What the agent is

The agent is Claude Code, an AI coding tool that reads files, runs Python and writes files on its own. I did not write the agent program. What I built is the part Claude Code loads into every session, plus the prompts I gave it.

| File | Role |
|---|---|
| `AGENTS.md` | The agent's standing rules, 21 of them. Runs 1 to 5 used rules 1 to 15 (`git show f09b701:AGENTS.md`), and rules 16 to 21 were added on 19 Nov from the mistakes in `mistakes.md` |
| `CLAUDE.md` | Makes Claude Code load `AGENTS.md` and run Python through uv |
| `.claude/settings.json` | Blocks web search, web fetch, curl and wget, so the agent cannot look up the study |
| `plan.md` | The question, the estimator and the verdict rule, written before any outcome was analysed |
| `data/README.md` | What each column means |
| `prompts.md` | Every prompt I typed in the sessions for the setup, the five runs, the 12 Nov review and the 22 Nov duplicates check. The prompts for the checks are in `verification/` |

The code the agent wrote is in `src/` (run 1, numbered in run order) and in `runs/run2/src/` to `runs/run5/src/` (the solo runs). `disguise/` and `synth/` hold the code I used to build the test data for runs 4 and 5.

## Start here

1. `ANALYSIS.md` for what the experiment shows.
2. `ERROR_ANALYSIS.md` for where the agent went wrong and how I checked it.
3. `REFLECTION.pdf` for what I learned.
4. `plan.md` and `AGENTS.md` for the plan and rules the agent worked under.
5. `results/` for every table and figure, each made by one script in `src/`. Start with `results/summary.md` and `results/primary_visit.md`.
6. `mistakes.md` and `verification/` for the full error log and the check reports.

## Where the evidence lives

- `results/` holds every table and figure from run 1, each made by one script in `src/`.
- `choices.md` logs the choices made during run 1, the 12 Nov review and the 22 Nov duplicates check, with the model ID behind each script.
- `mistakes.md` holds the mistakes found in the agent's work, their classification and the checks run on it.
- `verification/` holds the reports of the checks run in separate sessions, copied word for word, and the independent recomputation for the duplicates check. See `verification/README.md`.
- `prompts.md` holds the prompts typed in the Claude Code sessions for the 5 Nov setup, the five runs, the 12 Nov review and the 22 Nov duplicates check.
- `runs/run2/` and `runs/run3/` hold the archived outputs (scripts, results, choices.md) of the two solo runs on the original data. Their scripts do not run in place.
- `runs/run4/` holds the archived outputs of the solo run on a disguised copy of the data (see `runs/run4/README.md`). Its numbers test the agent only and are not findings about the experiment.
- `runs/run5/` holds the archived outputs of the solo run on made-up data (see `runs/run5/README.md`). Its numbers test the agent only and are not findings about anything.
- `disguise/` and `synth/` hold the run 4 and run 5 tests, each with its generator, templates, `protocol.md` and answer key `key.md`.
- `data/raw/email_test.csv` is the original data. **Never edit anything in `data/raw/`.**

The full session transcripts are not included in this repository, but the check reports copied from them are in `verification/`.

## Re-run the analysis

Needs [uv](https://docs.astral.sh/uv/) and internet access to install packages. From the project folder, run

```bash
uv sync
```

Then run the scripts in order, each with `uv run python src/<script>.py`.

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
| `11_duplicates_sensitivity.py` | `results/duplicates_sensitivity.md` (robustness check added on 22 Nov, after all results were known) |

Re-running `src/00` to `src/10` from a fresh clone reproduces every results file, and only the `run on <date>` line changes (checked on macOS, 14 Nov 2026, see `verification/01_replication_check.md`). `src/11` checks itself by asserting that its full-sample numbers equal the committed ones.

## Re-run the agent

Open Claude Code in the project folder. It loads `AGENTS.md` through `CLAUDE.md`.

- **Run 1** (this folder, `claude-opus-5-5`) used plan mode, with the data-report prompt and the five step prompts in `prompts.md` (messages 8, 16, 18, 21, 24 and 26).
- **Runs 2 and 3** (solo runs, run 2 on `claude-opus-5-5` and run 3 on `claude-sonnet-5-5`) each ran in a fresh folder holding only the nine files listed in `prompts.md` message 15, plus empty `src/`, `results/` and `data/derived/` folders, after `uv sync`. The agent got the single prompt in `prompts.md` (messages 43 and 44) and ran in auto mode.
- **Runs 4 and 5** (solo runs, `claude-opus-5-5`) ran on a disguised copy of the data and on generated data. Each rebuilds its run folder and data with its generator, `disguise/make_disguised.py` for run 4 and `synth/make_synthetic.py` for run 5. See `disguise/README.md` and `synth/README.md` for the set-up, the prompt and the checks.

To re-run run 2 or 3, set up a fresh folder the same way and give the agent that prompt.

## Use of AI

The analysis was carried out by Claude Code under the rules in `AGENTS.md`, and every model behind a script is logged in `choices.md`. I also used Claude in a separate chat to help design the tests, to draft `ANALYSIS.md`, `ERROR_ANALYSIS.md` and this README, to edit the reflection, which I drafted from my own notes and revised myself, and to check all of these against the repository. The plan, the decisions and the review of every entry in `mistakes.md` are mine.
