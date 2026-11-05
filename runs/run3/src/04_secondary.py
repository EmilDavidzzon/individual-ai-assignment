"""04_secondary.py
Secondary outcomes (plan.md): `conversion` and `spend` (non-spenders = 0), each e-mail arm vs No E-Mail.
Difference in means, unpooled SE, 95% CI. No verdicts, no multiplicity adjustment.
Also (additional, NOT in plan.md, labelled as such): Mens E-Mail vs Womens E-Mail for all three outcomes.
Outputs: results/04_secondary.csv, results/04_secondary.txt
"""
import sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "src")
from utils import diff_means, SEED

np.random.seed(SEED)
df = pd.read_csv("data/derived/email_clean.csv")
print("rows in analysis file:", len(df), "(no filtering)")

rows = []
pairs = [("Mens E-Mail", "No E-Mail", "planned"), ("Womens E-Mail", "No E-Mail", "planned"),
         ("Mens E-Mail", "Womens E-Mail", "additional (not in plan)")]
for outcome in ["conversion", "spend", "visit"]:
    for a, ref, status in pairs:
        if outcome == "visit" and status == "planned":
            continue  # primary outcome already reported by 03_primary.py
        sub = df[df.segment.isin([a, ref])].copy()
        d = diff_means(sub.loc[sub.segment == a, outcome], sub.loc[sub.segment == ref, outcome])
        sub["treat"] = (sub.segment == a).astype(int)
        m = smf.ols(f"{outcome} ~ treat", sub).fit(cov_type="HC1")
        assert np.isclose(m.params["treat"], d["diff"])  # model vs raw difference (rule 8)
        rows.append(dict(outcome=outcome, comparison=f"{a} vs {ref}", status=status,
                         n_arm=d["n1"], n_ref=d["n0"], mean_arm=d["mean1"], mean_ref=d["mean0"],
                         diff=d["diff"], ci_lo=d["ci_lo"], ci_hi=d["ci_hi"], p=d["p"],
                         ols_est=m.params["treat"], ols_n=int(m.nobs)))
out = pd.DataFrame(rows)
out.to_csv("results/04_secondary.csv", index=False)

lines = ["SECONDARY OUTCOMES. Estimator: difference in means (arm minus reference), unpooled SE, 95% CI. No verdicts.",
         "Sample per row: the two arms compared, as randomized. N per arm shown.",
         "conversion: difference in purchase rate (proportion; x100 = percentage points). spend: US dollars per customer (0 if no purchase).", ""]
for r in rows:
    scale, unit = (100, "pp") if r["outcome"] != "spend" else (1, "$")
    lines.append(f"[{r['status']}] {r['outcome']}: {r['comparison']} | N = {r['n_arm']} vs {r['n_ref']} | "
                 f"means {r['mean_arm']:.5f} vs {r['mean_ref']:.5f} | diff {scale*r['diff']:.3f} {unit}, "
                 f"95% CI [{scale*r['ci_lo']:.3f}, {scale*r['ci_hi']:.3f}], p = {r['p']:.3g} | "
                 f"OLS check estimate {scale*r['ols_est']:.3f} {unit} (N = {r['ols_n']})")
# descriptive context for spend
s = df.groupby("segment").agg(n=("spend", "size"), buyers=("conversion", "sum"), spend_mean=("spend", "mean"),
                              spend_max=("spend", "max"))
s["mean_spend_among_buyers"] = df[df.conversion == 1].groupby("segment")["spend"].mean()
lines += ["", "Descriptives by arm (all customers):", s.round(4).to_string(),
          "", "Note: spend is highly skewed (very few buyers); the normal-approximation CI for mean spend is approximate."]
txt = "\n".join(lines)
print(txt)
open("results/04_secondary.txt", "w").write(txt)
