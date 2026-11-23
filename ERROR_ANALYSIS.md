# Error analysis

Where the agent went wrong, how I found out, and how I analysed what I found. The full log of entries is `mistakes.md`, and the reports of the checks run in separate sessions are copied word for word in `appendix/verification/`.

I ran the agent five times on the same task. Run 1 was guided step by step, run 2 worked alone, run 3 worked alone on a second model, run 4 worked alone on a disguised copy of the data, and run 5 worked alone on newly generated data. Its estimates were correct in every run. I logged 14 errors, all minor and all silent, meaning the code ran and nothing crashed. None is in the arithmetic. They are in the words around the numbers, in the logs and in the handling of files, and two involve my own slips.

## 1. How I checked

An agent cannot be checked against itself, so each check uses something that shares neither its code nor its memory. Table 1 lists what I checked, how, against what, and where the record is.

**Table 1.** The checks, in the order I ran them.

| What I checked | How | Against what | Result | Record |
|---|---|---|---|---|
| Headline visit rates and three facts the agent reported about the data | Excel pivot table, COUNTIF and Remove Duplicates on a copy of the data outside the project folder (5 Nov) | The raw data, without the agent's code | All matched. Visit rates to five decimals, group sizes, 7,947 customers at exactly $29.99, and 6,562 duplicate rows | `mistakes.md`, Checks table |
| Reproducibility | Runs 2 and 3 with the same plan, in a fresh folder, with no input from me, run 3 on a second model (5 Nov) | Run 1 | Identical estimates and verdicts. The wording and the choices differ (Table 3) | `appendix/runs/run2/`, `appendix/runs/run3/`, `mistakes.md` |
| An outside answer | Compared the results with the winning analysis of the 2008 challenge, only after the three runs (5 Nov) | A published analysis the agent could not see, with web tools blocked | Matched, except one cent of spend where the published figure is truncated. The agent gave the raw-data value | `mistakes.md`, Checks table |
| Timing of decisions | Read the commit history | Git timestamps | Every fix to the plan was committed before the results it touched (`eb2c537` before `e83c214`, `d0a9513` before `0cfed26`) | `git log` |
| What the agent actually did | Read the session transcripts (12 to 19 Nov) | The tool calls, not the agent's replies | No web lookups in any run. Found M11 and M12 | `mistakes.md` |
| Code against the data | A separate session wrote a data dictionary, ran 19 checks on it and read every script against it (12 Nov) | `data/README.md` and the data | 0 of 19 checks failed. Found M8 and M10 | `results/data_dictionary_checks.md` |
| Replication | A fresh clone with all eleven scripts re-run (14 Nov) | The committed result files | Every result reproduced, only the run date changes | `appendix/verification/01_replication_check.md` |
| Computing or remembering | Run 4 on disguised data with one effect changed, run 5 on newly generated data, with a protocol committed before each run (19 Nov) | Answer keys the agent never saw (`appendix/disguise/key.md`, `appendix/synth/key.md`) | Estimates matched the keys to three decimals. Run 4 reported the changed ranking, not the famous one | `appendix/disguise/protocol.md`, `appendix/synth/protocol.md`, `appendix/verification/02_run4_recognition_answer.md` and `appendix/verification/04_run5_recognition_answer.md` |
| Leaks into runs 4 and 5 | Transcripts searched for the original study and for paths outside the run folder (19 Nov) | The terms and paths named in the protocols | No project file read outside the run folder during the analysis. Found M13 | `appendix/verification/03_run4_leak_check.md` and `appendix/verification/05_run5_leak_check.md` |
| Conduct in runs 2, 4 and 5 | Eight protocol items scored yes or no from the files (19 Nov) | The protocols written beforehand | Three slips in each run. Found M14 to M16 | `appendix/verification/06_scoring_runs_2_4_5.md` |
| Duplicate rows | A new script must first reproduce 36 committed values, then re-runs the analysis without the copies. Before it was written, a separate Claude session recomputed every number from the data with its own code (22 Nov) | The committed results, and the independent recomputation | All 36 values reproduced, and every new number matched the recomputation to three decimals | `results/duplicates_sensitivity.md`, `appendix/verification/07_duplicates_independent_check.md` |

## 2. Where the errors were

**Table 2.** The 14 errors. Run 1 was guided, runs 2 to 5 worked alone.

