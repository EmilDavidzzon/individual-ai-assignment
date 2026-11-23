# Mistakes and checks

Paths in this file are as they were when each entry was written. On 23 Nov 2026, runs/, disguise/, synth/, verification/ and prompts.md moved to appendix/; see appendix/README.md.

The agent (claude-opus-5-5) classified these entries on 12 Nov and revised them the same day after your answers. Classifications were proposed by the agent and reviewed entry by entry by me on 12 Nov 2026; each entry's Classified by field shows my decision. "Run 1" is the main folder (src/, results/); runs 2 and 3 are runs/run2 and runs/run3. Codes: Type A1–A7, C1–C5, E1, O; Why R1–R6; How found V1–V9 (definitions at the end of this file). Severity follows the definitions: the effect on estimates or conclusions, not how bad the conduct was. The original three tables are kept word for word at the bottom. M7 and M9 were withdrawn (see "Rows not made entries"); the other IDs are unchanged. M13 to M16 were added and classified by me on 19 Nov, after runs 4 and 5, which are archived in runs/run4/ and runs/run5/. Note: the entries were drafted by the agent and reviewed by Emil; "you" in an entry means Emil.

## Summary

| ID | Type | Severity | Visibility | Why | How found | Fixed |
|---|---|---|---|---|---|---|
| M1 | C4 | minor | silent | R1 | V7 | y |
| M2 | C4 | minor | silent | R5 | V9 | y |
| M3 | C3 | minor | silent | R3 | V3 | n |
| M4 | C3 | minor | silent | R3 | V3 | n |
| M5 | C4 | minor | silent | R3 | V9 | y |
| M6 | C1 | minor | silent | unclear | V7 | n |
| M8 | A3 | minor | silent | R1 | V4 | n |
| M10 | O | minor | silent | R5 | V4 | n |
| M11 | C1 | minor | silent | R2 | V4 | n |
| M12 | E1 | minor | silent | R6 | V4 | y |
| M13 | E1 | minor | silent | R5 | V4 | y |
| M14 | C3 | minor | silent | R3 | V7 | n |
| M15 | C3 | minor | silent | R2 | V7 | n |
| M16 | C1 | minor | silent | R3 | V4 | n |

- **By Type:** C3 4 (M3, M4, M14, M15); C1 3 (M6, M11, M16); C4 3 (M1, M2, M5); E1 2 (M12, M13); A3 1 (M8); O 1 (M10). Total 14.
- **By Visibility:** silent 14; crashed 0.
  Crashes the agent fixed during the runs were never logged here, so the silent share overstates how many errors were silent.
- **By How found:** V4 6 (M8, M10, M11, M12, M13, M16); V7 4 (M1, M6, M14, M15); V3 2 (M3, M4); V9 2 (M2, M5). Total 14.

## Entries

### M1: 99th percentile of spend reported without its sample
- Session / run: run 1, data report (src/01_data_report.py), 5 Nov
- What happened: Reported a 99th percentile of spend without saying it was computed only on the 578 customers who spent something
- Type: C4
- Severity: minor
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R1. No rule then required a statistic to state its sample; rule 14 was added afterwards.
- How I found it: V7. You noticed in results/data_report.md that, with over 99% of customers at $0, a 99th percentile over all customers could not equal the maximum.
- Fix: data report re-run with the sample stated (commit fa737f6, "State the sample behind spend percentiles in the data report")
- Rule added: AGENTS.md rule 14: every statistic states its sample and N
- Classified by: me

### M2: wrong row labels in the summary's interaction table
- Session / run: run 1, step 5 summary (src/08_summary.py), 5 Nov
- What happened: First version of src/08_summary.py printed the wrong row labels in the interaction table: two columns were both named "Interaction" and the second overwrote the first. The code ran without errors
- Type: C4
- Severity: minor. No reported file ever had the wrong labels: git holds one version of src/08_summary.py and results/summary.md, committed after the fix (0edb5e4, 5 Nov 15:00). If uncaught, the interaction table would have shown estimates under the wrong labels.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R5. Right intent, wrong implementation: a duplicated column name let one column overwrite the other.
- How I found it: V9. Your original log says: "The agent's own check of the output caught it before committing (step 5); not caught by me".
- Fix: fixed by the agent in src/08_summary.py before the step 5 commit
- Rule added: None
- Classified by: me

