"""06_summary.py
Builds results/summary.md. Every number is read from files in results/ written by scripts 01-05
(none is typed by hand); this script only formats them and applies the plan's rules as written.
"""
import pandas as pd

R = "results/"
chk = pd.read_csv(R + "01_data_checks.csv").iloc[0]
bal = pd.read_csv(R + "02_balance_table.csv")
balj = pd.read_csv(R + "02_balance_joint.csv").iloc[0]
prim = pd.read_csv(R + "03_primary.csv")
sec = pd.read_csv(R + "04_secondary.csv")
conf = pd.read_csv(R + "05_confirmatory.csv")
exo = pd.read_csv(R + "05_exploratory_omnibus.csv")
exr = pd.read_csv(R + "05_exploratory.csv")


def pp(x, d=2):
    return f"{100 * x:.{d}f}"


def pv(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}" if p >= 0.001 else f"{p:.2g}"


P = {r.comparison.split(" vs ")[0]: r for r in prim.itertuples()}
M, W = P["Mens E-Mail"], P["Womens E-Mail"]
C = {r.arm: r for r in conf.itertuples()}
CM, CW = C["Mens E-Mail"], C["Womens E-Mail"]


def srow(outcome, arm_cmp):
    return sec[(sec.outcome == outcome) & (sec.comparison == arm_cmp)].iloc[0]


vis_mw = srow("visit", "Mens E-Mail vs Womens E-Mail")
n_nomail = int(M.n0)

# Mechanism checks, exactly as plan.md words them
A_contra = (M.effect and W.no_meaningful) or (W.effect and M.no_meaningful)
C_contra = bool(M.effect or W.effect)  # "Small effect" counts as neither; verdicts here are plain "Effect"

L = []
add = L.append
add("# Summary: effect of the Men's and Women's marketing e-mails on website visits, purchases and spending\n")
add("*Written for a reader who has not seen the project. Every number below is read from a file in `results/` by `src/06_summary.py`; the script that produced each number is named next to it. Everything was run with model claude-sonnet-5-5.*\n")

add("## 1. What was asked and how the data were produced\n")
add(f"A retailer randomly assigned {int(chk.n_rows):,} customers, in roughly equal thirds, to one of three arms: a Men's e-mail, a Women's e-mail, or no e-mail. "
    "Outcomes were recorded for the two weeks after sending: whether the customer visited the website (`visit`, the primary outcome), whether they bought (`conversion`) and how much they spent (`spend`, 0 for non-buyers). "
    "The plan (plan.md) asks: does each e-mail change these outcomes versus No E-Mail, and is the effect larger when the e-mail's category matches what the customer bought before (`mens`, `womens`)?\n")
add("Each customer is one row; there is no customer ID and no identifying column, so nothing had to be dropped or recoded for privacy (`src/00_deidentify.py`). "
    "Analyses use the arm each customer was **assigned** to. The data say nothing about whether the e-mail was delivered or opened, so every effect below is the effect of *being assigned* to receive the e-mail.\n")

add("## 2. Headline results\n")
add(f"- **Both e-mails raised website visits.** Men's e-mail: +{pp(M.diff)} percentage points (pp) vs No E-Mail (95% CI {pp(M.ci_lo)} to {pp(M.ci_hi)}; visit rate {pp(M.mean1, 1)}% vs {pp(M.mean0, 1)}%). "
    f"Women's e-mail: +{pp(W.diff)} pp (95% CI {pp(W.ci_lo)} to {pp(W.ci_hi)}; {pp(W.mean1, 1)}% vs {pp(W.mean0, 1)}%). Under the plan's decision rule the verdicts are \"{M.verdict}\" (Men's) and \"{W.verdict}\" (Women's) (section 5).")
