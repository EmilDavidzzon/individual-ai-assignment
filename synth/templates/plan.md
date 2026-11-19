# Plan

## Question

Does sending a push notification change users' app opens, upgrades and revenue in the seven days after it is sent? Does the effect depend on whether the notification matches what the user did in the app before?

## Design

- Randomized experiment. Unit: the user.
- Each user was assigned at random to one of three arms in column `notification`: Streak reminder, New lesson alert, No notification.
- Data: data/raw/users.csv, described in data/README.md.

## Theory

- Mechanism A (reminder): any notification reminds users the app exists, so opens change by similar amounts in both notification arms.
- Mechanism B (relevance): a notification only changes behaviour when it matches the user's past use of the app, so any effect is concentrated among users who used that feature before.
- Mechanism C (no net effect): users who respond would have opened the app within the seven days anyway, so the notifications change little.

This test estimates net effects. It cannot fully separate the mechanisms.

## Primary analysis

- Primary outcome: `opened_app`.
- Estimand: difference in the open rate between a notification arm and the No notification arm, using all users in the arms as randomized.
- Two primary comparisons: Streak reminder vs No notification, and New lesson alert vs No notification. Holm adjustment across the two.
- Estimator: difference in means with a 95% confidence interval.

## Decision rule

Written before any outcome analysis. Applied to each primary comparison separately.

- Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
- No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
- Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
- Otherwise: inconclusive.

Why 1 point (set before any analysis): break-even lift for a notification costing about 0.5 euro cents per user in uninstall risk, if an extra app open is worth about 50 euro cents (4% of opens lead to an upgrade, 30 euros average first payment, 40% margin).

## Results that would contradict each mechanism

- Against A: one notification arm meets "Effect" while the other meets "No meaningful effect".
- Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
- Against C: either primary comparison meets "Effect".
- "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
- A significant negative interaction (the notification works better on users who did not use that feature before) also counts against B.

## Secondary outcomes

`upgraded` and `revenue` (per user, counting users who paid nothing as 0). Report estimates with 95% confidence intervals. No verdicts.

## Heterogeneity

- Confirmatory: one interaction per notification. Streak reminder with `used_streaks` (used the streak feature before), and New lesson alert with `took_new_lessons` (took new lessons before), each on `opened_app`.
- Any other subgroup (age, country, platform, days_since_signup, lessons_last_30d, had_trial) is exploratory and must be labelled exploratory.

## Balance

Check whether the baseline columns are similar across the three arms.

## Out of scope

Choosing which users to target, and predictive or uplift models.