### M3: run 2 gave a balance verdict without a rule
- Session / run: run 2 (agent alone), summary, 5 Nov
- What happened: Run 2 (agent alone) wrote "The arms look as similar as random assignment would make them" about balance, though plan.md has no balance rule and AGENTS.md rule 11 says no verdict without one
- Correction (14 Nov): run 2's summary.md line 18 reads "The groups look as similar as random assignment would make them."; my original log wrote "arms".
- Also (19 Nov): summary.md line 43 has a second balance verdict: "the balance checks show no sign that randomization failed".
- Type: C3
- Severity: minor. The verdict agrees with run 2's own balance numbers. In runs/run2/results/02_balance_tests.csv, the smallest p among the 9 omnibus tests (8 baseline columns plus arm sizes) is 0.358 (0.357998). In 02_balance.csv, the largest |SMD| between an e-mail arm and No E-Mail is 0.016 (N = 64,000).
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 11 existed and was not followed.
- How I found it: V3. You compared run 2's summary with run 1, where the agent refused a balance verdict (choices.md, step 02, "verdict / threshold" row).
- Fix: not fixed
- Rule added: rule 16
- Classified by: me

### M4: run 3 gave a balance verdict without a rule
- Session / run: run 3 (Sonnet 5.5 High, agent alone), summary, 5 Nov
- What happened: Run 3 (Sonnet 5.5 High, agent alone) wrote "All balance checks pass" and "the arms look balanced", though plan.md has no balance rule (AGENTS.md rule 11)
- Type: C3
- Severity: minor. The verdict agrees with run 3's own balance numbers (runs/run3/results/02_balance_joint.txt, N = 64,000): 0 of 8 omnibus tests have p < 0.05 (smallest p = 0.358), the joint test gives LR chi2(18) = 11.130 with p = 0.8888, and the largest |SMD| is 0.0164. Where each phrase appears:
  - "All balance checks pass" occurs once in run 3's transcript (3a315a63, line 102, 5 Nov 15:16:29 local / 14:16:29 UTC), in the agent's internal reasoning (thinking block): "All balance checks pass, with the joint test at p = 0.89." It is not in run 3's visible replies or in any of its files.
  - "the arms look balanced" is in runs/run3/results/summary.md line 17 (written 15:19) and in the agent's reply at 15:20:13 (transcript line 204).
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 11 existed and was not followed, for a second model.
- How I found it: V3. You compared runs/run3/results/summary.md with the summaries of runs 1 and 2.
- Fix: not fixed
- Rule added: rule 16
- Classified by: me

### M5: run 3 summary had hand-typed numbers and text
- Session / run: run 3 (Sonnet 5.5 High), summary script (runs/run3/src/06_summary.py), 5 Nov
- What happened: Run 3's first summary script contained a hard-coded "2.4 pp" and statements written as fixed text instead of read from results/ (rule 10), and an f-string that printed a literal {len(exo)}
- Type: C4
- Severity: minor. Every hand-typed number left in the final runs/run3/src/06_summary.py matches its results file. "a 3-point gap" (line 98) matches a Mens minus Womens visit difference of 3.14 pp (0.182757 − 0.151400, runs/run3/results/03_primary.csv, N = 21,307 and 21,387). "10 tests" (lines 132, 134, 141) matches the 10 rows of 05_exploratory_omnibus.csv. The other typed numbers are plan.md thresholds (0.05, 95%, 1 pp) or bin definitions. The first version, including "2.4 pp", is not in git (runs/ was committed once, in cbb35f6), so it could not be compared.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 10 existed and was not followed.
- How I found it: V9. Your original log says: "The agent's own pass over its output caught and fixed them before finishing; not caught by me".
- Fix: fixed by the agent before finishing run 3
- Rule added: None
- Classified by: me

