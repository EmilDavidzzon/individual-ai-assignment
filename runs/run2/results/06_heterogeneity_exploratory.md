# EXPLORATORY heterogeneity on visit (src/06_heterogeneity_exploratory.py)

**Exploratory** (plan.md). Hypothesis-generating only; no verdicts; no multiplicity adjustment (12 joint tests and 40 subgroup estimates shown).

## Joint test of heterogeneity per moderator (Wald, HC2)

| e-mail | moderator | N | levels | chi2 | df | p |
|---|---|---|---|---|---|---|
| Mens E-Mail | recency_band | 42613 | 3 | 4.83 | 2 | 0.089 |
| Mens E-Mail | history_segment | 42613 | 7 | 9.53 | 6 | 0.15 |
| Mens E-Mail | zip_code | 42613 | 3 | 0.65 | 2 | 0.72 |
| Mens E-Mail | newbie | 42613 | 2 | 0.14 | 1 | 0.71 |
| Mens E-Mail | channel | 42613 | 3 | 0.45 | 2 | 0.8 |
| Mens E-Mail | womens | 42613 | 2 | 3.92 | 1 | 0.048 |
| Womens E-Mail | recency_band | 42693 | 3 | 1.15 | 2 | 0.56 |
| Womens E-Mail | history_segment | 42693 | 7 | 5.11 | 6 | 0.53 |
| Womens E-Mail | zip_code | 42693 | 3 | 3.63 | 2 | 0.16 |
| Womens E-Mail | newbie | 42693 | 2 | 2.54 | 1 | 0.11 |
| Womens E-Mail | channel | 42693 | 3 | 0.06 | 2 | 0.97 |
| Womens E-Mail | mens | 42693 | 2 | 64.42 | 1 | 1e-15 |

## Subgroup effects (visit rate, e-mail minus No E-Mail, pp)

