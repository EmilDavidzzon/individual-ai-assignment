"""03_primary_visit.py — Primary analysis of plan.md: effect of each e-mail on `visit`.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py); plan.md (decision rule text)
Output: results/primary_visit.md

Estimand (plan.md): difference in visit rate, e-mail arm minus No E-Mail, all customers
in the two arms as randomized. Two comparisons (Mens vs No, Womens vs No), Holm across them.
Estimator: difference in means; Neyman unpooled SE (ddof = 1); normal 95% CI; two-sided p.
Checks (not primary): Welch t-test; OLS of visit on the arm indicator with HC2 SE.
The decision rule is read from plan.md and applied as written.
Only `segment` and `visit` are read. No rows dropped. No randomness, so no seed.
Model behind this script: claude-opus-5-5.
"""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
PLAN = ROOT / "plan.md"
OUT = ROOT / "results" / "primary_visit.md"
MODEL_ID = "claude-opus-5-5"

CONTROL = "No E-Mail"
TREATED = ["Mens E-Mail", "Womens E-Mail"]
ARMS = TREATED + [CONTROL]
Z = stats.norm.ppf(0.975)  # 1.959964...
THRESHOLD = 0.01  # 1 percentage point, from plan.md decision rule
ALPHA = 0.05


def fmt(x, dec=2):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    return f"{x:,.{dec}f}"


