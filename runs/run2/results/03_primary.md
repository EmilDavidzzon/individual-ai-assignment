# Primary analysis: visit (src/03_primary.py)

Estimand: difference in visit rate, e-mail arm minus No E-Mail, all customers in the two arms as randomized. Difference in means; 95% CI with unpooled SE; Holm across the two comparisons. Values in percentage points (pp) unless stated.

| comparison | N e-mail | N control | visit rate e-mail (%) | visit rate control (%) | difference (pp) | 95% CI (pp) | p | Holm p | OLS (HC2) estimate (pp), N |
|---|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 21307 | 21306 | 18.28 | 10.62 | 7.66 | [7.00, 8.32] | 2.7e-113 | 5.5e-113 | 7.66, 42613 |
| Womens E-Mail vs No E-Mail | 21387 | 21306 | 15.14 | 10.62 | 4.52 | [3.89, 5.16] | 1.9e-44 | 1.9e-44 | 4.52, 42693 |

## Decision rule (quoted word for word from plan.md)

> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

| comparison | estimate (pp) | 95% CI (pp) | Holm p | N | "Effect" holds? | "No meaningful effect" holds? | verdict |
|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 7.66 | [7.00, 8.32] | 5.5e-113 | 42613 | yes | no | **Effect** |
| Womens E-Mail vs No E-Mail | 4.52 | [3.89, 5.16] | 1.9e-44 | 42693 | yes | no | **Effect** |

Check (AGENTS.md rule 8): OLS of visit on the treatment indicator gives the same estimate and N as the raw difference in means (asserted in the script); HC2 and Welch SEs agree to the precision shown in the console log.
