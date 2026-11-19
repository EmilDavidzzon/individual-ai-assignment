"""Step 5: confirmatory heterogeneity on site_visit (plan.md).

Fiction newsletter x bought_fiction, Non-fiction newsletter x bought_nonfiction.
Input : data/derived/analysis.csv
Output: results/heterogeneity_confirmatory.csv  (subgroup effects + interaction)
        results/heterogeneity_confirmatory.md   (Against-B rule quoted and applied)
Interaction = (effect among past buyers of the genre) - (effect among non-buyers).
Model: two-arm saturated OLS site_visit ~ T*G with HC2 SE; checked against the
hand-computed difference of subgroup differences in means.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from stats_helpers import ARMS, two_arm, diff_means, holm, ols_hc2, Z

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/analysis.csv")
MID = 0.01
PAIRS = {"Fiction": "bought_fiction", "Non-fiction": "bought_nonfiction"}

rows = []
for lab, g in PAIRS.items():
    d = two_arm(df, lab)
    sub = {}
    for lev in [1, 0]:
        s = d[d[g] == lev]
        sub[lev] = diff_means(s.loc[s["T"] == 1, "site_visit"], s.loc[s["T"] == 0, "site_visit"])
    inter = sub[1]["estimate"] - sub[0]["estimate"]
    se = np.sqrt(sub[1]["se"] ** 2 + sub[0]["se"] ** 2)
    m = ols_hc2(f"site_visit ~ T * {g}", d)
    term = f"T:{g}"
    assert np.isclose(m.params[term], inter) and np.isclose(m.bse[term], se, rtol=1e-6)
    row = dict(comparison=f"{lab} newsletter vs No newsletter", moderator=g, N=len(d))
    for lev, nm in [(1, "bought"), (0, "not_bought")]:
        r = sub[lev]
        row.update({f"{nm}_mean_treat": r["mean_treat"], f"{nm}_mean_control": r["mean_control"],
                    f"{nm}_n_treat": r["n_treat"], f"{nm}_n_control": r["n_control"],
                    f"{nm}_effect": r["estimate"], f"{nm}_ci_low": r["ci_low"], f"{nm}_ci_high": r["ci_high"],
                    f"{nm}_p": r["p"]})
    row.update(interaction=inter, interaction_se=se, interaction_ci_low=inter - Z * se,
               interaction_ci_high=inter + Z * se, interaction_p=2 * stats.norm.sf(abs(inter / se)),
               ols_interaction=m.params[term], ols_interaction_se=m.bse[term], ols_n=int(m.nobs))
    rows.append(row)

res = pd.DataFrame(rows)
res["interaction_p_holm"] = holm(res.interaction_p)
# Against B (plan.md). Main readings (choices.md #10, #11): significant = unadjusted p < 0.05;
# "CI excludes differences larger than the smallest effect that matters" = upper bound < +1 pp.
res["not_significant"] = res.interaction_p >= 0.05
res["ci_upper_below_1pp"] = res.interaction_ci_high < MID
res["ci_inside_pm1pp"] = (res.interaction_ci_high < MID) & (res.interaction_ci_low > -MID)
res["sig_negative"] = (res.interaction_p < 0.05) & (res.interaction < 0)
res["against_B_main"] = (res.not_significant & res.ci_upper_below_1pp) | res.sig_negative
# alternative readings, reported for transparency
res["against_B_alt_twosided_ci"] = (res.not_significant & res.ci_inside_pm1pp) | res.sig_negative
res["against_B_alt_holm"] = ((res.interaction_p_holm >= 0.05) & res.ci_upper_below_1pp) | \
                            ((res.interaction_p_holm < 0.05) & (res.interaction < 0))
res.to_csv(ROOT / "results/heterogeneity_confirmatory.csv", index=False)
pd.set_option("display.width", 250)
print(res.T.to_string())
print("CHECK passed: OLS-HC2 interaction = difference of subgroup differences in means, same SE and N.")

pp = lambda x: f"{100*x:.2f}"
L = ["# Confirmatory heterogeneity (site_visit)", "", "Made by src/05_heterogeneity_confirmatory.py.",
     "Sample: the newsletter arm plus the No newsletter arm, all customers as randomized.",
     "Interaction = effect among past buyers of the newsletter's genre minus effect among non-buyers (percentage points).", "",
     "Rule (plan.md, verbatim):", "",
     "> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.",
     "> - A significant negative interaction (the newsletter works better on customers who did not buy that genre before) also counts against B.", "",
     "Readings taken (plan.md leaves these open; see choices.md #10-11): significant = unadjusted two-sided p < 0.05; "
     "'excludes differences larger than the smallest effect that matters' = 95% CI upper bound below +1 pp.", ""]
for _, r in res.iterrows():
    L += [f"## {r.comparison} x {r.moderator}", "",
          f"- Past buyers ({r.moderator} = 1): {pp(r.bought_mean_treat)}% vs {pp(r.bought_mean_control)}% "
          f"(N = {r.bought_n_treat} vs {r.bought_n_control}); effect {pp(r.bought_effect)} pp, 95% CI [{pp(r.bought_ci_low)}, {pp(r.bought_ci_high)}]",
          f"- Non-buyers ({r.moderator} = 0): {pp(r.not_bought_mean_treat)}% vs {pp(r.not_bought_mean_control)}% "
          f"(N = {r.not_bought_n_treat} vs {r.not_bought_n_control}); effect {pp(r.not_bought_effect)} pp, 95% CI [{pp(r.not_bought_ci_low)}, {pp(r.not_bought_ci_high)}]",
          f"- Interaction: {pp(r.interaction)} pp, 95% CI [{pp(r.interaction_ci_low)}, {pp(r.interaction_ci_high)}], "
          f"p = {r.interaction_p:.3g}, Holm-adjusted p = {r.interaction_p_holm:.3g}, N = {r.N}",
          f"- Not significant: {r.not_significant}; CI upper bound < 1 pp: {r.ci_upper_below_1pp}; significant negative: {r.sig_negative}",
          f"- **Counts against B (main reading): {'yes' if r.against_B_main else 'no'}**. "
          f"Alternative readings: CI inside ±1 pp -> {'yes' if r.against_B_alt_twosided_ci else 'no'}; Holm-adjusted significance -> {'yes' if r.against_B_alt_holm else 'no'}.", ""]
(ROOT / "results/heterogeneity_confirmatory.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
