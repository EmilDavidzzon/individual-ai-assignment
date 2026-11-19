# Newsletter experiment: results summary

*All numbers below are read from files in `results/` by `src/08_summary.py`; the script that computed each is named in each section. Analysis plan: `plan.md`. Every choice the plan did not settle: `choices.md`.*

## In one paragraph

A bookstore chain randomly split 56,000 recent customers into three equal groups: a Fiction newsletter (18,589), a Non-fiction newsletter (18,764), or no newsletter (18,647). In the two weeks after the send, 10.7% of the no-newsletter group visited the website, against 14.2% of the Fiction group and 15.3% of the Non-fiction group. That is 3.50 and 4.59 percentage points more. Both comparisons meet the plan's **"Effect"** verdict: each is clearly above zero and above the 1-point threshold the plan set as the smallest effect worth having. Purchases and spend also rose in both arms (no verdicts are planned for these). The Non-fiction newsletter's effect is concentrated among customers who had bought non-fiction before (7.43 vs 1.11 points). The Fiction newsletter's effect is about the same whether or not the customer had bought fiction before (3.69 vs 3.27 points).

![Effects on website visits](fig_site_visit_effects.png)

*Figure (src/07_figure.py): change in the two-week visit rate vs No newsletter, in percentage points with 95% CIs. Dashed line = 1 point, the plan's smallest effect that matters.*

## Design and what it supports

- **Unit:** one customer. **Assignment:** random, in equal thirds, to `Fiction newsletter`, `Non-fiction newsletter` or `No newsletter`. **Outcomes:** website visit (yes/no), purchase (yes/no) and spend in kronor (0 for non-buyers), all over the two weeks after the send.
- **Estimand:** the effect of being *assigned* a newsletter (intention to treat). The data do not say whether a newsletter was delivered or opened.
- **Causal claims:** random assignment is what makes the arm-vs-control differences causal effects of assignment. The balance checks below are consistent with randomization having worked. Subgroup effects (e.g. among past non-fiction buyers) are also causal within that subgroup, because assignment was random inside every subgroup. A *difference* between subgroups shows that the effect varies with past genre purchase. It does not show that genre history itself *causes* the difference, because past genre purchase was not randomized and goes along with other customer traits.
- **Data checks (src/01_clean.py):** 56,000 rows, no missing values, and every code matches data/README.md. No rows were dropped.

## 1. Balance (src/02_balance.py; results/balance_table.csv, results/balance_tests.csv)

All baseline columns look alike across the arms. Sample: all 56,000 customers.

- Largest standardised difference between a newsletter arm and the control, over all baseline variables and levels: 0.022 (0.1 is a common rule of thumb for imbalance).
- Per-variable tests across the three arms (chi-square or ANOVA): smallest p = 0.201.
- Arm sizes vs exact thirds: chi-square = 0.85, p = 0.653 (N = 56,000).
- Joint test of whether baseline variables predict assignment: Fiction vs control p = 0.739 (N = 37,236); Non-fiction vs control p = 0.781 (N = 37,411).

## 2. Primary analysis: website visits (src/03_primary.py; results/primary.csv, results/primary_verdicts.md)

Estimator (plan.md): difference in visit rate, newsletter arm minus No newsletter, all customers as randomized. 95% CI from the unequal-variance standard error. Holm adjustment across the two comparisons.

| Comparison | Visit rate, newsletter (N) | Visit rate, no newsletter (N) | Difference, pp [95% CI] | p | Holm p | Verdict |
|---|---|---|---|---|---|---|
| Fiction newsletter vs No newsletter | 14.2% (18,589) | 10.7% (18,647) | 3.50 [2.83, 4.17] | 1.2e-24 | 1.2e-24 | **Effect** |
| Non-fiction newsletter vs No newsletter | 15.3% (18,764) | 10.7% (18,647) | 4.59 [3.91, 5.27] | 5.4e-40 | 1.1e-39 | **Effect** |

**Decision rule, quoted word for word from plan.md** (applied to each comparison separately):

> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.

- *Fiction newsletter vs No newsletter*: estimate 3.50 pp, 95% CI [2.83, 4.17], Holm p = 1.2e-24, N = 37,236. "Effect" holds; "No meaningful effect" does not hold (upper bound 4.17 is not below 1). Verdict: **Effect**.
- *Non-fiction newsletter vs No newsletter*: estimate 4.59 pp, 95% CI [3.91, 5.27], Holm p = 1.1e-39, N = 37,411. "Effect" holds; "No meaningful effect" does not hold (upper bound 5.27 is not below 1). Verdict: **Effect**.

