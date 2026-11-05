# Balance of baseline columns across the three arms

- Made by: `src/02_balance.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv`. Columns read: the 8 baseline columns in data/README.md plus `segment`. **No outcome column was loaded.**
- Sample: all 64,000 customers as randomized. No rows dropped (exact duplicates kept).
- plan.md has no decision rule for balance, so this report gives numbers only, no verdict. p-values are not adjusted for multiple testing.

## 1. Customers per arm vs equal thirds

Sample: all customers, N = 64,000. README says arms were assigned in equal thirds.

| Arm | N | Share | Expected N (N/3) |
|---|---|---|---|
| Mens E-Mail | 21,307 | 33.29% | 21,333.3 |
| Womens E-Mail | 21,387 | 33.42% | 21,333.3 |
| No E-Mail | 21,306 | 33.29% | 21,333.3 |

Chi-square goodness of fit (df = 2): statistic = 0.203, p = 0.9037, N = 64,000.

## 2. Baseline columns by arm

Mean for `recency` and `history` (SD and median in brackets); share = 1 for every other row. N per arm: Mens E-Mail 21,307, Womens E-Mail 21,387, No E-Mail 21,306; all 64,000.

| Variable | Mens E-Mail (N = 21,307) | Womens E-Mail (N = 21,387) | No E-Mail (N = 21,306) | All (N = 64,000) |
|---|---|---|---|---|
| recency (months) | 5.774 (SD 3.513; median 6.00) | 5.768 (SD 3.512; median 6.00) | 5.750 (SD 3.498; median 5.00) | 5.764 (SD 3.508; median 6.00) |
| history (USD) | 242.836 (SD 260.356; median 157.22) | 242.537 (SD 255.333; median 160.09) | 240.883 (SD 252.739; median 156.66) | 242.086 (SD 256.159; median 158.11) |
| history = 29.99 (share) | 12.24% | 12.52% | 12.49% | 12.42% |
| mens = 1 (share) | 55.09% | 54.89% | 55.32% | 55.10% |
| womens = 1 (share) | 55.14% | 55.01% | 54.76% | 54.97% |
| newbie = 1 (share) | 50.15% | 50.32% | 50.20% | 50.22% |
| history_segment = `1) $0 - $100` (share) | 36.25% | 35.69% | 35.73% | 35.89% |
| history_segment = `2) $100 - $200` (share) | 22.02% | 22.10% | 22.70% | 22.27% |
| history_segment = `3) $200 - $350` (share) | 19.20% | 19.43% | 18.98% | 19.20% |
| history_segment = `4) $350 - $500` (share) | 9.84% | 10.23% | 9.97% | 10.01% |
| history_segment = `5) $500 - $750` (share) | 7.50% | 7.77% | 7.75% | 7.67% |
| history_segment = `6) $750 - $1,000` (share) | 3.02% | 2.77% | 2.92% | 2.90% |
| history_segment = `7) $1,000 +` (share) | 2.18% | 2.00% | 1.95% | 2.04% |
| zip_code = `Rural` (share) | 15.22% | 14.87% | 14.73% | 14.94% |
| zip_code = `Surburban` (share) | 44.59% | 45.12% | 45.18% | 44.96% |
| zip_code = `Urban` (share) | 40.19% | 40.01% | 40.09% | 40.10% |
| channel = `Multichannel` (share) | 12.09% | 12.06% | 12.23% | 12.13% |
| channel = `Phone` (share) | 43.37% | 44.20% | 43.78% | 43.78% |
| channel = `Web` (share) | 44.54% | 43.74% | 43.99% | 44.09% |

## 3. Pairwise comparisons

Difference = first arm minus second arm (in units of the variable; percentage points for shares). SMD = difference / sqrt((var1 + var2) / 2), sample variances. p = Welch t-test, unadjusted.

### Mens E-Mail vs No E-Mail

Sample: customers in these two arms, N = 42,613 (Mens E-Mail 21,307, No E-Mail 21,306).