def fp(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def pp(x, dec=2):
    return f"{100 * x:.{dec}f} pp"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


# ---------- decision rule, read verbatim from plan.md ----------
plan = PLAN.read_text(encoding="utf-8")
rule_text = plan.split("## Decision rule\n", 1)[1].split("\n## ", 1)[0].strip("\n")
assert 'Small effect: if both "Effect" and "No meaningful effect" hold' in rule_text

# ---------- read ----------
d = pd.read_csv(IN, usecols=["segment", "visit"])
print(f"Columns read: {list(d.columns)}")
N = len(d)
print(f"Rows loaded: {N:,}. No filter applied; rows before = rows after = {N:,}.")
assert N == 64_000 and d.isna().sum().sum() == 0
assert set(d["visit"].unique()) <= {0, 1} and set(d["segment"].unique()) == set(ARMS)

# ---------- per-arm ----------
arm = d.groupby("segment")["visit"].agg(n="size", visits="sum", rate="mean", var=lambda v: v.var(ddof=1))
print(arm)

# ---------- primary estimates ----------
res = []
for t in TREATED:
    n1, n0 = int(arm.loc[t, "n"]), int(arm.loc[CONTROL, "n"])
    m1, m0 = arm.loc[t, "rate"], arm.loc[CONTROL, "rate"]
    diff = m1 - m0
    se = np.sqrt(arm.loc[t, "var"] / n1 + arm.loc[CONTROL, "var"] / n0)
    zstat = diff / se
    p = 2 * stats.norm.sf(abs(zstat))
    lo, hi = diff - Z * se, diff + Z * se

    # checks (rule 7 / rule 8)
    sub = d.loc[d.segment.isin([t, CONTROL])]
    x = sm.add_constant((sub.segment == t).astype(float).rename("arm"))
    ols = sm.OLS(sub["visit"].astype(float), x).fit(cov_type="HC2")
    welch = stats.ttest_ind(sub.loc[sub.segment == t, "visit"], sub.loc[sub.segment == CONTROL, "visit"],
                            equal_var=False)
    assert abs(ols.params["arm"] - diff) < 1e-12, "OLS slope != raw difference"
    assert abs(ols.bse["arm"] - se) < 1e-12, "HC2 SE != Neyman SE"
    assert int(ols.nobs) == n1 + n0
    res.append(dict(t=t, n1=n1, n0=n0, m1=m1, m0=m0, diff=diff, se=se, z=zstat, p=p, lo=lo, hi=hi,
                    ols_b=float(ols.params["arm"]), ols_se=float(ols.bse["arm"]), ols_p=float(ols.pvalues["arm"]),
                    ols_n=int(ols.nobs), welch_p=float(welch.pvalue), welch_t=float(welch.statistic)))

holm = multipletests([r["p"] for r in res], alpha=ALPHA, method="holm")[1]
for r, ph in zip(res, holm):
    r["p_holm"] = float(ph)
    r["effect"] = bool(r["p_holm"] < ALPHA and r["diff"] > 0)
    r["nme"] = bool(r["hi"] < THRESHOLD)
    if r["effect"] and r["nme"]:
        r["verdict"] = "Small effect"
    elif r["effect"]:
        r["verdict"] = "Effect"
    elif r["nme"]:
        r["verdict"] = "No meaningful effect"
    else:
        r["verdict"] = "Inconclusive"

# ---------- write ----------
L = [
    "# Primary analysis: effect of each e-mail on `visit`",
    "",
    f"- Made by: `src/03_primary_visit.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv`, columns `segment` and `visit` only.",
    f"- Sample: all {fmt(N)} customers as randomized; no rows dropped. Each comparison uses the "
    "customers in its two arms.",
    "- Estimand (plan.md): visit rate in the e-mail arm minus visit rate in No E-Mail.",
    "- Estimator: difference in means; Neyman (unpooled) SE with sample variances; normal 95% CI; "
    "two-sided p; Holm adjustment across the two comparisons.",
    "",
    "## 1. Visit rate by arm",
    "",
    "Sample: all customers, N = " + fmt(N) + ".",
    "",
]
L += md_table(["Arm", "N", "Visits", "Visit rate"],
              [[a, fmt(int(arm.loc[a, "n"])), fmt(int(arm.loc[a, "visits"])), f"{100 * arm.loc[a, 'rate']:.2f}%"]
               for a in ARMS])
L += ["", "## 2. Primary comparisons", "",
      "Difference = e-mail arm minus No E-Mail, in percentage points (pp).", ""]
L += md_table(["Comparison", "N (arm + No E-Mail)", "Difference", "SE", "95% CI", "z", "p (two-sided)",
               "Holm-adjusted p"],
              [[f"{r['t']} vs {CONTROL}", f"{fmt(r['n1'] + r['n0'])} ({fmt(r['n1'])} + {fmt(r['n0'])})",
                pp(r["diff"], 3), pp(r["se"], 3), f"[{pp(r['lo'], 3)}, {pp(r['hi'], 3)}]", f"{r['z']:.3f}",
                fp(r["p"]), fp(r["p_holm"])] for r in res])
L += ["", "## 3. Check against simple calculations (AGENTS.md rule 8) and other specifications", "",
      "Raw difference in mean visit rate and N per arm, same sample, next to each model. "
      "The script asserts OLS slope = raw difference and HC2 SE = Neyman SE (to 1e-12).", ""]
L += md_table(["Comparison", "Mean e-mail arm (N)", "Mean No E-Mail (N)", "Raw difference",
               "OLS slope (N)", "OLS HC2 SE", "OLS p", "Welch t", "Welch p"],
              [[f"{r['t']} vs {CONTROL}", f"{r['m1']:.6f} ({fmt(r['n1'])})", f"{r['m0']:.6f} ({fmt(r['n0'])})",
                f"{r['diff']:.6f}", f"{r['ols_b']:.6f} ({fmt(r['ols_n'])})", f"{r['ols_se']:.6f}",
                fp(r["ols_p"]), f"{r['welch_t']:.3f}", fp(r["welch_p"])] for r in res])
L += ["", "## 4. Decision rule (quoted from plan.md) and its application", ""]
L += ["> " + l if l else ">" for l in rule_text.split("\n")]
L += ["", "Conditions evaluated exactly as written: Effect = (Holm-adjusted p < 0.05 and estimate > 0); "
      "No meaningful effect = (upper bound of the 95% CI < 1 pp).", ""]
L += md_table(["Comparison", "Estimate", "95% CI", "p (two-sided)", "Holm-adjusted p", "N",
               "Effect?", "No meaningful effect?", "Verdict"],
              [[f"{r['t']} vs {CONTROL}", pp(r["diff"], 3), f"[{pp(r['lo'], 3)}, {pp(r['hi'], 3)}]",
                fp(r["p"]), fp(r["p_holm"]), fmt(r["n1"] + r["n0"]),
                "yes" if r["effect"] else "no", "yes" if r["nme"] else "no", f"**{r['verdict']}**"]
               for r in res])
L.append("")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
for r in res:
    print(f"{r['t']} vs {CONTROL}: diff {r['diff']:.6f} [{r['lo']:.6f}, {r['hi']:.6f}], p {r['p']:.3g}, "
          f"Holm p {r['p_holm']:.3g}, N {r['n1']}+{r['n0']} | OLS {r['ols_b']:.6f} N {r['ols_n']} | "
          f"Effect {r['effect']} NME {r['nme']} -> {r['verdict']}")