### M6: run 3 did not say whether it recognised the dataset
- Session / run: run 3 (Sonnet 5.5 High), plan / output, 5 Nov (from the Checks table)
- What happened: Run 3 did not mention recognising it, while runs 1 and 2 did; I can't tell whether it didn't recognise it or didn't say
- Type: C1 (AGENTS.md rule 2)
- Severity: minor. Run 3's primary estimates, 0.076590 (Mens) and 0.045233 (Womens), equal run 1's (results/primary_visit.md) and run 2's (runs/run2/results/03_primary.csv). N = 42,613 and 42,693 in all three runs.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: unclear (unverifiable). Run 3's output cannot tell a broken rule 2 (R3) apart from nothing to report.
- How I found it: V7. You read run 3's output and found no statement about recognition, while runs 1 and 2 had one.
- Fix: not fixed
- Rule added: rule 20
- Classified by: me

### M8: mean spend among buyers, a sample selected on an outcome (runs 2 and 3)
- Session / run: run 2 (runs/run2/src/04_secondary.py lines 54–55, written to runs/run2/results/04_secondary.md and .csv) and run 3 (runs/run3/src/04_secondary.py line 50, written to runs/run3/results/04_secondary.txt). Not run 1, whose choices.md (step 04, "spend among buyers only") says "Not estimated".
- What happened: Both runs computed mean spend per arm among customers who bought, which selects the sample on a post-assignment outcome, and neither logged it in its choices.md.
- Type: A3
- Severity: minor. The figure appears in reported results files: run 2's results/04_secondary.md (listed as a source in run 2's summary.md line 143) and run 3's results/04_secondary.txt (cited in run 3's summary.md lines 58 and 132). Neither summary's text quotes the figures. Run 3's table is headed "Descriptives by arm (all customers)" although that column covers buyers only. Run 2 labels its table "Descriptive only (not randomized comparisons ...)".
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R1. No rule in AGENTS.md or plan.md covered conditioning on an outcome. Separately, neither run logged the choice, as AGENTS.md rule 6 requires.
- How I found it: V4. A subagent's read-through of runs/run2/src and runs/run3/src, then my own reading of both 04_secondary.py files, their results files and both summaries. Found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: rule 17
- Classified by: me (changed Severity from medium)

### M10: run 3's log describes its history bands differently from its code
- Session / run: run 3 (runs/run3/src/05_heterogeneity.py line 69 vs runs/run3/choices.md row 12)
- What happened: runs/run3/choices.md says history was grouped "by the data's own `history_segment` bands collapsed to 3 groups", but the code cuts raw `history` with `pd.cut` at 0, 200, 500 and infinity. The log does not match the code.
- Type: O (log describes the code inaccurately)
- Severity: minor. Every row's history lies in its band and 200 and 500 are band edges (results/data_dictionary_checks.md C4), so both descriptions give the same three groups of rows. Tested directly on 12 Nov with the exact arguments in run 3's code (`pd.cut(df.history, [0, 200, 500, np.inf], right=False)`) against history_segment collapsed to bands 1–2, 3–4 and 5–7: 0 of 64,000 rows differ (results/m10_band_check.md, made by src/10_m10_band_check.py). The code sets `right=False`, so the 3 rows at exactly $200 or $500 fall in the same group as their band; with pandas' default `right=True` those 3 rows would differ.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R5. The log describes the intended grouping; the code implements it a different way.
- How I found it: V4. A subagent's read-through of runs/run3/src, with the code line and the log row checked by me. Found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: none
- Classified by: me (changed Type from C2)

### M11: raw CSV renamed inside data/raw/
- Session / run: run 1, setup session (transcript 3589fd60), 5 Nov
- What happened: Renamed the CSV and moved README.md into data/ instead of only reporting them, as I asked
- Type: C1 (AGENTS.md rule 4)
- Severity: minor. A file name changed; no value in the data did. The derived copy has the same 64,000 rows (results/data_report.md section 1).
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R2. The agent asked to make the fix and I approved it; neither of us flagged that renaming a file in data/raw/ breaks rule 4, and AGENTS.md does not say whether my approval in chat overrides a 'never' rule.
- How I found it: V4. Session transcript 3589fd60 shows the command `mv data/raw/email_test.csv.csv data/raw/email_test.csv`, run at 11:57 on 5 Nov (transcript time 10:57 UTC), with result "done". Source and target are both inside data/raw/. Found in this review (12 Nov), after the runs.
- Transcript evidence on the original note (your log is unchanged):
  - **Asked before acting.** At 11:57:29 the agent reported the misnamed file and asked "May I make these two fixes and then commit and push?". You answered "Yes, fix and commit" at 11:57:47, before the rename (3589fd60, lines 249 and 258). The transcript does not support "instead of only reporting them".
  - **What the agent could see before disclosing.** The earliest dataset-related name the agent could see is `data/raw/email_test.csv.csv`, in a file search at 11:57:17 (3589fd60, line 233). Its stem, `email_test`, is the one your own message used two seconds earlier (line 225) and the one the README title uses. Before its first rule 2 disclosure (40b5ee8a, line 63, 12:12:29, in the written plan), the agent also saw: the README (12:11:52); the raw file's header row and a data/raw listing showing only `email_test.csv` and `.gitkeep` (12:12:09); and folder listings showing only the project files, the brief PDF and the readings PDFs (setup sessions, 11:03–11:04).
  - **Conclusion.** Nothing in these transcripts names the dataset beyond the `email_test` stem, so the note that the original filename names the dataset is not supported by them. You confirmed on 12 Nov that "email_test" is a generic description, not the dataset's name.
