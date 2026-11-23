# Choices log

Choices that plan.md does not settle. Columns: step, type (preprocessing / specification / inference), options considered, pick, why, asked the user?

## Model IDs

| Script / result | Model ID |
|---|---|
| src/00_deidentify.py, data/derived/email_test.csv | claude-opus-5-5 |
| src/01_data_report.py, results/data_report.md | claude-opus-5-5 |
| src/02_balance.py, results/balance.md, results/balance_smd.png | claude-opus-5-5 |
| src/03_primary_visit.py, results/primary_visit.md | claude-opus-5-5 |
| src/04_secondary.py, results/secondary_outcomes.md | claude-opus-5-5 |
| src/05_heterogeneity_confirmatory.py, results/heterogeneity_confirmatory.md | claude-opus-5-5 |
| src/06_heterogeneity_exploratory.py, results/heterogeneity_exploratory.md, results/heterogeneity_exploratory.png | claude-opus-5-5 |
| src/07_figures.py, results/fig_visit_by_arm.png, results/visit_rate_by_arm_ci.md, results/fig_confirmatory_interactions.png | claude-opus-5-5 |
| src/08_summary.py, results/summary.md | claude-opus-5-5 |

No subagents used so far. Seeds: only src/04_secondary.py uses randomness (bootstrap), seed 20261105 via numpy.random.default_rng; 00–03 use none.

## Decision rule (copied word for word from plan.md before any outcome model, 2026-11-05)

> Written before any outcome analysis. Applied to each primary comparison separately.
>
> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive.
>
> Why 1 point (set before any analysis): break-even lift for an e-mail costing about 1 cent per customer in list fatigue, if an extra visit is worth about $1.20 (3% of visits buy, $100 average order, 40% margin).

## Assumptions about the data (AGENTS.md rule 3)

- One row = one customer (README). No customer ID.
- `segment` = assigned arm (treatment). For later 0/1 coding: treatment = 1 means the named e-mail arm, No E-Mail = 0.
- `mens`, `womens`, `newbie`, `visit`, `conversion`: 1 = yes, 0 = no. `recency` in months; `history`, `spend` in USD; `spend` = 0 when no purchase.
- README documents no missing-value codes. Checked: no blanks, NA tokens or unparseable cells in any column (results/data_report.md, section 2).
- Blind (rule 2): I think I recognise this dataset as a well-known public e-mail marketing test. I am not using anything I remember about it and have not looked it up.

