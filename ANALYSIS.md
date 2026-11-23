# Analysis

Do the two marketing e-mails work? This is my write-up of the analysis the agent ran. Every number below is read from a file in this repository, named next to it, and each of those files is made by one script in `src/`. The agent's own summary is `results/summary.md`.

## The question and the data

Does sending a marketing e-mail change website visits, purchases and spending in the two weeks after it is sent, and does the effect depend on whether the e-mail matches what the customer bought before? The data is Kevin Hillstrom's 2008 MineThatData e-mail test. It holds 64,000 customers who had bought in the previous twelve months, assigned at random in equal thirds to a men's e-mail, a women's e-mail or no e-mail. One row is one customer, and there are no names or IDs (`data/README.md`).

## Why this analysis fits the data

Because customers were assigned at random, the difference in an outcome between an e-mail group and the no-e-mail group is an unbiased estimate of the effect of sending that e-mail. So the analysis is deliberately simple. For each e-mail it takes the difference in means against no e-mail, with a 95% confidence interval, counting every customer as randomized, and adjusts for the two comparisons with Holm's method. The main outcome is visits, because about 15% of customers visit and under 1% buy (14.68% and 0.90%, `results/data_report.md`), so visits give by far the most precise test.

Random assignment is what makes the comparison fair, so the balance check is reported as numbers only. Of 72 balance tests, none has a p-value below 0.05, and the largest standardized difference between any two arms is 0.0169 in size (`results/balance.md`, `results/summary.md`).

## What was fixed before any result

All of this was written into `plan.md` before the agent saw an outcome, together with a verdict rule. A comparison is an "Effect" if its Holm-adjusted p-value is below 0.05 and the estimate is positive, and "No meaningful effect" if the upper end of its interval is below 1 percentage point. That threshold is my break-even. An extra visit is worth about $1.20 and an e-mail costs about 1 cent per customer, and 1 cent divided by $1.20 is about 0.8 points, so the plan sets the threshold at a round 1 point. The plan also names three competing explanations (reminder, relevance and no net effect), each with a result that would contradict it, and two pre-specified subgroup tests. Every other subgroup is labelled exploratory. The commit history shows each later fix to the plan was committed before the results it touched (`eb2c537` before `e83c214`, and `d0a9513` before `0cfed26`).

## Results

**Table 1.** Effects in the two weeks after the send, all 64,000 customers as randomized (run 1, identical in runs 2 and 3).

| | No e-mail | Men's e-mail | Women's e-mail |
|---|---|---|---|
| Customers | 21,306 | 21,307 | 21,387 |
| Visited the website | 10.62% | 18.28% | 15.14% |
| Effect on visits, pp (95% CI) | | **+7.659** (6.995 to 8.323) | **+4.523** (3.889 to 5.157) |
| Verdict under the plan's rule | | **Effect** | **Effect** |
| Effect on buying, pp (95% CI) | | +0.681 (0.500 to 0.861) | +0.311 (0.150 to 0.472) |
| Effect on spend per customer, $ (95% CI) | | +0.770 (0.485 to 1.055) | +0.424 (0.169 to 0.680) |

Visits and verdicts are from `results/primary_visit.md`, buying and spend from `results/secondary_outcomes.md`.

**Both e-mails worked, the men's more.** Both meet "Effect" by a wide margin. Even the low ends of the intervals, 7.0 and 3.9 points, are far above the 1-point break-even. Purchases and spend rose too, with all four intervals above zero.

**The women's e-mail needs a match, the men's does not.** Among past buyers of women's items the women's e-mail lifted visits by 7.311 points, and among everyone else by only 1.108, a difference of +6.204 points (4.951 to 7.456, p < 0.0001). The men's e-mail lifted visits by about 7 to 8 points whether or not the customer had bought men's items before (8.157 and 7.058 points, difference +1.099, from -0.225 to 2.423, p = 0.104). Both are in `results/heterogeneity_confirmatory.md`, and `results/fig_confirmatory_interactions.png` shows them. On a logit scale the men's difference has p = 0.984, not 0.104, because both groups get about the same relative lift (`appendix/runs/run3/results/05_confirmatory.txt`). I report the additive scale, because extra visits are what pays.