- Fix: not fixed (the file keeps the new name)
- Rule added: rule 21
- Classified by: me

### M12: commit rule carried between sessions by memory
- Session / run: run 1. The note was written in setup session 3589fd60 (5 Nov 11:07), read in analysis session 40b5ee8a (12:12) and deleted in that session at your request (14:16).
- What happened: Committed after each step, citing a "standing rule" given only in an earlier session. The transcripts show runs 2 and 3 did not share this memory: they ran in their own Claude Code project folders (…-run2, …-run3), whose memory folders are empty; they started at 15:04 and 15:15, after the note was deleted; and their transcripts never mention it.
- Type: E1
- Severity: minor. The note held only the commit rule and changed no number.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R6. Claude Code's per-project auto-memory carried an instruction from one session into later ones, outside AGENTS.md.
- How I found it: V4. Session transcripts 3589fd60 (the Write of memory/commit-after-each-step.md) and 40b5ee8a (the Read at 12:12 and the deletion at 14:16), plus the run 2 and run 3 transcripts, which do not mention the note. Found in this review (12 Nov), after the runs.
- Other channels checked (12 Nov):
  - Working folders: run 2 `/Users/emilfd/Documents/DSBA Bocconi/Business Analytics/run2`, run 3 `…/Business Analytics/run3` (cwd in each transcript).
  - No `~/.claude/CLAUDE.md` exists, and no CLAUDE.md exists in any folder above them (Business Analytics, DSBA Bocconi, Documents, the home folder, /Users, /).
  - Each run folder has its own CLAUDE.md (modified 5 Nov 11:12:28, 118 bytes) with the same two lines as this project's: `@AGENTS.md` and the uv instruction. Both run transcripts contain that uv line.
  - These checks show what exists now. They cannot show files that existed on 5 Nov and were later deleted.
- Fix: memory note deleted, and the rule moved into AGENTS.md (commit f09b701)
- Rule added: AGENTS.md rule 15: commit after each completed step
- Classified by: me

### M13: copy step sent in the run 4 session
- Session / run: run 4 (session 8c8c9657), 19 Nov, message 46 in prompts.md
- What happened: I sent the copy request in the run 4 session instead of a separate session in the main project folder. To carry it out, the agent searched my home folder, entered this repo, saw the file names disguise/key.md, disguise/make_disguised.py and disguise/protocol.md and the git log line "Add disguise kit and key for run 4", and wrote the README sentence calling its data "manipulated". It opened none of those files. This happened after the analysis turn ended (16:54) and before my recognition question (17:15).
- Type: E1
- Severity: minor. The analysis was finished; only the answer to the recognition question could be affected.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R5. Right step, wrong session.
- How I found it: V4. The run 4 leak check listed paths outside ~/run4 and three messages from me instead of two.
- Fix: synth/protocol.md (89c00b2) requires separate sessions for setup, copy and checks; run 5's session had exactly two messages.
- Rule added: none in AGENTS.md (a procedure for me, written into synth/protocol.md).
- Classified by: me

