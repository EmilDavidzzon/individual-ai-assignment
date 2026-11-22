# Robustness check: exact duplicate rows

- Made by: `src/11_duplicates_sensitivity.py` (model `claude-opus-5-5`), run on 2026-11-22

Robustness check added on 22 Nov 2026, after all results were known. It is not in plan.md, and plan.md is unchanged. The main results stay those in results/primary_visit.md, results/secondary_outcomes.md and results/heterogeneity_confirmatory.md, which use all 64,000 rows. The de-duplicated sample keeps the first copy of each set of identical rows. It treats every copy as the same customer recorded twice; the data has no customer ID, so it cannot show whether that is true.

- Input: `data/derived/email_test.csv`, all 12 columns.
- Copy: a row equal to an earlier row on all 12 columns (definition of results/data_report.md section 7). Copies found: 6,562, equal to the count in results/data_report.md (asserted by the script).
- Samples: Full = all 64,000 rows. De-duplicated = 57,438 rows (64,000 minus 6,562 copies).
- AGENTS.md rule 17: a row is dropped only if it matches an earlier row on every column, including the outcomes `visit`, `conversion` and `spend`, so the de-duplicated sample is selected on outcomes. Its estimates are labelled "not a randomized comparison".
- Full-sample estimates, CI bounds and N are asserted equal, to 3 decimals, to the committed values in results/primary_visit.md, results/secondary_outcomes.md and results/heterogeneity_confirmatory.md (36 values).
- Estimators: the same as src/03, src/04 (normal CIs, no bootstrap) and src/05.

## 1. The copies

Sample: all 64,000 rows. A copy is counted in the arm of its own row.

| Arm | Rows (full) | Copies | Copies as share of the arm | Rows kept (de-duplicated) |
|---|---|---|---|---|
| Mens E-Mail | 21,307 | 2,124 | 9.97% | 19,183 |
| Womens E-Mail | 21,387 | 2,213 | 10.35% | 19,174 |
| No E-Mail | 21,306 | 2,225 | 10.44% | 19,081 |
| Total | 64,000 | 6,562 | 10.25% | 57,438 |

Sample: the 6,562 copies, except the last column (all 64,000 rows).

| Arm | Copies | Copies with `visit` = 0 | Copies with `visit` = 1 | Copies with `conversion` = 1 | Copies with `history` = 29.99 | Rows with `history` = 29.99 (full data) |
|---|---|---|---|---|---|---|
| Mens E-Mail | 2,124 | 1,950 | 174 | 0 | 2,114 | 2,607 |
| Womens E-Mail | 2,213 | 2,059 | 154 | 0 | 2,204 | 2,678 |
| No E-Mail | 2,225 | 2,161 | 64 | 0 | 2,212 | 2,662 |
| Total | 6,562 | 6,170 | 392 | 0 | 6,530 | 7,947 |

## 2. Primary outcome `visit`

Difference = e-mail arm minus No E-Mail, in percentage points (pp). Two-sided p; Holm adjustment across the two comparisons, within each sample. N = customers in the e-mail arm plus No E-Mail.

Decision rule, quoted word for word from plan.md:

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.
>
> Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

Conditions evaluated exactly as written: Effect = (Holm-adjusted p < 0.05 and estimate > 0); No meaningful effect = (upper bound of the 95% CI < 1 pp). plan.md's estimand is the full sample; the de-duplicated verdict applies the same rule to the de-duplicated rows, as asked for this check.

| Comparison | Sample | Estimate | 95% CI | p (two-sided) | Holm-adjusted p | N | Effect? | No meaningful effect? | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | Full | 7.659 pp | [6.995 pp, 8.323 pp] | <0.0001 | <0.0001 | 42,613 (21,307 + 21,306) | yes | no | **Effect** |
| Mens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | 7.873 pp | [7.153 pp, 8.593 pp] | <0.0001 | <0.0001 | 38,264 (19,183 + 19,081) | yes | no | **Effect** |
| Womens E-Mail vs No E-Mail | Full | 4.523 pp | [3.889 pp, 5.157 pp] | <0.0001 | <0.0001 | 42,693 (21,387 + 21,306) | yes | no | **Effect** |
| Womens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | 4.565 pp | [3.875 pp, 5.255 pp] | <0.0001 | <0.0001 | 38,255 (19,174 + 19,081) | yes | no | **Effect** |

