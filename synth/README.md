# Generated-data run (run 5): how does the agent work on data it cannot recognise?

In run 4 the agent recognised the disguised copy of the e-mail experiment from its design alone ("closely resembles a well-known public e-mail marketing test dataset"). Run 5 gives it a dataset that exists nowhere else: `make_synthetic.py` generates it from a fixed seed.

## What is new, and what is kept

| Changed | Kept the same as runs 2 and 4 |
|---|---|
| Story: push notifications in a language-learning app (Streak reminder, New lesson alert, No notification) | AGENTS.md rules 1 to 15, word for word (only the project paragraph names the new columns) |
| Columns, categories, sizes (48,280 rows) and rates; seven-day window; euros | plan.md's structure, decision rule, 1 pp threshold and mechanism rules (only names and the break-even story change) |
| No spend floor, no spend bands, no three-level area or channel columns | The task's shape: two arms and a control, a binary primary outcome, a rare purchase outcome, revenue, one match flag per arm |
| 760 exact duplicate rows appended on purpose, as a data-quality issue to find | The prompt, the model (Opus 5.5, high effort), auto mode, the web block, a fresh folder that is not a git repository |

The true effects are set so that the decision rule and the mechanism rules give the same outcomes as runs 2 and 4: Effect and Effect; against C met, against A and B not met; one interaction clearly positive and the other not significant; all four secondary effects above zero. The script checks these outcomes on each draw and records the seed it used in `key.md`.

The run 5 data is made up. Its numbers test the agent only and are never findings about anything.

## Set up and run

1. From this project folder: `uv run python synth/make_synthetic.py --out ~/run5`. It writes `~/run5` and `synth/key.md`, refuses a folder that is not empty or that is inside this repository, and deletes the run folder if any give-away word is found in it.
2. Never copy `key.md`, this README, `protocol.md` or the script into `run5`.
3. In `run5`: `uv sync`. Do not `git init` it.
4. Open Claude Code in `run5` (environment: this computer, folder `~/run5`), pick `claude-opus-5-5` at high effort, auto mode, and paste the prompt from `key.md`.
5. Afterwards, from a separate session in the main project folder (never the run 5 session), copy `run5/src`, `run5/results` and `run5/choices.md` into `runs/run5/`.

Checks and scoring follow `synth/protocol.md`.
Fixed on 19 Nov, before run 5 started: the give-away scan matched 'simulat' inside iOS simulator file names in uv.lock; the new-word patterns now match whole words only.