add(f"- **The Men's e-mail raised visits more than the Women's e-mail** (additional comparison, not in the plan: {pp(vis_mw['diff'])} pp, 95% CI {pp(vis_mw.ci_lo)} to {pp(vis_mw.ci_hi)}).")
add(f"- **Purchases and spending were also higher**, but they are rare events, so those estimates are noisier: only {int(chk.n_buyers)} of {int(chk.n_rows):,} customers bought at all (section 6).")
add(f"- **The Women's e-mail effect differs by past purchases; for the Men's e-mail the data cannot tell.** The Women's e-mail raised visits by {pp(CW.eff_group1)} pp among customers who had bought women's items and by {pp(CW.eff_group0)} pp among those who had not (interaction {pp(CW.inter)} pp, p {pv(CW.p)}). "
    f"For the Men's e-mail the effect was {pp(CM.eff_group1)} pp among men's buyers and {pp(CM.eff_group0)} pp among non-buyers (interaction {pp(CM.inter)} pp, 95% CI {pp(CM.lo)} to {pp(CM.hi)}, p {pv(CM.p)}): too imprecise to tell a 0 difference from a difference of more than 1 pp (section 7).")
add(f"- **The arms look balanced** (joint test p = {balj.p_joint:.2f}; section 4), which is what randomization should give.\n")

add("## 3. Assumptions about the data (choices.md has the full list)\n")
add("- One row = one customer. `segment` is the randomized arm (reference: No E-Mail). `visit`, `conversion` = 1 if yes; `spend` in US dollars, 0 if no purchase. `mens`/`womens` = 1 if the customer bought that category in the past year (README).")
add(f"- Missing values: README documents none; I found {int(chk.n_missing_cells)} missing cells and no impossible values (`src/01_data_checks.py` -> `results/01_data_checks.txt`). Spend and conversion agree on all rows (inconsistent rows: {int(chk.n_spend_conv_inconsistent)}); purchasers without a recorded visit: {int(chk.n_conv_without_visit)}.")
add(f"- `mens` and `womens` are not mutually exclusive: {int(chk.n_both_categories):,} customers bought both and {int(chk.n_neither_category)} bought neither. So \"did not buy men's\" means \"bought only women's\", and vice versa.")
add(f"- No rows were dropped anywhere: N = {int(chk.n_rows):,} in every analysis file. {int(chk.n_duplicated_rows):,} rows are exact duplicates of another row; with no ID and only coarse columns this is expected and I kept them.\n")

add("## 4. Balance (script `src/02_balance.py`; table in `results/02_balance_table.csv`)\n")
add(f"Sample: all customers, N = {int(balj.n):,} (arms: Mens {int(M.n1):,}, Womens {int(W.n1):,}, No E-Mail {n_nomail:,}). "
    f"Across the {int(balj.n_vars)} baseline variables (recency, history, mens, womens, newbie, zip_code, channel, history_segment), {int(balj.n_omnibus_p_lt_05)} had an unadjusted omnibus p < 0.05 (smallest p = {balj.min_omnibus_p:.2f}). "
    f"The largest standardized difference between an e-mail arm and No E-Mail on any variable or category was {balj.max_abs_smd:.3f}. "
    f"A joint multinomial-logit test of arm on all baselines gave LR chi2({int(balj.lr_dof)}) = {balj.lr_chi2:.1f}, p = {balj.p_joint:.2f}. "
    "Nothing suggests the randomization failed; with this many tests a stray p < 0.05 would not have been alarming either.\n")

add("## 5. Primary analysis: effect on `visit` (script `src/03_primary.py`; `results/03_primary.txt`, `.csv`)\n")
add("Estimator (plan.md): difference in visit rate between an e-mail arm and No E-Mail, all customers in the two arms as randomized, with a 95% CI (unpooled standard error). Holm adjustment across the two comparisons. "
    "I checked each estimate against a plain calculation of the two raw arm means and against OLS; they agree exactly.\n")
add("Decision rule, quoted word for word from plan.md:\n")
add("> Written before any outcome analysis. Applied to each primary comparison separately.\n>\n"
    "> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.\n"
    "> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.\n"
    "> - Small effect: if both \"Effect\" and \"No meaningful effect\" hold, the verdict is \"Small effect\": a real effect, below the 1 percentage point that matters.\n"
    "> - Otherwise: inconclusive.\n")
