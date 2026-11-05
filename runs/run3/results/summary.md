# Summary: effect of the Men's and Women's marketing e-mails on website visits, purchases and spending

*Written for a reader who has not seen the project. Every number below is read from a file in `results/` by `src/06_summary.py`; the script that produced each number is named next to it. Everything was run with model claude-sonnet-5-5.*

## 1. What was asked and how the data were produced

A retailer randomly assigned 64,000 customers, in roughly equal thirds, to one of three arms: a Men's e-mail, a Women's e-mail, or no e-mail. Outcomes were recorded for the two weeks after sending: whether the customer visited the website (`visit`, the primary outcome), whether they bought (`conversion`) and how much they spent (`spend`, 0 for non-buyers). The plan (plan.md) asks: does each e-mail change these outcomes versus No E-Mail, and is the effect larger when the e-mail's category matches what the customer bought before (`mens`, `womens`)?

Each customer is one row; there is no customer ID and no identifying column, so nothing had to be dropped or recoded for privacy (`src/00_deidentify.py`). Analyses use the arm each customer was **assigned** to. The data say nothing about whether the e-mail was delivered or opened, so every effect below is the effect of *being assigned* to receive the e-mail.

## 2. Headline results

- **Both e-mails raised website visits.** Men's e-mail: +7.66 percentage points (pp) vs No E-Mail (95% CI 7.00 to 8.32; visit rate 18.3% vs 10.6%). Women's e-mail: +4.52 pp (95% CI 3.89 to 5.16; 15.1% vs 10.6%). Under the plan's decision rule the verdicts are "Effect" (Men's) and "Effect" (Women's) (section 5).
- **The Men's e-mail raised visits more than the Women's e-mail** (additional comparison, not in the plan: 3.14 pp, 95% CI 2.43 to 3.84).
- **Purchases and spending were also higher**, but they are rare events, so those estimates are noisier: only 578 of 64,000 customers bought at all (section 6).
- **The Women's e-mail effect differs by past purchases; for the Men's e-mail the data cannot tell.** The Women's e-mail raised visits by 7.31 pp among customers who had bought women's items and by 1.11 pp among those who had not (interaction 6.20 pp, p <0.0001). For the Men's e-mail the effect was 8.16 pp among men's buyers and 7.06 pp among non-buyers (interaction 1.10 pp, 95% CI -0.23 to 2.42, p 0.1039): too imprecise to tell a 0 difference from a difference of more than 1 pp (section 7).
- **The arms look balanced** (joint test p = 0.89; section 4), which is what randomization should give.

## 3. Assumptions about the data (choices.md has the full list)

- One row = one customer. `segment` is the randomized arm (reference: No E-Mail). `visit`, `conversion` = 1 if yes; `spend` in US dollars, 0 if no purchase. `mens`/`womens` = 1 if the customer bought that category in the past year (README).
- Missing values: README documents none; I found 0 missing cells and no impossible values (`src/01_data_checks.py` -> `results/01_data_checks.txt`). Spend and conversion agree on all rows (inconsistent rows: 0); purchasers without a recorded visit: 0.
- `mens` and `womens` are not mutually exclusive: 6,448 customers bought both and 0 bought neither. So "did not buy men's" means "bought only women's", and vice versa.
- No rows were dropped anywhere: N = 64,000 in every analysis file. 6,562 rows are exact duplicates of another row; with no ID and only coarse columns this is expected and I kept them.

## 4. Balance (script `src/02_balance.py`; table in `results/02_balance_table.csv`)

Sample: all customers, N = 64,000 (arms: Mens 21,307, Womens 21,387, No E-Mail 21,306). Across the 8 baseline variables (recency, history, mens, womens, newbie, zip_code, channel, history_segment), 0 had an unadjusted omnibus p < 0.05 (smallest p = 0.36). The largest standardized difference between an e-mail arm and No E-Mail on any variable or category was 0.016. A joint multinomial-logit test of arm on all baselines gave LR chi2(18) = 11.1, p = 0.89. Nothing suggests the randomization failed; with this many tests a stray p < 0.05 would not have been alarming either.

## 5. Primary analysis: effect on `visit` (script `src/03_primary.py`; `results/03_primary.txt`, `.csv`)

Estimator (plan.md): difference in visit rate between an e-mail arm and No E-Mail, all customers in the two arms as randomized, with a 95% CI (unpooled standard error). Holm adjustment across the two comparisons. I checked each estimate against a plain calculation of the two raw arm means and against OLS; they agree exactly.

Decision rule, quoted word for word from plan.md:

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

| Comparison | N (e-mail arm / No E-Mail) | Visit rate (e-mail / none) | Difference (pp) | 95% CI (pp) | p (unadj.) | Holm p | "Effect"? | "No meaningful effect"? | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | 21,307 / 21,306 | 18.28% / 10.62% | 7.659 | 6.995 to 8.323 | <0.0001 | <0.0001 | True | False (upper bound 8.32 pp vs 1 pp) | **Effect** |
| Womens E-Mail vs No E-Mail | 21,387 / 21,306 | 15.14% / 10.62% | 4.523 | 3.889 to 5.157 | <0.0001 | <0.0001 | True | False (upper bound 5.16 pp vs 1 pp) | **Effect** |

Applying the rule as written: for both comparisons the Holm-adjusted p is far below 0.05 and the estimate is above 0, so "Effect" holds. The upper CI bounds (8.32 and 5.16 pp) are above 1 pp, so "No meaningful effect" does not hold, and neither is "Small effect". Verdicts: Men's e-mail = **Effect**; Women's e-mail = **Effect**.

Other specifications (reported, not primary; same samples): covariate-adjusted OLS gives 7.61 pp (Men's, CI 6.95 to 8.26) and 4.54 pp (Women's, CI 3.92 to 5.17); logit average marginal effects give 7.66 and 4.52 pp. None changes the picture.

### What the primary results say about the three mechanisms (plan.md's own contradiction rules)

- **A (reminder, similar effect from both e-mails).** Plan's rule: contradicted if one arm meets "Effect" while the other meets "No meaningful effect". Result: both arms meet "Effect", neither meets "No meaningful effect", so A is **not contradicted by the plan's rule**. The plan's rule does not test whether the two effects are equal. Separately, I computed the Men's-minus-Women's visit difference, 3.14 pp (95% CI 2.43 to 3.84); "similar amounts" is a stretch if a 3-point gap matters, but I have no rule for that and give no verdict.
- **C (no net effect).** Contradicted if either primary comparison meets "Effect": both do, so **C is contradicted** for the two-week visit outcome.
- **B (relevance)**: see section 7.

## 6. Secondary outcomes (script `src/04_secondary.py`; `results/04_secondary.txt`, `.csv`). Estimates only, no verdicts

Same estimator (difference in means, unpooled 95% CI) on all customers in the two arms compared. `spend` counts non-buyers as 0.

| Outcome | Comparison | N (arm / ref) | Mean (arm / ref) | Difference | 95% CI | p (unadj.) |
|---|---|---|---|---|---|---|
| conversion | Mens E-Mail vs No E-Mail | 21,307 / 21,306 | 1.253% / 0.573% | 0.681 pp | 0.500 to 0.861 pp | <0.0001 |
| conversion | Womens E-Mail vs No E-Mail | 21,387 / 21,306 | 0.884% / 0.573% | 0.311 pp | 0.150 to 0.472 pp | 0.00016 |
| spend | Mens E-Mail vs No E-Mail | 21,307 / 21,306 | $1.423 / $0.653 | $0.770 | $0.485 to $1.055 | <0.0001 |
| spend | Womens E-Mail vs No E-Mail | 21,387 / 21,306 | $1.077 / $0.653 | $0.424 | $0.169 to $0.680 | 0.0011 |

Purchases are rare (578 buyers in all), so the spend estimates rest on few people and the normal-approximation intervals are approximate (spend is very skewed). The direction matches the visit results: both e-mails are associated with more purchases and more spend per customer than No E-Mail.

## 7. Heterogeneity

### Confirmatory (planned): e-mail x matching past purchase, outcome `visit` (script `src/05_heterogeneity.py`; `results/05_confirmatory.txt`, `.csv`)

Model: linear probability (OLS, robust SEs) of `visit` on arm x past-purchase indicator, within the e-mail arm plus No E-Mail. The interaction is the effect among past buyers of the category minus the effect among non-buyers. Checked against the raw subgroup differences: identical.

| E-mail x flag | N (two arms) | Effect if flag = 0 (pp) | Effect if flag = 1 (pp) | Interaction (pp) | 95% CI (pp) | p | Counts against B (plan's rule)? |
|---|---|---|---|---|---|---|---|
| Mens E-Mail x mens | 42,613 | 7.06 (N 9,568 / 9,519) | 8.16 (N 11,739 / 11,787) | 1.10 | -0.23 to 2.42 | 0.1039 | False |
| Womens E-Mail x womens | 42,693 | 1.11 (N 9,622 / 9,638) | 7.31 (N 11,765 / 11,668) | 6.20 | 4.95 to 7.46 | <0.0001 | False |

Plan's rule for "against B": the interaction is not significant **and** its CI excludes differences larger than the smallest effect that matters; or a significant negative interaction. The plan does not define the smallest effect that matters for an interaction; I used 1 pp, the plan's break-even visit lift (my reading, logged as choice 10).

- **Women's e-mail:** the interaction is large and significant (Holm p <0.0001) and positive; the effect among customers who had not bought women's items is small but still above 0 (1.11 pp). This pattern is what mechanism B predicts, and the plan's rule does not count against B.
- **Men's e-mail:** the interaction (1.10 pp) is not significant at 0.05, but its CI (-0.23 to 2.42 pp) does **not** exclude differences larger than 1 pp, so the plan's rule does not count against B either. The plan's rules therefore give no verdict on B for the Men's e-mail: the interval is compatible both with no difference and with a difference of up to 2.42 pp. Descriptively, the Men's e-mail raised visits by 7.06 pp even among customers who had not bought men's items, which is not what an effect "concentrated" in matching buyers would look like. The plan has no rule that turns this into a verdict, so I give none. (On the logit scale the same interaction has p = 0.98, i.e. the *relative* effect is almost identical in the two groups; the 'difference in pp' reading is sensitive to the scale, one reason to be cautious.)

### Exploratory (not planned as confirmatory; no verdicts)

Subgroups: recency (bins 1-3, 4-6, 7-9, 10-12 months), history (<$200, $200-$500, >=$500), zip_code, newbie, channel; each for both e-mails on `visit`. Script `src/05_heterogeneity.py`; full per-subgroup estimates with N and CIs in `results/05_exploratory.txt` and `.csv`. Interaction tests (Wald, robust SE) for 10 arm-by-subgroup combinations:

| E-mail | Subgroup variable (EXPLORATORY) | N (two arms) | Wald chi2 (df) | p (unadj.) | Holm p over the 10 tests |
|---|---|---|---|---|---|
| Mens E-Mail | recency_bin | 42,613 | 3.48 (3) | 0.3236 | 1.0000 |
| Mens E-Mail | history_bin | 42,613 | 7.31 (2) | 0.0259 | 0.2591 |
| Mens E-Mail | zip_code | 42,613 | 0.65 (2) | 0.7207 | 1.0000 |
| Mens E-Mail | newbie_g | 42,613 | 0.14 (1) | 0.7082 | 1.0000 |
| Mens E-Mail | channel | 42,613 | 0.45 (2) | 0.7989 | 1.0000 |
| Womens E-Mail | recency_bin | 42,693 | 2.37 (3) | 0.4989 | 1.0000 |
| Womens E-Mail | history_bin | 42,693 | 4.06 (2) | 0.1312 | 1.0000 |
| Womens E-Mail | zip_code | 42,693 | 3.63 (2) | 0.1627 | 1.0000 |
| Womens E-Mail | newbie_g | 42,693 | 2.54 (1) | 0.1108 | 0.9974 |
| Womens E-Mail | channel | 42,693 | 0.06 (2) | 0.9705 | 1.0000 |

1 of 10 exploratory interaction tests have unadjusted p < 0.05 (Mens E-Mail x history_bin, p = 0.0259); 0 survive Holm adjustment over the 10 tests. With 10 tests, about 0.5 nominal hits would be expected by chance alone if no heterogeneity existed, so a lone nominal hit is weak evidence. Subgroup effects whose 95% CI includes 0 or lies below 0: 0 of 30 subgroup estimates (smallest lower CI bound: 1.07 pp, in Womens E-Mail x zip_code = Rural).

## 8. What the design supports, and what it does not

- **Causal reading of the arm comparisons:** supported by random assignment (README and plan.md state customers were randomized in equal thirds) and by the balance results in section 4. I did not witness the randomization, so "randomized" rests on the README.
- **What is estimated:** the effect of being *assigned* an e-mail on outcomes within two weeks, among customers who had purchased within the previous year. It does not say anything about customers outside that group, nor about effects beyond two weeks (C could still hold over a longer horizon, e.g. if the visits are pulled forward from later).
- **Heterogeneity by `mens`/`womens` etc.:** these are baseline characteristics and were not randomized. The interaction says the effect differs across these groups; it does not say that *having bought the category* is what causes the difference (buyers of a category differ from non-buyers in other ways, e.g. the two flags overlap and correlate with other traits).
- **Mechanisms:** the test estimates net effects and cannot separate A, B and C (plan.md says so). Section 5 and 7 only apply the plan's contradiction rules.

## 9. Choices I made without asking, and what I am unsure about

Full log: `choices.md`. Main points:

- Primary estimator details left open by plan.md: unpooled SE with normal reference, two-sided p-values, Holm across the two primary comparisons only; the decision-rule CI is the ordinary (not Holm-widened) 95% CI. The upper bounds are so far from 1 pp that no reasonable alternative would change a verdict.
- I used 1 pp as "the smallest effect that matters" for the interaction in the "against B" rule. Plan.md defines 1 pp for the visit effect only; applying it to the interaction is my reading. A different threshold would change the Men's e-mail reading only if it were above 2.42 pp (the larger absolute CI end).
- The interaction model is a linear probability model (scale = percentage points, same as the primary estimand); the logit version gives a very different p for the Men's interaction (see section 7).
- Exploratory subgroup bins for `recency` and `history` are my own, set before running the subgroup analysis (after the primary results were known); different bins could give different p-values.
- The extra Men's-vs-Women's comparison and the covariate-adjusted/logit specifications are additions of mine, not in plan.md, and are labelled as such.
- **Unsure:** (1) whether assigned customers actually received/opened the e-mail (data silent), so effects are about assignment; (2) how "visit" was recorded is not documented; (3) the Men's-e-mail interaction is imprecise, so I cannot say whether B holds for it; (4) spend and conversion rest on very few buyers. I did not look up the study and do not draw on any memory of it. No `mistakes.md` exists; plan.md was not changed.

## 10. Where each number comes from

| Script | Output in `results/` | Content |
|---|---|---|
| `src/00_deidentify.py` | `data/derived/email_clean.csv` | column whitelist copy (no identifiers existed) |
| `src/01_data_checks.py` | `01_data_checks.txt/.csv` | missing values, coding, consistency |
| `src/02_balance.py` | `02_balance_table.csv`, `02_balance_joint.txt/.csv` | balance |
| `src/03_primary.py` | `03_primary.txt/.csv` | primary estimates and verdicts |
| `src/04_secondary.py` | `04_secondary.txt/.csv` | conversion, spend (+ extra Men's vs Women's) |
| `src/05_heterogeneity.py` | `05_confirmatory.*`, `05_exploratory*.csv/.txt` | interactions and subgroups |
| `src/06_summary.py` | `summary.md` | this document |