**Checks.** OLS with HC2 robust errors on the same samples gives exactly the same estimates, SEs and N, as it should (results/primary_checks.csv). A covariate-adjusted estimate (Lin method; sensitivity only, not used for the verdict) barely moves: Fiction 3.43 pp [2.77, 4.09], Non-fiction 4.57 pp [3.90, 5.24].

## 3. Secondary outcomes: purchase and spend (src/04_secondary.py; results/secondary.csv)

Estimates with 95% CIs only. The plan sets **no verdicts** for these and no multiplicity adjustment. Spend counts non-buyers as 0 kr.

| Outcome | Comparison | Newsletter mean (N) | No-newsletter mean (N) | Difference [95% CI] | p |
|---|---|---|---|---|---|
| Purchase rate | Fiction newsletter vs No newsletter | 1.2% (18,589) | 0.6% (18,647) | 0.66 pp [0.47, 0.85] | 1.1e-11 |
| Purchase rate | Non-fiction newsletter vs No newsletter | 0.9% (18,764) | 0.6% (18,647) | 0.32 pp [0.14, 0.49] | 3.0e-04 |
| Spend per customer (kr) | Fiction newsletter vs No newsletter | 13.11 (18,589) | 6.38 (18,647) | 6.73 kr [3.89, 9.57] | 3.3e-06 |
| Spend per customer (kr) | Non-fiction newsletter vs No newsletter | 10.68 (18,764) | 6.38 (18,647) | 4.30 kr [1.62, 6.99] | 0.002 |

Purchases are rare. Buyers: 228 in the Fiction arm, 165 in the Non-fiction arm, 105 in the control arm. So spend is very skewed. A bootstrap CI (5,000 resamples, fixed seed) agrees with the normal CI: Fiction [3.97, 9.62] kr, Non-fiction [1.63, 6.99] kr. The ranking flips relative to visits: Fiction raises purchases and spend more than Non-fiction, although Non-fiction raises visits more. The plan does not compare the two newsletter arms directly, so I give no test of that difference.

## 4. Heterogeneity

### 4a. Confirmatory: does the effect depend on past purchase of the newsletter's genre? (src/05_heterogeneity_confirmatory.py; results/heterogeneity_confirmatory.csv)

Outcome: website visit. Sample: the newsletter arm plus the No newsletter arm. Interaction = effect among past buyers of that genre minus effect among non-buyers.

| Newsletter × past purchase | Effect, bought genre before (N) | Effect, did not (N) | Interaction, pp [95% CI] | p | Holm p |
|---|---|---|---|---|---|
| Fiction newsletter × bought_fiction | 3.69 [2.76, 4.61] (20,600) | 3.27 [2.30, 4.23] (16,636) | 0.42 [-0.91, 1.76] | 0.536 | 0.536 |
| Non-fiction newsletter × bought_nonfiction | 7.43 [6.46, 8.40] (20,466) | 1.11 [0.19, 2.03] (16,945) | 6.32 [4.98, 7.66] | 2.4e-20 | 4.8e-20 |

- **Non-fiction newsletter:** the effect is much larger among past non-fiction buyers. The interaction is positive and clearly non-zero. Among customers who had *not* bought non-fiction, the effect is 1.11 pp [0.19, 2.03].
- **Fiction newsletter:** no detectable difference between past fiction buyers and non-buyers. The interaction CI runs from -0.91 to 1.76 pp, so differences somewhat above 1 point cannot be ruled out. Customers who had not bought fiction (all of whom had bought non-fiction) still respond by 3.27 pp.

### 4b. Exploratory subgroups: labelled EXPLORATORY (src/06_heterogeneity_exploratory.py; results/heterogeneity_exploratory*.csv)

Outcome: website visit. For each subgroup variable: a joint test that the effect is the same in every level. p-values are unadjusted, with Holm across these 14 tests for reference. Per-level effects with CIs are in results/heterogeneity_exploratory.csv.

| Comparison | Subgroup variable | Levels | Joint test p | Holm p (14 tests) |
|---|---|---|---|---|
| Fiction newsletter | area | 3 | 0.015 | 0.178 |
| Fiction newsletter | channel | 3 | 0.923 | 1.000 |
| Fiction newsletter | new_customer | 2 | 0.170 | 1.000 |
| Fiction newsletter | months_bin | 4 | 0.433 | 1.000 |
| Fiction newsletter | spend_past_year_band | 7 | 0.832 | 1.000 |
| Fiction newsletter | genre_history | 3 | 0.034 | 0.373 |
| Fiction newsletter | bought_nonfiction | 2 | 0.137 | 1.000 |
| Non-fiction newsletter | area | 3 | 0.082 | 0.818 |
| Non-fiction newsletter | channel | 3 | 0.940 | 1.000 |
| Non-fiction newsletter | new_customer | 2 | 0.275 | 1.000 |
| Non-fiction newsletter | months_bin | 4 | 0.558 | 1.000 |
| Non-fiction newsletter | spend_past_year_band | 7 | 0.611 | 1.000 |
| Non-fiction newsletter | genre_history | 3 | 1.3e-19 | 1.9e-18 |
| Non-fiction newsletter | bought_fiction | 2 | 4.5e-14 | 5.9e-13 |