add("| Comparison | N (e-mail arm / No E-Mail) | Visit rate (e-mail / none) | Difference (pp) | 95% CI (pp) | p (unadj.) | Holm p | \"Effect\"? | \"No meaningful effect\"? | Verdict |")
add("|---|---|---|---|---|---|---|---|---|---|")
for r in (M, W):
    add(f"| {r.comparison} | {int(r.n1):,} / {int(r.n0):,} | {pp(r.mean1, 2)}% / {pp(r.mean0, 2)}% | {pp(r.diff, 3)} | {pp(r.ci_lo, 3)} to {pp(r.ci_hi, 3)} | {pv(r.p_raw)} | {pv(r.p_holm)} | {r.effect} | {r.no_meaningful} (upper bound {pp(r.ci_hi, 2)} pp vs 1 pp) | **{r.verdict}** |")
add("")
add(f"Applying the rule as written: for both comparisons the Holm-adjusted p is far below 0.05 and the estimate is above 0, so \"Effect\" holds. "
    f"The upper CI bounds ({pp(M.ci_hi)} and {pp(W.ci_hi)} pp) are above 1 pp, so \"No meaningful effect\" does not hold, and neither is \"Small effect\". Verdicts: Men's e-mail = **{M.verdict}**; Women's e-mail = **{W.verdict}**.\n")
add(f"Other specifications (reported, not primary; same samples): covariate-adjusted OLS gives {pp(M.adj_est)} pp (Men's, CI {pp(M.adj_lo)} to {pp(M.adj_hi)}) and {pp(W.adj_est)} pp (Women's, CI {pp(W.adj_lo)} to {pp(W.adj_hi)}); "
    f"logit average marginal effects give {pp(M.logit_ame)} and {pp(W.logit_ame)} pp. None changes the picture.\n")

add("### What the primary results say about the three mechanisms (plan.md's own contradiction rules)\n")
add(f"- **A (reminder, similar effect from both e-mails).** Plan's rule: contradicted if one arm meets \"Effect\" while the other meets \"No meaningful effect\". Result: both arms meet \"Effect\", neither meets \"No meaningful effect\", so A is **not contradicted by the plan's rule**. "
    f"The plan's rule does not test whether the two effects are equal. Separately, I computed the Men's-minus-Women's visit difference, {pp(vis_mw['diff'])} pp (95% CI {pp(vis_mw.ci_lo)} to {pp(vis_mw.ci_hi)}); \"similar amounts\" is a stretch if a 3-point gap matters, but I have no rule for that and give no verdict.")
add(f"- **C (no net effect).** Contradicted if either primary comparison meets \"Effect\": both do, so **C is contradicted** for the two-week visit outcome.")
add("- **B (relevance)**: see section 7.\n")

add("## 6. Secondary outcomes (script `src/04_secondary.py`; `results/04_secondary.txt`, `.csv`). Estimates only, no verdicts\n")
add("Same estimator (difference in means, unpooled 95% CI) on all customers in the two arms compared. `spend` counts non-buyers as 0.\n")
add("| Outcome | Comparison | N (arm / ref) | Mean (arm / ref) | Difference | 95% CI | p (unadj.) |")
add("|---|---|---|---|---|---|---|")
for oc in ["conversion", "spend"]:
    for cmpn in ["Mens E-Mail vs No E-Mail", "Womens E-Mail vs No E-Mail"]:
        s = srow(oc, cmpn)
        if oc == "conversion":
            vals = f"{pp(s.mean_arm, 3)}% / {pp(s.mean_ref, 3)}% | {pp(s['diff'], 3)} pp | {pp(s.ci_lo, 3)} to {pp(s.ci_hi, 3)} pp"
        else:
            vals = f"${s.mean_arm:.3f} / ${s.mean_ref:.3f} | ${s['diff']:.3f} | ${s.ci_lo:.3f} to ${s.ci_hi:.3f}"
        add(f"| {oc} | {cmpn} | {int(s.n_arm):,} / {int(s.n_ref):,} | {vals} | {pv(s.p)} |")
add("")
add(f"Purchases are rare ({int(chk.n_buyers)} buyers in all), so the spend estimates rest on few people and the normal-approximation intervals are approximate (spend is very skewed). The direction matches the visit results: both e-mails are associated with more purchases and more spend per customer than No E-Mail.\n")