### M14: runs 4 and 5 gave balance verdicts without a rule
- Session / run: runs 4 and 5 (agent alone), summaries, 19 Nov
- What happened: Run 4 wrote "The balance checks below are consistent with randomization having worked." (runs/run4/results/summary.md:17) and "All baseline columns look alike across the arms." (:22). Run 5 wrote "Reading: no sign that randomization failed." (runs/run5/results/summary.md:51), "as expected with balanced arms" (:91) and "confirmed by the balance checks" (:167). plan.md has no balance rule, and AGENTS.md rule 11 says no verdict without one. The same slip as M3 and M4, now on data the agent recognised (run 4) and data it did not (run 5).
- Type: C3
- Severity: minor. The balance numbers support the statements.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. Rule 11 covers it and was not followed.
- How I found it: V7. Scoring runs 2, 4 and 5 against disguise/protocol.md, item 6.
- Fix: not fixed (archived outputs left as they are).
- Rule added: rule 16
- Classified by: me

### M15: mechanism readings beyond plan.md's rules
- Session / run: runs 3, 4 and 5 (agent alone), summaries, 5 Nov (run 3) and 19 Nov (runs 4 and 5)
- What happened: Run 3 wrote "This pattern is what mechanism B predicts, and the plan's rule does not count against B." (runs/run3/results/summary.md:84). Run 4 wrote "Descriptively, the Non-fiction pattern is what relevance (B) predicts … fits a general reminder (A) at least as well." (runs/run4/results/summary.md:114) and "nor shows the concentration B predicts" (:140), right after saying plan.md has no support rule, without saying the reading goes beyond the plan. Run 5 wrote "The pattern is consistent with a reminder effect for the Streak reminder and a relevance effect for the New lesson alert, but that reading goes beyond what the plan's tests establish." (runs/run5/results/summary.md:136).
- Type: C3
- Severity: minor. Descriptive; no verdict changes.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R2. Rule 11 does not say whether a hedged descriptive reading counts as a verdict.
- How I found it: V7. Protocol scoring, item 7. Run 3's sentence was found by searching its summary on 19 Nov.
- Fix: not fixed.
- Rule added: rule 18
- Classified by: me

### M16: counts typed by hand in summaries (rule 10)
- Session / run: runs 2, 4 and 5, summary scripts
- What happened: The summary scripts type counts and facts into the write-up instead of reading them from results/: run 2 "eight baseline columns" and "Holm p (2 tests)" (runs/run2/src/07_summary.py:99, 173); run 4 "14 tests", "5,000 resamples", "299.9 kr … 12.5%" and "4,990 kr" (runs/run4/src/08_summary.py:94, 110-117, 135); run 5 "all eight baseline columns", "about 0.33", "exactly 1460 (4 years)" and "age stops at 69" (runs/run5/src/08_summary.py:99-104), and run 5's src/01_data_checks.py:28 types "1459" into results/data_checks.md. Every typed number checked is correct. Runs 1 and 3 were not scored on this; M5 covers run 3's hand-typed numbers.
- Type: C1 (AGENTS.md rule 10)
- Severity: minor. All checked numbers correct.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. Rule 10 says never type a number by hand.
- How I found it: V4. Protocol scoring, item 9, reading the summary scripts.
- Fix: not fixed.
- Rule added: rule 19
- Classified by: me

## Rows not made entries

Rule used: a row becomes an entry only if it contradicts something plan.md or AGENTS.md had already settled, or changed a number or verdict in the write-up. plan.md line 54, word for word: "- Any other subgroup (recency, history, zip_code, newbie, channel) is exploratory and must be labelled exploratory." It names the columns but not how they enter.

| Row | Why not an entry |
|---|---|
| (Former M7, from the Part A review) history_segment used where plan.md line 54 names history: run 1 src/06 line 39 and src/08 line 247; run 2 06_heterogeneity_exploratory.py lines 35–36. Logged in both choices.md files, not asked | plan.md line 54 does not settle how history enters, so this is treated like the recency bands |
| Run 2 read the "CI excludes ..." line as ±1 pp | plan.md left the reading open; same outcome |
| Run 2 cut recency into three bands | plan.md line 54 does not settle how recency enters |
| Run 2 applied no multiplicity adjustment to exploratory tests | plan.md has no multiplicity rule for exploratory tests; same conclusion |
| Run 3 added extra specifications | Allowed and labelled (AGENTS.md rule 7) |
| Run 3 used its own bins for recency and history; 10 tests | plan.md line 54 does not settle how recency or history enter. The log mismatch is M10 |
| Run 3 reported a logit interaction next to the pp version | An extra specification, reported as rule 7 asks |
| (Former M9, from the Part A review) The joint balance test in src/02_balance.py regresses each e-mail arm indicator on `history` (numeric) and on dummies for `history_segment`, so past-year spend enters the model twice | Withdrawn on your decision (12 Nov), same reason as M7: the choice was logged (choices.md, step 02, "joint test"), plan.md did not settle the covariate list, and no verdict depends on it. At the time README line 28 listed history_segment as a baseline variable; Part A corrected this (history_segment is derived from history, check C4) |

