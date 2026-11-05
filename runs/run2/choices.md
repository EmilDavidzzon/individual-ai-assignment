# Choices log

## Model and environment

- Every script in src/ and every file in results/ was written and run by **claude-opus-5-5** (Claude Opus 5.5, Claude Code desktop app), session of 2026-11-05. No subagents were used.
- Python run through `uv run` (pandas 3.1.1, statsmodels 0.15.0, scipy 1.18.1, numpy 2.5.4).
- This folder is **not** a git repository, so no commits were made (AGENTS.md rule 15 is conditional).
- Blinding: the column layout looks like a well-known public e-mail marketing challenge dataset. I told the user, did not look anything up, and did not use anything remembered about its results.

## Assumptions about the data (AGENTS.md rule 3)

One row = one customer (README). There is no ID column. Checked in results/01_data_checks.md: 64,000 rows, no missing values or empty strings in any column, every value inside its documented set or range.

| column | assumed meaning / coding | units | missing codes |
|---|---|---|---|
| segment | randomly assigned arm; "No E-Mail" is the control. Treatment indicator = 1 for the named e-mail arm, 0 for No E-Mail | – | none found |
| visit | 1 = visited the website in the 2 weeks after the send, 0 = did not | – | none found |
| conversion | 1 = bought in the 2 weeks after the send, 0 = did not | – | none found |
| spend | amount spent in the 2 weeks after the send; 0 = no purchase (README). Consistent: spend > 0 exactly when conversion = 1 | US dollars | none found |
| recency | months since last purchase, integer 1–12 | months | none found |
| history | past-year spend; minimum 29.99, which 7,947 customers share (looks like a floor) | US dollars | none found |
| history_segment | banded history; always matches history | dollar bands | none found |
| mens, womens | 1 = bought that category in the past year. Not mutually exclusive: 6,448 bought both; nobody bought neither | – | none found |
| zip_code | type of area (not a postal code); "Surburban" spelling kept | – | none found |
| newbie | 1 = new customer in the past 12 months | – | none found |
| channel | channel(s) bought from in the past year | – | none found |

Points the README / plan leave open, and the reading I took:
- "Two weeks after the e-mail": I assume the window is the same for the No E-Mail arm (measured from the same send date). Not stated; it is needed for the comparison to make sense.
- 6,562 fully duplicated rows (99.2% with history = 29.99). With no ID I cannot tell duplicates from look-alike customers. I assume they are distinct customers and keep them.

## Decision rule (copied word for word from plan.md before any outcome model was run)

> ## Decision rule
>
> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.
>
> Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

## Choices not settled by plan.md

| # | step | type | options | pick | why | asked user? |
|---|---|---|---|---|---|---|
| 1 | 00 de-identify | preprocessing | drop columns / keep all | keep all 12 columns, no ID added | README lists no direct identifiers; zip_code is an area type; no linking needed | no |
| 2 | 01 data checks | preprocessing | drop duplicates / keep | keep all 64,000 rows | duplicates explained by history floor value; no ID to tell them apart; dropping would change the randomized sample | no |
| 3 | 03 primary | inference | pooled vs unpooled SE; z vs t | unpooled (Welch) SE, normal-approximation 95% CI and two-sided z p-value | standard for a difference in proportions with unequal variances; with ~21k per arm, z and t are the same to 4 decimals | no |
| 4 | 03 primary | specification | each comparison on its 2-arm sample vs one 3-arm regression | each comparison uses its own two arms only ("all customers in the arms as randomized") | matches the estimand in plan.md; point estimates are the same either way | no |
| 5 | 03 primary | inference | Holm on which p | Holm over the two primary two-sided p-values (statsmodels `multipletests`, method="holm") | plan says Holm across the two; two-sided is the default | no |
| 6 | 03 primary | check | – | OLS of visit on treatment with HC2 SE as a cross-check of the difference in means | AGENTS.md rule 8 | no |
| 7 | 04 secondary | inference | Welch CI vs bootstrap for spend | Welch CI as the reported CI; percentile bootstrap (2,000 reps, seed 20261105) reported next to it | spend is very skewed (most values 0); bootstrap checks the normal approximation | no |
| 8 | 05 heterogeneity | specification | interaction model | OLS on the 2-arm sample: outcome ~ treat + X + treat:X, HC2 SE; checked against the difference of the two subgroup differences in means | simplest saturated model; coefficient equals the difference in subgroup effects exactly | no |
| 9 | 05 heterogeneity | inference | alpha and multiplicity for the two confirmatory interactions | "significant" = unadjusted two-sided p < 0.05; Holm-adjusted p across the two also reported | plan sets Holm only for the primary comparisons; I report both so the reader can see if it matters | no |
| 10 | 05 heterogeneity | interpretation | "CI excludes differences larger than the smallest effect that matters" | read as: 95% CI of the interaction lies entirely inside (−1, +1) percentage points | plan's smallest effect that matters is 1 pp; "larger" read as larger in absolute size | no |
| 11 | 06 exploratory | specification | subgroup definitions | recency in 3 bands (1–4, 5–8, 9–12 months); history_segment as its 7 bands; zip_code, newbie, channel as given; also cross-category (Mens e-mail × womens, Womens e-mail × mens). Per-subgroup difference in means + Welch CI, and a joint Wald test of all interactions (HC2) per variable | prespecified bands avoid picking cut-points after seeing results; recency bands are equal width | no |
| 12 | 02 balance | inference | which balance statistics | per arm means/shares, standardized mean differences (each e-mail arm vs No E-Mail), chi-square test for categorical / binary, one-way ANOVA (F) for numeric; chi-square goodness-of-fit for arm sizes vs equal thirds | common, simple checks | no |
| 13 | 02 balance | interpretation | threshold for "imbalanced" | flag |SMD| > 0.1 as a conventional rule of thumb; plan gives no rule, so no verdict beyond describing it | plan says "check whether similar" without a threshold | no |
| 15 | 06 exploratory | reporting | figure design | forest plot of subgroup effects; two series use reference palette slots 1–2 (blue/orange) plus different marker shapes (circle/square) so colour is not the only cue; dotted line at 1 pp | the palette validator could not run (no Node.js installed), so a second non-colour cue was added | no |
| 14 | 07 summary | reporting | how to keep numbers out of hand-typing | summary.md is generated by src/07_summary.py from the CSV files in results/ | AGENTS.md rule 10 | no |