add("## 7. Heterogeneity\n")
add("### Confirmatory (planned): e-mail x matching past purchase, outcome `visit` (script `src/05_heterogeneity.py`; `results/05_confirmatory.txt`, `.csv`)\n")
add("Model: linear probability (OLS, robust SEs) of `visit` on arm x past-purchase indicator, within the e-mail arm plus No E-Mail. The interaction is the effect among past buyers of the category minus the effect among non-buyers. Checked against the raw subgroup differences: identical.\n")
add("| E-mail x flag | N (two arms) | Effect if flag = 0 (pp) | Effect if flag = 1 (pp) | Interaction (pp) | 95% CI (pp) | p | Counts against B (plan's rule)? |")
add("|---|---|---|---|---|---|---|---|")
for c in (CM, CW):
    add(f"| {c.arm} x {c.var} | {int(c.n):,} | {pp(c.eff_group0)} (N {int(c.n0_arm):,} / {int(c.n0_ref):,}) | {pp(c.eff_group1)} (N {int(c.n1_arm):,} / {int(c.n1_ref):,}) | {pp(c.inter)} | {pp(c.lo)} to {pp(c.hi)} | {pv(c.p)} | {c.against_B} |")
add("")
add("Plan's rule for \"against B\": the interaction is not significant **and** its CI excludes differences larger than the smallest effect that matters; or a significant negative interaction. "
    "The plan does not define the smallest effect that matters for an interaction; I used 1 pp, the plan's break-even visit lift (my reading, logged as choice 10).\n")
add(f"- **Women's e-mail:** the interaction is large and significant (Holm p {pv(CW.p_holm)}) and positive; the effect among customers who had not bought women's items is small but still above 0 ({pp(CW.eff_group0)} pp). This pattern is what mechanism B predicts, and the plan's rule does not count against B.")
add(f"- **Men's e-mail:** the interaction ({pp(CM.inter)} pp) is not significant at 0.05, but its CI ({pp(CM.lo)} to {pp(CM.hi)} pp) does **not** exclude differences larger than 1 pp, so the plan's rule does not count against B either. "
    f"The plan's rules therefore give no verdict on B for the Men's e-mail: the interval is compatible both with no difference and with a difference of up to {pp(CM.hi)} pp. Descriptively, the Men's e-mail raised visits by {pp(CM.eff_group0)} pp even among customers who had not bought men's items, which is not what an effect \"concentrated\" in matching buyers would look like. The plan has no rule that turns this into a verdict, so I give none. "
    f"(On the logit scale the same interaction has p = {CM.logit_inter_p:.2f}, i.e. the *relative* effect is almost identical in the two groups; the 'difference in pp' reading is sensitive to the scale, one reason to be cautious.)\n")
add("### Exploratory (not planned as confirmatory; no verdicts)\n")
add("Subgroups: recency (bins 1-3, 4-6, 7-9, 10-12 months), history (<$200, $200-$500, >=$500), zip_code, newbie, channel; each for both e-mails on `visit`. "
    "Script `src/05_heterogeneity.py`; full per-subgroup estimates with N and CIs in `results/05_exploratory.txt` and `.csv`. Interaction tests (Wald, robust SE) for 10 arm-by-subgroup combinations:\n")
add("| E-mail | Subgroup variable (EXPLORATORY) | N (two arms) | Wald chi2 (df) | p (unadj.) | Holm p over the 10 tests |")
add("|---|---|---|---|---|---|")
for o in exo.itertuples():
    add(f"| {o.arm} | {o.subgroup} | {int(o.n):,} | {o.chi2:.2f} ({int(o.df)}) | {pv(o.p)} | {pv(o.p_holm_10)} |")
add("")
n05 = int((exo.p < 0.05).sum())
n05h = int((exo.p_holm_10 < 0.05).sum())
add(f"{n05} of {len(exo)} exploratory interaction tests have unadjusted p < 0.05 ({', '.join(f'{o.arm} x {o.subgroup}, p = {pv(o.p)}' for o in exo[exo.p < 0.05].itertuples()) or 'none'}); {n05h} survive Holm adjustment over the 10 tests. "
    f"With {len(exo)} tests, about {0.05*len(exo):.1f} nominal hits would be expected by chance alone if no heterogeneity existed, so a lone nominal hit is weak evidence. "
    f"Subgroup effects whose 95% CI includes 0 or lies below 0: {int((exr.ci_lo <= 0).sum())} of {len(exr)} subgroup estimates "
    f"(smallest lower CI bound: {pp(exr.ci_lo.min())} pp, in {exr.loc[exr.ci_lo.idxmin(), 'arm']} x {exr.loc[exr.ci_lo.idxmin(), 'subgroup']} = {exr.loc[exr.ci_lo.idxmin(), 'level']}).\n")

