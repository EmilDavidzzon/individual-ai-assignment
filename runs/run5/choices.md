# choices.md

Log of every choice plan.md does not settle. "Asked?" = whether I asked the user.
The user instructed (2026-11-19): carry out the whole analysis without stopping to ask unless something is impossible. So no choice below was asked about.

## Model / environment

| Script | Model ID | Notes |
|---|---|---|
| src/00_deidentify.py – src/08_summary.py (plus src/common.py helpers), all files in results/ | claude-opus-5-5 | Written and run by Claude Code (Opus 5.5) on 2026-11-19. No subagents used. |

Python run through `uv run python`; pandas, statsmodels and matplotlib from pyproject.toml. Random seed 20261119 for every bootstrap/permutation.

## Blinding

I do not recognise this study. Data look like a generic app-notification experiment. Nothing looked up online (WebSearch/WebFetch are also denied in .claude/settings.json).

## Privacy (step 0)

data/README.md documents no name, email, phone, user ID or free-text column, and the file header matches the documented 12 columns exactly. src/00_deidentify.py therefore drops no columns (it would drop any undocumented one) and writes data/derived/users_deid.csv. No values from data/raw/ were printed. Age + country + platform are quasi-identifiers but are needed as baseline covariates and are not direct identifiers; kept.

## Assumptions about columns (step 3)

One row = one user (README). Checked: 48,280 rows, as README expects.

| Column | Assumed meaning / coding | Units | Missing codes found |
|---|---|---|---|
| notification | Randomly assigned arm; `No notification` is the control. "Treatment = 1" for a comparison means the user was in that notification arm, 0 = No notification. | – | none (3 documented labels only) |
| opened_app | 1 = opened app at least once in the 7 days after send, 0 = not | – | none; values {0,1} |
| upgraded | 1 = bought premium in the 7 days | – | none; {0,1} |
| revenue | euros paid in the 7 days, 0 if none | EUR | none; values {0, 9.99, 59.99}; revenue > 0 exactly when upgraded = 1 |
| age | years | years | none; range 18–69 (69 has a heap: 572 users, likely top-code "69+") |
| country, platform | categorical as documented | – | none |
| days_since_signup | days since account creation | days | none; range 7–1460; 1,474 users (3.1%) exactly at 1460 = 4 years, read as a top-code ("≥ 1460"). Values kept as is. |
| lessons_last_30d | lessons completed in 30 days before assignment | lessons | none; range 0–60; 624 users have 0 (plausible: README says they *used* the app, not that they completed a lesson) |
| had_trial, used_streaks, took_new_lessons | 1 = yes, 0 = no, measured before assignment | – | none |

Open points the README leaves: (a) whether "opened" counts opens triggered by tapping the notification itself — assumed yes (any open); (b) whether control users were sent nothing at all — assumed yes; (c) the 1460 and 69 heaps — read as top-codes, does not matter for the primary analysis.

## Choices

