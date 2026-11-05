# Heterogeneity: confirmatory interactions (pre-specified in plan.md)

- Made by: `src/05_heterogeneity_confirmatory.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv`, columns `segment`, `visit`, `mens`, `womens` only.
- Sample: all 64,000 customers as randomized; no rows dropped. Each interaction uses the customers in its e-mail arm plus No E-Mail.
- Outcome: `visit`. Model: OLS `visit ~ T + G + T:G` (T = 1 for the e-mail arm, G = past purchase of the e-mail's category), HC2 SE, plain 95% CI, two-sided p **not adjusted**.
- Interaction = effect of the e-mail among G = 1 minus effect among G = 0 (percentage points).
- Numbers only. plan.md has no verdict rule for these interactions; the section "Results that would contradict each mechanism" is not applied in this report.
- Note: no customer has `mens` = 0 and `womens` = 0, so `mens` = 0 means a women's-only buyer and vice versa; 6,448 customers bought both (results/data_report.md).

## Mens E-Mail × `mens` (confirmatory)

Sample: Mens E-Mail and No E-Mail, N = 42,613.

### Effect of the e-mail within each group

| Group | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect (e-mail − No E-Mail) | SE | 95% CI | N |
|---|---|---|---|---|---|---|---|---|
| `mens` = 1 | 11,739 | 19.61% | 11,787 | 11.45% | 8.157 pp | 0.469 pp | [7.237 pp, 9.077 pp] | 23,526 |
| `mens` = 0 | 9,568 | 16.64% | 9,519 | 9.58% | 7.058 pp | 0.486 pp | [6.106 pp, 8.010 pp] | 19,087 |

### Interaction

| Term | Estimate | SE (HC2) | 95% CI | p (two-sided, unadjusted) | N |
|---|---|---|---|---|---|
| T × `mens` | 1.099 pp | 0.676 pp | [-0.225 pp, 2.423 pp] | 0.1039 | 42,613 |

Check (AGENTS.md rule 8): difference of the two raw within-group effects = 8.157 pp − 7.058 pp = 0.010986; model interaction = 0.010986; sqrt(SE₁² + SE₀²) = 0.006755; HC2 SE = 0.006755; model N = 42,613 = 42,613 (sum of the four cells).

## Womens E-Mail × `womens` (confirmatory)

Sample: Womens E-Mail and No E-Mail, N = 42,693.

### Effect of the e-mail within each group

| Group | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect (e-mail − No E-Mail) | SE | 95% CI | N |
|---|---|---|---|---|---|---|---|---|
| `womens` = 1 | 11,765 | 18.45% | 11,668 | 11.14% | 7.311 pp | 0.461 pp | [6.407 pp, 8.216 pp] | 23,433 |
| `womens` = 0 | 9,622 | 11.09% | 9,638 | 9.98% | 1.108 pp | 0.442 pp | [0.241 pp, 1.975 pp] | 19,260 |

### Interaction

| Term | Estimate | SE (HC2) | 95% CI | p (two-sided, unadjusted) | N |
|---|---|---|---|---|---|
| T × `womens` | 6.204 pp | 0.639 pp | [4.951 pp, 7.456 pp] | <0.0001 | 42,693 |

Check (AGENTS.md rule 8): difference of the two raw within-group effects = 7.311 pp − 1.108 pp = 0.062036; model interaction = 0.062036; sqrt(SE₁² + SE₀²) = 0.006391; HC2 SE = 0.006391; model N = 42,693 = 42,693 (sum of the four cells).

## Summary of the two confirmatory interactions

Numbers only; no verdict.

| Interaction | Effect among G = 1 | Effect among G = 0 | Interaction | 95% CI | p (two-sided, unadjusted) | N |
|---|---|---|---|---|---|---|
| Mens E-Mail × `mens` | 8.157 pp | 7.058 pp | 1.099 pp | [-0.225 pp, 2.423 pp] | 0.1039 | 42,613 |
| Womens E-Mail × `womens` | 7.311 pp | 1.108 pp | 6.204 pp | [4.951 pp, 7.456 pp] | <0.0001 | 42,693 |

