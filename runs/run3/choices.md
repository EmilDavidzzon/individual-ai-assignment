# choices.md

Model behind every script and result in this file: **claude-sonnet-5-5** (Sonnet 5.5), copied from my environment information. No subagents were used.
Random seed used wherever randomness appears: 20261105 (set in each script that needs it).

## Decision rule (copied word for word from plan.md, before any outcome model was run)

> ## Decision rule
>
> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

Contradiction rules from plan.md (also copied, used only for the mechanism section):

> - Against A: one e-mail arm meets "Effect" while the other meets "No meaningful effect".
> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
> - Against C: either primary comparison meets "Effect".
> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
> - A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B.

## Assumptions about the data (AGENTS.md rule 3)

- One row = one customer (README). 64,000 rows expected. No customer ID, so duplicates cannot be checked and no rows are linked.
- `segment`: the arm as randomized; the analysis uses the assigned arm (README gives no information on whether e-mails were actually delivered/opened, so this is intention-to-treat as randomized). Reference arm: `No E-Mail`.
- `visit`, `conversion`: 1 = yes, 0 = no, within two weeks after the e-mail. `spend`: US dollars in the same window, 0 if no purchase.
- `mens`, `womens`: 1 = bought that category in the past year, 0 = no. Not mutually exclusive (README does not say they are; I check).
- `newbie`: 1 = new customer in the past twelve months.
- `recency`: months since last purchase (integer; README says the sample was customers whose last purchase was within 12 months, so I expect 1–12).
- `history`: past-year spend in dollars; `history_segment`: banded version of it.
- Missing-value codes: none documented. Checked in 01_data_checks.py (results in results/01_data_checks.txt).
- Open point: the README does not say whether the "two weeks" window is the same for all customers or how "visit" was recorded; I take it as stated.
- Open point: "the data ... Surburban" is spelled that way in the data; kept as is.

## Choices log

Columns: step | type | options | pick and why | asked user?

| # | Step | Type | Options | Pick and why | Asked? |
|---|------|------|---------|--------------|--------|
| 1 | De-identification | preprocessing | drop columns / hash an ID / nothing | No column is identifying and there is no ID, so the script only enforces a column whitelist and copies the file to data/derived/. | No |
| 2 | Data checks | preprocessing | drop duplicate rows / drop rows with odd values / keep all | Kept all 64,000 rows. No missing values, no impossible values; the 6,562 duplicated rows are not removable evidence of duplicates because there is no ID and all columns are low-cardinality. Plan says "all customers in the arms as randomized". | No |
| 3 | Balance | inference | adjust p-values for multiplicity / report unadjusted | Reported unadjusted p-values plus a joint multinomial-logit LR test and standardized differences; plan only says "check whether similar". Unadjusted is the conservative choice for detecting imbalance. | No |
| 4 | Primary estimator | specification | pooled-variance vs unpooled (Welch/z) SE; t vs normal | Unpooled SE, normal (z) reference, applied to the two arms in each comparison (e-mail arm and No E-Mail). With ~21,300 per arm t and z are indistinguishable. Plan says "difference in means with a 95% CI", no variance form given. Cross-checked against OLS with HC1 SEs. | No |
| 5 | Primary p-value | inference | two-sided z test of difference = 0; one-sided | Two-sided z test on the unpooled SE. Plan's "Holm-adjusted p < 0.05" does not say one/two-sided; two-sided is the conventional default, and the rule separately requires estimate > 0. Holm over the two primary comparisons only. | No |
| 6 | Decision-rule CI | inference | unadjusted 95% CI / Holm-adjusted (wider) CI | The rule says "95% confidence interval" for the "No meaningful effect" clause; I use the unadjusted 95% CI, which is the one the plan's estimator names. A Holm-adjusted CI would be wider; the sensitivity is reported in results/03_primary.txt only if it would change a verdict. | No |
| 7 | Threshold units | specification | proportion vs percentage points | `visit` is 0/1, so the difference in means is a proportion; 1 percentage point = 0.01. | No |
| 8 | Secondary outcomes | specification | same estimator as primary / different | Same difference in means + unpooled 95% CI for `conversion` and `spend` (spend counts non-spenders as 0). No verdicts, no multiplicity adjustment (plan: none). | No |
| 9 | Heterogeneity model | specification | OLS linear probability with interaction / logit interaction | OLS (linear probability model) of `visit` on arm × covariate within the two-arm sample (e-mail arm and No E-Mail), HC1 robust SEs. Linear probability keeps the interaction on the same risk-difference scale as the primary estimand and the 1 pp threshold. Logit sensitivity reported. | No |
| 10 | "Smallest effect that matters" for the Against-B rule | specification | 1 pp (plan's break-even) / other | Plan says "smallest effect that matters" and sets 1 percentage point as the break-even lift in visit rate. I use 1 pp as the smallest effect that matters, applied to the interaction (difference in effects between mens/womens buyers and non-buyers). This is my reading; the plan does not state it explicitly for the interaction. Flagged in summary. | No |
| 11 | Interaction p-value / CI | inference | two-sided t-test on interaction coefficient, 95% CI | Two-sided, 95%. Plan asks for no multiplicity adjustment for the two confirmatory interactions; I report unadjusted p and, for information, Holm over the two. "Not significant" is read as unadjusted p ≥ 0.05; I check whether the Holm version changes the reading. | No |
| 12 | Exploratory subgroups | specification | all 5 listed (recency, history, zip_code, newbie, channel) | Each run as arm × subgroup interaction (omnibus F/Wald test) and subgroup-specific differences for both arms on `visit`. Continuous variables (recency, history) cut into pre-defined bins: recency 1-3, 4-6, 7-9, 10-12 months; history by the data's own `history_segment` bands collapsed to 3 groups (<$200, $200-$500, >=$500). Labelled exploratory; no verdicts. | No |
| 13 | Extra specifications | specification | none / more | Added, labelled "additional (not in plan)": covariate-adjusted OLS and logit average marginal effect for the primary comparisons, and Mens-vs-Womens e-mail comparisons for all three outcomes. All reported; none used for a verdict. | No |
| 14 | Summary | reporting | hand-typed / generated | results/summary.md is generated by src/06_summary.py from files in results/ so no number is typed by hand (AGENTS rule 10). | No |
| 15 | Version control | process | init git / leave | Folder is not a git repository; AGENTS rule 15 applies only if it is, so I did not create one. | No |