- Only 2 of 14 tests stay below 0.05 after Holm: Non-fiction newsletter × genre_history, Non-fiction newsletter × bought_fiction. Both are for the Non-fiction newsletter and mostly restate the confirmatory finding: every customer bought at least one genre, so 'did not buy fiction' means 'bought only non-fiction'.
- Unadjusted p < 0.05 but not after Holm: Fiction × area (p = 0.015). The Fiction effect looks smaller in the Countryside (1.03 pp [-0.92, 2.97], N = 5,550) than in Cities (4.28 pp). Fiction × genre history is also unadjusted-only. Treat these as leads, not findings.
- No sign that the effect varies by channel, new vs returning customer, months since last purchase, or past-year spend band.

## 5. What the results say about the three mechanisms (rules from plan.md, applied as written)

> - Against A: one newsletter arm meets "Effect" while the other meets "No meaningful effect".
> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
> - Against C: either primary comparison meets "Effect".
> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
> - A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.

- **Mechanism C (no net effect):** contradicted. Fiction verdict = Effect, Non-fiction verdict = Effect.
- **Mechanism A (reminder):** not contradicted by the plan's rule: both arms meet "Effect", and neither meets "No meaningful effect".
- **Mechanism B (relevance):** not contradicted by the plan's rule. Non-fiction: interaction significant and positive, so the rule does not apply. Fiction: interaction not significant, but its CI upper bound (1.76 pp) is above 1 pp, so the rule's second condition fails. The result is the same under the alternative readings in choices.md (#10, #11).

The plan defines only what would *contradict* each mechanism, not what would support one, so I give no verdict in favour of any mechanism. Descriptively, the Non-fiction pattern is what relevance (B) predicts. The Fiction pattern, a similar lift among customers who never bought fiction, is not what B alone would predict, and fits a general reminder (A) at least as well. As plan.md says, this test cannot fully separate the mechanisms.

## Caveats

- **Purchase may be online-only.** Every purchaser in the data also has a website visit. The README says purchase means 'bought something' (stores included), but the data look like online or site-tracked purchases. If store purchases are missing, effects on total buying could differ.
- **Odd values in spend columns, undocumented:** past-year spend has a floor at 299.9 kr for 12.5% of customers. Two-week spend has many values at exactly 299.9 kr and a maximum of 4,990 kr that appears several times, possibly a cap. These do not affect the primary analysis.
- **Exact duplicate rows were kept.** There is no customer ID. Almost all duplicates sit at the 299.9 kr floor, where identical rows are expected by chance.
- The effect is of *assignment* to a newsletter over *two weeks*. Nothing here says how long it lasts, or how it would change if newsletters were sent repeatedly.
- Secondary outcomes and exploratory subgroups are not part of the decision rule. They are reported with unadjusted p-values (Holm for reference in 4b).
- **Blinding:** the dataset resembles a well-known public e-mail marketing test. I did not look it up and did not use anything I might remember about it.

## Choices made without asking the user (details in choices.md)

1. Kept all rows, including exact duplicates (no ID; duplicates look like chance collisions).
2. CI and p-values from the unequal-variance (Neyman) SE with a normal critical value. Two-arm sample per comparison.
3. The decision rule's "95% CI" taken as the unadjusted CI. Holm applied only to the p-value, as written.
4. Added a covariate-adjusted (Lin) estimate as a sensitivity check only, and a bootstrap CI for spend.
5. Balance statistics: SMDs, chi-square/ANOVA, arm-size test, joint regression test. The plan names none.
6. For 'Against B': 'significant' = unadjusted p < 0.05; 'CI excludes differences larger than the smallest effect' = upper bound < +1 pp. Alternatives reported; they do not change the result.
7. Exploratory bins: months since purchase in quarters (1–3, 4–6, 7–9, 10–12); README spend bands. Added cross-genre and genre-history subgroups as exploratory.

## What I am not sure about

- Whether `purchase` / `spend` include store purchases (see caveat). If not, the secondary outcomes measure online buying only.
- Whether the 299.9 kr floor and the repeated 4,990 kr maximum are coding artefacts. They do not affect the verdicts.
- Whether the two newsletters' visit effects really differ from each other. The plan does not test this, so I did not.
- How to read the Fiction interaction result: it neither contradicts B under the plan's rule nor shows the concentration B predicts. The CI is too wide to settle it.

