# EXPLORATORY heterogeneity: other subgroups (visit)

**EXPLORATORY.** plan.md: "Any other subgroup (recency, history, zip_code, newbie, channel) is exploratory and must be labelled exploratory." Nothing here is confirmatory; no verdicts, no ranking.

- Made by: `src/06_heterogeneity_exploratory.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv`, columns `segment`, `visit`, `mens`, `womens`, `recency`, `history_segment`, `zip_code`, `newbie`, `channel`.
- Sample: all 64,000 customers as randomized; no rows dropped. Each analysis uses one e-mail arm plus No E-Mail.
- Outcome: `visit`. Effect = visit rate in the e-mail arm minus No E-Mail, within the subgroup (percentage points). Per-level 95% CIs are **unadjusted**.
- Levels are the data's own: `recency` 12 values, `history_segment` 7 bands (used for `history`), `zip_code` 3, `newbie` 2, `channel` 3; plus the e-mail's *other* category (Mens E-Mail × `womens`, Womens E-Mail × `mens`).
- Overall effects (all customers in the two arms), recomputed here and checked against results/primary_visit.md: Mens E-Mail 7.659 pp; Womens E-Mail 4.523 pp.

## 1. EXPLORATORY omnibus heterogeneity tests

OLS `visit ~ T * C(level)` within the e-mail arm and No E-Mail, HC2 SE; Wald F-test that all T × level interactions are 0. Holm adjustment is across all 12 exploratory omnibus tests in this table.

| Comparison | Variable | Levels | F | df | p (unadjusted) | Holm-adjusted p (across all 12 exploratory omnibus tests) | N |
|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | `recency` | 12 | 1.036 | 11, 42,589 | 0.4110 | 1.0000 | 42,613 |
| Mens E-Mail vs No E-Mail | `history_segment` | 7 | 1.588 | 6, 42,599 | 0.1460 | 1.0000 | 42,613 |
| Mens E-Mail vs No E-Mail | `zip_code` | 3 | 0.327 | 2, 42,607 | 0.7207 | 1.0000 | 42,613 |
| Mens E-Mail vs No E-Mail | `newbie` | 2 | 0.140 | 1, 42,609 | 0.7082 | 1.0000 | 42,613 |
| Mens E-Mail vs No E-Mail | `channel` | 3 | 0.224 | 2, 42,607 | 0.7989 | 1.0000 | 42,613 |
| Mens E-Mail vs No E-Mail | `womens` | 2 | 3.921 | 1, 42,609 | 0.0477 | 0.5245 | 42,613 |
| Womens E-Mail vs No E-Mail | `recency` | 12 | 1.040 | 11, 42,669 | 0.4070 | 1.0000 | 42,693 |
| Womens E-Mail vs No E-Mail | `history_segment` | 7 | 0.852 | 6, 42,679 | 0.5299 | 1.0000 | 42,693 |
| Womens E-Mail vs No E-Mail | `zip_code` | 3 | 1.815 | 2, 42,687 | 0.1628 | 1.0000 | 42,693 |
| Womens E-Mail vs No E-Mail | `newbie` | 2 | 2.542 | 1, 42,689 | 0.1108 | 1.0000 | 42,693 |
| Womens E-Mail vs No E-Mail | `channel` | 3 | 0.030 | 2, 42,687 | 0.9705 | 1.0000 | 42,693 |
| Womens E-Mail vs No E-Mail | `mens` | 2 | 64.424 | 1, 42,689 | <0.0001 | <0.0001 | 42,693 |

Omnibus tests: 12. With unadjusted p < 0.05: 2. With Holm-adjusted p < 0.05: 1. EXPLORATORY: these counts are not verdicts.

## 2. EXPLORATORY effects within each subgroup level

N per arm on every row; CIs unadjusted. Check (AGENTS.md rule 8): for every row the script asserts that the model's level effect (T + T × level) equals the raw within-level difference, and that each model's N equals the two arms' N.

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `recency`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `history_segment`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `zip_code`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `newbie`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `channel`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Mens E-Mail vs No E-Mail, by `womens`

| Level | N Mens E-Mail | Visit rate Mens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `recency`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `history_segment`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `zip_code`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `newbie`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `channel`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

### EXPLORATORY — Womens E-Mail vs No E-Mail, by `mens`

| Level | N Womens E-Mail | Visit rate Womens E-Mail | N No E-Mail | Visit rate No E-Mail | Effect | SE | 95% CI (unadjusted) | N |
|---|---|---|---|---|---|---|---|---|