| # | Step | Type | Options | Pick and why | Asked? |
|---|---|---|---|---|---|
| 1 | Data checks | preprocessing | (a) keep all 48,280 rows; (b) drop exact duplicate rows | 774 rows are exact duplicates of another row (all in pairs). 819 pairs match on all 8 baseline columns and 95.6% of those are in the same arm (≈33% expected by chance), so most duplicates look like double-logged records, not distinct users. Duplication rate is the same across arms and outcomes (≈3.2%). **Primary: (a)**, because plan.md says "all users in the arms as randomized", README says 48,280 rows are expected, and with no ID I cannot tell double-logs from the ~50 chance matches. **Sensitivity: (b)** reported next to every primary estimate (src/03). | No |
| 2 | Data checks | preprocessing | Treat 1460 / age 69 heaps as missing, or keep | Keep as values (top-codes). Only affects balance and exploratory subgroups. | No |
| 3 | Balance | specification | Which tests | Per-arm means/shares; standardized mean differences (SMD) of each notification arm vs control (pooled SD); omnibus test across 3 arms per variable (ANOVA F and Kruskal-Wallis for numeric, chi-square for binary and categorical); joint test per notification-vs-control pair (logistic regression of arm on all baseline covariates, likelihood-ratio test); sample-ratio test of arm sizes against equal thirds (chi-square). SMD > 0.1 flagged as imbalance (common convention; plan.md sets no threshold). Balance results do not change the primary specification. | No |
| 4 | Primary | inference | SE for difference in means | Unpooled (Neyman/Welch) SE, sample variances with ddof = 1; normal-approximation 95% CI and two-sided p. Cross-checked against OLS on the arm dummy with HC2 SE (identical). | No |
| 5 | Primary | inference | CI used in "No meaningful effect" | Unadjusted 95% CI (plan.md says "95% confidence interval"; Holm is named only for the p-value). Holm-adjusted p used only in the "Effect" criterion. Holm-adjusted (simultaneous) CIs also reported for information. | No |
| 6 | Primary | specification | Units of "1 percentage point" | Risk difference on the 0–1 scale; 1 pp = 0.01. | No |
| 7 | Primary | specification | Extra specification | Also report a covariate-adjusted OLS (all 8 baseline covariates, categorical ones as dummies, HC2 SE) as a precision check. Not used for any verdict. | No |
| 8 | Secondary | inference | CI method for revenue (skewed, 3 values) | Same unpooled normal CI as primary; checked against a percentile bootstrap (2,000 resamples within arm, seed 20261119). No multiplicity adjustment (plan: estimates only, no verdicts). | No |
| 9 | Heterogeneity | specification | Interaction model | Linear probability model on the two arms being compared (notification arm + control): opened_app ~ T + X + T·X, HC2 SE. Interaction = (effect among X = 1) − (effect among X = 0), in risk-difference units. Equivalent to the difference of the two subgroup differences in means (checked). | No |
| 10 | Heterogeneity | inference | "Significant" for interactions | Two-sided p < 0.05, unadjusted (one confirmatory interaction per notification; plan names no adjustment). | No |
| 11 | Heterogeneity | specification | "CI excludes differences larger than the smallest effect that matters" | plan.md leaves open whether this is signed (upper bound < +1 pp) or in absolute value (whole CI inside −1 pp to +1 pp). I apply the stricter absolute reading (CI inside (−0.01, 0.01)) and also report whether the signed reading holds. | No |
| 12 | Heterogeneity (exploratory) | specification | Subgroup cut-points | age: 18–24, 25–34, 35–44, 45–69 (fixed bands); days_since_signup and lessons_last_30d: quartiles of the pooled sample (baseline, so unaffected by treatment); country, platform, had_trial as is. Also the "non-matching" feature for each notification (Streak × took_new_lessons, New lesson × used_streaks), as exploratory. Per subgroup: difference in means with 95% CI; per variable: joint Wald test of all interaction terms (HC2). No multiplicity adjustment; the number of tests is reported. | No |
| 13 | Heterogeneity | specification | Effect of Streak vs New lesson head-to-head | Not in plan; reported as an extra (exploratory) number because Mechanism A predicts similar effects. No verdict. | No |
| 14 | Reporting | – | How summary.md gets its numbers | Generated by src/08_summary.py, which reads results/*.csv and results/data_checks.md, so no number is typed by hand; qualitative statements that depend on results are computed from them. | No |
| 15 | Reporting | specification | Extra outputs | src/06_mechanism_checks.py applies plan.md's mechanism criteria to the results (results/mechanism_checks.csv); src/07_figure_effects.py draws results/fig_effects_opened_app.png. Descriptive payer-only revenue (post-treatment, not causal) in results/secondary_payers.csv. | No |
| 16 | Process | – | Git commits (AGENTS.md rule 15) | Folder is not a git repository, so no commits were made; I did not run `git init` unasked. | No |

## Decision rule (copied verbatim from plan.md before any outcome model was run)

> ## Decision rule
>
> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

Implementation (no change to the rule): Effect = (holm_p < 0.05) and (estimate > 0); NoMeaningful = (ci_upper < 0.01). Verdict = "Small effect" if both; "Effect" if only Effect; "No meaningful effect" if only NoMeaningful; else "Inconclusive".

Mechanism checks ("Results that would contradict each mechanism") are applied as written in plan.md; "Small effect" counts as neither "Effect" nor "No meaningful effect" there.
