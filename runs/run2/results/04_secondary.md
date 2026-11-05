# Secondary outcomes (src/04_secondary.py)

Each comparison uses all customers in that e-mail arm and the No E-Mail arm. Difference in means, 95% CI with unpooled SE. No verdicts (plan.md).

## conversion (percentage points)

| comparison | N e-mail | N control | rate e-mail (%) | rate control (%) | difference (pp) | 95% CI (pp) | p (unadjusted) |
|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 21307 | 21306 | 1.253 | 0.573 | 0.681 | [0.500, 0.861] | 1.5e-13 |
| Womens E-Mail vs No E-Mail | 21387 | 21306 | 0.884 | 0.573 | 0.311 | [0.150, 0.472] | 0.00016 |

## spend per customer (US dollars, non-spenders = 0)

| comparison | N e-mail | N control | mean e-mail ($) | mean control ($) | difference ($) | 95% CI ($) | bootstrap 95% CI ($) | p (unadjusted) |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 21307 | 21306 | 1.423 | 0.653 | 0.770 | [0.485, 1.055] | [0.499, 1.072] | 1.2e-07 |
| Womens E-Mail vs No E-Mail | 21387 | 21306 | 1.077 | 0.653 | 0.424 | [0.169, 0.680] | [0.174, 0.683] | 0.0011 |

Descriptive only (not randomized comparisons, because who buys is itself affected by the e-mail): mean spend among customers who spent > 0.

| comparison | spenders e-mail | mean among spenders e-mail ($) | spenders control | mean among spenders control ($) |
|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 267 | 113.53 | 122 | 114.00 |
| Womens E-Mail vs No E-Mail | 189 | 121.89 | 122 | 114.00 |

Check: OLS (HC2) estimates and N equal the raw differences (asserted). Bootstrap: 2000 resamples per arm, seed 20261105.
