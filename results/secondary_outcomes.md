# Secondary outcomes: `conversion` and `spend`

- Made by: `src/04_secondary.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv`, columns `segment`, `conversion`, `spend` only.
- Sample: all 64,000 customers as randomized; no rows dropped. Each comparison uses the customers in its two arms. `spend` is per customer, with customers who spent nothing counted as 0.
- Estimator: difference in means (e-mail arm minus No E-Mail); Neyman (unpooled) SE; normal 95% CI; two-sided p, **not adjusted** for multiple comparisons.
- plan.md: report estimates with 95% confidence intervals, **no verdicts**. None are given here.

## 1. Outcomes by arm

Sample: all customers, N = 64,000.

| Arm | N | Buyers (conversion = 1) | Conversion rate | Mean spend per customer | SD spend | Customers with spend > 0 | Total spend | Max spend |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail | 21,307 | 267 | 1.253% | $1.4226 | $17.754 | 267 | $30,311.69 | $499.00 |
| Womens E-Mail | 21,387 | 189 | 0.884% | $1.0772 | $15.116 | 189 | $23,038.11 | $499.00 |
| No E-Mail | 21,306 | 122 | 0.573% | $0.6528 | $11.588 | 122 | $13,908.33 | $499.00 |

All columns use every customer in the arm (N in the second column).

## 2. Estimates: e-mail arm minus No E-Mail

Conversion in percentage points (pp); spend in USD per customer.

| Outcome | Comparison | N (arm + No E-Mail) | Estimate | SE | 95% CI | p (two-sided, unadjusted) |
|---|---|---|---|---|---|---|
| `conversion` | Mens E-Mail vs No E-Mail | 42,613 (21,307 + 21,306) | 0.681 pp | 0.092 pp | [0.500 pp, 0.861 pp] | <0.0001 |
| `conversion` | Womens E-Mail vs No E-Mail | 42,693 (21,387 + 21,306) | 0.311 pp | 0.082 pp | [0.150 pp, 0.472 pp] | 0.0002 |
| `spend` | Mens E-Mail vs No E-Mail | 42,613 (21,307 + 21,306) | $0.770 | $0.145 | [$0.485, $1.055] | <0.0001 |
| `spend` | Womens E-Mail vs No E-Mail | 42,693 (21,387 + 21,306) | $0.424 | $0.130 | [$0.169, $0.680] | 0.0011 |

## 3. Check against simple calculations (AGENTS.md rule 8) and other specifications

Raw means and N per arm, same sample, next to each model. The script asserts OLS slope = raw difference and HC2 SE = Neyman SE (to 1e-10).

| Outcome | Comparison | Mean e-mail arm (N) | Mean No E-Mail (N) | Raw difference | OLS slope (N) | OLS HC2 SE | Welch t | Welch p |
|---|---|---|---|---|---|---|---|---|
| `conversion` | Mens E-Mail vs No E-Mail | 0.012531 (21,307) | 0.005726 (21,306) | 0.006805 | 0.006805 (42,613) | 0.000921 | 7.390 | <0.0001 |
| `conversion` | Womens E-Mail vs No E-Mail | 0.008837 (21,387) | 0.005726 (21,306) | 0.003111 | 0.003111 (42,693) | 0.000823 | 3.782 | 0.0002 |
| `spend` | Mens E-Mail vs No E-Mail | 1.422617 (21,307) | 0.652789 (21,306) | 0.769827 | 0.769827 (42,613) | 0.145247 | 5.300 | <0.0001 |
| `spend` | Womens E-Mail vs No E-Mail | 1.077202 (21,387) | 0.652789 (21,306) | 0.424412 | 0.424412 (42,693) | 0.130333 | 3.256 | 0.0011 |

## 4. Extra specification: bootstrap 95% CI (check for skew)

Percentile bootstrap, B = 5,000 resamples, resampling customers within each arm, seed 20261105. Shown because `spend` is very skewed and few customers buy. Not the plan's estimator.

| Outcome | Comparison | N | Estimate | Normal 95% CI | Bootstrap 95% CI | Neyman SE | Bootstrap SE |
|---|---|---|---|---|---|---|---|
| `conversion` | Mens E-Mail vs No E-Mail | 42,613 | 0.681 pp | [0.500 pp, 0.861 pp] | [0.497 pp, 0.864 pp] | 0.092 pp | 0.093 pp |
| `conversion` | Womens E-Mail vs No E-Mail | 42,693 | 0.311 pp | [0.150 pp, 0.472 pp] | [0.152 pp, 0.475 pp] | 0.082 pp | 0.083 pp |
| `spend` | Mens E-Mail vs No E-Mail | 42,613 | $0.770 | [$0.485, $1.055] | [$0.483, $1.061] | $0.145 | $0.147 |
| `spend` | Womens E-Mail vs No E-Mail | 42,693 | $0.424 | [$0.169, $0.680] | [$0.174, $0.696] | $0.130 | $0.132 |

