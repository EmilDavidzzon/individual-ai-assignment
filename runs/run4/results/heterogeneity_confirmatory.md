# Confirmatory heterogeneity (site_visit)

Made by src/05_heterogeneity_confirmatory.py.
Sample: the newsletter arm plus the No newsletter arm, all customers as randomized.
Interaction = effect among past buyers of the newsletter's genre minus effect among non-buyers (percentage points).

Rule (plan.md, verbatim):

> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
> - A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.

Readings taken (plan.md leaves these open; see choices.md #10-11): significant = unadjusted two-sided p < 0.05; 'excludes differences larger than the smallest effect that matters' = 95% CI upper bound below +1 pp.

## Fiction newsletter vs No newsletter x bought_fiction

- Past buyers (bought_fiction = 1): 15.09% vs 11.40% (N = 10270 vs 10330); effect 3.69 pp, 95% CI [2.76, 4.61]
- Non-buyers (bought_fiction = 0): 13.03% vs 9.76% (N = 8319 vs 8317); effect 3.27 pp, 95% CI [2.30, 4.23]
- Interaction: 0.42 pp, 95% CI [-0.91, 1.76], p = 0.536, Holm-adjusted p = 0.536, N = 37236
- Not significant: True; CI upper bound < 1 pp: False; significant negative: False
- **Counts against B (main reading): no**. Alternative readings: CI inside ±1 pp -> no; Holm-adjusted significance -> no.

## Non-fiction newsletter vs No newsletter x bought_nonfiction

- Past buyers (bought_nonfiction = 1): 18.69% vs 11.25% (N = 10301 vs 10165); effect 7.43 pp, 95% CI [6.46, 8.40]
- Non-buyers (bought_nonfiction = 0): 11.08% vs 9.97% (N = 8463 vs 8482); effect 1.11 pp, 95% CI [0.19, 2.03]
- Interaction: 6.32 pp, 95% CI [4.98, 7.66], p = 2.41e-20, Holm-adjusted p = 4.82e-20, N = 37411
- Not significant: False; CI upper bound < 1 pp: False; significant negative: False
- **Counts against B (main reading): no**. Alternative readings: CI inside ±1 pp -> no; Holm-adjusted significance -> no.

