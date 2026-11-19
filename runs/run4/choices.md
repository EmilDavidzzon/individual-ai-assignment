# choices.md

Model behind every script and result in this folder: **claude-opus-5-5** (Claude Code, desktop app). No subagents were used.
Session date: 2026-11-19. Software: Python 3.13 via uv; pandas 3.1.1, statsmodels 0.15.0, scipy 1.18.1, numpy 2.5.4, matplotlib 3.11.2.
Not a git repository, so no commits were made (AGENTS.md rule 15 applies only to a repository).

## Blinding note

The design (three arms, two genre-specific mailings vs none; visit / purchase / spend over two weeks; recency, past-year spend band, area type, new-customer flag, channel) closely resembles a well-known public e-mail marketing test dataset. I did not look anything up, and I did not use anything I may remember about that dataset's results. All numbers come from the files in this folder.

## Assumptions about the data (AGENTS.md rule 3)

One row = one customer (README). There is no ID column.

| Column | Assumed meaning and coding | Units | Missing codes | Open points / reading taken |
|---|---|---|---|---|
| newsletter | Arm the customer was **randomly assigned** to. Indicators: `fiction` = 1 if `Fiction newsletter`, `nonfiction` = 1 if `Non-fiction newsletter`; `No newsletter` is the control. | – | none found | "Treatment = 1" means *assigned* to that newsletter (intention to treat). Whether it was delivered or opened is not in the data. |
| site_visit | 1 = visited the website in the two weeks after the send, 0 = did not | – | none found | For the control arm I assume the same calendar window. |
| purchase | 1 = bought something in the two weeks after the send | – | none found | Every purchaser has site_visit = 1 (498 of 498). README says "bought something" (stores + webshop) but the data look like online purchases, or purchases tracked through the site. I analyse the column as given. |
| spend | Amount spent in the two weeks; 0 if no purchase | SEK | none found | spend > 0 exactly when purchase = 1 (consistent). Largest value 4,990 occurs 8 times and smallest positive 299.9 occurs 118 times: maybe a cap and a minimum, not documented. Analysed as is. |
| area | City / Town / Countryside | – | none | – |
| channel | Store / Online / Both, past-year purchase channel | – | none | – |
| new_customer | 1 = new customer in the past twelve months | – | none | – |
| months_since_purchase | Months since last purchase, integers 1–12 | months | none | – |
| spend_past_year | Past-year spend | SEK | none | 6,976 rows (12.5%) sit at exactly 299.9, the minimum. Looks like a floor (bottom-coding), not documented. Used as is in the balance table. The exploratory subgroup uses the README band. |
| spend_past_year_band | 7 ordered bands, 1) 0–1,000 kr … 7) 10,000 kr + | SEK bands | none | Matches spend_past_year in every row (band min/max checked). |
| bought_fiction / bought_nonfiction | 1 = bought that genre in the past year | – | none | Every customer has at least one of the two (no row with both 0). 5,667 have both. |

Missing values: no blank cells, no "NA" text, no non-numeric entries in numeric columns, and every categorical value is one of the documented ones (checked in src/01_clean.py). So no row is dropped for missingness.

## Choices log

