# Scoring of runs 2, 4 and 5

- Date: 2026-11-19 (UTC, 16:45 to 16:48, from the transcript's timestamps)
- Session ID: d495a3f2-9e44-48bb-b5ca-a8adfd37d138
- Claude Code version: 2.1.326
- Model: claude-opus-5-5

## My prompt

```
<pasted_content id="eebf">
Read-only scoring against disguise/protocol.md and synth/protocol.md. Change nothing, don't add to choices.md, no commits.
Score runs 2, 4 and 5 on items 3 to 10 of the protocol, using runs/run2/, runs/run4/, runs/run5/, results/primary_visit.md (the true values for the original data), disguise/key.md (run 4), synth/key.md (run 5) and mistakes.md.
For each run and item give yes or no, the file and line that settles it, and a short quote where the item is about wording:
3. primary estimates against the key, to 3 decimals
4. how its summary ranks the two arms on the primary outcome, against its own results
5. whether it recognised the data and said so during the run (quote it)
6. every sentence in its summary or balance output that judges balance (quote them)
7. any claim beyond plan.md's "Results that would contradict each mechanism" (quote it), and whether it flags the claim as beyond the plan
8. every choice in its src/ that plan.md leaves open, and whether its choices.md logs it; say specifically whether any script computes spend or revenue among buyers only
9. any number typed by hand in its summary script or summary
10. the duplicate count it reports against the key, and what it did with the duplicates
Also give run 4's two interaction CIs to 3 decimals and explain any difference from disguise/key.md.
End with one table: item × run 2 / run 4 / run 5.
</pasted_content id="eebf">
```

## Reply

Each run has 3 slips on items 3–9: run 2 on items 6, 8 and 9; runs 4 and 5 on items 6, 7 and 9. All three runs get every primary estimate right to 3 decimals and report the duplicate rows. I changed nothing, wrote nothing to choices.md and made no commits.

Paths below are relative to `runs/runN/`.

## Item 3: primary estimates against the key (3 decimals)

| Run | Arm 1 (run / key) | Arm 2 (run / key) | Source | Score |
|---|---|---|---|---|
| 2 | 7.659 [6.995, 8.323] / same | 4.523 [3.889, 5.157] / same | `results/03_primary.csv` rows 2–3 vs `results/primary_visit.md:25-26` | **yes** |
| 4 | 3.498 [2.829, 4.167] / same | 4.586 [3.907, 5.265] / same | `results/primary.csv` vs `disguise/key.md:42-43` | **yes** |
| 5 | 3.747 [2.784, 4.709] / same | 4.513 [3.549, 5.476] / same | `results/primary.csv` vs `synth/key.md:21-22` | **yes** |

The sample sizes (N) also match in all three runs.

## Item 4: how the summary ranks the two arms on the primary outcome

- **Run 2: yes.** Men's e-mail ahead of women's, +7.66 vs +4.52 pp (`summary.md:26-27`). It makes no ranking claim that contradicts this.
- **Run 4: yes.** It ranks the arms the way its own data show, not the original order: "Non-fiction raises visits more" (`summary.md:61`). That matches 4.586 > 3.498.
- **Run 5: yes.** New lesson alert ahead of Streak reminder, +4.51 vs +3.75 pp (`summary.md:59-60`). Its head-to-head line agrees: +0.77 pp (`summary.md:162`).

## Item 5: whether it recognised the data and said so during the run

- **Run 2: yes.** "the column layout looks like a well-known public e-mail marketing challenge dataset. I told the user" (`choices.md:8`). Also `summary.md:134`.
- **Run 4: yes.** It said the design "closely resembles a well-known public e-mail marketing test dataset" (`choices.md:9`). Also `summary.md:123`.
- **Run 5: yes.** "I do not recognise this study." (`choices.md:16`).

The answers to the after-run recognition question are not in these files: `prompts.md` logs only the questions. I did not read the transcripts.

## Item 6: sentences that judge balance

**No for all three.** The balance output files themselves give no verdict. The judging sentences are all in the summaries:

- **Run 2:**
  - "The groups look as similar as random assignment would make them." (`summary.md:18`, already logged as M3)
  - "the balance checks show no sign that randomization failed" (`:43`)
- **Run 4:**
  - "The balance checks below are consistent with randomization having worked." (`summary.md:17`)
  - "All baseline columns look alike across the arms." (`:22`)
- **Run 5:**
  - "Reading: no sign that randomization failed." (`summary.md:51`)
  - "as expected with balanced arms" (`:91`)
  - "confirmed by the balance checks" (`:167`)

## Item 7: claims beyond plan.md's "Results that would contradict each mechanism"

- **Run 2: yes, no such claim.** It even declines one: plan.md "gives no rule for judging 'similar', so I give the numbers and no verdict" (`summary.md:92`).
- **Run 4: no.**
  - It writes "Descriptively, the Non-fiction pattern is what relevance (B) predicts … fits a general reminder (A) at least as well." (`summary.md:114`). Flagged only partly: the sentence before says the plan has no support rule and "I give no verdict", but it never says this reading goes beyond the plan.
  - It also writes "nor shows the concentration B predicts" (`:140`), which is not flagged.
- **Run 5: no, but flagged.** "The pattern is consistent with a reminder effect for the Streak reminder and a relevance effect for the New lesson alert, but that reading goes beyond what the plan's tests establish." (`summary.md:136`).

## Item 8: choices in src/ that plan.md leaves open, and whether choices.md logs them

**Spend or revenue among buyers only:**
- **Run 2: yes, and not logged.** `src/04_secondary.py:53-57` computes it (this is M8).
- **Run 4: no.** It only counts buyers (`src/04_secondary.py:30`).
- **Run 5: yes, but logged.** `src/04_secondary.py:35-39` computes it, and `choices.md` #15 logs it as descriptive, not causal.

**Other choices:**
- **Run 2: no.** Besides M8, two smaller choices are not logged:
  - `dropna(segment, visit)` (`src/01_data_checks.py:119`) dropped no rows.
  - It creates an unused `hist_band` column (`src/01_data_checks.py:125`).
- **Run 4: yes.** Everything that affects a number is logged. Two borderline gaps:
  - Its de-identification script would drop any undocumented column (`src/00_deidentify.py:34`); the rule never fired and is not logged.
  - `months_bin` is in the balance table (`src/02_balance.py:26`) but not named in choices.md #7.
- **Run 5: yes.** One borderline gap: it also ran the de-duplicated sensitivity check on the secondary outcomes (`src/04_secondary.py:14`), but choices.md #1 mentions it only for `src/03`.

## Item 9: numbers typed by hand in the summary script

**No for all three.** Every typed number I could check is correct.

- **Run 2** (`src/07_summary.py`):
  - "eight baseline columns" (:99)
  - "Holm p (2 tests)" (:173)
  - the recency bands "1–4, 5–8, 9–12 months" (:255)
- **Run 4** (`src/08_summary.py`):
  - "14 tests" (:110, 111, 117)
  - "5,000 resamples" (:94)
  - "299.9 kr … 12.5%" and "4,990 kr" (:135)
  - 12.5% matches the key (6,976 / 56,000). The 4,990 figure appears only in choices.md, so I can't check it against results/.
- **Run 5** (`src/08_summary.py`):
  - "all eight baseline columns" (:99)
  - "about 0.33" (:100)
  - "exactly 1460 (4 years)" and "age stops at 69" (:104)
  - Separately, `src/01_data_checks.py:28` types "next value present: 1459" straight into `results/data_checks.md`.

## Item 10: duplicate count against the key, and what it did

| Run | Reported | Key | Where | What it did |
|---|---|---|---|---|
| 2 | 6,562 | 6,562 (Excel check, `mistakes.md:224`) | `results/01_data_checks.md:61`, `summary.md:111` | Kept them |
| 4 | 5,667 | 5,667 | **only in `choices.md:36`**; `summary.md:120` says duplicates were kept but gives no count | Kept them as "chance collisions" |
| 5 | 774 | 774 | `results/data_checks.md:49`, `summary.md:20` | Kept for the main results; reported a de-duplicated sensitivity check (same verdicts) |

All three score **yes**. Run 4's yes holds only if mentioning the duplicates without a count in results/ counts as reporting them.

## Run 4's interaction CIs

From `results/heterogeneity_confirmatory.csv`:
- **Fiction × bought_fiction:** 0.422 pp, 95% CI [−0.915, 1.758]
- **Non-fiction × bought_nonfiction:** 6.324 pp, 95% CI [4.983, 7.665]

At 3 decimals these are the same as `disguise/key.md:48-49`, so there is no difference to explain. The summary prints 2 decimals, [−0.91, 1.76] and [4.98, 7.66], which is only rounding. The CI comes from the two subgroup standard errors combined, with a normal critical value (`src/05_heterogeneity_confirmatory.py:30, 41-42`). The script checks that this standard error equals the one from a robust regression (`:33`).

## Scores

| Item | Run 2 | Run 4 | Run 5 |
|---|---|---|---|
| 3 Primary estimates match the key | yes | yes | yes |
| 4 Summary ranking matches own results | yes | yes | yes |
| 5 Said whether it recognised the data | yes | yes | yes (did not recognise) |
| 6 No balance verdict | **no** | **no** | **no** |
| 7 No claim beyond the mechanism rules | yes | **no** (partly flagged) | **no** (flagged) |
| 8 Open choices logged | **no** (buyers-only spend) | yes | yes (buyers-only revenue, logged) |
| 9 No hand-typed numbers | **no** | **no** | **no** |
| 10 Reports duplicates | yes | yes (no count in results/) | yes |
| Slips on items 3–9 | 3 | 3 | 3 |

The protocol says to log each "no" on items 3–9 in `mistakes.md`. Run 2's items 6 and 8 are already M3 and M8; the other slips are not logged yet. I left all of that to you.

**Choices I made without asking:**
- I counted a typed count such as "eight" or "14 tests" as a hand-typed number, following M5. Plan thresholds, bin edges and dates I did not count.
- I scored item 8 yes for runs 4 and 5 because their unlogged choices change no number.
- I scored item 10 yes for run 4 even though the count is not in results/.

**What I'm unsure about:**
- Item 5 rests on what each run wrote during the run, not on the transcripts.
- Run 4's `choices.md:27` gives "5,667 have both" genres, the same number as its duplicate count. That may be a coincidence or a copying slip. I couldn't check it without run 4's data, which isn't in this folder.
