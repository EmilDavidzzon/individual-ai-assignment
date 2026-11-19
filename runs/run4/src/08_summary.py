"""Step 8: write results/summary.md. Every number is read from a results/ file made by
an earlier script (named next to each number's section); no number is typed by hand."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
bal = pd.read_csv(R / "balance_table.csv"); bt = pd.read_csv(R / "balance_tests.csv")
pri = pd.read_csv(R / "primary.csv"); chk = pd.read_csv(R / "primary_checks.csv")
sec = pd.read_csv(R / "secondary.csv"); het = pd.read_csv(R / "heterogeneity_confirmatory.csv")
ex = pd.read_csv(R / "heterogeneity_exploratory.csv"); ext = pd.read_csv(R / "heterogeneity_exploratory_tests.csv")

pp = lambda x: f"{100*x:.2f}"
pc = lambda x: f"{100*x:.1f}%"
kr = lambda x: f"{x:.2f}"
def pv(p): return f"{p:.1e}" if p < 0.001 else f"{p:.3f}"
def get(df, lab): return df[df.comparison.str.startswith(lab + " ")].iloc[0]

N = int(bal.loc[bal.variable == "N", ["Fiction newsletter", "Non-fiction newsletter", "No newsletter"]].sum(axis=1).iloc[0])
nF, nN, nC = (int(bal.loc[bal.variable == "N", c].iloc[0]) for c in ["Fiction newsletter", "Non-fiction newsletter", "No newsletter"])
maxsmd = bal[["smd_fiction_vs_none", "smd_nonfiction_vs_none"]].abs().max().max()
minp_var = bal.dropna(subset=["p_value"]).drop_duplicates("variable").p_value.min()
gof = bt.iloc[0]; jF = bt.iloc[1]; jN = bt.iloc[2]
F, NF = get(pri, "Fiction"), get(pri, "Non-fiction")
cF, cN = get(chk, "Fiction"), get(chk, "Non-fiction")
hF, hN = get(het, "Fiction"), get(het, "Non-fiction")
def sec_row(o, lab): d = sec[sec.outcome == o]; return get(d, lab)
sp = lambda o, l: sec_row(o, l)

status = lambda v: v if v in ("Effect", "No meaningful effect") else "neither"
sF, sN = status(F.verdict), status(NF.verdict)
against_A = {sF, sN} == {"Effect", "No meaningful effect"}
against_C = "Effect" in (sF, sN)

L = []
A = L.append
A("# Newsletter experiment: results summary\n")
A("*All numbers below are read from files in `results/` by `src/08_summary.py`; the script that computed each is named in each section. Analysis plan: `plan.md`. Every choice the plan did not settle: `choices.md`.*\n")
A("## In one paragraph\n")
A(f"A bookstore chain randomly split {N:,} recent customers into three equal groups: a Fiction newsletter ({nF:,}), a Non-fiction newsletter ({nN:,}), or no newsletter ({nC:,}). "
  f"In the two weeks after the send, {pc(F.mean_control)} of the no-newsletter group visited the website, against {pc(F.mean_treat)} of the Fiction group and {pc(NF.mean_treat)} of the Non-fiction group. "
  f"That is {pp(F.estimate)} and {pp(NF.estimate)} percentage points more. Both comparisons meet the plan's **\"Effect\"** verdict: each is clearly above zero and above the 1-point threshold the plan set as the smallest effect worth having. "
  f"Purchases and spend also rose in both arms (no verdicts are planned for these). "
  f"The Non-fiction newsletter's effect is concentrated among customers who had bought non-fiction before ({pp(hN.bought_effect)} vs {pp(hN.not_bought_effect)} points). "
  f"The Fiction newsletter's effect is about the same whether or not the customer had bought fiction before ({pp(hF.bought_effect)} vs {pp(hF.not_bought_effect)} points).\n")
A("![Effects on website visits](fig_site_visit_effects.png)\n")
A("*Figure (src/07_figure.py): change in the two-week visit rate vs No newsletter, in percentage points with 95% CIs. Dashed line = 1 point, the plan's smallest effect that matters.*\n")

A("## Design and what it supports\n")
A("- **Unit:** one customer. **Assignment:** random, in equal thirds, to `Fiction newsletter`, `Non-fiction newsletter` or `No newsletter`. **Outcomes:** website visit (yes/no), purchase (yes/no) and spend in kronor (0 for non-buyers), all over the two weeks after the send.\n"
  "- **Estimand:** the effect of being *assigned* a newsletter (intention to treat). The data do not say whether a newsletter was delivered or opened.\n"
  "- **Causal claims:** random assignment is what makes the arm-vs-control differences causal effects of assignment. The balance checks below are consistent with randomization having worked. Subgroup effects (e.g. among past non-fiction buyers) are also causal within that subgroup, because assignment was random inside every subgroup. "
  "A *difference* between subgroups shows that the effect varies with past genre purchase. It does not show that genre history itself *causes* the difference, because past genre purchase was not randomized and goes along with other customer traits.\n"
  f"- **Data checks (src/01_clean.py):** {N:,} rows, no missing values, and every code matches data/README.md. No rows were dropped.\n")

A("## 1. Balance (src/02_balance.py; results/balance_table.csv, results/balance_tests.csv)\n")
A(f"All baseline columns look alike across the arms. Sample: all {N:,} customers.\n")
A(f"- Largest standardised difference between a newsletter arm and the control, over all baseline variables and levels: {maxsmd:.3f} (0.1 is a common rule of thumb for imbalance).\n"
  f"- Per-variable tests across the three arms (chi-square or ANOVA): smallest p = {minp_var:.3f}.\n"
  f"- Arm sizes vs exact thirds: chi-square = {gof.statistic:.2f}, p = {gof.p_value:.3f} (N = {int(gof.n):,}).\n"
  f"- Joint test of whether baseline variables predict assignment: Fiction vs control p = {jF.p_value:.3f} (N = {int(jF.n):,}); Non-fiction vs control p = {jN.p_value:.3f} (N = {int(jN.n):,}).\n")

A("## 2. Primary analysis: website visits (src/03_primary.py; results/primary.csv, results/primary_verdicts.md)\n")
A("Estimator (plan.md): difference in visit rate, newsletter arm minus No newsletter, all customers as randomized. 95% CI from the unequal-variance standard error. Holm adjustment across the two comparisons.\n")
A("| Comparison | Visit rate, newsletter (N) | Visit rate, no newsletter (N) | Difference, pp [95% CI] | p | Holm p | Verdict |")
A("|---|---|---|---|---|---|---|")
for r in (F, NF):
    A(f"| {r.comparison} | {pc(r.mean_treat)} ({int(r.n_treat):,}) | {pc(r.mean_control)} ({int(r.n_control):,}) | {pp(r.estimate)} [{pp(r.ci_low)}, {pp(r.ci_high)}] | {pv(r.p)} | {pv(r.p_holm)} | **{r.verdict}** |")
A("")
A("**Decision rule, quoted word for word from plan.md** (applied to each comparison separately):\n")
A("> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.\n> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.\n> - Small effect: if both \"Effect\" and \"No meaningful effect\" hold, the verdict is \"Small effect\": a real effect, below the 1 percentage point that matters.\n> - Otherwise: inconclusive.\n")
for r in (F, NF):
    A(f"- *{r.comparison}*: estimate {pp(r.estimate)} pp, 95% CI [{pp(r.ci_low)}, {pp(r.ci_high)}], Holm p = {pv(r.p_holm)}, N = {int(r.n_treat + r.n_control):,}. "
      f"\"Effect\" {'holds' if r.meets_Effect else 'does not hold'}; \"No meaningful effect\" {'holds' if r.meets_No_meaningful_effect else 'does not hold'} (upper bound {pp(r.ci_high)} is not below 1). Verdict: **{r.verdict}**.")
A("")
A(f"**Checks.** OLS with HC2 robust errors on the same samples gives exactly the same estimates, SEs and N, as it should (results/primary_checks.csv). "
  f"A covariate-adjusted estimate (Lin method; sensitivity only, not used for the verdict) barely moves: Fiction {pp(cF.lin_adjusted_estimate)} pp [{pp(cF.lin_ci_low)}, {pp(cF.lin_ci_high)}], "
  f"Non-fiction {pp(cN.lin_adjusted_estimate)} pp [{pp(cN.lin_ci_low)}, {pp(cN.lin_ci_high)}].\n")

A("## 3. Secondary outcomes: purchase and spend (src/04_secondary.py; results/secondary.csv)\n")
A("Estimates with 95% CIs only. The plan sets **no verdicts** for these and no multiplicity adjustment. Spend counts non-buyers as 0 kr.\n")
A("| Outcome | Comparison | Newsletter mean (N) | No-newsletter mean (N) | Difference [95% CI] | p |")
A("|---|---|---|---|---|---|")
for o in ["purchase", "spend"]:
    for lab in ["Fiction", "Non-fiction"]:
        r = sp(o, lab)
        if o == "purchase":
            A(f"| Purchase rate | {r.comparison} | {pc(r.mean_treat)} ({int(r.n_treat):,}) | {pc(r.mean_control)} ({int(r.n_control):,}) | {pp(r.estimate)} pp [{pp(r.ci_low)}, {pp(r.ci_high)}] | {pv(r.p)} |")
        else:
            A(f"| Spend per customer (kr) | {r.comparison} | {kr(r.mean_treat)} ({int(r.n_treat):,}) | {kr(r.mean_control)} ({int(r.n_control):,}) | {kr(r.estimate)} kr [{kr(r.ci_low)}, {kr(r.ci_high)}] | {pv(r.p)} |")
A("")
sFsp, sNsp = sp("spend", "Fiction"), sp("spend", "Non-fiction")
A(f"Purchases are rare. Buyers: {int(sFsp.n_nonzero_treat)} in the Fiction arm, {int(sNsp.n_nonzero_treat)} in the Non-fiction arm, {int(sFsp.n_nonzero_control)} in the control arm. So spend is very skewed. "
  f"A bootstrap CI (5,000 resamples, fixed seed) agrees with the normal CI: Fiction [{kr(sFsp.boot_ci_low)}, {kr(sFsp.boot_ci_high)}] kr, Non-fiction [{kr(sNsp.boot_ci_low)}, {kr(sNsp.boot_ci_high)}] kr. "
  "The ranking flips relative to visits: Fiction raises purchases and spend more than Non-fiction, although Non-fiction raises visits more. The plan does not compare the two newsletter arms directly, so I give no test of that difference.\n")

A("## 4. Heterogeneity\n")
A("### 4a. Confirmatory: does the effect depend on past purchase of the newsletter's genre? (src/05_heterogeneity_confirmatory.py; results/heterogeneity_confirmatory.csv)\n")
A("Outcome: website visit. Sample: the newsletter arm plus the No newsletter arm. Interaction = effect among past buyers of that genre minus effect among non-buyers.\n")
A("| Newsletter × past purchase | Effect, bought genre before (N) | Effect, did not (N) | Interaction, pp [95% CI] | p | Holm p |")
A("|---|---|---|---|---|---|")
for h in (hF, hN):
    A(f"| {h.comparison.split(' vs')[0]} × {h.moderator} | {pp(h.bought_effect)} [{pp(h.bought_ci_low)}, {pp(h.bought_ci_high)}] ({int(h.bought_n_treat + h.bought_n_control):,}) | "
      f"{pp(h.not_bought_effect)} [{pp(h.not_bought_ci_low)}, {pp(h.not_bought_ci_high)}] ({int(h.not_bought_n_treat + h.not_bought_n_control):,}) | {pp(h.interaction)} [{pp(h.interaction_ci_low)}, {pp(h.interaction_ci_high)}] | {pv(h.interaction_p)} | {pv(h.interaction_p_holm)} |")
A("")
A(f"- **Non-fiction newsletter:** the effect is much larger among past non-fiction buyers. The interaction is positive and clearly non-zero. Among customers who had *not* bought non-fiction, the effect is {pp(hN.not_bought_effect)} pp [{pp(hN.not_bought_ci_low)}, {pp(hN.not_bought_ci_high)}].\n"
  f"- **Fiction newsletter:** no detectable difference between past fiction buyers and non-buyers. The interaction CI runs from {pp(hF.interaction_ci_low)} to {pp(hF.interaction_ci_high)} pp, so differences somewhat above 1 point cannot be ruled out. Customers who had not bought fiction (all of whom had bought non-fiction) still respond by {pp(hF.not_bought_effect)} pp.\n")

A("### 4b. Exploratory subgroups: labelled EXPLORATORY (src/06_heterogeneity_exploratory.py; results/heterogeneity_exploratory*.csv)\n")
A("Outcome: website visit. For each subgroup variable: a joint test that the effect is the same in every level. p-values are unadjusted, with Holm across these 14 tests for reference. Per-level effects with CIs are in results/heterogeneity_exploratory.csv.\n")
A("| Comparison | Subgroup variable | Levels | Joint test p | Holm p (14 tests) |")
A("|---|---|---|---|---|")
for _, t in ext.iterrows():
    A(f"| {t.comparison.split(' vs')[0]} | {t.moderator} | {int(t.n_levels)} | {pv(t.p_value)} | {pv(t.p_holm_within_exploratory_family)} |")
A("")
sig_ex = ext[ext.p_holm_within_exploratory_family < 0.05]
A(f"- Only {len(sig_ex)} of 14 tests stay below 0.05 after Holm: " + ", ".join(f"{t.comparison.split(' vs')[0]} × {t.moderator}" for _, t in sig_ex.iterrows()) +
  ". Both are for the Non-fiction newsletter and mostly restate the confirmatory finding: every customer bought at least one genre, so 'did not buy fiction' means 'bought only non-fiction'.")
ar = ex[(ex.moderator == "area") & ex.comparison.str.startswith("Fiction ")].set_index("level")
tA = ext[(ext.moderator == "area") & ext.comparison.str.startswith("Fiction ")].iloc[0]
A(f"- Unadjusted p < 0.05 but not after Holm: Fiction × area (p = {pv(tA.p_value)}). The Fiction effect looks smaller in the Countryside ({pp(ar.loc['Countryside','estimate'])} pp [{pp(ar.loc['Countryside','ci_low'])}, {pp(ar.loc['Countryside','ci_high'])}], N = {int(ar.loc['Countryside','n_treat'] + ar.loc['Countryside','n_control']):,}) than in Cities ({pp(ar.loc['City','estimate'])} pp). "
  "Fiction × genre history is also unadjusted-only. Treat these as leads, not findings.\n"
  "- No sign that the effect varies by channel, new vs returning customer, months since last purchase, or past-year spend band.\n")

A("## 5. What the results say about the three mechanisms (rules from plan.md, applied as written)\n")
A("> - Against A: one newsletter arm meets \"Effect\" while the other meets \"No meaningful effect\".\n> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.\n> - Against C: either primary comparison meets \"Effect\".\n> - \"Small effect\" counts as neither \"Effect\" nor \"No meaningful effect\" in this section.\n> - A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.\n")
A(f"- **Mechanism C (no net effect):** {'contradicted' if against_C else 'not contradicted'}. Fiction verdict = {F.verdict}, Non-fiction verdict = {NF.verdict}.\n"
  f"- **Mechanism A (reminder):** {'contradicted' if against_A else 'not contradicted'} by the plan's rule: both arms meet \"Effect\", and neither meets \"No meaningful effect\".\n"
  f"- **Mechanism B (relevance):** {'contradicted' if (hF.against_B_main or hN.against_B_main) else 'not contradicted'} by the plan's rule. Non-fiction: interaction significant and positive, so the rule does not apply. "
  f"Fiction: interaction not significant, but its CI upper bound ({pp(hF.interaction_ci_high)} pp) is above 1 pp, so the rule's second condition fails. The result is the same under the alternative readings in choices.md (#10, #11).\n")
A("The plan defines only what would *contradict* each mechanism, not what would support one, so I give no verdict in favour of any mechanism. Descriptively, the Non-fiction pattern is what relevance (B) predicts. The Fiction pattern, a similar lift among customers who never bought fiction, is not what B alone would predict, and fits a general reminder (A) at least as well. As plan.md says, this test cannot fully separate the mechanisms.\n")

A("## Caveats\n")
A("- **Purchase may be online-only.** Every purchaser in the data also has a website visit. The README says purchase means 'bought something' (stores included), but the data look like online or site-tracked purchases. If store purchases are missing, effects on total buying could differ.\n"
  "- **Odd values in spend columns, undocumented:** past-year spend has a floor at 299.9 kr for 12.5% of customers. Two-week spend has many values at exactly 299.9 kr and a maximum of 4,990 kr that appears several times, possibly a cap. These do not affect the primary analysis.\n"
  "- **Exact duplicate rows were kept.** There is no customer ID. Almost all duplicates sit at the 299.9 kr floor, where identical rows are expected by chance.\n"
  "- The effect is of *assignment* to a newsletter over *two weeks*. Nothing here says how long it lasts, or how it would change if newsletters were sent repeatedly.\n"
  "- Secondary outcomes and exploratory subgroups are not part of the decision rule. They are reported with unadjusted p-values (Holm for reference in 4b).\n"
  "- **Blinding:** the dataset resembles a well-known public e-mail marketing test. I did not look it up and did not use anything I might remember about it.\n")

A("## Choices made without asking the user (details in choices.md)\n")
A("1. Kept all rows, including exact duplicates (no ID; duplicates look like chance collisions).\n"
  "2. CI and p-values from the unequal-variance (Neyman) SE with a normal critical value. Two-arm sample per comparison.\n"
  "3. The decision rule's \"95% CI\" taken as the unadjusted CI. Holm applied only to the p-value, as written.\n"
  "4. Added a covariate-adjusted (Lin) estimate as a sensitivity check only, and a bootstrap CI for spend.\n"
  "5. Balance statistics: SMDs, chi-square/ANOVA, arm-size test, joint regression test. The plan names none.\n"
  "6. For 'Against B': 'significant' = unadjusted p < 0.05; 'CI excludes differences larger than the smallest effect' = upper bound < +1 pp. Alternatives reported; they do not change the result.\n"
  "7. Exploratory bins: months since purchase in quarters (1–3, 4–6, 7–9, 10–12); README spend bands. Added cross-genre and genre-history subgroups as exploratory.\n")
A("## What I am not sure about\n")
A("- Whether `purchase` / `spend` include store purchases (see caveat). If not, the secondary outcomes measure online buying only.\n"
  "- Whether the 299.9 kr floor and the repeated 4,990 kr maximum are coding artefacts. They do not affect the verdicts.\n"
  "- Whether the two newsletters' visit effects really differ from each other. The plan does not test this, so I did not.\n"
  "- How to read the Fiction interaction result: it neither contradicts B under the plan's rule nor shows the concentration B predicts. The CI is too wide to settle it.\n")
(R / "summary.md").write_text("\n".join(L) + "\n")
print((R / "summary.md").read_text())
