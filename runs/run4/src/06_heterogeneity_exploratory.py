"""Step 6: EXPLORATORY heterogeneity on site_visit (labelled exploratory per plan.md).

Input : data/derived/analysis.csv
Output: results/heterogeneity_exploratory.csv        (effect per subgroup level, 95% CI)
        results/heterogeneity_exploratory_tests.csv  (joint HC2 Wald test: equal effect across levels)
Per newsletter vs No newsletter, two-arm sample. Model site_visit ~ T * C(moderator), HC2.
Check: each level's model-implied effect equals that level's raw difference in means.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from stats_helpers import ARMS, two_arm, diff_means, holm, ols_hc2

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/analysis.csv")
MODS = ["area", "channel", "new_customer", "months_bin", "spend_past_year_band", "genre_history", "cross_genre"]
CROSS = {"Fiction": "bought_nonfiction", "Non-fiction": "bought_fiction"}

eff_rows, test_rows = [], []
for lab in ARMS:
    d = two_arm(df, lab)
    for mod in MODS:
        var = CROSS[lab] if mod == "cross_genre" else mod
        d["M"] = d[var].astype(str)
        levels = sorted(d.M.unique())
        m = ols_hc2("site_visit ~ T * C(M)", d)
        inter = [n for n in m.params.index if n.startswith("T:C(M)")]
        R = np.zeros((len(inter), len(m.params)))
        for i, n in enumerate(inter):
            R[i, list(m.params.index).index(n)] = 1
        w = m.wald_test(R, scalar=True)
        test_rows.append(dict(label="EXPLORATORY", comparison=f"{lab} newsletter vs No newsletter",
                              moderator=var, n_levels=len(levels), N=int(m.nobs),
                              wald_chi2=float(w.statistic), df=len(inter), p_value=float(w.pvalue)))
        for lev in levels:
            s = d[d.M == lev]
            r = diff_means(s.loc[s["T"] == 1, "site_visit"], s.loc[s["T"] == 0, "site_visit"])
            implied = m.params["T"] + (m.params.get(f"T:C(M)[T.{lev}]", 0.0))
            assert np.isclose(implied, r["estimate"]), (lab, var, lev)
            eff_rows.append(dict(label="EXPLORATORY", comparison=f"{lab} newsletter vs No newsletter",
                                 moderator=var, level=lev, **r))

eff = pd.DataFrame(eff_rows)
tests = pd.DataFrame(test_rows)
tests["p_holm_within_exploratory_family"] = holm(tests.p_value)
eff.to_csv(ROOT / "results/heterogeneity_exploratory.csv", index=False)
tests.to_csv(ROOT / "results/heterogeneity_exploratory_tests.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
e = eff.copy()
for c in ["mean_treat", "mean_control", "estimate", "ci_low", "ci_high"]:
    e[c] = (100 * e[c]).round(2)
print(e[["comparison", "moderator", "level", "n_treat", "n_control", "mean_treat", "mean_control", "estimate", "ci_low", "ci_high", "p"]].to_string())
print(tests.round(5).to_string())
print("CHECK passed: every model-implied subgroup effect equals the raw subgroup difference in means.")