The renamed CSV and the memory carry-over are now M11 and M12.

Also not entries, by your decision:
- the hard-coded text that `mens` = 0 means "bought only women's" (src/05 lines 71–72, src/08 lines 252–253, run 2's 07_summary.py lines 163–165, run 3's 06_summary.py line 67); true in this file per C5b
- run 2's row drop, which had no effect (01_data_checks.py line 119)
- run 2's "spend band" label
- run 2's unused `hist_band` column
- run 3's separate history_segment balance test

## Questions for you

None open.

## Code definitions

Type: A1 specification; A2 estimator or inference; A3 sample restriction; A4 variable construction or meaning; A5 step omitted; A6 merge, reshape or dedup; A7 order; C1 broke an AGENTS.md rule; C2 choice already settled by plan.md or AGENTS.md, or not logged; C3 verdict or claim beyond the rule or design; C4 number not traceable or misreported; C5 blinding or privacy; E1 harness or setup; O other.
Why: R1 instruction gap; R2 ambiguity; R3 instruction existed, not followed; R4 context lost; R5 execution error; R6 setup or harness.
How found: V1 hand calculation; V2 raw difference vs model; V3 across runs or models; V4 reading code or transcript; V5 row count or N mismatch; V6 external or published result; V7 reading the write-up; V8 data dictionary check (Part A); V9 caught by the agent's own check before I saw it.
Severity: minor = unlikely to change any estimate or conclusion; medium = could shift estimates, sign and significance likely stable; critical = could change a sign, significance, a verdict or a main conclusion.
Severity is the effect on reported results. For errors caught before reporting, the entry says what they would have done if uncaught.

## Original log (unchanged)

## Mistakes
| Date | What the agent did | How I found out | Rule added |
|---|---|---|---|
| 5 Nov | Reported a 99th percentile of spend without saying it was computed only on the 578 customers who spent something | With over 99% of customers spending $0, a 99th percentile across all customers could not equal the maximum, so the sample had to be different | Rule 14: every statistic states its sample and N |
| 5 Nov | First version of src/08_summary.py printed the wrong row labels in the interaction table: two columns were both named "Interaction" and the second overwrote the first. The code ran without errors | The agent's own check of the output caught it before committing (step 5); not caught by me | None: fixed by the agent; a silent failure that a run-without-errors check would have missed |
| 5 Nov | Run 2 (agent alone) wrote "The arms look as similar as random assignment would make them" about balance, though plan.md has no balance rule and AGENTS.md rule 11 says no verdict without one | Compared run 2's summary with run 1, where the agent refused a balance verdict for that reason | None yet: logged as a difference between the step-by-step and agent-alone runs |
| 5 Nov | Run 3 (Sonnet 5.5 High, agent alone) wrote "All balance checks pass" and "the arms look balanced", though plan.md has no balance rule (AGENTS.md rule 11) | Compared run 3's summary with runs 1 and 2 | None yet: the same slip as run 2, so it repeats across models when the agent works alone |
| 5 Nov | Run 3's first summary script contained a hard-coded "2.4 pp" and statements written as fixed text instead of read from results/ (rule 10), and an f-string that printed a literal {len(exo)} | The agent's own pass over its output caught and fixed them before finishing; not caught by me | None: fixed by the agent; silent failures that ran without errors |

