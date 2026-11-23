"""Step 2: balance of baseline covariates across the three arms.

Outputs: results/balance_table.csv, results/balance_tests.csv
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from common import load, ARM_COL, CONTROL, ARMS, NUMERIC, CATEG

df = load()
print("Rows used:", len(df))
all_arms = [CONTROL] + ARMS

# dummies for categorical levels so every row of the table is a mean/share
X = df[NUMERIC].copy()
for c in CATEG:
    for lev in sorted(df[c].unique()):
        X[f"{c}={lev}"] = (df[c] == lev).astype(int)
X[ARM_COL] = df[ARM_COL]

rows = []
for v in [c for c in X.columns if c != ARM_COL]:
    r = {"variable": v}
    sd_c = X.loc[X[ARM_COL] == CONTROL, v].std(ddof=1)
    for a in all_arms:
        r[f"mean_{a}"] = X.loc[X[ARM_COL] == a, v].mean()
    for a in ARMS:
        sd_a = X.loc[X[ARM_COL] == a, v].std(ddof=1)
        pooled = np.sqrt((sd_a**2 + sd_c**2) / 2)
        r[f"smd_{a}_vs_control"] = (r[f"mean_{a}"] - r[f"mean_{CONTROL}"]) / pooled if pooled > 0 else np.nan
    rows.append(r)
tab = pd.DataFrame(rows)
n_row = {"variable": "N"} | {f"mean_{a}": int((df[ARM_COL] == a).sum()) for a in all_arms}
tab = pd.concat([pd.DataFrame([n_row]), tab], ignore_index=True)
tab.to_csv("results/balance_table.csv", index=False)
print(tab.round(4).to_string())

tests = []
# sample ratio test
counts = df[ARM_COL].value_counts().reindex(all_arms)
chi, p = stats.chisquare(counts.values)
tests.append(dict(test="Sample ratio vs equal thirds (chi-square)", variable="arm sizes",
                  statistic=chi, df=2, p=p, n=len(df)))
# omnibus per variable across 3 arms
for v in NUMERIC:
    groups = [df.loc[df[ARM_COL] == a, v] for a in all_arms]
    if set(df[v].unique()) <= {0, 1}:
        ct = pd.crosstab(df[v], df[ARM_COL])
        chi, p, dof, _ = stats.chi2_contingency(ct, correction=False)
        tests.append(dict(test="Chi-square, 3 arms", variable=v, statistic=chi, df=dof, p=p, n=len(df)))
    else:
        F, p = stats.f_oneway(*groups)
        tests.append(dict(test="ANOVA F, 3 arms", variable=v, statistic=F, df=2, p=p, n=len(df)))
        H, p2 = stats.kruskal(*groups)
        tests.append(dict(test="Kruskal-Wallis, 3 arms", variable=v, statistic=H, df=2, p=p2, n=len(df)))
for v in CATEG:
    ct = pd.crosstab(df[v], df[ARM_COL])
    chi, p, dof, _ = stats.chi2_contingency(ct, correction=False)
    tests.append(dict(test="Chi-square, 3 arms", variable=v, statistic=chi, df=dof, p=p, n=len(df)))
# joint test per notification arm vs control: logit(arm) on all covariates, LR test
form = "t ~ age + C(country) + C(platform) + days_since_signup + lessons_last_30d + had_trial + used_streaks + took_new_lessons"
for a in ARMS:
    d = df[df[ARM_COL].isin([a, CONTROL])].assign(t=lambda x: (x[ARM_COL] == a).astype(int))
    m = smf.logit(form, d).fit(disp=0)
    tests.append(dict(test=f"Joint LR test, logit({a} vs control) on all baseline covariates",
                      variable="all baseline", statistic=m.llr, df=m.df_model, p=m.llr_pvalue, n=len(d)))
tests = pd.DataFrame(tests)
tests.to_csv("results/balance_tests.csv", index=False)
print(tests.round(4).to_string())
smd_cols = [c for c in tab.columns if c.startswith("smd_")]
print("Max |SMD|:", tab[smd_cols].abs().max().max().round(4), "; any > 0.1:", bool((tab[smd_cols].abs() > 0.1).any().any()))
