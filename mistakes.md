# Mistakes and checks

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