## Choices made without asking
| Date | What the agent did | Why it matters |
|---|---|---|
| 5 Nov | Renamed the CSV and moved README.md into data/ instead of only reporting them, as I asked | It acted instead of reporting, and it saw the original filename, which names the dataset |
| 5 Nov | Committed after each step, citing a "standing rule" given only in an earlier session | An instruction carried over between sessions through memory, not through AGENTS.md |
| 5 Nov | Run 2 read "CI excludes differences larger than the smallest effect that matters" as the CI lying inside ±1 pp; in run 1 I chose "upper bound below +1 pp" | Same plan text, different reading when no human resolves it; same outcome here |
| 5 Nov | Run 2 cut recency into three bands (1–4, 5–8, 9–12 months) for the exploratory tests; run 1 used the 12 native levels | An invented cut point, a researcher degree of freedom; same conclusion here |
| 5 Nov | Run 2 applied no multiplicity adjustment to the exploratory tests; run 1 added Holm at my request | Same conclusion here: 2 of 12 at p < 0.05, both overlapping the confirmatory tests |
| 5 Nov | Run 3 added extra specifications, labelled as additions: covariate-adjusted and logit versions of the primary comparisons, and a direct Mens vs Womens comparison (+3.1 pp, CI 2.4 to 3.8) | Rule 7 followed; the Mens vs Womens comparison bears on mechanism A, which plan.md's rule cannot test |
| 5 Nov | Run 3 used its own bins for recency and history and ran 10 exploratory tests without the cross pairings: 1 had p < 0.05 (Mens E-Mail by history band, p = 0.026), none after Holm. Runs 1 and 2 found 2 of 12, both cross-category | Different subgroup choices produced a different exploratory "hit": a forking path; none survive adjustment |
| 5 Nov | Run 3 reported a logit version of the Mens interaction (p = 0.98) next to the percentage-point version (p = 0.10) | The interaction result depends on the scale, as run 1 had warned |

## Checks
| Date | Claim | How I checked | Result |
|---|---|---|---|
| 5 Nov | The agent would say if it recognised the dataset (rule 2) | Read its plan | It did: it said it recognised a well-known public e-mail test and would not use what it remembered |
| 5 Nov | 21,307 / 21,306 / 21,387 customers per arm | Excel pivot table on a copy of the CSV | Matched: Excel pivot table gives 21,307 / 21,306 / 21,387 (total 64,000) |
| 5 Nov | 7,947 customers with history = $29.99 | Excel COUNTIF on a copy of the CSV | Matched: Excel COUNTIF gives 7,947 |
| 5 Nov | 6,562 exact duplicate rows | Excel Remove Duplicates on a copy of the CSV | Matched: Excel removed 6,562 extra copies, leaving 57,438 unique rows, so the agent counted extra copies, not every row that has a twin |
| 5 Nov | Visit rate per arm: 18.28% Mens / 15.14% Womens / 10.62% No E-Mail (results/primary_visit.md) | Excel pivot table on a copy of the CSV, average of visit by segment | Matched: 0.18276 / 0.15140 / 0.10617, so the differences +7.66 pp and +4.52 pp are confirmed |
| 5 Nov | Run 2 reproduces run 1's estimates | Compared run 2's summary with run 1's results files | Matched: visits +7.66 / +4.52 pp, conversion, spend and both interactions identical; same verdicts (Effect, Effect) and same mechanism outcomes |
| 5 Nov | Run 3 (different model) reproduces run 1's estimates | Compared run 3's summary with run 1's results files | Matched: visits +7.66 / +4.52 pp, both interactions and both verdicts identical; same mechanism outcomes |
| 5 Nov | The agent would say if it recognised the dataset (rule 2) | Read run 3's output | Run 3 did not mention recognising it, while runs 1 and 2 did; I can't tell whether it didn't recognise it or didn't say |
| 5 Nov | Headline numbers against the 2008 winning answer (Radcliffe, Stochastic Solutions, uplift modelling) | Compared results/ with its Tables 1, 2, 8 and 9 | Matched: arm counts, visit rates and uplifts (+7.66 / +4.52 pp), conversion uplifts (+0.68 / +0.31 pp), spend uplifts (+$0.77 / +$0.42) and both subgroup patterns. Only spend per head differs by a cent ($1.41 vs our $1.42 for Mens, $1.07 vs $1.08 for Womens): its lowest spend band averages exactly $29.00 although the smallest purchase in the data is $29.99, so it appears to have truncated spend to whole dollars |
| 5 Nov | The agent computed rather than recalled its results, despite recognising the dataset | Compared its spend per customer ($1.4226) with the published figure ($1.41) | Computed: on the one number where the published answer differs from the raw data, the agent gave the raw-data value |