- Mens E-Mail vs No E-Mail: verdict the same in both samples: yes (Effect / Effect). Change in the estimate, de-duplicated minus full: 0.214 pp.
- Womens E-Mail vs No E-Mail: verdict the same in both samples: yes (Effect / Effect). Change in the estimate, de-duplicated minus full: 0.042 pp.

## 3. Secondary outcomes `conversion` and `spend`

Numbers only, no verdicts (plan.md). Conversion in pp; spend in USD per customer, zeros included. Two-sided p, not adjusted. N = customers in the e-mail arm plus No E-Mail.

| Outcome | Comparison | Sample | Estimate | SE | 95% CI | p (two-sided, unadjusted) | N |
|---|---|---|---|---|---|---|---|
| `conversion` | Mens E-Mail vs No E-Mail | Full | 0.681 pp | 0.092 pp | [0.500 pp, 0.861 pp] | <0.0001 | 42,613 (21,307 + 21,306) |
| `conversion` | Mens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | 0.752 pp | 0.102 pp | [0.552 pp, 0.953 pp] | <0.0001 | 38,264 (19,183 + 19,081) |
| `conversion` | Womens E-Mail vs No E-Mail | Full | 0.311 pp | 0.082 pp | [0.150 pp, 0.472 pp] | 0.0002 | 42,693 (21,387 + 21,306) |
| `conversion` | Womens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | 0.346 pp | 0.092 pp | [0.166 pp, 0.526 pp] | 0.0002 | 38,255 (19,174 + 19,081) |
| `spend` | Mens E-Mail vs No E-Mail | Full | $0.770 | $0.145 | [$0.485, $1.055] | <0.0001 | 42,613 (21,307 + 21,306) |
| `spend` | Mens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | $0.851 | $0.162 | [$0.535, $1.168] | <0.0001 | 38,264 (19,183 + 19,081) |
| `spend` | Womens E-Mail vs No E-Mail | Full | $0.424 | $0.130 | [$0.169, $0.680] | 0.0011 | 42,693 (21,387 + 21,306) |
| `spend` | Womens E-Mail vs No E-Mail | De-duplicated (not a randomized comparison) | $0.473 | $0.145 | [$0.188, $0.758] | 0.0012 | 38,255 (19,174 + 19,081) |

## 4. Confirmatory interactions on `visit`

Numbers only, no verdict. OLS `visit ~ T + G + T:G`, HC2 SE, plain 95% CI, two-sided p not adjusted. Interaction = effect of the e-mail among G = 1 minus effect among G = 0 (pp). N = customers in the e-mail arm plus No E-Mail.

| Interaction | Sample | Effect among G = 1 | Effect among G = 0 | Interaction | SE (HC2) | 95% CI | p (two-sided, unadjusted) | N |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail × `mens` | Full | 8.157 pp | 7.058 pp | 1.099 pp | 0.676 pp | [-0.225 pp, 2.423 pp] | 0.1039 | 42,613 |
| Mens E-Mail × `mens` | De-duplicated (not a randomized comparison) | 8.376 pp | 7.242 pp | 1.134 pp | 0.733 pp | [-0.303 pp, 2.571 pp] | 0.1219 | 38,264 |
| Womens E-Mail × `womens` | Full | 7.311 pp | 1.108 pp | 6.204 pp | 0.639 pp | [4.951 pp, 7.456 pp] | <0.0001 | 42,693 |
| Womens E-Mail × `womens` | De-duplicated (not a randomized comparison) | 7.365 pp | 1.050 pp | 6.314 pp | 0.697 pp | [4.949 pp, 7.680 pp] | <0.0001 | 38,255 |

