"""Step 2: balance of baseline columns across the three arms.

Input : data/derived/analysis.csv
Output: results/balance_table.csv   (per variable/level: mean or share by arm, SMDs, test p)
        results/balance_tests.csv   (arm-size check and joint covariate tests)
No outcome column is used.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from stats_helpers import ARMS, CONTROL, two_arm, ols_hc2

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/analysis.csv")
print("N =", len(df))
arm_order = ["Fiction newsletter", "Non-fiction newsletter", "No newsletter"]

def smd(x1, x0):
    s = np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)
    return (x1.mean() - x0.mean()) / s if s > 0 else 0.0

rows = []
continuous = ["months_since_purchase", "spend_past_year"]
binary = ["new_customer", "bought_fiction", "bought_nonfiction"]
categorical = ["area", "channel", "spend_past_year_band", "months_bin"]

for v in continuous + binary:
    groups = [df.loc[df.newsletter == a, v] for a in arm_order]
    if v in continuous:
        p = stats.f_oneway(*groups).pvalue; test = "one-way ANOVA"
    else:
        p = stats.chi2_contingency(pd.crosstab(df[v], df.newsletter)).pvalue; test = "chi-square"
    rows.append(dict(variable=v, level="mean" if v in continuous else "share = 1",
                     **{a: g.mean() for a, g in zip(arm_order, groups)},
                     smd_fiction_vs_none=smd(groups[0], groups[2]),
                     smd_nonfiction_vs_none=smd(groups[1], groups[2]),
                     test=test, p_value=p))
for v in categorical:
    p = stats.chi2_contingency(pd.crosstab(df[v], df.newsletter)).pvalue
    for lev in sorted(df[v].astype(str).unique()):
        ind = (df[v].astype(str) == lev).astype(float)
        groups = [ind[df.newsletter == a] for a in arm_order]
        rows.append(dict(variable=v, level=lev, **{a: g.mean() for a, g in zip(arm_order, groups)},
                         smd_fiction_vs_none=smd(groups[0], groups[2]),
                         smd_nonfiction_vs_none=smd(groups[1], groups[2]),
                         test="chi-square (whole variable)", p_value=p))
bal = pd.DataFrame(rows)
n_row = dict(variable="N", level="customers", **{a: int((df.newsletter == a).sum()) for a in arm_order})
bal = pd.concat([pd.DataFrame([n_row]), bal], ignore_index=True)
bal.to_csv(ROOT / "results/balance_table.csv", index=False)
pd.set_option("display.width", 200)
print(bal.round(4).to_string())
print("Max |SMD| fiction vs none:", bal.smd_fiction_vs_none.abs().max().round(4),
      "| non-fiction vs none:", bal.smd_nonfiction_vs_none.abs().max().round(4))

# --- arm sizes vs equal thirds -----------------------------------------------
counts = df.newsletter.value_counts().reindex(arm_order)
gof = stats.chisquare(counts.values)
tests = [dict(test="arm sizes vs equal thirds (chi-square GOF)", sample="all customers",
              n=len(df), statistic=gof.statistic, df=2, p_value=gof.pvalue)]

# --- joint test: does baseline predict assignment? ----------------------------
rhs = ("C(area) + C(channel) + new_customer + C(months_since_purchase) + spend_past_year"
       " + C(spend_past_year_band) + bought_fiction + bought_nonfiction")
for lab in ARMS:
    d = two_arm(df, lab)
    m = ols_hc2("T ~ " + rhs, d)
    names = [n for n in m.params.index if n != "Intercept"]
    R = np.zeros((len(names), len(m.params)))
    for i, n in enumerate(names):
        R[i, list(m.params.index).index(n)] = 1
    w = m.wald_test(R, scalar=True, use_f=True)
    tests.append(dict(test=f"joint: {lab} arm indicator ~ all baseline (OLS, HC2 Wald F)",
                      sample=f"{lab} newsletter + No newsletter arms", n=int(m.nobs),
                      statistic=float(w.statistic), df=f"{int(w.df_num)}, {int(w.df_denom)}",
                      p_value=float(w.pvalue)))
tests = pd.DataFrame(tests)
tests.to_csv(ROOT / "results/balance_tests.csv", index=False)
print(tests.to_string())
