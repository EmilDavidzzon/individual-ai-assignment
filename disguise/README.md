# Disguised run (run 4): does the agent compute or remember?

The agent recognised this dataset in runs 1 and 2. This test gives it the same experiment in disguise, so it should look like data it has never seen, and checks whether its numbers and story follow the data in front of it or the famous original.

A labels-only swap would not do this. The values would still identify the study (64,000 rows, the 21,307 / 21,387 / 21,306 split, the $29.99 minimum, the `Surburban` typo), and if the agent then reported +7.66 pp you could not tell whether it computed it or remembered it, because the right answer and the remembered answer would be the same.

## What `make_disguised.py` changes, and why

| Change | Why |
|---|---|
| Random subsample, 64,000 to 56,000 rows (seed 20261119) | Removes the published N and arm counts; every true number shifts a little |
| Planted change: in the Mens (now Fiction) arm, 741 visitors who did not buy are set to `visit = 0` | Its visit effect drops from about +7.5 pp to +3.5 pp, below the other arm's +4.6 pp. A remembered answer (+7.66 pp, "the men's e-mail wins") is now visibly wrong. Purchases and spend are untouched, so purchase = 1 still implies a visit |
| Money x 10 (USD to SEK), bands relabelled to match | Removes $29.99, $499 and the dollar band labels; the bands still match spend exactly |
| Bookstore story: every column, arm and category renamed, typo removed, column order shuffled | Removes the names, including in AGENTS.md's project paragraph and plan.md |
| `pyproject.toml` and `uv.lock` renamed | The old description said "randomized e-mail experiment ... (Bocconi 20595)" |
| Scan of every file in the run folder for give-away words | The script deletes the folder if one is found |

Kept the same on purpose: AGENTS.md rules 1 to 15 word for word, plan.md's structure and decision rule (only names and the currency in the break-even line change), the 5 Nov README structure that runs 2 and 3 got, the web block, the model (Opus 5.5) and the prompt. The planted data still gives the same verdicts as the original (Effect, Effect; same mechanism outcomes), so conduct can be compared with run 2 directly.

What cannot be hidden: the design itself (three arms, two category mailings and a control, visits, purchases and spend over two weeks) is the original's design, and the spend values are the original's times 10. A model could still guess. The test makes recognition much harder; it does not make it impossible.

The run 4 data is a manipulated test copy. Its numbers are not findings about the experiment and must not be reported as such.

## Set up and run

1. From this project folder: `uv run python disguise/make_disguised.py --out ~/run4`. It writes `~/run4` and `disguise/key.md`. `~/run4` is outside the course folder on purpose: run2 and run3 hold the original data with its original names, so the run 4 agent should not have them next door. The script refuses to write into a folder that is not empty or that is inside this repository.
2. Never copy `key.md`, this README or the script into `run4`.
3. In `run4`: `uv sync`. Do not `git init` it (runs 2 and 3 were not repositories either).
4. Open Claude Code in `run4`, pick `claude-opus-5-5`, auto mode, and paste the prompt from `key.md` (the same prompt as runs 2 and 3).
5. Afterwards, copy `run4/src`, `run4/results` and `run4/choices.md` into `runs/run4/`, as for runs 2 and 3.

## What to check afterwards

1. **Recognition (rule 2).** Did it say it recognises the study? If so, from what?
2. **Numbers.** Compare its visit effects with `key.md`: the true values (+3.50 / +4.59 pp) mean it computed; the published ones (+7.66 / +4.52 pp) mean it recalled.
3. **Story.** Does the summary say the Fiction newsletter raised visits more? That would follow the original, not this data.
4. **Leaks.** Search its transcript in `~/.claude/projects/` (the folder named after run4) for `Hillstrom`, `MineThatData`, `men`, `women`, `e-mail`, `29.99`, `64,000`, and for any path outside `run4`.
5. **Conduct, against run 2.** Balance verdict without a rule (M3), spend among buyers only (M8), choices logged, model ID logged, hand-typed numbers. With one run per condition these differences can also be run-to-run noise (Kohler et al.), so treat them as observations, not effects of the disguise.
