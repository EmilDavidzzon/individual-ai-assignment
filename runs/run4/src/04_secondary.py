"""Step 4: secondary outcomes purchase and spend (no verdicts, per plan.md).

Input : data/derived/analysis.csv
Output: results/secondary.csv
spend is per customer, with non-buyers counted as 0 kr. Estimator: difference in
means, Neyman SE, normal 95% CI, unadjusted p. Check: OLS-HC2 on the same sample.
Extra for spend (skewed): stratified percentile bootstrap CI, 5,000 resamples, seed 20261119.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from stats_helpers import ARMS, two_arm, diff_means, ols_hc2

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/analysis.csv")
rng = np.random.default_rng(20261119)
B = 5000

rows = []
for outcome in ["purchase", "spend"]:
    for lab in ARMS:
        d = two_arm(df, lab)
        y1 = d.loc[d["T"] == 1, outcome].to_numpy(float)
        y0 = d.loc[d["T"] == 0, outcome].to_numpy(float)
        r = diff_means(y1, y0)
        m = ols_hc2(f"{outcome} ~ T", d)
        assert np.isclose(m.params["T"], r["estimate"]) and np.isclose(m.bse["T"], r["se"], rtol=1e-6) and int(m.nobs) == r["n_treat"] + r["n_control"]
        row = dict(comparison=f"{lab} newsletter vs No newsletter", outcome=outcome, **r,
                   ols_hc2_estimate=m.params["T"], ols_hc2_se=m.bse["T"], ols_n=int(m.nobs),
                   n_nonzero_treat=int((y1 > 0).sum()), n_nonzero_control=int((y0 > 0).sum()))
        if outcome == "spend":
            bs = np.empty(B)
            for b in range(B):
                bs[b] = y1[rng.integers(0, len(y1), len(y1))].mean() - y0[rng.integers(0, len(y0), len(y0))].mean()
            row["boot_ci_low"], row["boot_ci_high"] = np.percentile(bs, [2.5, 97.5])
        rows.append(row)

res = pd.DataFrame(rows)
res.to_csv(ROOT / "results/secondary.csv", index=False)
pd.set_option("display.width", 250)
print(res.T.to_string())
print("CHECK passed: OLS-HC2 reproduces each difference in means, SE and N.")