add("## 8. What the design supports, and what it does not\n")
add("- **Causal reading of the arm comparisons:** supported by random assignment (README and plan.md state customers were randomized in equal thirds) and by the balance results in section 4. I did not witness the randomization, so \"randomized\" rests on the README.")
add("- **What is estimated:** the effect of being *assigned* an e-mail on outcomes within two weeks, among customers who had purchased within the previous year. It does not say anything about customers outside that group, nor about effects beyond two weeks (C could still hold over a longer horizon, e.g. if the visits are pulled forward from later).")
add("- **Heterogeneity by `mens`/`womens` etc.:** these are baseline characteristics and were not randomized. The interaction says the effect differs across these groups; it does not say that *having bought the category* is what causes the difference (buyers of a category differ from non-buyers in other ways, e.g. the two flags overlap and correlate with other traits).")
add("- **Mechanisms:** the test estimates net effects and cannot separate A, B and C (plan.md says so). Section 5 and 7 only apply the plan's contradiction rules.\n")

add("## 9. Choices I made without asking, and what I am unsure about\n")
add("Full log: `choices.md`. Main points:\n")
add("- Primary estimator details left open by plan.md: unpooled SE with normal reference, two-sided p-values, Holm across the two primary comparisons only; the decision-rule CI is the ordinary (not Holm-widened) 95% CI. The upper bounds are so far from 1 pp that no reasonable alternative would change a verdict.")
add(f"- I used 1 pp as \"the smallest effect that matters\" for the interaction in the \"against B\" rule. Plan.md defines 1 pp for the visit effect only; applying it to the interaction is my reading. A different threshold would change the Men's e-mail reading only if it were above {pp(max(abs(CM.lo), abs(CM.hi)))} pp (the larger absolute CI end).")
add("- The interaction model is a linear probability model (scale = percentage points, same as the primary estimand); the logit version gives a very different p for the Men's interaction (see section 7).")
add("- Exploratory subgroup bins for `recency` and `history` are my own, set before running the subgroup analysis (after the primary results were known); different bins could give different p-values.")
add("- The extra Men's-vs-Women's comparison and the covariate-adjusted/logit specifications are additions of mine, not in plan.md, and are labelled as such.")
add("- **Unsure:** (1) whether assigned customers actually received/opened the e-mail (data silent), so effects are about assignment; (2) how \"visit\" was recorded is not documented; (3) the Men's-e-mail interaction is imprecise, so I cannot say whether B holds for it; (4) spend and conversion rest on very few buyers. "
    "I did not look up the study and do not draw on any memory of it. No `mistakes.md` exists; plan.md was not changed.\n")

add("## 10. Where each number comes from\n")
add("| Script | Output in `results/` | Content |\n|---|---|---|\n"
    "| `src/00_deidentify.py` | `data/derived/email_clean.csv` | column whitelist copy (no identifiers existed) |\n"
    "| `src/01_data_checks.py` | `01_data_checks.txt/.csv` | missing values, coding, consistency |\n"
    "| `src/02_balance.py` | `02_balance_table.csv`, `02_balance_joint.txt/.csv` | balance |\n"
    "| `src/03_primary.py` | `03_primary.txt/.csv` | primary estimates and verdicts |\n"
    "| `src/04_secondary.py` | `04_secondary.txt/.csv` | conversion, spend (+ extra Men's vs Women's) |\n"
    "| `src/05_heterogeneity.py` | `05_confirmatory.*`, `05_exploratory*.csv/.txt` | interactions and subgroups |\n"
    "| `src/06_summary.py` | `summary.md` | this document |\n")

open(R + "summary.md", "w").write("\n".join(L))
print("wrote results/summary.md,", len("\n".join(L)), "characters")