## Log

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| 00 de-identify | preprocessing | drop columns / keep all | Keep all 12 columns, no ID created | No documented column identifies a person; `zip_code` is an area type, not a postal code. Script stops if an undocumented column appears. | No (in approved plan) |
| 00 de-identify | preprocessing | copy as typed numbers / copy as text | Copy every value as text | Derived file is then a faithful copy of raw; types are checked in 01. | No |
| 01 data report | preprocessing | drop odd rows / count them | Count only, drop nothing | First look; any exclusion would change plan.md's "all customers as randomized" sample. | No (in approved plan) |
| 01 data report | specification | summarise outcomes by arm / pooled | Pooled only | User asked for no between-arm outcome comparison yet. | No (follows user's instruction) |
| 01 data report | preprocessing | what counts as missing | Empty/whitespace cells plus common NA tokens (`NA`, `N/A`, `NaN`, `null`, `None`, `.`, `?`, `-`) | README gives no missing code; this list catches the usual ones. | No |
| 01 data report | specification | band bounds for `history_segment` check: inclusive / half-open | Both bounds inclusive for the out-of-band count; rows exactly on a bound counted separately; top band `7) $1,000 +` has no upper bound | Labels share their edges (e.g. $100 in bands 1 and 2), so the labels do not say which band an edge value belongs to. | No |
| 01 data report | specification | how to treat `mens = womens = 0` (README silent) | Report the count, keep rows | README doesn't say whether it can happen. Result: 0 such rows, so the point is moot for now. | No |
| 01 data report | specification | how `newbie` relates to `recency` (README silent) | Report the cross-tab only, no rule | README does not define the link. | No |
| 01 data report | specification | extra checks not in the plan | Added: rows at the maximum of `history` / `spend`; most frequent `history` values; how many duplicate rows have `history` = 29.99 | The first run showed 6,562 duplicate rows and a `spend` 99th percentile equal to its max (both computed on the 578 customers with spend > 0); these checks help explain them. | No |
| 02 balance | preprocessing | read all columns / read baseline + `segment` only | `usecols` = 8 baseline columns + `segment` | User asked not to look at any outcome; outcomes are then never loaded. | No (follows user's instruction) |
| 02 balance | preprocessing | keep / drop the 6,562 exact duplicate rows | Keep all 64,000 rows | plan.md estimand uses all customers as randomized. | No |
| 02 balance | specification | which comparisons | Three pairs (Mens vs No, Womens vs No, Mens vs Womens) plus tests across all three arms | plan.md says "across the three arms"; the two primary contrasts are vs No E-Mail. | No |
| 02 balance | specification | metric set | Per-arm mean/SD/median or share; difference, SMD (denominator sqrt of average of the two variances), Welch t-test; chi-square of independence (categorical/binary, and `recency` as 12 categories); one-way ANOVA and Kruskal–Wallis (`recency`, `history`); chi-square goodness of fit of arm sizes vs equal thirds | plan.md names no metric; these are standard and cover means, shares and the skew in `history`. | No |
| 02 balance | specification | categorical coding | One 0/1 indicator per category for `history_segment`, `zip_code`, `channel` | Lets each category be compared and given an SMD. | No |
| 02 balance | specification | extra baseline row | Added share with `history` = 29.99 | Value behind most duplicate rows (data report); a baseline value, so allowed. | No |
| 02 balance | specification | joint test | Per e-mail arm vs No E-Mail: OLS of arm indicator on `recency`, `history` (numeric), `mens`, `womens`, `newbie`, dummies for `history_segment`, `zip_code`, `channel` (first category alphabetically = reference); Wald F-test that all 15 slopes = 0 | Tests whether the baseline columns together predict assignment. Linear model rather than logit, for simplicity. | No |
| 02 balance | inference | SEs in the joint test | HC2 robust | The outcome is 0/1, so errors are heteroskedastic by construction. | No |
| 02 balance | inference | multiplicity | No adjustment; report the count of tests (72) and of p < 0.05 | plan.md's Holm adjustment covers only the two primary outcome comparisons. | No |
| 02 balance | inference | verdict / threshold (e.g. abs(SMD) < 0.1) | Numbers only, no verdict, no threshold lines in the figure | plan.md has no balance decision rule (AGENTS.md rule 11). | Yes, after the run (2026-11-05): user chose to keep balance numbers-only, with no rule added to plan.md |
| 02 balance | specification | figure colours | First three default categorical slots (#2a78d6, #eb6834, #1baf7a) plus distinct marker shapes | Palette validator could not be run (Node not installed); shapes give a second cue besides colour. | No |
| 03 primary (before any outcome seen) | specification | plan.md decision rule silent when "Effect" and "No meaningful effect" both hold | Added to plan.md: "Small effect" line in Decision rule | Gap in the rule; settled before any between-arm outcome comparison (steps 00–02 compared none; 01 summarised outcomes pooled only). | Yes: user's wording, user asked for the plan.md change |
| 03 primary (before any outcome seen) | specification | how "Small effect" counts in "Results that would contradict each mechanism" | Added to plan.md: "Small effect" counts as neither "Effect" nor "No meaningful effect" there | Same gap, settled at the same time, before any outcome was looked at; same commit as the line above. | Yes: user's wording, user asked for the plan.md change |
| 03 primary | inference | two-sided / one-sided p; plain / multiplicity-adjusted CI for "No meaningful effect" | Two-sided p, Holm on p only; ordinary 95% CI per comparison | Literal reading of plan.md. | Yes: user picked this |
| 03 primary | inference | SE and CI method for the difference in means | Neyman unpooled SE, sqrt(s1²/n1 + s0²/n0) with ddof = 1; normal 95% CI (±1.959964 SE); two-sided z p-value | Standard for a randomized difference in means; N ≈ 21,000 per arm so z vs t is immaterial. Welch t p and OLS with HC2 SE reported as checks. | No |
| 03 primary | inference | rule edge cases | Conditions use strict inequalities as written (Holm p < 0.05, estimate > 0, CI upper < 0.01); estimate of exactly 0 is not "above 0" | Applies the words of the rule; no rounding before comparison. | No |
| 03 primary | preprocessing | sample | All 64,000 rows read (`segment`, `visit` only); each comparison uses its two arms; duplicates kept | plan.md: "all customers in the arms as randomized". | No |
| 04 secondary | specification | estimator for `conversion` and `spend` | Same as primary: difference in means, Neyman SE (ddof = 1), normal 95% CI, two-sided p | plan.md says only "estimates with 95% confidence intervals"; consistency with step 2. OLS/HC2 and Welch reported as checks. | No |
| 04 secondary | specification | which comparisons | Mens vs No E-Mail and Womens vs No E-Mail only; no Mens vs Womens | Same contrasts as the primary analysis; plan.md names no others. | No |
| 04 secondary | inference | p-values / multiplicity | Report unadjusted two-sided p, labelled unadjusted; no adjustment | plan.md gives no multiplicity rule for secondary outcomes and asks for no verdicts. | No |
| 04 secondary | inference | extra check for skew | Percentile bootstrap 95% CI, B = 5,000, resampling within each arm, seed 20261105 | `spend` is very skewed (578 buyers of 64,000; 12 at the $499 max); checks the normal CI. | No |
| 04 secondary | specification | spend among buyers only | Not estimated | Conditioning on purchase selects on a post-assignment outcome, so the comparison is not randomized; not plan.md's estimand. | No |
| 04 secondary | preprocessing | sample | All 64,000 rows (`segment`, `conversion`, `spend` only); duplicates kept; spend = 0 for non-buyers as in the data | plan.md: per customer, zeros counted. | No |
| 05 heterogeneity (after primary results known, before any interaction estimated) | inference | meaning of "not significant" in Against B | Unadjusted two-sided p ≥ 0.05, each interaction judged on its own | Settled by the user. | Yes: user's pick |
| 05 heterogeneity (after primary results known, before any interaction estimated) | inference | meaning of "CI excludes differences larger than the smallest effect that matters" in Against B | Upper bound of the interaction's plain 95% CI below +1 pp | Settled by the user; 1 pp is the decision rule's threshold. | Yes: user's pick |
| 05 heterogeneity (after primary results known, before any interaction estimated) | specification | plan.md change | Added to "Results that would contradict each mechanism": "A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B." | User's wording, added at the user's request. Primary results (steps 2–3) were known; no interaction had been estimated. | Yes: user asked |
| 05 heterogeneity | inference | meaning of "significant" in the new negative-interaction line | Unadjusted two-sided p < 0.05 and estimate < 0 | My reading, consistent with the user's reading of "not significant" above. | No |
| 05 heterogeneity | specification | interaction scale and model | Additive (pp): OLS visit ~ T + G + T:G within the e-mail arm + No E-Mail; HC2 SE; plain 95% CI; interaction = effect among G = 1 minus effect among G = 0 | Matches the primary estimand (difference in visit rates); saturated model so the coefficient equals the difference of raw subgroup differences. | No |
| 06 heterogeneity exploratory | specification | outcome for exploratory subgroups | `visit` only | Primary outcome; conversion has 122–267 buyers per arm, too few to split. | No |
| 06 heterogeneity exploratory | specification | subgroup coding | Native levels: recency 12 values, history_segment 7 bands (for `history`), zip_code 3, newbie 2, channel 3; plus Mens E-Mail × womens and Womens E-Mail × mens | No cut points invented; history_segment is the data's own banding. Cross pairings are "other subgroups", so exploratory. | No |
| 06 heterogeneity exploratory | inference | heterogeneity test per variable | Omnibus HC2 Wald F-test that all T × level interactions = 0, within e-mail arm + No E-Mail | One test per variable × arm instead of many pairwise level tests. | No |
| 06 heterogeneity exploratory | inference | multiplicity | Per-level CIs unadjusted (labelled); omnibus table shows unadjusted p and Holm-adjusted p across all exploratory omnibus tests; counts at p < 0.05 for both | Holm column at the user's request. | Yes: user asked for Holm column |
| 07 figures | inference | CI for each arm's visit rate | Normal: rate ± 1.959964 × SD/sqrt(N), sample SD; numbers written to results/visit_rate_by_arm_ci.md | Same approximation as the primary analysis; N ≈ 21,000 per arm. | No |
| 07 figures | specification | reference lines in the interaction figure | Zero line and a dashed +1 pp line labelled as plan.md's smallest effect that matters | The 1 pp threshold comes from plan.md's rule, not from me; no other threshold drawn. | No |
| 08 summary | specification | how summary numbers are produced | Parsed from results/*.md tables by src/08_summary.py, with each number tagged by file and script; quotes read verbatim from plan.md | AGENTS.md rule 10: no number typed by hand. | No |
| 08 summary | specification | which tests "the heterogeneity tests below" (Against B) refers to | The two confirmatory interactions only | They are the tests about category match; plan.md marks all others exploratory. | No |
| 08 summary | specification | Against B per e-mail or jointly | Per e-mail; summary reports that "either" and "both" readings give the same outcome here | plan.md says "the interaction" (singular). | No |
| 08 summary | specification | wording when a mechanism line's condition fails | "condition not met", with a note that this is not evidence for the mechanism | plan.md names only results that contradict mechanisms and says the test cannot fully separate them. | No |

## Appended 2026-11-12: data dictionary (Part A)

Model IDs for this step (appended; the table above is unchanged):

| Script / result | Model ID |
|---|---|
| src/09_data_dictionary_checks.py, results/data_dictionary_checks.md | claude-opus-5-5 |
| data/README.md edits (Part A) | claude-opus-5-5 |
| A5 review of runs/run2/src and runs/run3/src (two read-only subagents) | claude-opus-5-5 (each subagent reported this ID from its environment) |

Seeds: src/09 uses no randomness.

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| 09 checks | preprocessing | read typed / read every cell as text, then parse | Text, then parse | Nothing is coerced before it is checked. No rows dropped, fixed, deduplicated or recoded. | No (in approved plan) |
| 09 checks | specification | what counts as missing | Same list as src/01 (empty/whitespace plus common NA tokens) | Keeps the two scripts comparable; README documents no missing code. | No |
| 09 checks | specification | band rule for history vs history_segment (labels share edges) | Main rule lower ≤ history < upper, band 7 no upper bound; also report rows on an edge and the count with both ends inclusive | Labels do not say which band an edge value belongs to. | Yes: user approved the default |
| 09 checks | specification | allowed range for recency | Integer ≤ 12 (README l.7); check reports min and max, and the README states what it finds, tagged with the check | README says last purchase within twelve months; whether 0 can occur is not stated. | Yes: user's instruction |
| 09 checks | specification | allowed range for history and spend | history > 0, spend ≥ 0, both marked "inferred" | README l.7 implies a past-year purchase; l.24 gives 0 for no purchase; neither states a bound. | No (in approved plan) |
| 09 checks | specification | status of mens/womens both-1 and both-0 counts | "count", not FAIL | No stated rule forbids either. | No |
| 09 checks | specification | extra checks beyond the six asked | Added C7 (segment × mens, segment × womens) and C8 (zip_code values containing a digit) | Evidence for the "Do not confuse" section. | No (in approved plan) |
| README | specification | role of history_segment (one role per column) | "derived from another column (history)", with "pre-treatment" in its meaning cell | README l.28 calls it baseline; the check shows it is the band of history. | Yes: user's pick |
| README | specification | how to mark sources | Short tags (Rn = old README line, Pn = plan.md line, Cx = check) with a key above the table | Keeps the table readable; old README line numbers refer to commit 8bddf0e. | No |
| README | specification | units for 0/1 and text columns | "none" | Every column needs a units cell; these have no unit. | No |
| README | specification | header "Values" | Renamed "Allowed values", marked [changed] | The task asks for allowed values; the cell contents are kept. | No |
| README | specification | known issues not from failed checks | Listed from results/data_report.md with section numbers, no interpretation, nothing dropped | No check failed; these are the data features already counted. | Yes: user approved the default |
| A5 review | specification | scope | src/ read by me; runs/run2/src and runs/run3/src read by two read-only subagents, findings spot-checked against the code by me | User asked for runs/ reported separately. | Yes: user's instruction |

## Appended 2026-11-12: M10 band check

| Script / result | Model ID |
|---|---|
| src/10_m10_band_check.py, results/m10_band_check.md | claude-opus-5-5 |

Seeds: src/10 uses no randomness.

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| 10 M10 band check | specification | how to compare run 3's history groups with history_segment | Apply run 3's exact `pd.cut` arguments (`[0, 200, 500, inf]`, `right=False`, from runs/run3/src/05_heterogeneity.py line 69) and compare row by row with history_segment collapsed to bands 1–2, 3–4, 5–7 (band number = the label's leading digit); also report rows at exactly 200 or 500, and the count under pandas' default `right=True` for comparison only | Tests the M10 severity claim directly instead of inferring it from check C4. | Yes: user asked for the test and for it to be saved as a script |

## Appended 2026-11-22: duplicates sensitivity

Robustness check added after all results were known; not in plan.md, and plan.md is unchanged.

| Script / result | Model ID |
|---|---|
| src/11_duplicates_sensitivity.py, results/duplicates_sensitivity.md | claude-opus-5-5 |

Seeds: src/11 uses no randomness. No subagents used.

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| 11 duplicates | preprocessing | definition of a copy; which copy to keep | Row equal to an earlier row on all 12 columns; keep the first copy | Same definition as results/data_report.md section 7. | Yes: user's instruction |
| 11 duplicates | preprocessing | read values as text (as src/01) or typed | Find copies on the text read, as src/01 does; script asserts the typed read flags the same rows | Keeps the count identical to data_report.md by construction; the assert shows the choice does not matter here. | No |
| 11 duplicates | preprocessing | arm of a copy | A copy is counted in the arm of its own row | `segment` is one of the 12 columns, so a copy and its first copy are always in the same arm. | No |
| 11 duplicates | preprocessing | `history` = 29.99 test | Float equality `history == 29.99` on the typed read | Same test as src/01. | No |
| 11 duplicates | specification | estimators | Same as src/03 (Neyman SE, normal CI, Holm), src/04 (normal CI, no bootstrap), src/05 (OLS with T:G, HC2) | User asked for exactly the original estimators. | Yes: user's instruction |
| 11 duplicates | inference | Holm family for the de-duplicated sample | Holm across the two comparisons within each sample separately | Mirrors src/03; the two samples are not one family of tests. | No |
| 11 duplicates | inference | decision rule on the de-duplicated sample | plan.md rule applied as written to both samples, with a note that plan.md's estimand is the full sample | User asked for a verdict for each sample. | Yes: user's instruction |
| 11 duplicates | inference | AGENTS.md rule 17 | De-duplicated estimates labelled "not a randomized comparison" | Copies are defined on all columns, including `visit`, `conversion` and `spend`, so whether a row is dropped depends on outcomes. | No |
| 11 duplicates | specification | sign of "change in the estimate" | De-duplicated minus full, in pp | User did not fix the direction. | No |
| 11 duplicates | specification | layout of "side by side" | One row per sample, the two samples in adjacent rows, with a Sample column | Fits the primary table (10 columns per sample) without a very wide table. | No |
| 11 duplicates | specification | extra content in the results file | Added SE columns in sections 3–4 and a section 5 with the AGENTS.md rule 8 checks (raw means and N next to each model) | Rule 8 asks for the raw comparison next to each model; SE was in the original tables. No interpretation added. | No |
| 11 duplicates | specification | which committed values to assert | Estimates, CI bounds and N for primary, secondary and interactions (also both within-group effects for interactions), compared as the same 3-decimal strings; SE and p not asserted | User asked for every estimate and CI bound to 3 decimals; N added as a cheap extra check. | No |
| 11 duplicates | specification | commit | Not committed until the user says OK | User's instruction replaces AGENTS.md rule 15 for this task. | Yes: user's instruction |

## Appended 2026-11-23: kit and repository layout (no analysis)

Tooling and file layout only. No data was analysed, no outcome was compared between arms, and the agent was not run. plan.md, AGENTS.md, data/, src/ and results/ are unchanged. Rule 20: yes, I recognise the study (it is named in ANALYSIS.md and in the request); nothing I remember about it was used.

| Script / result | Model ID |
|---|---|
| kit/new_run.py, kit/texts.py, kit/specs/hillstrom.toml, kit/specs/TEMPLATE.toml, kit/specs/example_synthetic.toml, kit/README.md | claude-opus-5-5 |
| README.md (rewritten), path strings in ANALYSIS.md and ERROR_ANALYSIS.md, appendix/README.md, the added section in appendix/prompts.md, the note line in mistakes.md | claude-opus-5-5 |
| .claude/settings.json and CLAUDE.md (appendix entries), path constants in appendix/disguise/make_disguised.py and appendix/synth/make_synthetic.py | claude-opus-5-5 |

Seeds: the kit draws at random only with --sample, and refuses it without --seed. Its tests used seed 1. No subagents used. Type is "tooling" or "layout" here, because no choice was about preprocessing, specification or inference in an analysis.

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| kit | tooling | pyproject.toml, uv.lock and .python-version: read the root's / keep copies in kit/ | Read the root's, with this repository's name taken out | The request said both; copies could drift. | Yes: user picked my recommendation |
| kit | tooling | history_segment in the exploratory list of a built plan | Added spec field `covariates.derived`: such covariates stay in balance and leave that list | Root plan.md leaves it out, because it is the band of history. | Yes: user approved |
| kit | tooling | name of the spec for this data | kit/specs/hillstrom.toml | The user's name; ANALYSIS.md already names the study. | Yes: user approved |
| kit | tooling | verdict for a significant effect in the other direction | "Opposite effect" line, on by default, off in hillstrom.toml | Otherwise a harmful arm is called "No meaningful effect". | Yes: user's wording; its place, after "Small effect" and before "Otherwise", is mine |
| kit | tooling | how "Opposite effect" counts in the contradiction lines | Counts as neither "Effect" nor "No meaningful effect", unless an `against` line names it | Otherwise the lines can be read both ways. | Yes: user approved and added the exception |
| kit | tooling | what a filter may name | Covariates, the cluster column and the treatment column; arms are checked after the filter | Dropping a whole arm is a valid subset; outcomes and unnamed columns break or may break randomization. | Yes: user's instruction |
| kit | tooling | filters that name the treatment and keep different rows in different arms | Refused | Allowing the treatment column made this possible, and it breaks the randomization. | No (reported in A4) |
| kit | tooling | other refusals beyond the request | --sample without --seed or larger than the data; a cluster in more than one arm; `against` or `notes` without a decision rule; CLAUDE.local.md or a .claude/CLAUDE.md above --out; unknown spec fields | Each would make the run folder wrong or not repeatable. | Yes: user approved, except unknown fields (in the approved design, not asked separately) |
| kit | tooling | non-numeric primary outcome: warn / refuse | Refuse; warn for secondary outcomes | The decision rule is in its units. | Yes: user's instruction |
| kit | tooling | printing unexpected treatment values (rule 1) | Print value and count for at most 10 of them; with more, counts only | With more, the column is probably not the treatment. | Yes: user approved |
| kit | tooling | errors from pandas in a filter | Show the error's type only | The full message can quote a data value (rule 1). | No |
| kit | tooling | how a subset is taken | Filter first, then a simple random sample across all arms; original row order; every cell kept as its text; no subset = byte copy | Values in the run folder equal the original cell by cell. | Yes: user approved the design |
| kit | tooling | what the run folder's data/README.md says about a subset | Rows before and after, filter, sample, seed, rows per arm; a copied dictionary also says this section wins where numbers differ | A copied dictionary's counts describe the full data. | Rows per arm and the last sentence: No |
| kit | tooling | columns without a role in a built data/README.md | Undescribed ones listed as "must not be used"; described ones listed as having no role in plan.md | The agent would otherwise have to guess. | No |
| kit | tooling | run prompt when plan.md has no secondary outcomes | Drop those words too; add a comma where "with the decision rule" would read as covering the next part | The prompt would name something plan.md lacks. | Yes: user approved |
| kit | tooling | "a" or "an" before the treatment word | By its first letter | Simple; can be wrong for words like "hour". | No |
| T6 | tooling | one-arm variant of hillstrom.toml | Mechanism A left out, remaining letters shifted, one interaction | Mechanism A compares two e-mail arms. | No |
| B1 | layout | how to find moving paths | Four folder names followed by a slash, plus prompts.md, in every tracked text file | Finds the mentions with or without backticks. | No |
| B3 | layout | short forms such as `verification/02` in ERROR_ANALYSIS.md, and bare script names in README.md | Full file names | They were not real paths. | Yes: user approved |
| B3 | layout | README.md's "Start here" and "Where the evidence lives" lists | Folded into the new sections | The user's section list has no place for them, and the facts are kept. | No |
| B4 | layout | which messages the new section of appendix/prompts.md holds | Messages 52 to 55, typed up to that step | The step says "so far"; later messages came after it, and the appendix is now locked. | No |
| B5 | layout | form of the table of moved paths | All files and folders; old paths in plain text, new ones in backticks | The link check then counts only paths that should exist. | No |
| B6a | layout | expected misses | REFLECTION.pdf (not added yet) and the placeholder in kit/README.md | Neither is a broken path. | Yes: user approved |
| B6b | layout | results/balance.md section 6: largest rounding gap between the OLS slope and the raw difference is 8.97e-14 in the committed file and 2.28e-13 in every rerun (branch and main, 23 Nov); all other results lines equal apart from "run on", images and data/derived identical | Accepted; results/balance.md left as committed; one sentence added to README.md | Not caused by this branch. Likely the maths library in macOS (updated 15 Nov), but I am not certain. The script's own limit is 1e-9, and no estimate, CI, p-value or N changed. | Yes: user's decision and wording |
| B6c | layout | key.md lines that may differ | "run on" and "Run folder written" | The second records --out. | Yes: user approved |
| B6e | layout | how to show that nothing uses the archive | Search of kit/ and src/, plus src/00 to src/11 and kit T1 in a clone with appendix/ deleted | Stronger than a search alone. | No |
| B7 | layout | checking that a Grep in appendix/ is refused | A shell grep, because this session has no Grep tool | Refused, as was the Read tool. | No |

Correction (23 Nov): the first sentence of this section is too broad. No new analysis was run and the agent was not run; the existing scripts in src/ and the two test-data generators were re-run in temporary clones, only to check that they still reproduce the committed results and answer keys.
