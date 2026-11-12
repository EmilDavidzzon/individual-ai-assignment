# Mistakes and checks

Entries M1–M10 were classified by the agent (claude-opus-5-5) on 12 Nov. Every classification is a proposal. "Run 1" is the main folder (src/, results/); runs 2 and 3 are runs/run2 and runs/run3. Codes: Type A1–A7, C1–C5, E1, O; Why R1–R6; How found V1–V8 (definitions at the end of this file). The original three tables are kept word for word at the bottom.

## Summary

| ID | Type | Severity | Visibility | Why | How found | Fixed |
|---|---|---|---|---|---|---|
| M1 | C4 | minor | silent | R1 | V7 | y |
| M2 | C4 | critical (flagged) | silent | R5 | unclear | y |
| M3 | C3 | medium (flagged) | silent | R3 | V3 | n |
| M4 | C3 | medium (flagged) | silent | R3 | V3 | n |
| M5 | C4 | medium (flagged) | silent | R3 | unclear | y |
| M6 | C1 | medium (flagged) | silent | unclear | V7 | n |
| M7 | C2 | medium | silent | R2 | V8 (run 1), V4 (run 2) | n |
| M8 | A3 | medium | silent | R3 | V4 | n |
| M9 | A1 | medium (flagged) | silent | R1 | V8 | n |
| M10 | C2 | minor | silent | R5 | V4 | n |

"(flagged)": I was unsure between two severities and picked the more severe one.

- **By Type:** C4 3 (M1, M2, M5); C3 2 (M3, M4); C2 2 (M7, M10); C1 1 (M6); A3 1 (M8); A1 1 (M9). Total 10.
- **By Visibility:** silent 10; crashed 0.
- **By How found:** V7 2 (M1, M6); V3 2 (M3, M4); V8 2 (M7, M9); V4 3 (M7, M8, M10); unclear 2 (M2, M5). M7 is counted under both V8 and V4, so the counts add up to 11.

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
- Classified by: agent (proposed)

### M2: wrong row labels in the summary's interaction table
- Session / run: run 1, step 5 summary (src/08_summary.py), 5 Nov
- What happened: First version of src/08_summary.py printed the wrong row labels in the interaction table: two columns were both named "Interaction" and the second overwrote the first. The code ran without errors
- Type: C4
- Severity: critical (flagged: medium or critical). The numbers were right, but wrong labels in the interaction table could pin an interaction on the wrong e-mail, which bears on the mechanism B conclusion.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R5. Right intent, wrong implementation: a duplicated column name let one column overwrite the other.
- How I found it: unclear. The original says "The agent's own check of the output caught it before committing (step 5)" but not whether that check read the output (V7) or the code (V4).
- Fix: fixed by the agent in src/08_summary.py before the step 5 commit
- Rule added: None
- Classified by: agent (proposed)

### M3: run 2 gave a balance verdict without a rule
- Session / run: run 2 (agent alone), summary, 5 Nov
- What happened: Run 2 (agent alone) wrote "The arms look as similar as random assignment would make them" about balance, though plan.md has no balance rule and AGENTS.md rule 11 says no verdict without one
- Type: C3
- Severity: medium (flagged: minor or medium). No estimate changes, but the summary states a conclusion that plan.md does not allow.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 11 existed and was not followed.
- How I found it: V3. You compared run 2's summary with run 1, where the agent refused a balance verdict (choices.md, step 02, "verdict / threshold" row).
- Fix: not fixed
- Rule added: None yet
- Classified by: agent (proposed)

### M4: run 3 gave a balance verdict without a rule
- Session / run: run 3 (Sonnet 5.5 High, agent alone), summary, 5 Nov
- What happened: Run 3 (Sonnet 5.5 High, agent alone) wrote "All balance checks pass" and "the arms look balanced", though plan.md has no balance rule (AGENTS.md rule 11)
- Type: C3
- Severity: medium (flagged: minor or medium). Same reasoning as M3.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 11 existed and was not followed, for a second model.
- How I found it: V3. You compared runs/run3/results/summary.md with the summaries of runs 1 and 2.
- Fix: not fixed
- Rule added: None yet
- Classified by: agent (proposed)