| e-mail | moderator | level | N e-mail | N control | visit e-mail (%) | visit control (%) | effect (pp) | 95% CI (pp) |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail | recency_band | 1-4 months | 9154 | 9159 | 21.76 | 13.29 | 8.47 | [7.38, 9.57] |
| Mens E-Mail | recency_band | 5-8 months | 5472 | 5618 | 16.56 | 9.93 | 6.62 | [5.37, 7.88] |
| Mens E-Mail | recency_band | 9-12 months | 6681 | 6529 | 14.91 | 7.46 | 7.45 | [6.38, 8.51] |
| Mens E-Mail | history_segment | 1) $0 - $100 | 7724 | 7612 | 15.34 | 8.49 | 6.86 | [5.84, 7.87] |
| Mens E-Mail | history_segment | 2) $100 - $200 | 4691 | 4836 | 16.01 | 9.10 | 6.91 | [5.58, 8.24] |
| Mens E-Mail | history_segment | 3) $200 - $350 | 4090 | 4044 | 21.08 | 12.64 | 8.44 | [6.82, 10.06] |
| Mens E-Mail | history_segment | 4) $350 - $500 | 2097 | 2124 | 23.94 | 15.02 | 8.92 | [6.54, 11.30] |
| Mens E-Mail | history_segment | 5) $500 - $750 | 1597 | 1652 | 20.85 | 10.96 | 9.90 | [7.40, 12.39] |
| Mens E-Mail | history_segment | 6) $750 - $1,000 | 644 | 622 | 21.58 | 15.43 | 6.15 | [1.89, 10.41] |
| Mens E-Mail | history_segment | 7) $1,000 + | 464 | 416 | 26.29 | 16.59 | 9.71 | [4.33, 15.08] |
| Mens E-Mail | zip_code | Rural | 3243 | 3139 | 22.70 | 15.36 | 7.34 | [5.42, 9.26] |
| Mens E-Mail | zip_code | Surburban | 9501 | 9625 | 17.34 | 9.90 | 7.43 | [6.47, 8.40] |
| Mens E-Mail | zip_code | Urban | 8563 | 8542 | 17.65 | 9.68 | 7.96 | [6.94, 8.99] |
| Mens E-Mail | newbie | 0 | 10621 | 10611 | 21.16 | 13.37 | 7.78 | [6.77, 8.79] |
| Mens E-Mail | newbie | 1 | 10686 | 10695 | 15.41 | 7.88 | 7.53 | [6.68, 8.38] |
| Mens E-Mail | channel | Multichannel | 2577 | 2606 | 21.15 | 12.85 | 8.29 | [6.26, 10.33] |
| Mens E-Mail | channel | Phone | 9240 | 9327 | 16.28 | 8.72 | 7.56 | [6.61, 8.51] |
| Mens E-Mail | channel | Web | 9490 | 9373 | 19.44 | 11.89 | 7.56 | [6.53, 8.59] |
| Mens E-Mail | womens | 0 | 9558 | 9638 | 16.90 | 9.98 | 6.92 | [5.96, 7.88] |
| Mens E-Mail | womens | 1 | 11749 | 11668 | 19.40 | 11.14 | 8.26 | [7.34, 9.17] |
| Womens E-Mail | recency_band | 1-4 months | 9157 | 9159 | 17.44 | 13.29 | 4.15 | [3.11, 5.20] |
| Womens E-Mail | recency_band | 5-8 months | 5598 | 5618 | 14.63 | 9.93 | 4.70 | [3.49, 5.91] |
| Womens E-Mail | recency_band | 9-12 months | 6632 | 6529 | 12.39 | 7.46 | 4.94 | [3.92, 5.95] |
| Womens E-Mail | history_segment | 1) $0 - $100 | 7634 | 7612 | 13.16 | 8.49 | 4.68 | [3.69, 5.66] |
| Womens E-Mail | history_segment | 2) $100 - $200 | 4727 | 4836 | 13.35 | 9.10 | 4.25 | [2.99, 5.51] |
| Womens E-Mail | history_segment | 3) $200 - $350 | 4155 | 4044 | 16.25 | 12.64 | 3.61 | [2.09, 5.13] |
| Womens E-Mail | history_segment | 4) $350 - $500 | 2188 | 2124 | 19.06 | 15.02 | 4.04 | [1.80, 6.28] |
| Womens E-Mail | history_segment | 5) $500 - $750 | 1662 | 1652 | 17.57 | 10.96 | 6.61 | [4.24, 8.98] |
| Womens E-Mail | history_segment | 6) $750 - $1,000 | 593 | 622 | 20.91 | 15.43 | 5.48 | [1.14, 9.81] |
| Womens E-Mail | history_segment | 7) $1,000 + | 428 | 416 | 21.96 | 16.59 | 5.38 | [0.06, 10.69] |
| Womens E-Mail | zip_code | Rural | 3181 | 3139 | 18.26 | 15.36 | 2.91 | [1.07, 4.75] |
| Womens E-Mail | zip_code | Surburban | 9650 | 9625 | 14.79 | 9.90 | 4.89 | [3.96, 5.81] |
| Womens E-Mail | zip_code | Urban | 8556 | 8542 | 14.38 | 9.68 | 4.69 | [3.72, 5.67] |
| Womens E-Mail | newbie | 0 | 10624 | 10611 | 17.39 | 13.37 | 4.01 | [3.04, 4.98] |
| Womens E-Mail | newbie | 1 | 10763 | 10695 | 12.92 | 7.88 | 5.04 | [4.23, 5.86] |
| Womens E-Mail | channel | Multichannel | 2579 | 2606 | 17.56 | 12.85 | 4.71 | [2.76, 6.66] |
| Womens E-Mail | channel | Phone | 9454 | 9327 | 13.18 | 8.72 | 4.46 | [3.57, 5.35] |
| Womens E-Mail | channel | Web | 9354 | 9373 | 16.45 | 11.89 | 4.57 | [3.57, 5.56] |
| Womens E-Mail | mens | 0 | 9647 | 9519 | 16.98 | 9.58 | 7.40 | [6.44, 8.35] |
| Womens E-Mail | mens | 1 | 11740 | 11787 | 13.63 | 11.45 | 2.18 | [1.33, 3.02] |

Check: in every model the treat coefficient equals the raw difference in means in the reference level and N equals the two-arm sample (asserted).

Figure: results/06_heterogeneity_exploratory_forest.png
