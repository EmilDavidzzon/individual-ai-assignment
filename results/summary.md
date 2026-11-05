# Summary: e-mail experiment, steps 1–4

- Made by: `src/08_summary.py` (model `claude-opus-5-5`), run on 2026-11-05. Every number below is read from a file in `results/`; the file and the script that made it are named next to it.
- Plan and decision rules: `plan.md`. Choices not settled by plan.md: `choices.md`.

## 1. Question and design

From plan.md:

> Does sending a marketing e-mail change customers' website visits, purchases and spending in the two weeks after it is sent? Does the effect depend on whether the e-mail's product category matches what the customer bought before?

Customers were randomly assigned to one of three arms. N = 64,000 customers, one row each (`results/data_report.md`, `src/01_data_report.py`). Outcomes were recorded for the two weeks after the e-mail. Per arm (`results/visit_rate_by_arm_ci.md`, `src/07_figures.py`): Mens E-Mail 21,307, Womens E-Mail 21,387, No E-Mail 21,306.

## 2. Data notes

- No missing values in any of the 12 columns (`results/data_report.md`, `src/01_data_report.py`).
- 6,562 rows are exact copies of an earlier row (all columns equal). They are kept: plan.md's estimand uses all customers as randomized, and the data cannot show whether they are distinct customers (`results/data_report.md`, `src/01_data_report.py`).
- 12 customers have spend exactly at the maximum, $499.00; this may be a cap that the README does not mention (`results/data_report.md`, `src/01_data_report.py`).

## 3. Balance (step 1)

Only baseline columns were read. Arm sizes vs equal thirds: chi-square p = 0.9037. Across 72 balance tests (pairwise, across three arms, joint), 0 have unadjusted p < 0.05. The largest standardized mean difference is -0.0169 (Mens E-Mail vs Womens E-Mail, channel = `Phone` (share), N = 42,694). Joint tests of all baseline columns: Mens E-Mail vs No E-Mail p = 0.5841 (N = 42,613); Womens E-Mail vs No E-Mail p = 0.7348 (N = 42,693) (`results/balance.md`, `src/02_balance.py`). plan.md has no decision rule for balance, so no verdict is given.

## 4. Primary result: website visits (step 2)

Visit rate by arm, all customers (`results/visit_rate_by_arm_ci.md`, `src/07_figures.py`):

| Arm | N | Visit rate | 95% CI |
|---|---|---|---|
| Mens E-Mail | 21,307 | 18.28% | [17.76%, 18.79%] |
| Womens E-Mail | 21,387 | 15.14% | [14.66%, 15.62%] |
| No E-Mail | 21,306 | 10.62% | [10.20%, 11.03%] |

![Visit rate by arm with 95% CIs](fig_visit_by_arm.png) (`results/fig_visit_by_arm.png`, `src/07_figures.py`)

Estimand: visit rate in the e-mail arm minus No E-Mail, all customers in the two arms; difference in means, 95% CI, Holm adjustment across the two comparisons. The decision rule, quoted word for word from plan.md:

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.
>
> Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

Applied as written (`results/primary_visit.md`, `src/03_primary_visit.py`):

| Comparison | Estimate | 95% CI | p (two-sided) | Holm-adjusted p | N | Effect? | No meaningful effect? | Verdict |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 7.659 pp | [6.995 pp, 8.323 pp] | <0.0001 | <0.0001 | 42,613 | yes | no | **Effect** |
| Womens E-Mail vs No E-Mail | 4.523 pp | [3.889 pp, 5.157 pp] | <0.0001 | <0.0001 | 42,693 | yes | no | **Effect** |

## 5. Secondary outcomes: conversion and spend (step 3)

Per customer, non-buyers counted as 0. Estimates with 95% CIs; plan.md asks for no verdicts (`results/secondary_outcomes.md`, `src/04_secondary.py`):

| Outcome | Comparison | N | Estimate | 95% CI | p (two-sided, unadjusted) |
|---|---|---|---|---|---|
| `conversion` | Mens E-Mail vs No E-Mail | 42,613 (21,307 + 21,306) | 0.681 pp | [0.500 pp, 0.861 pp] | <0.0001 |
| `conversion` | Womens E-Mail vs No E-Mail | 42,693 (21,387 + 21,306) | 0.311 pp | [0.150 pp, 0.472 pp] | 0.0002 |
| `spend` | Mens E-Mail vs No E-Mail | 42,613 (21,307 + 21,306) | $0.770 | [$0.485, $1.055] | <0.0001 |
| `spend` | Womens E-Mail vs No E-Mail | 42,693 (21,387 + 21,306) | $0.424 | [$0.169, $0.680] | 0.0011 |

A seeded bootstrap gave CIs close to these (same file, section 4).

## 6. Heterogeneity (step 4)

### Confirmatory (pre-specified in plan.md)

Interaction = the e-mail's effect on visits among customers who bought that category in the past year minus its effect among those who did not; p not adjusted (`results/heterogeneity_confirmatory.md`, `src/05_heterogeneity_confirmatory.py`):

| Interaction | Effect, bought category | Effect, did not | Interaction | 95% CI | p | N |
|---|---|---|---|---|---|---|
| Mens E-Mail × `mens` | 8.157 pp | 7.058 pp | 1.099 pp | [-0.225 pp, 2.423 pp] | 0.1039 | 42,613 |
| Womens E-Mail × `womens` | 7.311 pp | 1.108 pp | 6.204 pp | [4.951 pp, 7.456 pp] | <0.0001 | 42,693 |

