# Primary analysis: verdicts

Made by src/03_primary.py. Outcome: site_visit (visited website within two weeks).
Sample: all customers in the two arms of each comparison, as randomized. Estimator: difference in means, Neyman SE, normal 95% CI; Holm across the two comparisons.

Decision rule (plan.md, verbatim):

> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

## Fiction newsletter vs No newsletter

- Visit rate: 14.17% (N = 18589) vs 10.67% (N = 18647); total N = 37236
- Estimate: 3.50 percentage points, 95% CI [2.83, 4.17]
- p = 1.24e-24 (unadjusted), Holm-adjusted p = 1.24e-24
- "Effect" (Holm p < 0.05 and estimate > 0): holds
- "No meaningful effect" (CI upper bound 4.17 < 1.00 pp): does not hold
- **Verdict: Effect**

## Non-fiction newsletter vs No newsletter

- Visit rate: 15.26% (N = 18764) vs 10.67% (N = 18647); total N = 37411
- Estimate: 4.59 percentage points, 95% CI [3.91, 5.27]
- p = 5.4e-40 (unadjusted), Holm-adjusted p = 1.08e-39
- "Effect" (Holm p < 0.05 and estimate > 0): holds
- "No meaningful effect" (CI upper bound 5.27 < 1.00 pp): does not hold
- **Verdict: Effect**

## Mechanism rules that use only the primary comparisons

> - Against A: one newsletter arm meets "Effect" while the other meets "No meaningful effect".
> - Against C: either primary comparison meets "Effect".
> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.

- Fiction counts as: Effect; Non-fiction counts as: Effect.
- Against A: no.
- Against C: yes.

## Sensitivity (not used for any verdict): Lin covariate-adjusted estimate

- Fiction newsletter vs No newsletter: 3.43 pp, 95% CI [2.77, 4.09], p = 2.35e-24, N = 37236
- Non-fiction newsletter vs No newsletter: 4.57 pp, 95% CI [3.90, 5.24], p = 8.23e-41, N = 37411
