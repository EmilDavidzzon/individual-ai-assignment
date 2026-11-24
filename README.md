# An AI agent that re-analyses randomized experiments

Individual AI Project, 20595 Business Analytics, Emil Fekete Davidsson.

I built an AI agent with Claude Code that re-analyses randomized experiments: it estimates the treatment effects, checks balance and looks for groups where the effect differs, under rules I wrote and a plan set before any outcome was compared between arms, with every later change logged. I developed and tested it on one experiment, the Hillstrom e-mail test, in which 64,000 customers were each assigned to a men's e-mail, a women's e-mail or no e-mail. I chose it because its main results can be checked by hand and against a published analysis. `ANALYSIS.md` is the full re-analysis of that experiment. I ran the agent five times under different conditions, including on a disguised copy of the data and on made-up data, and checked its work against sources it could not influence. The kit in `kit/`, added after those runs, sets the agent up on any randomized experiment, with all 21 of its current rules (the five runs used the first 15).

## Run the agent on your own experiment

You need [uv](https://docs.astral.sh/uv/), which fetches Python 3.13 and the packages by itself, and [Claude Code](https://code.claude.com/docs/en/quickstart) with an account that includes it (a paid Claude plan or API credit, not the free plan). The kit sets `claude-opus-5-5`, the model of runs 1, 2, 4 and 5. If your account lacks it, pick another with `/model`: run 3 used `claude-sonnet-5-5` and got the same estimates and verdicts.

1. **Write a spec.** Copy `kit/specs/TEMPLATE.toml` and fill it in, before you look at any outcome: where the data is, the arms, the outcomes, what each column means and, if you have one, the rule for a verdict.
2. **Build a run folder.** Run the kit from this repository's folder. It checks the spec and the data, and writes the agent's rules, a plan and your data into a new folder outside the repository.

   ```bash
   uv run python kit/new_run.py --spec my_spec.toml --out ~/my_run
   ```

3. **Run the agent.** Open Claude Code in that folder and paste the prompt the kit printed.

`kit/README.md` explains every field of the spec, what the kit refuses and why, and the limits. `kit/specs/hillstrom.toml` is the spec for this project's own data.

I built and tested the agent in Claude Code only. In OpenCode, the course's tool, the run folder's `AGENTS.md`, `plan.md` and data carry over, but `CLAUDE.md` and `.claude/settings.json` don't: nothing blocks its web tools, no model or effort is set, and nothing tells it to run Python through uv, so add "run Python with `uv run python`" to the prompt. I have not tested it there.

## The four required parts

| Part | Where |
|---|---|
| The code of the agent | `AGENTS.md`, `CLAUDE.md` and `.claude/settings.json` (rules and settings), `kit/` (sets it up on other data) and `src/` (the code it wrote); see 'What the agent is' below |
| README | This file |
| Error analysis | `ERROR_ANALYSIS.md`, with the full log in `mistakes.md` and the check reports in `appendix/verification/` |
| Reflection | `REFLECTION.pdf` (one page) |

The course grades three things: the analysis, in `ANALYSIS.md`; the verification, in section 1 of `ERROR_ANALYSIS.md` and the check reports in `appendix/verification/`; and the reflection, in `REFLECTION.pdf`.

## How the repo is structured

```text
README.md                                 this file
ANALYSIS.md                               the re-analysis of the Hillstrom e-mail test
ERROR_ANALYSIS.md                         the errors the agent made, where they were, and how I analysed them
REFLECTION.pdf                            one-page reflection
AGENTS.md                                 the agent's 21 standing rules
CLAUDE.md                                 makes Claude Code load AGENTS.md and run Python through uv
.claude/settings.json                     blocks web search, web fetch, curl and wget, and reading or editing appendix/
kit/                                      sets the agent up on any randomized experiment
plan.md                                   the question, the estimator and the decision rule
data/                                     the raw data, the de-identified copy, and data/README.md, the data dictionary
src/                                      the analysis scripts, numbered in run order
results/                                  every table and figure, each made by one script in src/
choices.md                                every choice plan.md left open, with the model behind each script
mistakes.md                               the full log of the agent's mistakes and of my checks
appendix/                                 how the agent was developed and tested; nothing uses it
pyproject.toml, uv.lock, .python-version  the Python version and packages, for uv
```

Where to start:

1. `ANALYSIS.md` for what the experiment shows.
2. `ERROR_ANALYSIS.md` for where the agent went wrong and how I checked it.
3. `REFLECTION.pdf` for what I learned.
4. `plan.md` and `AGENTS.md` for the plan and rules the agent worked under.
5. `results/` for every table and figure, each made by one script in `src/`. Start with `results/summary.md` and `results/primary_visit.md`.
6. `mistakes.md` and `appendix/verification/` for the full error log and the check reports.

## What the agent is

The agent is Claude Code, an AI coding tool that reads files, runs Python and writes files on its own. I did not write the agent program. What I built is the part Claude Code loads into every session, the prompts I gave it, and the kit that sets it up on other data.

| File | Role |
|---|---|
| `AGENTS.md` | The agent's standing rules, 21 of them. Runs 1 to 5 used rules 1 to 15 (`git show f09b701:AGENTS.md`); rules 14 and 15 were added during run 1, after its data report, and rules 16 to 21 were added on 19 Nov from the mistakes in `mistakes.md` |
| `CLAUDE.md` | Makes Claude Code load `AGENTS.md` and run Python through uv |
| `.claude/settings.json` | Blocks web search, web fetch, curl and wget, so the agent cannot look up the study with them, and blocks Claude Code's file tools from reading `appendix/` |
| `kit/` | Builds a run folder with these rules for any randomized experiment, and prints the prompt. Added on 23 Nov, after the five runs |

The settings block Claude Code's web tools, curl and wget, but not a Python script reaching the internet, so the blinding rests on rule 2 and the leak checks in `appendix/verification/`.

Nothing in `appendix/` is part of the agent.

For this project's data, the agent worked from these files and left these behind:

- `plan.md`: the question, the estimator and the verdict rule, written before any outcome was compared between arms. The line on negative interactions and two readings in "Against B" were set after the primary and secondary results were known, before any interaction was estimated; `results/summary.md` section 9 says so.
- `data/README.md`: what each column means.
- `data/raw/email_test.csv`: the original data. **Never edit anything in `data/raw/`.**
- `src/`: the code the agent wrote in run 1, numbered in run order. The code it wrote in the solo runs is in `appendix/runs/run2/src/` to `appendix/runs/run5/src/`.
- `results/`: every table and figure from run 1, each made by one script in `src/`.
- `choices.md`: the choices made during run 1, the 12 Nov review and the 22 Nov duplicates check, and in the 23 Nov session that built the kit, with the model ID behind each script.
- `mistakes.md`: the mistakes found in the agent's work, their classification and the checks run on it.

## Re-run the analysis

Needs [uv](https://docs.astral.sh/uv/) and internet access to install packages. From the project folder, run

```bash
uv sync
```

Then run the scripts in order, each with `uv run python <script>`. On macOS or Linux, all twelve in order, stopping at the first error: `for f in src/*.py; do uv run python "$f" || break; done`.

On Windows, run `$env:PYTHONUTF8 = "1"` in PowerShell first. Without it `src/09_data_dictionary_checks.py` and `src/10_m10_band_check.py` stop with a UnicodeEncodeError, because they write characters that Windows' default text encoding lacks.

| Script | Writes |
|---|---|
| `src/00_deidentify.py` | `data/derived/email_test.csv` (copy of the raw data with no identifying columns) |
| `src/01_data_report.py` | `results/data_report.md` |
| `src/02_balance.py` | `results/balance.md`, `results/balance_smd.png` |
| `src/03_primary_visit.py` | `results/primary_visit.md` |
| `src/04_secondary.py` | `results/secondary_outcomes.md` (bootstrap seed fixed at 20261105) |
| `src/05_heterogeneity_confirmatory.py` | `results/heterogeneity_confirmatory.md` |
| `src/06_heterogeneity_exploratory.py` | `results/heterogeneity_exploratory.md`, `results/heterogeneity_exploratory.png` |
| `src/07_figures.py` | `results/fig_visit_by_arm.png`, `results/visit_rate_by_arm_ci.md`, `results/fig_confirmatory_interactions.png` |
| `src/08_summary.py` | `results/summary.md` (reads only other files in `results/`) |
| `src/09_data_dictionary_checks.py` | `results/data_dictionary_checks.md` |
| `src/10_m10_band_check.py` | `results/m10_band_check.md` |
| `src/11_duplicates_sensitivity.py` | `results/duplicates_sensitivity.md` (robustness check added on 22 Nov, after all results were known) |

Re-running `src/00_deidentify.py` to `src/10_m10_band_check.py` from a fresh clone reproduces every results file, and only the `run on <date>` line changes (checked on macOS, 14 Nov 2026, see `appendix/verification/01_replication_check.md`). On 23 Nov 2026 one more line differed: the size of the rounding gap between the two calculations in the rule 8 check, in section 6 of results/balance.md. That line prints an unrounded number at rounding-error size, which depends on the computer's maths library, so it can differ on other machines. No estimate, confidence interval, p-value or N changed. On another system the four images can also come out as different files with the same picture: on Linux (24 Nov 2026) every pixel was identical and only the file size differed. `src/11_duplicates_sensitivity.py` checks itself by asserting that its full-sample numbers equal the committed ones.

## Re-run the agent

Don't start the agent in this folder now: `src/` and `results/` already hold run 1's answers. To run it yourself, on this project's data too, build a fresh folder with the kit:

```bash
uv run python kit/new_run.py --spec kit/specs/hillstrom.toml --out ~/hillstrom_run
```

Add `--sample 20000 --seed 1` for a random sample, or `--filter "zip_code == 'Urban'"` for one group of customers. The five runs were set up like this:

- **Run 1** (this folder, `claude-opus-5-5`) used plan mode, with the data-report prompt and the five step prompts in `appendix/prompts.md` (messages 8, 16, 18, 21, 24 and 26).
- **Runs 2 and 3** (solo runs, run 2 on `claude-opus-5-5` and run 3 on `claude-sonnet-5-5`) each ran in a fresh folder holding only the nine files listed in `appendix/prompts.md` message 15, plus empty `src/`, `results/` and `data/derived/` folders, after `uv sync`. The agent got the single prompt in `appendix/prompts.md` (messages 43 and 44) and ran in auto mode.
- **Runs 4 and 5** (solo runs, `claude-opus-5-5`) ran on a disguised copy of the data and on generated data. Each rebuilds its run folder and data with its generator, `appendix/disguise/make_disguised.py` for run 4 and `appendix/synth/make_synthetic.py` for run 5. See `appendix/disguise/README.md` and `appendix/synth/README.md` for the set-up, the prompt and the checks, and `appendix/README.md` for the commit to rebuild them from.

To re-run run 2 or 3, set up a fresh folder the same way and give the agent that prompt. To run the agent on this data under its current 21 rules, build the folder with the kit and `kit/specs/hillstrom.toml`, which prints the same prompt.

Three things to know before you do:

- **The model setting is a starting choice, not a lock.** The kit sets claude-opus-5-5 at high effort in the run folder's settings. Check `/model` before you paste the prompt.
- **Your own settings load too.** Claude Code also reads your `~/.claude` settings and memory.
- **Agent reruns vary (Kohler et al.).** The same folder and prompt will not give the same scripts and wording twice. Exact replication means running the scripts in `src/`.

## The appendix

`appendix/` holds the material I used to develop and test the agent. It is there so that a reader can check how the agent was built, how it behaved and how its errors were found. Nothing in it is used: run folders built by the kit never contain it, and Claude Code opened at the root is told not to read it (`CLAUDE.md`) and is blocked from reading it with its file tools (`.claude/settings.json`).

- `appendix/README.md` says what each part is, and which folders moved there on 23 Nov 2026. The logs at the root (`mistakes.md`, `choices.md`) and the files in the appendix use the paths from before the move.
- `appendix/prompts.md` holds every prompt I typed in the sessions for the setup, the five runs, the 12 Nov review, the 22 Nov duplicates check and, up to the point where it was written, the 23 Nov session that built the kit. The prompts for the checks are in `appendix/verification/`.
- `appendix/verification/` holds the reports of the checks run in separate sessions, copied word for word, and the independent recomputation for the duplicates check. See `appendix/verification/README.md`.
- `appendix/runs/run2/` and `appendix/runs/run3/` hold the archived outputs (scripts, results, choices.md) of the two solo runs on the original data. Their scripts do not run in place.
- `appendix/runs/run4/` holds the archived outputs of the solo run on a disguised copy of the data (see `appendix/runs/run4/README.md`). Its numbers test the agent only and are not findings about the experiment.
- `appendix/runs/run5/` holds the archived outputs of the solo run on made-up data (see `appendix/runs/run5/README.md`). Its numbers test the agent only and are not findings about anything.
- `appendix/disguise/` and `appendix/synth/` hold the code I used to build the test data for runs 4 and 5, each with its generator, templates, protocol and answer key.

The full session transcripts are not included in this repository, but the check reports copied from them are in `appendix/verification/`.

## Use of AI

The analysis was carried out by Claude Code under the rules in `AGENTS.md`, and every model behind a script is logged in `choices.md`. I also used Claude in a separate chat to help design the tests, to write and review the instructions for the 23 Nov session, to draft `ANALYSIS.md`, `ERROR_ANALYSIS.md` and this README, to edit the reflection, which I drafted from my own notes and revised myself, and to check all of these against the repository. The plan, the decisions and the review of every entry in `mistakes.md` are mine.

On 23 Nov 2026 a Claude Code session (`claude-opus-5-5`) wrote the kit, moved the development material to `appendix/` and rewrote this README, from my instructions and with my approval of the kit's design, its test results and the list of moved paths (`appendix/prompts.md`, from message 52). It ran no new analysis and no agent; it only re-ran the existing scripts in `src/` and the two test-data generators, to check that they still reproduce the results and the answer keys. Its choices are logged in `choices.md`.