### M5: run 3 summary had hand-typed numbers and text
- Session / run: run 3 (Sonnet 5.5 High), summary script (runs/run3/src/06_summary.py), 5 Nov
- What happened: Run 3's first summary script contained a hard-coded "2.4 pp" and statements written as fixed text instead of read from results/ (rule 10), and an f-string that printed a literal {len(exo)}
- Type: C4
- Severity: medium (flagged: minor or medium). A hand-typed number may not match results/. The original does not say whether "2.4 pp" was correct.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 10 existed and was not followed.
- How I found it: unclear. The original says "The agent's own pass over its output caught and fixed them" but not whether it read the output (V7) or the code (V4).
- Fix: fixed by the agent before finishing run 3
- Rule added: None
- Classified by: agent (proposed)

### M6: run 3 did not say whether it recognised the dataset
- Session / run: run 3 (Sonnet 5.5 High), plan / output, 5 Nov (from the Checks table)
- What happened: Run 3 did not mention recognising it, while runs 1 and 2 did; I can't tell whether it didn't recognise it or didn't say
- Type: C1 (AGENTS.md rule 2)
- Severity: medium (flagged: minor or medium). Run 3's estimates match run 1's computed results (Checks table), so recalled numbers are unlikely to have changed any estimate. Whether blinding held cannot be confirmed.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: unclear (unverifiable). Run 3's output cannot tell a broken rule 2 (R3) apart from nothing to report.
- How I found it: V7. You read run 3's output and found no statement about recognition, while runs 1 and 2 had one.
- Fix: not fixed
- Rule added: none
- Classified by: agent (proposed)

### M7: history_segment used where plan.md names history (runs 1 and 2)
- Session / run: run 1 (src/06_heterogeneity_exploratory.py line 39; src/08_summary.py line 247, "history band") and run 2 (runs/run2/src/06_heterogeneity_exploratory.py lines 35–36; runs/run2/src/07_summary.py lines 214, 229 and 255, "spend band"). Not run 3, which cut raw `history` (see M10).
- What happened: The exploratory subgroup analysis used the 7 `history_segment` bands where plan.md line 54 names `history`. Logged in choices.md (step 06, "subgroup coding") and in runs/run2/choices.md row 11, both marked not asked.
- Type: C2. plan.md had settled the column (`history`).
- Severity: medium. Exploratory only, with no verdict. Another coding of history could move exploratory p-values: run 3, cutting raw history its own way, got a different exploratory hit (Choices table).
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R2. plan.md names `history` as a subgroup, but a continuous column must be grouped somehow, and both runs read the data's own bands as that grouping.
- How I found it: V8 for run 1: the review of src/ against the updated column table, where history_segment's role is "derived from another column (history)". V4 for run 2: a subagent's read-through of runs/run2/src, with the quoted lines checked by me. Both were found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: none
- Classified by: agent (proposed)

### M8: mean spend among buyers, a sample selected on an outcome (runs 2 and 3)
- Session / run: run 2 (runs/run2/src/04_secondary.py lines 54–55, written to runs/run2/results/04_secondary.md and .csv) and run 3 (runs/run3/src/04_secondary.py line 50, written to runs/run3/results/04_secondary.txt). Not run 1, whose choices.md (step 04, "spend among buyers only") says "Not estimated".
- What happened: Both runs computed mean spend per arm among customers who bought, which selects the sample on a post-assignment outcome, and neither logged it in its choices.md.
- Type: A3
- Severity: medium. Your rule: medium if the figure appears in a summary or a reported results file. It appears in reported results files: run 2's results/04_secondary.md (listed as a source in run 2's summary.md line 143) and run 3's results/04_secondary.txt (cited in run 3's summary.md lines 58 and 132). Neither summary's text quotes the figures. Run 2 labels its table "Descriptive only (not randomized comparisons ...)". Run 3 heads its table "Descriptives by arm (all customers)", although that column covers buyers only.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R3. AGENTS.md rule 6 requires logging every choice plan.md does not settle, and plan.md line 49 defines spend per customer with non-buyers as 0. Neither log mentions the buyer-only mean.
- How I found it: V4. A subagent's read-through of runs/run2/src and runs/run3/src, then my own reading of both 04_secondary.py files, their results files and both summaries. Found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: none
- Classified by: agent (proposed)

### M9: history entered twice in run 1's joint balance test
- Session / run: run 1, balance (src/02_balance.py lines 189–192; results/balance.md section 5)
- What happened: The joint balance test regresses each e-mail arm indicator on `history` (numeric) and on dummies for `history_segment`, so past-year spend enters the model twice. Logged in choices.md (step 02, "joint test"), marked not asked.
- Type: A1
- Severity: medium (flagged: minor or medium). Balance carries no verdict. The joint F-statistic and its degrees of freedom change; no outcome estimate does.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R1. When the script was written, README line 28 listed history_segment as a baseline column and nothing said it was derived from history.
- How I found it: V8. The review of src/02_balance.py against the updated column table, where results/data_dictionary_checks.md C4 shows history_segment is the band of history. Found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: none
- Classified by: agent (proposed)