| Variable | Difference | SMD | Welch p | N |
|---|---|---|---|---|
| recency (months) | 0.024 | 0.0068 | 0.4807 | 42,613 |
| history (USD) | 1.953 | 0.0076 | 0.4320 | 42,613 |
| history = 29.99 (share) | -0.26 pp | -0.0079 | 0.4173 | 42,613 |
| mens = 1 (share) | -0.23 pp | -0.0046 | 0.6362 | 42,613 |
| womens = 1 (share) | 0.38 pp | 0.0076 | 0.4335 | 42,613 |
| newbie = 1 (share) | -0.04 pp | -0.0009 | 0.9267 | 42,613 |
| history_segment = `1) $0 - $100` (share) | 0.52 pp | 0.0109 | 0.2598 | 42,613 |
| history_segment = `2) $100 - $200` (share) | -0.68 pp | -0.0164 | 0.0913 | 42,613 |
| history_segment = `3) $200 - $350` (share) | 0.22 pp | 0.0055 | 0.5723 | 42,613 |
| history_segment = `4) $350 - $500` (share) | -0.13 pp | -0.0043 | 0.6604 | 42,613 |
| history_segment = `5) $500 - $750` (share) | -0.26 pp | -0.0097 | 0.3147 | 42,613 |
| history_segment = `6) $750 - $1,000` (share) | 0.10 pp | 0.0061 | 0.5308 | 42,613 |
| history_segment = `7) $1,000 +` (share) | 0.23 pp | 0.0158 | 0.1022 | 42,613 |
| zip_code = `Rural` (share) | 0.49 pp | 0.0137 | 0.1586 | 42,613 |
| zip_code = `Surburban` (share) | -0.58 pp | -0.0117 | 0.2255 | 42,613 |
| zip_code = `Urban` (share) | 0.10 pp | 0.0020 | 0.8387 | 42,613 |
| channel = `Multichannel` (share) | -0.14 pp | -0.0042 | 0.6660 | 42,613 |
| channel = `Phone` (share) | -0.41 pp | -0.0083 | 0.3930 | 42,613 |
| channel = `Web` (share) | 0.55 pp | 0.0110 | 0.2556 | 42,613 |

### Womens E-Mail vs No E-Mail

Sample: customers in these two arms, N = 42,693 (Womens E-Mail 21,387, No E-Mail 21,306).

| Variable | Difference | SMD | Welch p | N |
|---|---|---|---|---|
| recency (months) | 0.018 | 0.0052 | 0.5925 | 42,693 |
| history (USD) | 1.654 | 0.0065 | 0.5012 | 42,693 |
| history = 29.99 (share) | 0.03 pp | 0.0008 | 0.9316 | 42,693 |
| mens = 1 (share) | -0.43 pp | -0.0086 | 0.3726 | 42,693 |
| womens = 1 (share) | 0.25 pp | 0.0049 | 0.6093 | 42,693 |
| newbie = 1 (share) | 0.13 pp | 0.0026 | 0.7917 | 42,693 |
| history_segment = `1) $0 - $100` (share) | -0.03 pp | -0.0007 | 0.9442 | 42,693 |
| history_segment = `2) $100 - $200` (share) | -0.60 pp | -0.0143 | 0.1400 | 42,693 |
| history_segment = `3) $200 - $350` (share) | 0.45 pp | 0.0114 | 0.2409 | 42,693 |
| history_segment = `4) $350 - $500` (share) | 0.26 pp | 0.0087 | 0.3700 | 42,693 |
| history_segment = `5) $500 - $750` (share) | 0.02 pp | 0.0006 | 0.9465 | 42,693 |
| history_segment = `6) $750 - $1,000` (share) | -0.15 pp | -0.0088 | 0.3622 | 42,693 |
| history_segment = `7) $1,000 +` (share) | 0.05 pp | 0.0035 | 0.7177 | 42,693 |
| zip_code = `Rural` (share) | 0.14 pp | 0.0040 | 0.6826 | 42,693 |
| zip_code = `Surburban` (share) | -0.05 pp | -0.0011 | 0.9104 | 42,693 |
| zip_code = `Urban` (share) | -0.09 pp | -0.0018 | 0.8555 | 42,693 |
| channel = `Multichannel` (share) | -0.17 pp | -0.0053 | 0.5852 | 42,693 |
| channel = `Phone` (share) | 0.43 pp | 0.0086 | 0.3730 | 42,693 |
| channel = `Web` (share) | -0.26 pp | -0.0051 | 0.5948 | 42,693 |

