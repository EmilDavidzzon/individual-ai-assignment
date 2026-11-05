# Plan

## Question

Does sending a marketing e-mail change customers' website visits, purchases and spending in the two weeks after it is sent? Does the effect depend on whether the e-mail's product category matches what the customer bought before?

## Design

- Randomized experiment. Unit: the customer.
- Each customer was assigned at random to one of three arms in column `segment`: Mens E-Mail, Womens E-Mail, No E-Mail.
- Data: data/raw/email_test.csv, described in data/README.md.

## Theory

- Mechanism A (reminder): any e-mail reminds customers the store exists, so visits change by similar amounts in both e-mail arms.
- Mechanism B (relevance): an e-mail only changes behaviour when its category matches the customer's past purchases, so any effect is concentrated among customers who bought that category before.
- Mechanism C (no net effect): customers who respond would have visited or bought within the two weeks anyway, so the e-mails change little.

This test estimates net effects. It cannot fully separate the mechanisms.

## Primary analysis

- Primary outcome: `visit`.
- Estimand: difference in the visit rate between an e-mail arm and the No E-Mail arm, using all customers in the arms as randomized.
- Two primary comparisons: Mens E-Mail vs No E-Mail, and Womens E-Mail vs No E-Mail. Holm adjustment across the two.
- Estimator: difference in means with a 95% confidence interval.

## Decision rule

Written before any outcome analysis. Applied to each primary comparison separately.

- Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
- No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
- Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
- Otherwise: inconclusive.

Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

## Results that would contradict each mechanism

- Against A: one e-mail arm meets "Effect" while the other meets "No meaningful effect".
- Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
- Against C: either primary comparison meets "Effect".
- "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
- A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B.

## Secondary outcomes

`conversion` and `spend` (per customer, counting customers who spent nothing as 0). Report estimates with 95% confidence intervals. No verdicts.

## Heterogeneity

- Confirmatory: one interaction per e-mail. Mens E-Mail with `mens` (past men's purchase), and Womens E-Mail with `womens` (past women's purchase), each on `visit`.
- Any other subgroup (recency, history, zip_code, newbie, channel) is exploratory and must be labelled exploratory.

## Balance

Check whether the baseline columns are similar across the three arms.

## Out of scope

Choosing which customers to target, and predictive or uplift models.