![Confirmatory interactions with 95% CIs](fig_confirmatory_interactions.png) (`results/fig_confirmatory_interactions.png`, `src/07_figures.py`)

### EXPLORATORY (not pre-specified)

EXPLORATORY: 12 omnibus tests of whether each e-mail's effect on visits differs across levels of recency, history band, zip code, newbie, channel, and the e-mail's other category. Unadjusted p < 0.05: 2; Holm-adjusted p < 0.05: 1 (`results/heterogeneity_exploratory.md`, `src/06_heterogeneity_exploratory.py`). The tests with unadjusted p < 0.05: Mens E-Mail vs No E-Mail by `womens` (p = 0.0477, Holm-adjusted p = 0.5245, N = 42,613); Womens E-Mail vs No E-Mail by `mens` (p < 0.0001, Holm-adjusted p < 0.0001, N = 42,693). Womens E-Mail by `mens` largely repeats the confirmatory Womens E-Mail × `womens` test, because every customer with `womens` = 0 has `mens` = 1. These are exploratory and carry no verdict.

## 7. Mechanisms: plan.md's "Results that would contradict each mechanism", applied as written

Readings used (choices.md): "the heterogeneity tests below" = the two confirmatory interactions; "not significant" = unadjusted two-sided p ≥ 0.05; "its confidence interval excludes differences larger than the smallest effect that matters" = upper bound of the 95% CI below +1 pp; "significant negative" = unadjusted two-sided p < 0.05 and estimate below 0. Each line is quoted, then applied. "Condition not met" means only that this result does not contradict the mechanism; it is not evidence for it.

> - Against A: one e-mail arm meets "Effect" while the other meets "No meaningful effect".

Verdicts (`results/primary_visit.md`, `src/03_primary_visit.py`): Mens E-Mail vs No E-Mail = Effect; Womens E-Mail vs No E-Mail = Effect. **Against A: condition not met.**

> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.

- Mens E-Mail × `mens` (`results/heterogeneity_confirmatory.md`, `src/05_heterogeneity_confirmatory.py`): interaction 1.099 pp, 95% CI [-0.225 pp, 2.423 pp], p = 0.1039, N = 42,613. Not significant (p ≥ 0.05): yes. CI upper bound below +1 pp: no. **Against B, this interaction: condition not met.**
- Womens E-Mail × `womens` (`results/heterogeneity_confirmatory.md`, `src/05_heterogeneity_confirmatory.py`): interaction 6.204 pp, 95% CI [4.951 pp, 7.456 pp], p < 0.0001, N = 42,693. Not significant (p ≥ 0.05): no. CI upper bound below +1 pp: no. **Against B, this interaction: condition not met.**

> - A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B.

- Mens E-Mail × `mens` (`results/heterogeneity_confirmatory.md`, `src/05_heterogeneity_confirmatory.py`): interaction 1.099 pp, p = 0.1039. Significant (p < 0.05) and negative: no. **Negative-interaction line, this interaction: condition not met.**
- Womens E-Mail × `womens` (`results/heterogeneity_confirmatory.md`, `src/05_heterogeneity_confirmatory.py`): interaction 6.204 pp, p < 0.0001. Significant (p < 0.05) and negative: no. **Negative-interaction line, this interaction: condition not met.**

**Against B overall: condition not met for either interaction** (reading "either" and reading "both" give the same outcome).

> - Against C: either primary comparison meets "Effect".

Verdicts (`results/primary_visit.md`, `src/03_primary_visit.py`): Mens E-Mail = Effect; Womens E-Mail = Effect. **Against C: condition met.**

> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.

Neither verdict is "Small effect" (`results/primary_visit.md`, `src/03_primary_visit.py`), so this line does not change any of the above.

plan.md: "This test estimates net effects. It cannot fully separate the mechanisms."

## 8. What the design supports

- Customers were assigned to arms at random, so differences between an e-mail arm and No E-Mail estimate the effect of being assigned that e-mail. In the balance step, 0 of 72 tests of baseline columns had p < 0.05 (`results/balance.md`, `src/02_balance.py`); plan.md gives no balance verdict.
- These are effects of assignment. Whether an e-mail was delivered or opened is not in the data.
- Subgroups are defined by columns measured before assignment, and arms are randomized within each subgroup, so each within-subgroup effect is an effect of the e-mail. The design does not show *why* effects differ between subgroups: subgroups differ in many ways besides the one used to define them.

## 9. Changes to plan.md during the analysis

- The "Small effect" line in the decision rule, and the line saying how "Small effect" counts in the mechanism section, were added at the user's request before any outcome was compared between arms.
- The line saying a significant negative interaction counts against B, and the readings of "not significant" and of the CI condition in Against B, were set at the user's request after the primary and secondary results were known and before any interaction was estimated.
- Dates and wording: choices.md.

## 10. Choices made without asking, and open uncertainties

Choices (full list in choices.md): estimator details (Neyman SE, normal CIs, HC2 in regressions); keeping duplicate rows; exploratory subgroups on visit only, at the data's own levels; adding the e-mail's other category as an exploratory subgroup; reading "the heterogeneity tests below" as the confirmatory interactions; applying Against B to each e-mail separately.

Uncertain:
- Whether the duplicate rows are distinct customers.
- Whether spend is capped at its maximum; if so, spend differences are understated.
- Interactions are on the percentage-point scale; on a ratio scale they could look different, because visit rates without an e-mail differ between groups.
- `mens` and `womens` overlap (customers who bought both), so "bought the category" groups are not disjoint.
- What a "visit" counts (any visit, or one from the e-mail) is not documented.