### Mens E-Mail vs Womens E-Mail

Sample: customers in these two arms, N = 42,694 (Mens E-Mail 21,307, Womens E-Mail 21,387).

| Variable | Difference | SMD | Welch p | N |
|---|---|---|---|---|
| recency (months) | 0.006 | 0.0016 | 0.8647 | 42,694 |
| history (USD) | 0.299 | 0.0012 | 0.9046 | 42,694 |
| history = 29.99 (share) | -0.29 pp | -0.0087 | 0.3693 | 42,694 |
| mens = 1 (share) | 0.20 pp | 0.0040 | 0.6758 | 42,694 |
| womens = 1 (share) | 0.13 pp | 0.0026 | 0.7848 | 42,694 |
| newbie = 1 (share) | -0.17 pp | -0.0034 | 0.7216 | 42,694 |
| history_segment = `1) $0 - $100` (share) | 0.56 pp | 0.0116 | 0.2310 | 42,694 |
| history_segment = `2) $100 - $200` (share) | -0.09 pp | -0.0021 | 0.8304 | 42,694 |
| history_segment = `3) $200 - $350` (share) | -0.23 pp | -0.0059 | 0.5435 | 42,694 |
| history_segment = `4) $350 - $500` (share) | -0.39 pp | -0.0129 | 0.1814 | 42,694 |
| history_segment = `5) $500 - $750` (share) | -0.28 pp | -0.0104 | 0.2831 | 42,694 |
| history_segment = `6) $750 - $1,000` (share) | 0.25 pp | 0.0149 | 0.1240 | 42,694 |
| history_segment = `7) $1,000 +` (share) | 0.18 pp | 0.0123 | 0.2025 | 42,694 |
| zip_code = `Rural` (share) | 0.35 pp | 0.0097 | 0.3163 | 42,694 |
| zip_code = `Surburban` (share) | -0.53 pp | -0.0107 | 0.2710 | 42,694 |
| zip_code = `Urban` (share) | 0.18 pp | 0.0037 | 0.6996 | 42,694 |
| channel = `Multichannel` (share) | 0.04 pp | 0.0011 | 0.9094 | 42,694 |
| channel = `Phone` (share) | -0.84 pp | -0.0169 | 0.0808 | 42,694 |
| channel = `Web` (share) | 0.80 pp | 0.0162 | 0.0950 | 42,694 |

## 4. Tests across all three arms, one variable at a time

Sample: all customers, N = 64,000. Unadjusted p-values.

| Variable | Test | Statistic | df | p | N |
|---|---|---|---|---|---|
| mens | chi-square independence | 0.796 | 2 | 0.6717 | 64,000 |
| womens | chi-square independence | 0.633 | 2 | 0.7289 | 64,000 |
| newbie | chi-square independence | 0.137 | 2 | 0.9339 | 64,000 |
| history_2999 | chi-square independence | 0.978 | 2 | 0.6133 | 64,000 |
| history_segment | chi-square independence | 13.153 | 12 | 0.3580 | 64,000 |
| zip_code | chi-square independence | 2.872 | 4 | 0.5795 | 64,000 |
| channel | chi-square independence | 3.632 | 4 | 0.4580 | 64,000 |
| recency (12 categories) | chi-square independence | 13.378 | 22 | 0.9221 | 64,000 |
| recency | one-way ANOVA (F) | 0.270 | 2, 63,997 | 0.7631 | 64,000 |
| recency | Kruskal-Wallis (H) | 0.461 | 2 | 0.7941 | 64,000 |
| history | one-way ANOVA (F) | 0.359 | 2, 63,997 | 0.6980 | 64,000 |
| history | Kruskal-Wallis (H) | 0.810 | 2 | 0.6669 | 64,000 |

