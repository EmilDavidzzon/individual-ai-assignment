"""02_balance.py
Balance of baseline columns across the three arms (sample: all 64,000 customers, as randomized).
Outputs: results/02_balance_table.csv, results/02_balance_joint.txt
Per baseline variable: arm means (or shares), standardized difference vs No E-Mail for each e-mail arm,
and an omnibus test across the 3 arms (one-way ANOVA F for numeric/binary, chi-square for categorical levels).
Joint test: multinomial logit of arm on all baselines, LR test against intercept-only.
All p-values are reported unadjusted; with ~8 variables, about 1 in 20 would be < 0.05 by chance under randomization.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

np.random.seed(20261105)
df = pd.read_csv("data/derived/email_clean.csv")
ARMS = ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]
print("N total:", len(df), "| N per arm:", df.segment.value_counts()[ARMS].to_dict())

rows = []

def smd(x1, x0):
    pooled = np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)
    return (x1.mean() - x0.mean()) / pooled

# numeric / binary
for c in ["recency", "history", "mens", "womens", "newbie"]:
    g = {a: df.loc[df.segment == a, c] for a in ARMS}
    F, p = stats.f_oneway(*g.values())
    rows.append(dict(variable=c, level="(mean)", test="ANOVA F", **{f"mean_{a}": g[a].mean() for a in ARMS},
                     smd_mens_vs_no=smd(g["Mens E-Mail"], g["No E-Mail"]),
                     smd_womens_vs_no=smd(g["Womens E-Mail"], g["No E-Mail"]),
                     stat=F, p_value=p, N=len(df)))

# categorical: omnibus chi-square per variable, plus level shares
for c in ["zip_code", "channel", "history_segment"]:
    ct = pd.crosstab(df[c], df.segment)[ARMS]
    chi2, p, dof, _ = stats.chi2_contingency(ct)
    for lvl in ct.index:
        ind = (df[c] == lvl).astype(float)
        g = {a: ind[df.segment == a] for a in ARMS}
        rows.append(dict(variable=c, level=lvl, test=f"chi2({dof}) for whole variable", **{f"mean_{a}": g[a].mean() for a in ARMS},
                         smd_mens_vs_no=smd(g["Mens E-Mail"], g["No E-Mail"]),
                         smd_womens_vs_no=smd(g["Womens E-Mail"], g["No E-Mail"]),
                         stat=chi2, p_value=p, N=len(df)))

tab = pd.DataFrame(rows)
tab.to_csv("results/02_balance_table.csv", index=False)
pd.set_option("display.width", 250)
print(tab.round(4).to_string())

# joint test: multinomial logit
X = pd.get_dummies(df[["recency", "history", "mens", "womens", "newbie", "zip_code", "channel"]],
                   columns=["zip_code", "channel"], drop_first=True).astype(float)
X = sm.add_constant(X)
y = pd.Categorical(df.segment, categories=ARMS).codes
full = sm.MNLogit(y, X).fit(disp=0, maxiter=200)
null = sm.MNLogit(y, X[["const"]]).fit(disp=0)
lr = 2 * (full.llf - null.llf)
dof = (X.shape[1] - 1) * 2
p_joint = stats.chi2.sf(lr, dof)
txt = (f"Joint balance test. Sample: all customers, N = {len(df)} (per arm: {df.segment.value_counts()[ARMS].to_dict()}).\n"
       f"Multinomial logit of arm on recency, history, mens, womens, newbie, zip_code, channel dummies "
       f"(history_segment omitted: it is a banding of history).\n"
       f"LR chi2({dof}) = {lr:.3f}, p = {p_joint:.4f}\n"
       f"Max |SMD| across all rows of the table: {tab[['smd_mens_vs_no','smd_womens_vs_no']].abs().max().max():.4f}\n"
       f"Number of omnibus tests with p<0.05 (counting each variable once): "
       f"{(tab.drop_duplicates('variable').p_value < 0.05).sum()} of {tab.variable.nunique()}\n")
print(txt)
open("results/02_balance_joint.txt", "w").write(txt)

pd.DataFrame([dict(lr_chi2=lr, lr_dof=dof, p_joint=p_joint,
                   max_abs_smd=tab[["smd_mens_vs_no", "smd_womens_vs_no"]].abs().max().max(),
                   n_vars=tab.variable.nunique(),
                   n_omnibus_p_lt_05=int((tab.drop_duplicates("variable").p_value < 0.05).sum()),
                   min_omnibus_p=tab.p_value.min(), n=len(df))]).to_csv("results/02_balance_joint.csv", index=False)
