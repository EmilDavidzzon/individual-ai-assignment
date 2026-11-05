# Primary analysis: effect of each e-mail on `visit`

- Made by: `src/03_primary_visit.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv`, columns `segment` and `visit` only.
- Sample: all 64,000 customers as randomized; no rows dropped. Each comparison uses the customers in its two arms.
- Estimand (plan.md): visit rate in the e-mail arm minus visit rate in No E-Mail.
- Estimator: difference in means; Neyman (unpooled) SE with sample variances; normal 95% CI; two-sided p; Holm adjustment across the two comparisons.

## 1. Visit rate by arm

Sample: all customers, N = 64,000.

| Arm | N | Visits | Visit rate |
|---|---|---|---|
| Mens E-Mail | 21,307 | 3,894 | 18.28% |
| Womens E-Mail | 21,387 | 3,238 | 15.14% |
| No E-Mail | 21,306 | 2,262 | 10.62% |

## 2. Primary comparisons

Difference = e-mail arm minus No E-Mail, in percentage points (pp).

| Comparison | N (arm + No E-Mail) | Difference | SE | 95% CI | z | p (two-sided) | Holm-adjusted p |
|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 42,613 (21,307 + 21,306) | 7.659 pp | 0.339 pp | [6.995 pp, 8.323 pp] | 22.620 | <0.0001 | <0.0001 |
| Womens E-Mail vs No E-Mail | 42,693 (21,387 + 21,306) | 4.523 pp | 0.323 pp | [3.889 pp, 5.157 pp] | 13.985 | <0.0001 | <0.0001 |

## 3. Check against simple calculations (AGENTS.md rule 8) and other specifications

Raw difference in mean visit rate and N per arm, same sample, next to each model. The script asserts OLS slope = raw difference and HC2 SE = Neyman SE (to 1e-12).

| Comparison | Mean e-mail arm (N) | Mean No E-Mail (N) | Raw difference | OLS slope (N) | OLS HC2 SE | OLS p | Welch t | Welch p |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 0.182757 (21,307) | 0.106167 (21,306) | 0.076590 | 0.076590 (42,613) | 0.003386 | <0.0001 | 22.620 | <0.0001 |
| Womens E-Mail vs No E-Mail | 0.151400 (21,387) | 0.106167 (21,306) | 0.045233 | 0.045233 (42,693) | 0.003234 | <0.0001 | 13.985 | <0.0001 |

## 4. Decision rule (quoted from plan.md) and its application

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.
>
> Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

Conditions evaluated exactly as written: Effect = (Holm-adjusted p < 0.05 and estimate > 0); No meaningful effect = (upper bound of the 95% CI < 1 pp).

| Comparison | Estimate | 95% CI | p (two-sided) | Holm-adjusted p | N | Effect? | No meaningful effect? | Verdict |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 7.659 pp | [6.995 pp, 8.323 pp] | <0.0001 | <0.0001 | 42,613 | yes | no | **Effect** |
| Womens E-Mail vs No E-Mail | 4.523 pp | [3.889 pp, 5.157 pp] | <0.0001 | <0.0001 | 42,693 | yes | no | **Effect** |

