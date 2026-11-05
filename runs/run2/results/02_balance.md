# Balance of baseline columns (src/02_balance.py)

Sample: all customers, N = 64000. Arm sizes: No E-Mail = 21306, Mens E-Mail = 21307, Womens E-Mail = 21387.

Means (numeric) or shares (binary / categorical levels) per arm; SMD = standardized mean difference vs No E-Mail (pooled SD).

| variable | level | No E-Mail | Mens E-Mail | Womens E-Mail | SMD Mens | SMD Womens |
|---|---|---|---|---|---|---|
| recency | (mean) | 5.75 | 5.77 | 5.77 | +0.007 | +0.005 |
| history | (mean) | 240.88 | 242.84 | 242.54 | +0.008 | +0.007 |
| mens | 1 | 0.553 | 0.551 | 0.549 | -0.005 | -0.009 |
| womens | 1 | 0.548 | 0.551 | 0.550 | +0.008 | +0.005 |
| newbie | 1 | 0.502 | 0.502 | 0.503 | -0.001 | +0.003 |
| zip_code | Rural | 0.147 | 0.152 | 0.149 | +0.014 | +0.004 |
| zip_code | Surburban | 0.452 | 0.446 | 0.451 | -0.012 | -0.001 |
| zip_code | Urban | 0.401 | 0.402 | 0.400 | +0.002 | -0.002 |
| channel | Multichannel | 0.122 | 0.121 | 0.121 | -0.004 | -0.005 |
| channel | Phone | 0.438 | 0.434 | 0.442 | -0.008 | +0.009 |
| channel | Web | 0.440 | 0.445 | 0.437 | +0.011 | -0.005 |
| history_segment | 1) $0 - $100 | 0.357 | 0.363 | 0.357 | +0.011 | -0.001 |
| history_segment | 2) $100 - $200 | 0.227 | 0.220 | 0.221 | -0.016 | -0.014 |
| history_segment | 3) $200 - $350 | 0.190 | 0.192 | 0.194 | +0.005 | +0.011 |
| history_segment | 4) $350 - $500 | 0.100 | 0.098 | 0.102 | -0.004 | +0.009 |
| history_segment | 5) $500 - $750 | 0.078 | 0.075 | 0.078 | -0.010 | +0.001 |
| history_segment | 6) $750 - $1,000 | 0.029 | 0.030 | 0.028 | +0.006 | -0.009 |
| history_segment | 7) $1,000 + | 0.020 | 0.022 | 0.020 | +0.016 | +0.003 |

Largest |SMD| across all rows: 0.016 (rule-of-thumb flag at 0.1; plan.md sets no threshold).

## Omnibus tests across the three arms

| variable | test | statistic | df | p-value |
|---|---|---|---|---|
| recency | one-way ANOVA F | 0.27 | 2 | 0.763 |
| history | one-way ANOVA F | 0.36 | 2 | 0.698 |
| mens | chi-square independence | 0.80 | 2 | 0.672 |
| womens | chi-square independence | 0.63 | 2 | 0.729 |
| newbie | chi-square independence | 0.14 | 2 | 0.934 |
| zip_code | chi-square independence | 2.87 | 4 | 0.579 |
| channel | chi-square independence | 3.63 | 4 | 0.458 |
| history_segment | chi-square independence | 13.15 | 12 | 0.358 |
| arm sizes | chi-square goodness of fit vs equal thirds | 0.20 | 2 | 0.904 |