## What it means

Applying the plan's rules as written, "no net effect" is contradicted, because both e-mails meet "Effect". Neither the reminder nor the relevance explanation is contradicted (`results/summary.md`, section 7). Going beyond the plan's rules, my reading is that each explains part of the result. The men's e-mail beat the women's by 3.14 points (2.43 to 3.84, an extra comparison in `appendix/runs/run3/results/summary.md`), which is not the similar lift a pure reminder predicts, and relevance fits only the women's e-mail. My test of the reminder explanation was weak, since it could only fail if one e-mail did nothing at all.

For the business, multiplying Table 1 by 100,000 customers, the men's e-mail brings about 7,700 extra visits, 680 extra orders and $77,000 in extra spend, and the women's about 4,500, 310 and $42,000. At the plan's 40% margin that is roughly $31,000 and $17,000 against the plan's cost of about 1 cent per customer, or $1,000, so both e-mails pay for themselves many times over. The plan left targeting out of scope, so I draw no targeting rule from the subgroup results. They do suggest that sending the women's e-mail only to past women's buyers would be worth testing next.

## Does keeping the duplicate rows matter?

The data has 6,562 rows that repeat an earlier row on all 12 columns, and no customer ID, so it cannot show whether a repeated row is a second customer or the same customer recorded twice (`results/data_report.md`, `data/README.md`). The main analysis keeps them, because the plan's estimand counts all customers as randomized.

A robustness check, added on 22 November after all results were known and not part of the plan, re-runs the analysis without the copies (`src/11_duplicates_sensitivity.py`, `results/duplicates_sensitivity.md`). Before it reports anything new, the script must reproduce 36 committed full-sample values. Both verdicts stay "Effect". The visit effects move from +7.659 to +7.873 points for the men's e-mail and from +4.523 to +4.565 points for the women's. Buying, spend and the two interactions tell the same story (men's interaction +1.134, from -0.303 to 2.571, p = 0.1219, and women's +6.314, from 4.949 to 7.680), and the plan's mechanism rules give the same outcomes as before.

The de-duplicated numbers are not the better estimate. A copy has to match on the outcomes too, so dropping copies removes mostly customers who did not visit (6,170 of the 6,562), which is why every estimate moves up slightly. The copies themselves point to distinct customers. 6,530 of them sit at exactly $29.99 of past spending, the minimum, where only 7,947 of all 64,000 customers are. Records entered twice would be spread across all spending levels. That is suggestive, not proof, but together with the unchanged verdicts it supports keeping the rows.

## Limits

These are effects of sending, not of reading, since opens were not recorded. Two weeks cannot show whether visits were only pulled forward from later. The two e-mails differ in content as well as audience, so the data cannot say why the men's e-mail works so broadly. Twelve customers spent exactly $499.00, the maximum, which may be a cap the data description does not mention, and if so the spend effects are understated (`results/summary.md`). Finally, whether the men's e-mail works better on past men's buyers depends on the scale, as shown above.

## Where each number comes from

| Result | File | Script |
|---|---|---|
| Visit rates, visit effects, verdicts | `results/primary_visit.md` | `src/03_primary_visit.py` |
| Buying and spend effects | `results/secondary_outcomes.md` | `src/04_secondary.py` |
| Subgroup differences (interactions) | `results/heterogeneity_confirmatory.md` | `src/05_heterogeneity_confirmatory.py` |
| Balance tests | `results/balance.md` | `src/02_balance.py` |
| Duplicates, $29.99 and $499 counts, overall rates | `results/data_report.md` | `src/01_data_report.py` |
| Mechanism rules applied | `results/summary.md` | `src/08_summary.py` |
| Analysis without the duplicate rows | `results/duplicates_sensitivity.md` | `src/11_duplicates_sensitivity.py` |
| Logit-scale p-value, men's vs women's e-mail | `appendix/runs/run3/results/05_confirmatory.txt`, `appendix/runs/run3/results/summary.md` | run 3's own scripts in `appendix/runs/run3/src/` |

The per-100,000 figures and the margin figures are my own arithmetic on Table 1, using the plan's 40% margin and 1-cent cost.
