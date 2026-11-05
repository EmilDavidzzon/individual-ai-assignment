"""Step 2: balance of baseline columns across the three arms.

Input : data/derived/analysis.csv
Output: results/02_balance.csv  (one row per baseline variable/level)
        results/02_balance_tests.csv (one omnibus test per baseline variable + arm sizes)
        results/02_balance.md   (readable version of both)

Uses only baseline columns (measured before assignment). No outcomes.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "derived" / "analysis.csv")
RES = ROOT / "results"
print(f"Rows used: {len(df)} (all customers, no filter)")

ARMS = ["control", "mens_email", "womens_email"]
LABEL = {"control": "No E-Mail", "mens_email": "Mens E-Mail", "womens_email": "Womens E-Mail"}
n = df.arm.value_counts()

rows, tests = [], []

def smd(x1, x0):
    s = np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)
    return (x1.mean() - x0.mean()) / s if s > 0 else np.nan

def add_row(var, level, x):
    g = {a: x[df.arm == a] for a in ARMS}
    rows.append({
        "variable": var, "level": level,
        **{f"mean_{a}": g[a].mean() for a in ARMS},
        "smd_mens_vs_control": smd(g["mens_email"], g["control"]),
        "smd_womens_vs_control": smd(g["womens_email"], g["control"]),
    })

# numeric
for v in ["recency", "history"]:
    add_row(v, "(mean)", df[v])
    f, p = stats.f_oneway(*[df.loc[df.arm == a, v] for a in ARMS])
    tests.append({"variable": v, "test": "one-way ANOVA F", "statistic": f, "df": "2", "p_value": p})

# binary and categorical (shares)
for v in ["mens", "womens", "newbie", "zip_code", "channel", "history_segment"]:
    levels = [1] if v in ["mens", "womens", "newbie"] else sorted(df[v].unique())
    for lev in levels:
        add_row(v, str(lev), (df[v] == lev).astype(float))
    tab = pd.crosstab(df[v], df.arm)
    chi2, p, dof, _ = stats.chi2_contingency(tab, correction=False)
    tests.append({"variable": v, "test": "chi-square independence", "statistic": chi2,
                  "df": str(dof), "p_value": p})

# arm sizes vs equal thirds
obs = n[ARMS].values
chi2, p = stats.chisquare(obs)
tests.append({"variable": "arm sizes", "test": "chi-square goodness of fit vs equal thirds",
              "statistic": chi2, "df": "2", "p_value": p})

bal = pd.DataFrame(rows)
tst = pd.DataFrame(tests)
bal.to_csv(RES / "02_balance.csv", index=False)
tst.to_csv(RES / "02_balance_tests.csv", index=False)

max_smd = bal[["smd_mens_vs_control", "smd_womens_vs_control"]].abs().max().max()
md = ["# Balance of baseline columns (src/02_balance.py)", "",
      f"Sample: all customers, N = {len(df)}. Arm sizes: " +
      ", ".join(f"{LABEL[a]} = {n[a]}" for a in ARMS) + ".", "",
      "Means (numeric) or shares (binary / categorical levels) per arm; SMD = standardized "
      "mean difference vs No E-Mail (pooled SD).", "",
      "| variable | level | No E-Mail | Mens E-Mail | Womens E-Mail | SMD Mens | SMD Womens |",
      "|---|---|---|---|---|---|---|"]
for _, r in bal.iterrows():
    fmt = "{:.2f}" if r.level == "(mean)" else "{:.3f}"
    md.append(f"| {r.variable} | {r.level} | " +
              " | ".join(fmt.format(r[f'mean_{a}']) for a in ARMS) +
              f" | {r.smd_mens_vs_control:+.3f} | {r.smd_womens_vs_control:+.3f} |")
md += ["", f"Largest |SMD| across all rows: {max_smd:.3f} "
       f"(rule-of-thumb flag at 0.1; plan.md sets no threshold).", "",
       "## Omnibus tests across the three arms", "",
       "| variable | test | statistic | df | p-value |", "|---|---|---|---|---|"]
for _, r in tst.iterrows():
    md.append(f"| {r.variable} | {r.test} | {r.statistic:.2f} | {r.df} | {r.p_value:.3f} |")
(RES / "02_balance.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