## 5. Joint test: do the baseline columns together predict assignment?

Within each e-mail arm and No E-Mail: OLS of the indicator (1 = e-mail arm, 0 = No E-Mail) on `recency`, `history` (numeric), `mens`, `womens`, `newbie`, and dummies for `history_segment`, `zip_code`, `channel` (first category alphabetically = reference). HC2 robust standard errors. Wald F-test that all slopes are 0.

| Comparison | Slopes | F | df | p | N |
|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 15 | 0.882 | 15, 42,597 | 0.5841 | 42,613 |
| Womens E-Mail vs No E-Mail | 15 | 0.750 | 15, 42,677 | 0.7348 | 42,693 |

## 6. Check: models against simple calculations (AGENTS.md rule 8)

For every pairwise row, OLS of the variable on an arm indicator (1 = first arm) in the same two-arm sample. Its slope must equal the raw difference in means and its N the sum of the two arms.

| Pair | Variable | Raw difference | OLS slope | N per arm | OLS N |
|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | recency (months) | 0.023948 | 0.023948 | 21,307 + 21,306 | 42,613 |
| Mens E-Mail vs No E-Mail | history (USD) | 1.953278 | 1.953278 | 21,307 + 21,306 | 42,613 |
| Mens E-Mail vs No E-Mail | mens = 1 (share) | -0.002279 | -0.002279 | 21,307 + 21,306 | 42,613 |
| Womens E-Mail vs No E-Mail | recency (months) | 0.018155 | 0.018155 | 21,387 + 21,306 | 42,693 |
| Womens E-Mail vs No E-Mail | history (USD) | 1.653980 | 1.653980 | 21,387 + 21,306 | 42,693 |
| Womens E-Mail vs No E-Mail | mens = 1 (share) | -0.004293 | -0.004293 | 21,387 + 21,306 | 42,693 |
| Mens E-Mail vs Womens E-Mail | recency (months) | 0.005793 | 0.005793 | 21,307 + 21,387 | 42,694 |
| Mens E-Mail vs Womens E-Mail | history (USD) | 0.299297 | 0.299297 | 21,307 + 21,387 | 42,694 |
| Mens E-Mail vs Womens E-Mail | mens = 1 (share) | 0.002014 | 0.002014 | 21,307 + 21,387 | 42,694 |

All 57 pairwise rows checked; largest |OLS slope − raw difference| = 8.97e-14; every OLS N equals the two arms' N.

Joint models (section 5): N and mean of the indicator.

| Comparison | Model N | N e-mail arm | N No E-Mail | Sum | Share e-mail (raw) | Mean fitted value |
|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 42,613 | 21,307 | 21,306 | 42,613 | 0.5000 | 0.5000 |
| Womens E-Mail vs No E-Mail | 42,693 | 21,387 | 21,306 | 42,693 | 0.5009 | 0.5009 |

## 7. How many tests

Tests run in this report: 72 (sections 1, 3, 4, 5). With p < 0.05 (unadjusted): 0. These tests share data and variables (e.g. `history` and its bands), so they are not independent. No verdict is drawn: plan.md has no balance rule.

Largest |SMD| per pair (section 3):

| Pair | Variable | SMD | N |
|---|---|---|---|
| Mens E-Mail vs No E-Mail | history_segment = `2) $100 - $200` (share) | -0.0164 | 42,613 |
| Womens E-Mail vs No E-Mail | history_segment = `2) $100 - $200` (share) | -0.0143 | 42,693 |
| Mens E-Mail vs Womens E-Mail | channel = `Phone` (share) | -0.0169 | 42,694 |
