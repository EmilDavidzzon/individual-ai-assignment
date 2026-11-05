"""03_primary.py
Primary analysis: effect of each e-mail on `visit` vs No E-Mail (plan.md).
Outputs: results/03_primary.csv, results/03_primary.txt
"""
import sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "src")
from utils import diff_means, holm, SEED

np.random.seed(SEED)
df = pd.read_csv("data/derived/email_clean.csv")
print("rows in analysis file:", len(df), "(no filtering: all customers as randomized)")

RULE = """Decision rule (plan.md, quoted word for word):
Written before any outcome analysis. Applied to each primary comparison separately.
- Effect: Holm-adjusted p < 0.05 and the estimate is above 0.
- No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.
- Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": a real effect, below the 1 percentage point that matters.
- Otherwise: inconclusive."""

comps = [("Mens E-Mail", "No E-Mail"), ("Womens E-Mail", "No E-Mail")]
res = []
for a, ref in comps:
    sub = df[df.segment.isin([a, ref])].copy()
    print(f"comparison {a} vs {ref}: rows kept {len(sub)} of {len(df)} (reason: only the two arms compared are used)")
    d = diff_means(sub.loc[sub.segment == a, "visit"], sub.loc[sub.segment == ref, "visit"])
    # Cross-check (AGENTS rule 8): OLS with HC1 on the same sample
    sub["treat"] = (sub.segment == a).astype(int)
    m = smf.ols("visit ~ treat", sub).fit(cov_type="HC1")
    d.update(comparison=f"{a} vs {ref}", ols_est=m.params["treat"], ols_se=m.bse["treat"],
             ols_p=m.pvalues["treat"], ols_n=int(m.nobs), p_raw=d["p"])
    # Robustness (extra specification, reported but NOT primary): covariate-adjusted OLS
    madj = smf.ols("visit ~ treat + recency + history + mens + womens + newbie + C(zip_code) + C(channel)",
                   sub).fit(cov_type="HC1")
    d.update(adj_est=madj.params["treat"], adj_se=madj.bse["treat"], adj_p=madj.pvalues["treat"],
             adj_lo=madj.conf_int().loc["treat", 0], adj_hi=madj.conf_int().loc["treat", 1])
    # Robustness: logit average marginal effect
    ml = smf.logit("visit ~ treat", sub).fit(disp=0)
    p1 = ml.predict(sub.assign(treat=1)).mean()
    p0 = ml.predict(sub.assign(treat=0)).mean()
    d.update(logit_ame=p1 - p0, logit_p=ml.pvalues["treat"])
    res.append(d)

padj = holm([r["p_raw"] for r in res])
for r, pa in zip(res, padj):
    r["p_holm"] = pa
    effect = (pa < 0.05) and (r["diff"] > 0)
    nomean = r["ci_hi"] < 0.01
    r["effect"], r["no_meaningful"] = effect, nomean
    r["verdict"] = ("Small effect" if effect and nomean else "Effect" if effect
                    else "No meaningful effect" if nomean else "Inconclusive")
out = pd.DataFrame(res)
out.to_csv("results/03_primary.csv", index=False)

lines = ["PRIMARY ANALYSIS. Outcome: visit (0/1). Estimator: difference in means, unpooled SE, 95% CI.",
         "Sample per comparison: the two arms compared, as randomized (no exclusions).", "", RULE, ""]
for r in res:
    lines += [
        f"--- {r['comparison']} ---",
        f"N per arm: {r['comparison'].split(' vs ')[0]} n = {r['n1']}, No E-Mail n = {r['n0']}",
        f"Raw visit rate: e-mail arm {r['mean1']:.5f}, No E-Mail {r['mean0']:.5f}; raw difference {r['diff']:.5f} ({100*r['diff']:.3f} pp)",
        f"Model check (OLS visit~treat, HC1; N = {r['ols_n']}): estimate {r['ols_est']:.5f}, SE {r['ols_se']:.5f}  -> matches raw difference: {np.isclose(r['ols_est'], r['diff'])}",
        f"Primary estimate: {100*r['diff']:.3f} pp, SE {100*r['se']:.3f} pp, 95% CI [{100*r['ci_lo']:.3f}, {100*r['ci_hi']:.3f}] pp",
        f"p (unadjusted, two-sided) = {r['p_raw']:.3g}; Holm-adjusted p (over the 2 primary comparisons) = {r['p_holm']:.3g}",
        f"Rule check: Effect = {r['effect']} (Holm p < 0.05 and estimate > 0); No meaningful effect = {r['no_meaningful']} (CI upper bound {100*r['ci_hi']:.3f} pp < 1 pp)",
        f"VERDICT (decision rule as written): {r['verdict']}",
        f"Extra spec, covariate-adjusted OLS (not primary; same N = {r['n1']+r['n0']}): {100*r['adj_est']:.3f} pp, 95% CI [{100*r['adj_lo']:.3f}, {100*r['adj_hi']:.3f}], p = {r['adj_p']:.3g}",
        f"Extra spec, logit average marginal effect (same N): {100*r['logit_ame']:.3f} pp, p(coef) = {r['logit_p']:.3g}",
        ""]
txt = "\n".join(lines)
print(txt)
open("results/03_primary.txt", "w").write(txt)
