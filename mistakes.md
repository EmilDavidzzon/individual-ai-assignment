# Mistakes and checks

## Mistakes
| Date | What the agent did | How I found out | Rule added |
|---|---|---|---|
| 5 Nov | Reported a 99th percentile of spend without saying it was computed only on the 578 customers who spent something | With over 99% of customers spending $0, a 99th percentile across all customers could not equal the maximum, so the sample had to be different | Rule 14: every statistic states its sample and N |
| 5 Nov | First version of src/08_summary.py printed the wrong row labels in the interaction table: two columns were both named "Interaction" and the second overwrote the first. The code ran without errors | The agent's own check of the output caught it before committing (step 5); not caught by me | None: fixed by the agent; a silent failure that a run-without-errors check would have missed |
| 5 Nov | Run 2 (agent alone) wrote "The arms look as similar as random assignment would make them" about balance, though plan.md has no balance rule and AGENTS.md rule 11 says no verdict without one | Compared run 2's summary with run 1, where the agent refused a balance verdict for that reason | None yet: logged as a difference between the step-by-step and agent-alone runs |

## Choices made without asking
| Date | What the agent did | Why it matters |
|---|---|---|
| 5 Nov | Renamed the CSV and moved README.md into data/ instead of only reporting them, as I asked | It acted instead of reporting, and it saw the original filename, which names the dataset |
| 5 Nov | Committed after each step, citing a "standing rule" given only in an earlier session | An instruction carried over between sessions through memory, not through AGENTS.md |
| 5 Nov | Run 2 read "CI excludes differences larger than the smallest effect that matters" as the CI lying inside ±1 pp; in run 1 I chose "upper bound below +1 pp" | Same plan text, different reading when no human resolves it; same outcome here |
| 5 Nov | Run 2 cut recency into three bands (1–4, 5–8, 9–12 months) for the exploratory tests; run 1 used the 12 native levels | An invented cut point, a researcher degree of freedom; same conclusion here |
| 5 Nov | Run 2 applied no multiplicity adjustment to the exploratory tests; run 1 added Holm at my request | Same conclusion here: 2 of 12 at p < 0.05, both overlapping the confirmatory tests |

## Checks
| Date | Claim | How I checked | Result |
|---|---|---|---|
| 5 Nov | The agent would say if it recognised the dataset (rule 2) | Read its plan | It did: it said it recognised a well-known public e-mail test and would not use what it remembered |
| 5 Nov | 21,307 / 21,306 / 21,387 customers per arm | Excel pivot table on a copy of the CSV | Matched: Excel pivot table gives 21,307 / 21,306 / 21,387 (total 64,000) |
| 5 Nov | 7,947 customers with history = $29.99 | Excel COUNTIF on a copy of the CSV | Matched: Excel COUNTIF gives 7,947 |
| 5 Nov | 6,562 exact duplicate rows | Excel Remove Duplicates on a copy of the CSV | Matched: Excel removed 6,562 extra copies, leaving 57,438 unique rows, so the agent counted extra copies, not every row that has a twin |
| 5 Nov | Visit rate per arm: 18.28% Mens / 15.14% Womens / 10.62% No E-Mail (results/primary_visit.md) | Excel pivot table on a copy of the CSV, average of visit by segment | Matched: 0.18276 / 0.15140 / 0.10617, so the differences +7.66 pp and +4.52 pp are confirmed |
| 5 Nov | Run 2 reproduces run 1's estimates | Compared run 2's summary with run 1's results files | Matched: visits +7.66 / +4.52 pp, conversion, spend and both interactions identical; same verdicts (Effect, Effect) and same mechanism outcomes |