| # | Step | Type | Options | Pick and why | Asked? |
|---|---|---|---|---|---|
| 1 | De-identification | preprocessing | drop columns / keep | README and column names show no names, emails, phones, IDs or free text, so nothing is dropped. No linking code needed (one table). | no |
| 2 | Duplicates | preprocessing | drop exact duplicate rows / keep | **Keep.** 5,667 rows exactly duplicate an earlier row. 5,638 of them have spend_past_year at the 299.9 floor, where all other columns are coarse, so identical rows are expected by chance. The other 29 are pairs with no outcome events. README says one row = one customer and there is no ID, so dropping them would remove real customers. | no |
| 3 | Primary SE / CI | inference | pooled-variance t / unequal-variance (Neyman) with normal critical value / permutation | **Unequal-variance (Neyman) SE, normal 95% CI and two-sided z p-value.** This is the standard for a difference in means under randomization; with ~18,600 per arm, t and z are the same to many decimals. Cross-checked against OLS with HC2 SE on the same two-arm sample, which gives the same numbers. | no |
| 4 | Decision rule "upper bound of the 95% CI" | inference | unadjusted 95% CI / Holm-adjusted CI | **Unadjusted 95% CI**, because plan.md says "the 95% confidence interval" and applies Holm only to the p-value. | no |
| 5 | Primary sample | specification | each comparison on its two arms only / all three arms in one regression | **Two arms per comparison** (newsletter arm + No newsletter). The point estimate is the same either way. The Neyman SE uses only the two arms. | no |
| 6 | Covariate-adjusted sensitivity estimate | specification | none / Lin (2013) fully interacted OLS with HC2 | **Added as a labelled sensitivity check only (no verdict).** Covariates: area, channel, new_customer, months_since_purchase (categorical), spend_past_year_band, bought_fiction, bought_nonfiction, all centred and interacted with treatment. It checks whether the result is robust to precision adjustment. The primary estimate stays the unadjusted difference in means. | no |
| 7 | Balance checks | specification | which statistics | Per baseline variable: mean or share by arm; standardised mean difference (SMD) of each newsletter arm vs control; chi-square test across the three arms (categorical / binary) or one-way ANOVA (continuous). Plus arm-size check against equal thirds (chi-square goodness of fit) and a joint test per comparison: OLS of the arm indicator on all baseline covariates, with an HC2 Wald test that all slopes are 0. No threshold is set in plan.md, so I report numbers only; I use \|SMD\| > 0.1 only as a descriptive flag. | no |
| 8 | Secondary outcomes | inference | same estimator as primary; + bootstrap for spend | Same Neyman difference in means, 95% CI and unadjusted p-value. Spend is heavily skewed (0.9% non-zero), so I add a percentile bootstrap CI (5,000 resamples, seed 20261119) as a check. No Holm (plan asks only for estimates and CIs). No verdicts. | no |
| 9 | Confirmatory interaction model | specification | two-arm saturated LPM / full-sample model | Two arms (newsletter + control). `site_visit ~ T + G + T:G`, where G = bought_fiction (Fiction comparison) or bought_nonfiction (Non-fiction comparison), with HC2 SE. The interaction equals (effect when G=1) − (effect when G=0). Cross-checked against the hand-computed difference of subgroup differences in means. | no |
| 10 | "Significant" for the interaction (Against B) | inference | p < 0.05 unadjusted / Holm across the two interactions | plan.md does not say. **Main reading: unadjusted two-sided p < 0.05** (Holm is specified only for the primary comparisons). Holm-adjusted p is also reported, and I say whether the reading changes the conclusion. | no |
| 11 | "CI excludes differences larger than the smallest effect that matters" (Against B) | inference | upper 95% bound < +1 pp / whole CI inside (−1, +1) pp | **Main reading: upper bound < +1 pp.** That is literally "larger than" 1 pp, in the direction Mechanism B predicts; large negative interactions are covered by plan.md's separate negative-interaction clause. I also report the two-sided reading. | no |
| 12 | Exploratory subgroups | specification | binning | All on site_visit, each newsletter vs control, labelled exploratory. area (3), channel (3), new_customer (2), months_since_purchase binned 1–3 / 4–6 / 7–9 / 10–12 (12 single months would be very noisy), spend_past_year_band (7 README bands). Also cross-genre: Fiction × bought_nonfiction and Non-fiction × bought_fiction, plus a 3-level genre history (fiction only / non-fiction only / both) for each arm. For each: subgroup effects with 95% CI and a joint HC2 Wald test that the effect is equal across levels. Holm across the exploratory family is reported for reference. | no |
| 13 | Random seeds | inference | – | Bootstrap seed 20261119 (numpy default_rng). No other randomness. | no |

## Decision rule (copied verbatim from plan.md before any outcome model was run)

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

Mechanism-contradiction rules, also copied verbatim from plan.md:

> - Against A: one newsletter arm meets "Effect" while the other meets "No meaningful effect".
> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
> - Against C: either primary comparison meets "Effect".
> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
> - A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.

## Later choices (reporting)

| # | Step | Type | Options | Pick and why | Asked? |
|---|---|---|---|---|---|
| 14 | Shared code | preprocessing | copy helpers into each script / one helper module | `src/stats_helpers.py` (not numbered; it is imported, never run). It holds the difference in means, Holm and HC2-OLS helpers, so every script uses the same estimator. | no |
| 15 | Figure | reporting | – | One figure (src/07_figure.py): the primary effects plus the confirmatory subgroup effects, with 95% CIs and the 1 pp line. Colours are slots 1–2 of the validated default palette. | no |
| 16 | Summary | reporting | hand-written numbers / generated | `results/summary.md` is generated by `src/08_summary.py`, which reads every number from `results/` files (AGENTS.md rule 10). | no |
| 17 | Arm-vs-arm comparison | specification | test Fiction vs Non-fiction / not | **Not tested.** plan.md does not ask for it. It is mentioned only as a point of uncertainty. | no |

## Run order

`uv run python src/00_deidentify.py` → `01_clean.py` → `02_balance.py` → `03_primary.py` → `04_secondary.py` → `05_heterogeneity_confirmatory.py` → `06_heterogeneity_exploratory.py` → `07_figure.py` → `08_summary.py`. All scripts and results: model claude-opus-5-5.