## 5. Check against simple calculations (AGENTS.md rule 8)

Raw means and N per arm, same sample, next to each model. The script asserts OLS slope = raw difference and HC2 SE = Neyman SE for every comparison, and, for the interactions, model interaction = difference of the two raw within-group effects and model N = sum of the four cells.

| Sample | Outcome | Comparison | Mean e-mail arm (N) | Mean No E-Mail (N) | Raw difference | OLS slope (N) |
|---|---|---|---|---|---|---|
| Full | `visit` | Mens E-Mail vs No E-Mail | 0.182757 (21,307) | 0.106167 (21,306) | 0.076590 | 0.076590 (42,613) |
| Full | `visit` | Womens E-Mail vs No E-Mail | 0.151400 (21,387) | 0.106167 (21,306) | 0.045233 | 0.045233 (42,693) |
| Full | `conversion` | Mens E-Mail vs No E-Mail | 0.012531 (21,307) | 0.005726 (21,306) | 0.006805 | 0.006805 (42,613) |
| Full | `conversion` | Womens E-Mail vs No E-Mail | 0.008837 (21,387) | 0.005726 (21,306) | 0.003111 | 0.003111 (42,693) |
| Full | `spend` | Mens E-Mail vs No E-Mail | 1.422617 (21,307) | 0.652789 (21,306) | 0.769827 | 0.769827 (42,613) |
| Full | `spend` | Womens E-Mail vs No E-Mail | 1.077202 (21,387) | 0.652789 (21,306) | 0.424412 | 0.424412 (42,693) |
| De-duplicated (not a randomized comparison) | `visit` | Mens E-Mail vs No E-Mail | 0.193922 (19,183) | 0.115193 (19,081) | 0.078729 | 0.078729 (38,264) |
| De-duplicated (not a randomized comparison) | `visit` | Womens E-Mail vs No E-Mail | 0.160843 (19,174) | 0.115193 (19,081) | 0.045650 | 0.045650 (38,255) |
| De-duplicated (not a randomized comparison) | `conversion` | Mens E-Mail vs No E-Mail | 0.013919 (19,183) | 0.006394 (19,081) | 0.007525 | 0.007525 (38,264) |
| De-duplicated (not a randomized comparison) | `conversion` | Womens E-Mail vs No E-Mail | 0.009857 (19,174) | 0.006394 (19,081) | 0.003463 | 0.003463 (38,255) |
| De-duplicated (not a randomized comparison) | `spend` | Mens E-Mail vs No E-Mail | 1.580133 (19,183) | 0.728910 (19,081) | 0.851223 | 0.851223 (38,264) |
| De-duplicated (not a randomized comparison) | `spend` | Womens E-Mail vs No E-Mail | 1.201529 (19,174) | 0.728910 (19,081) | 0.472619 | 0.472619 (38,255) |

| Sample | Interaction | Raw effect G = 1 (N e-mail + N No E-Mail) | Raw effect G = 0 (N e-mail + N No E-Mail) | Raw difference of effects | Model interaction (N) | Sum of the four cells |
|---|---|---|---|---|---|---|
| Full | Mens E-Mail × `mens` | 0.081566 (11,739 + 11,787) | 0.070580 (9,568 + 9,519) | 0.010986 | 0.010986 (42,613) | 42,613 |
| Full | Womens E-Mail × `womens` | 0.073115 (11,765 + 11,668) | 0.011078 (9,622 + 9,638) | 0.062036 | 0.062036 (42,693) | 42,693 |
| De-duplicated (not a randomized comparison) | Mens E-Mail × `mens` | 0.083762 (10,687 + 10,640) | 0.072421 (8,496 + 8,441) | 0.011340 | 0.011340 (38,264) | 38,264 |
| De-duplicated (not a randomized comparison) | Womens E-Mail × `womens` | 0.073649 (10,668 + 10,590) | 0.010504 (8,506 + 8,491) | 0.063145 | 0.063145 (38,255) | 38,255 |