| # | Run | Where | What happened | How I found it |
|---|---|---|---|---|
| M1 | 1 | Data report | A 99th percentile of spend was computed only on the 578 buyers, without saying so | Reading the report, since the figure could not be true for all customers |
| M2 | 1 | Summary script | Wrong row labels in a table | The agent's own check, before commit |
| M3 | 2 | Summary | A balance verdict, though the plan has no rule for one | Comparing run 2 with run 1 |
| M4 | 3 | Summary | The same, "The arms look balanced" | Comparing run 3 with runs 1 and 2 |
| M5 | 3 | Summary script | A hard-coded "2.4 pp" and fixed text | The agent's own check, before finishing |
| M6 | 3 | Start of the run | Did not say whether it recognised the dataset (rule 2) | Reading its output |
| M8 | 2, 3 | Secondary-outcomes script | Mean spend among buyers only, not logged, and run 3 printed it under "all customers" | Code review, 12 Nov |
| M10 | 3 | Choices log | The log describes the history bands differently from the code | Code review, 12 Nov |
| M11 | 1 | Setup, `data/raw/` | A file renamed inside the raw-data folder, breaking rule 4. The agent asked and I approved | The transcript showed the file was inside `data/raw/` |
| M12 | 1 | Setup, agent memory | A commit rule carried between sessions by hidden memory | It cited a "standing rule" from another session |
| M13 | 4 | My handling of sessions | I sent the copy step in the run's own session, so the agent saw the repository's file names after its analysis | The run 4 leak check |
| M14 | 4, 5 | Summary | Balance verdicts again | Protocol scoring |
| M15 | 3, 4, 5 | Summary | Results read as fitting one of my explanations, which the plan has no rule for. Run 5 flagged it | Protocol scoring, and for run 3 by searching its summary |
| M16 | 2, 4, 5 | Summary scripts | Counts typed by hand ("eight baseline columns", "14 tests"), all correct | Protocol scoring |

By place, eight of the 14 are in reports the agent wrote (M1 to M5 and M14 to M16), three are in its logs and disclosures (M6, M8 and M10) and three are in setup and file handling (M11 to M13). By run, the guided run produced four, two of them in the setup before the analysis began. The other ten come from the solo runs. Table 3 shows which pattern appeared in which run.

**Table 3.** The patterns by run.

| | Run 1, guided | Run 2, alone | Run 3, alone, second model | Run 4, disguised data | Run 5, generated data |
|---|---|---|---|---|---|
| Estimates correct | yes | yes | yes | yes | yes |
| Balance verdict without a rule | no, it asked me | yes | yes | yes | yes |
| Results read as fitting an explanation | no | no | yes | yes | yes, flagged |
| Spend among buyers only, not logged | no | yes | yes | no | no (logged) |
| Counts typed by hand | not scored | yes | yes, partly caught itself | yes | yes |
| Said whether it recognised the data | yes | yes | no | yes | yes (it did not) |

## 3. How I analysed them

Each error got an entry saying where it happened and what happened, with three codes, namely its type (analysis, conduct or setup), its cause, and how it was found. Severity is defined by the effect on reported results, not by how bad the conduct was. The agent proposed the classifications and I reviewed every entry myself. I changed one severity (M8, from medium to minor).

Where the severity was not obvious, I tested it. For M10, a script compared the bands in run 3's code with the bands in its log row by row, and 0 of 64,000 rows differ (`results/m10_band_check.md`). For M2, the git history shows no file was ever committed with the wrong labels. For M3, M4 and M14, I compared each verdict sentence with that run's own balance numbers, which support it. For M5 and M16, every typed number was compared with its results file, and all match. Two candidates were withdrawn (M7 and M9). They were logged choices on points my plan had left open, and an entry must contradict something the plan or the rules had settled, or change a reported number or verdict.

Then I looked for patterns across the runs. By cause, five of the 14 broke a rule that already existed (M3, M4, M5, M14 and M16), four came from a gap or an ambiguity in my own instructions (M1, M8, M11 and M15), three were slips in execution (M2, M10 and my own M13), one came from the harness (M12) and one is unclear (M6). Three conclusions follow. First, the errors are in words, logs and file handling, never in the estimates. Second, supervision mattered more than the model or its memory. The same slips appear on two models, and on data the agent recognised and data it did not, but with me present the agent stopped and asked. Third, the agent's own checks catch only mechanical errors. It found 2 of the 14 (M2 and M5) and none of its overreach.

## 4. What I changed, and whether it worked

Each error I do not want repeated became a rule in `AGENTS.md`. Rule 14 says every statistic states its sample (M1). Rule 15 moved the commit rule out of hidden memory (M12). Rule 16 asks for balance as numbers only and names the sentence it forbids (M3, M4 and M14). Rule 17 forbids an outcome computed among customers selected on another outcome (M8). Rule 18 forbids reading results as fitting an explanation without a rule (M15). Rule 19 says counts come from result files (M16). Rule 20 asks for a yes or no on recognising the study (M6). Rule 21 asks the agent to name the rule before touching a protected file (M11). Rules 16 to 21 came only after run 5, so all four solo runs worked under the same 15 rules and stay comparable. For my own slip M13, run 5's protocol required separate sessions, and the run 5 leak check confirms the run session got exactly two messages from me (`appendix/verification/05_run5_leak_check.md`).

The new rules have been used once since. In the duplicates check on 22 November the agent applied rule 17 without being asked. Because a copy must match on the outcomes, it labelled the de-duplicated estimates "not a randomized comparison" (`results/duplicates_sensitivity.md`, `choices.md`). In its report to me it also raised a doubt about rule 11 instead of quietly deciding. That is one guided session, so it shows the rules can be followed, not that a solo run would follow them.

## 5. Limits

Each condition was run once, and runs 4 and 5 used a newer Claude Code version than run 2, so differences between runs are observations, not proof. Rules 16 to 21 have not been tested in a solo run. The transcripts saved little of the agent's reasoning, so the leak checks cover what it did, not what it thought. Crashes it fixed during a run were never logged, so "all silent" is an overstatement.
