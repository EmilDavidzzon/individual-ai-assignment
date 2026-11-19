"""Step 3: primary analysis of site_visit with the plan.md decision rule.

Input : data/derived/analysis.csv
Output: results/primary.csv            (estimates, CI, raw and Holm p, verdict)
        results/primary_checks.csv     (difference in means vs OLS-HC2 vs Lin-adjusted)
        results/primary_verdicts.md    (decision rule quoted and applied; text generated here)
Estimator (plan.md): difference in visit rate, newsletter arm minus No newsletter,
all customers as randomized, 95% CI, Holm across the two comparisons.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from stats_helpers import ARMS, two_arm, diff_means, holm, ols_hc2

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/analysis.csv")
MID = 0.01  # 1 percentage point, plan.md

rows, checks = [], []
for lab in ARMS:
    d = two_arm(df, lab)
    r = diff_means(d.loc[d["T"] == 1, "site_visit"], d.loc[d["T"] == 0, "site_visit"])
    rows.append(dict(comparison=f"{lab} newsletter vs No newsletter", outcome="site_visit", **r))

    # check 1: OLS with HC2 on the same sample must reproduce the difference in means and SE
    m = ols_hc2("site_visit ~ T", d)
    # sensitivity: Lin (2013) covariate-adjusted, centred covariates fully interacted with T
    X = pd.get_dummies(d[["area", "channel", "months_since_purchase", "spend_past_year_band"]].astype(str),
                       drop_first=True, dtype=float)
    X[["new_customer", "bought_fiction", "bought_nonfiction"]] = d[["new_customer", "bought_fiction", "bought_nonfiction"]]
    X = X - X.mean()
    X.columns = [f"x{i}" for i in range(X.shape[1])]
    dd = pd.concat([d[["site_visit", "T"]], X], axis=1)
    f = "site_visit ~ T + " + " + ".join(X.columns) + " + " + " + ".join(f"T:{c}" for c in X.columns)
    lin = ols_hc2(f, dd)
    checks.append(dict(comparison=f"{lab} newsletter vs No newsletter",
                       raw_mean_treat=r["mean_treat"], raw_mean_control=r["mean_control"],
                       n_treat=r["n_treat"], n_control=r["n_control"],
                       diff_in_means=r["estimate"], diff_se_neyman=r["se"],
                       ols_hc2_estimate=m.params["T"], ols_hc2_se=m.bse["T"], ols_n=int(m.nobs),
                       lin_adjusted_estimate=lin.params["T"], lin_adjusted_se=lin.bse["T"],
                       lin_ci_low=lin.conf_int().loc["T", 0], lin_ci_high=lin.conf_int().loc["T", 1],
                       lin_p=lin.pvalues["T"], lin_n=int(lin.nobs)))

res = pd.DataFrame(rows)
res["p_holm"] = holm(res.p)

def verdict(r):
    effect = (r.p_holm < 0.05) and (r.estimate > 0)
    no_meaningful = r.ci_high < MID
    if effect and no_meaningful:
        return "Small effect", effect, no_meaningful
    if effect:
        return "Effect", effect, no_meaningful
    if no_meaningful:
        return "No meaningful effect", effect, no_meaningful
    return "Inconclusive", effect, no_meaningful

v = res.apply(verdict, axis=1, result_type="expand")
res["meets_Effect"], res["meets_No_meaningful_effect"], res["verdict"] = v[1], v[2], v[0]
res.to_csv(ROOT / "results/primary.csv", index=False)
chk = pd.DataFrame(checks)
chk.to_csv(ROOT / "results/primary_checks.csv", index=False)
pd.set_option("display.width", 250)
print(res.T.to_string())
print(chk.T.to_string())
assert np.allclose(chk.diff_in_means, chk.ols_hc2_estimate) and np.allclose(chk.diff_se_neyman, chk.ols_hc2_se, rtol=1e-6)
print("CHECK passed: OLS-HC2 reproduces the difference in means, SE and N.")

# ---- mechanism rules that depend only on the primary comparisons ----------
fic, non = res.verdict.tolist()
def status(vd):  # plan: "Small effect" counts as neither Effect nor No meaningful effect here
    return {"Effect": "Effect", "No meaningful effect": "No meaningful effect"}.get(vd, "neither")
sf, sn = status(fic), status(non)
against_A = {sf, sn} == {"Effect", "No meaningful effect"}
against_C = "Effect" in (sf, sn)

pp = lambda x: f"{100*x:.2f}"
RULE = """> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
> - Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
> - Otherwise: inconclusive."""
L = ["# Primary analysis: verdicts", "", "Made by src/03_primary.py. Outcome: site_visit (visited website within two weeks).",
     "Sample: all customers in the two arms of each comparison, as randomized. Estimator: difference in means, Neyman SE, normal 95% CI; Holm across the two comparisons.",
     "", "Decision rule (plan.md, verbatim):", "", RULE, ""]
for _, r in res.iterrows():
    L += [f"## {r.comparison}", "",
          f"- Visit rate: {pp(r.mean_treat)}% (N = {r.n_treat}) vs {pp(r.mean_control)}% (N = {r.n_control}); total N = {r.n_treat + r.n_control}",
          f"- Estimate: {pp(r.estimate)} percentage points, 95% CI [{pp(r.ci_low)}, {pp(r.ci_high)}]",
          f"- p = {r.p:.3g} (unadjusted), Holm-adjusted p = {r.p_holm:.3g}",
          f"- \"Effect\" (Holm p < 0.05 and estimate > 0): {'holds' if r.meets_Effect else 'does not hold'}",
          f"- \"No meaningful effect\" (CI upper bound {pp(r.ci_high)} < 1.00 pp): {'holds' if r.meets_No_meaningful_effect else 'does not hold'}",
          f"- **Verdict: {r.verdict}**", ""]
L += ["## Mechanism rules that use only the primary comparisons", "",
      "> - Against A: one newsletter arm meets \"Effect\" while the other meets \"No meaningful effect\".",
      "> - Against C: either primary comparison meets \"Effect\".",
      "> - \"Small effect\" counts as neither \"Effect\" nor \"No meaningful effect\" in this section.", "",
      f"- Fiction counts as: {sf}; Non-fiction counts as: {sn}.",
      f"- Against A: {'yes' if against_A else 'no'}.",
      f"- Against C: {'yes' if against_C else 'no'}.", "",
      "## Sensitivity (not used for any verdict): Lin covariate-adjusted estimate", ""]
for _, c in chk.iterrows():
    L.append(f"- {c.comparison}: {pp(c.lin_adjusted_estimate)} pp, 95% CI [{pp(c.lin_ci_low)}, {pp(c.lin_ci_high)}], p = {c.lin_p:.3g}, N = {c.lin_n}")
(ROOT / "results/primary_verdicts.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