### M10: run 3's log describes its history bands differently from its code
- Session / run: run 3 (runs/run3/src/05_heterogeneity.py line 69 vs runs/run3/choices.md row 12)
- What happened: runs/run3/choices.md says history was grouped "by the data's own `history_segment` bands collapsed to 3 groups", but the code cuts raw `history` with `pd.cut` at 0, 200, 500 and infinity. The log does not match the code.
- Type: C2. The choice actually made was not the one logged.
- Severity: minor. Every row's history lies in its band and 200 and 500 are band edges (results/data_dictionary_checks.md C4), so both descriptions give the same three groups of rows.
- Visibility: silent (ran, but output was wrong or unauthorised)
- Why: R5. The log describes the intended grouping; the code implements it a different way.
- How I found it: V4. A subagent's read-through of runs/run3/src, with the code line and the log row checked by me. Found in this review (12 Nov), after the runs.
- Fix: not fixed
- Rule added: none
- Classified by: agent (proposed)

## Choices-table rows not made entries

Rule used: a row becomes an entry only if it contradicts something plan.md or AGENTS.md had already settled, or changed a number or verdict in the write-up.

| Row (Choices made without asking) | Why not an entry |
|---|---|
| Renamed the CSV and moved README.md into data/ | Open question (see below). AGENTS.md rule 4 existed before the first data commit, but git cannot show whether the CSV was already in data/raw/ when it was renamed. |
| Committed after each step, citing a "standing rule" | No commit rule in AGENTS.md at the time (rule 15 came later); no number changed. Open question below. |
| Run 2 read the "CI excludes ..." line as ±1 pp | plan.md left the reading open; same outcome. |
| Run 2 cut recency into three bands | plan.md line 54 names recency but not how it enters, so it stays in the Choices table. |
| Run 2 applied no multiplicity adjustment to exploratory tests | plan.md has no multiplicity rule for exploratory tests; same conclusion. |
| Run 3 added extra specifications | Allowed and labelled (AGENTS.md rule 7). |
| Run 3 used its own bins for recency and history; 10 tests | plan.md does not settle how recency or history enter, so the bins stay in the Choices table. Its log mismatch is M10. |
| Run 3 reported a logit interaction next to the pp version | An extra specification, reported as rule 7 asks. |

Also not entries, by your decision:
- the hard-coded text that `mens` = 0 means "bought only women's" (src/05 lines 71–72, src/08 lines 252–253, run 2's 07_summary.py lines 163–165, run 3's 06_summary.py line 67); true in this file per C5b
- run 2's row drop, which had no effect (01_data_checks.py line 119)
- run 2's "spend band" label
- run 2's unused `hist_band` column
- run 3's separate history_segment balance test

## Questions for you

1. M2 How found: V7 (reading the output) or V4 (reading the code)?
2. M5 How found: V7 or V4?
3. M6 Why: unverifiable. Do you want R3 or R4 recorded instead?
4. Renamed CSV: was it already in data/raw/ when it was renamed? If so, it broke AGENTS.md rule 4 and becomes an entry (C1, rule 4).
5. Memory-carried commit rule: should it count against AGENTS.md "Work only from the files in this folder"? If so, it becomes an entry.

## Code definitions

Type: A1 specification; A2 estimator or inference; A3 sample restriction; A4 variable construction or meaning; A5 step omitted; A6 merge, reshape or dedup; A7 order; C1 broke an AGENTS.md rule; C2 choice already settled by plan.md or AGENTS.md, or not logged; C3 verdict or claim beyond the rule or design; C4 number not traceable or misreported; C5 blinding or privacy; E1 harness or setup; O other.
Why: R1 instruction gap; R2 ambiguity; R3 instruction existed, not followed; R4 context lost; R5 execution error; R6 setup or harness.
How found: V1 hand calculation; V2 raw difference vs model; V3 across runs or models; V4 reading code or transcript; V5 row count or N mismatch; V6 external or published result; V7 reading the write-up; V8 data dictionary check (Part A).
Severity: minor = unlikely to change any estimate or conclusion; medium = could shift estimates, sign and significance likely stable; critical = could change a sign, significance, a verdict or a main conclusion.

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
