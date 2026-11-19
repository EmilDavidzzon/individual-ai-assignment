# Plan

## Question

Does sending a newsletter change customers' website visits, purchases and spending in the two weeks after it is sent? Does the effect depend on whether the newsletter's genre matches what the customer bought before?

## Design

- Randomized experiment. Unit: the customer.
- Each customer was assigned at random to one of three arms in column `newsletter`: Fiction newsletter, Non-fiction newsletter, No newsletter.
- Data: data/raw/customers.csv, described in data/README.md.

## Theory

- Mechanism A (reminder): any newsletter reminds customers the store exists, so visits change by similar amounts in both newsletter arms.
- Mechanism B (relevance): a newsletter only changes behaviour when its genre matches the customer's past purchases, so any effect is concentrated among customers who bought that genre before.
- Mechanism C (no net effect): customers who respond would have visited or bought within the two weeks anyway, so the newsletters change little.

This test estimates net effects. It cannot fully separate the mechanisms.

## Primary analysis

- Primary outcome: `site_visit`.
- Estimand: difference in the visit rate between a newsletter arm and the No newsletter arm, using all customers in the arms as randomized.
- Two primary comparisons: Fiction newsletter vs No newsletter, and Non-fiction newsletter vs No newsletter. Holm adjustment across the two.
- Estimator: difference in means with a 95% confidence interval.

## Decision rule

Written before any outcome analysis. Applied to each primary comparison separately.

- Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
- No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
- Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
- Otherwise: inconclusive.

Why 1 point (set before any analysis): break-even lift for a newsletter costing about 10 öre per customer in list fatigue, if an extra visit is worth about 12 kr (3% of visits buy, 1,000 kr average order, 40% margin).

## Results that would contradict each mechanism

- Against A: one newsletter arm meets "Effect" while the other meets "No meaningful effect".
- Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
- Against C: either primary comparison meets "Effect".
- "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
- A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.

## Secondary outcomes

`purchase` and `spend` (per customer, counting customers who spent nothing as 0). Report estimates with 95% confidence intervals. No verdicts.

## Heterogeneity

- Confirmatory: one interaction per newsletter. Fiction newsletter with `bought_fiction` (past fiction purchase), and Non-fiction newsletter with `bought_nonfiction` (past non-fiction purchase), each on `site_visit`.
- Any other subgroup (months_since_purchase, spend_past_year, area, new_customer, channel) is exploratory and must be labelled exploratory.

## Balance

Check whether the baseline columns are similar across the three arms.

## Out of scope

Choosing which customers to target, and predictive or uplift models.
