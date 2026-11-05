# Visit rate by arm with 95% confidence intervals

- Made by: `src/07_figures.py` (model `claude-opus-5-5`), run on 2026-11-05
- Sample: all 64,000 customers as randomized; no rows dropped. Columns read: `segment`, `visit` (plus `mens`, `womens` for the interaction figure).
- CI: rate ± 1.959964 × SD / sqrt(N), sample SD (normal approximation). Numbers behind `results/fig_visit_by_arm.png`.

| Arm | N | Visits | Visit rate | 95% CI |
|---|---|---|---|---|
| Mens E-Mail | 21,307 | 3,894 | 18.28% | [17.76%, 18.79%] |
| Womens E-Mail | 21,387 | 3,238 | 15.14% | [14.66%, 15.62%] |
| No E-Mail | 21,306 | 2,262 | 10.62% | [10.20%, 11.03%] |
