"""05_heterogeneity_confirmatory.py — Confirmatory heterogeneity of plan.md on `visit`.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py)
Output: results/heterogeneity_confirmatory.md

plan.md: "one interaction per e-mail. Mens E-Mail with `mens` (past men's purchase), and
Womens E-Mail with `womens` (past women's purchase), each on `visit`."
Model per pair, within the e-mail arm + No E-Mail: OLS visit ~ T + G + T:G, HC2 SE.
Interaction = (effect among G = 1) - (effect among G = 0), in percentage points.
Unadjusted two-sided p (user's reading for Against B). Numbers only: no verdict, and the
"Results that would contradict each mechanism" section is NOT applied here.
Only `segment`, `visit`, `mens`, `womens` are read. No rows dropped. No randomness.
Model behind this script: claude-opus-5-5.
"""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
OUT = ROOT / "results" / "heterogeneity_confirmatory.md"
MODEL_ID = "claude-opus-5-5"
CONTROL = "No E-Mail"
PAIRS = [("Mens E-Mail", "mens"), ("Womens E-Mail", "womens")]
Z = stats.norm.ppf(0.975)


def fmt(x, dec=2):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    return f"{x:,.{dec}f}"


def fp(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def pp(x, dec=3):
    return f"{100 * x:.{dec}f} pp"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


d = pd.read_csv(IN, usecols=["segment", "visit", "mens", "womens"])
print(f"Columns read: {list(d.columns)}")
N = len(d)
print(f"Rows loaded: {N:,}. No filter applied; rows before = rows after = {N:,}.")
assert N == 64_000 and d.isna().sum().sum() == 0

L = [
    "# Heterogeneity: confirmatory interactions (pre-specified in plan.md)",
    "",
    f"- Made by: `src/05_heterogeneity_confirmatory.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv`, columns `segment`, `visit`, `mens`, `womens` only.",
    f"- Sample: all {fmt(N)} customers as randomized; no rows dropped. Each interaction uses the "
    "customers in its e-mail arm plus No E-Mail.",
    "- Outcome: `visit`. Model: OLS `visit ~ T + G + T:G` (T = 1 for the e-mail arm, G = past purchase "
    "of the e-mail's category), HC2 SE, plain 95% CI, two-sided p **not adjusted**.",
    "- Interaction = effect of the e-mail among G = 1 minus effect among G = 0 (percentage points).",
    "- Numbers only. plan.md has no verdict rule for these interactions; the section "
    "\"Results that would contradict each mechanism\" is not applied in this report.",
    "- Note: no customer has `mens` = 0 and `womens` = 0, so `mens` = 0 means a women's-only buyer and "
    "vice versa; 6,448 customers bought both (results/data_report.md).",
    "",
]

summary = []
for arm, G in PAIRS:
    sub = d.loc[d.segment.isin([arm, CONTROL])].copy()
    sub["T"] = (sub.segment == arm).astype(float)
    sub["G"] = sub[G].astype(float)
    sub["TG"] = sub["T"] * sub["G"]
    n_sub = len(sub)

    # raw cells
    cells, eff = [], {}
    for g in (1, 0):
        c1 = sub.loc[(sub["T"] == 1) & (sub["G"] == g), "visit"]
        c0 = sub.loc[(sub["T"] == 0) & (sub["G"] == g), "visit"]
        diff = c1.mean() - c0.mean()
        se = np.sqrt(c1.var(ddof=1) / len(c1) + c0.var(ddof=1) / len(c0))
        eff[g] = (diff, se, len(c1), len(c0))
        cells.append([f"`{G}` = {g}", fmt(len(c1)), f"{100 * c1.mean():.2f}%", fmt(len(c0)),
                      f"{100 * c0.mean():.2f}%", pp(diff), pp(se),
                      f"[{pp(diff - Z * se)}, {pp(diff + Z * se)}]", fmt(len(c1) + len(c0))])

    X = sm.add_constant(sub[["T", "G", "TG"]])
    m = sm.OLS(sub["visit"].astype(float), X).fit(cov_type="HC2")
    b, se_b, p_b = float(m.params["TG"]), float(m.bse["TG"]), float(m.pvalues["TG"])
    lo, hi = b - Z * se_b, b + Z * se_b
    raw_int = eff[1][0] - eff[0][0]
    raw_se = np.sqrt(eff[1][1] ** 2 + eff[0][1] ** 2)
    assert abs(b - raw_int) < 1e-12, "interaction != difference of raw subgroup differences"
    assert abs(se_b - raw_se) < 1e-10, "HC2 SE != sqrt(SE1^2 + SE0^2)"
    assert abs(float(m.params["T"]) - eff[0][0]) < 1e-12, "T coefficient != effect among G = 0"
    assert int(m.nobs) == n_sub
    summary.append(dict(arm=arm, G=G, b=b, se=se_b, lo=lo, hi=hi, p=p_b, n=n_sub,
                        e1=eff[1], e0=eff[0], raw=raw_int))

    L += [f"## {arm} × `{G}` (confirmatory)", "",
          f"Sample: {arm} and {CONTROL}, N = {fmt(n_sub)}.", "",
          "### Effect of the e-mail within each group", ""]
    L += md_table([f"Group", f"N {arm}", f"Visit rate {arm}", f"N {CONTROL}", f"Visit rate {CONTROL}",
                   "Effect (e-mail − No E-Mail)", "SE", "95% CI", "N"], cells)
    L += ["", "### Interaction", ""]
    L += md_table(["Term", "Estimate", "SE (HC2)", "95% CI", "p (two-sided, unadjusted)", "N"],
                  [[f"T × `{G}`", pp(b), pp(se_b), f"[{pp(lo)}, {pp(hi)}]", fp(p_b), fmt(int(m.nobs))]])
    L += ["", "Check (AGENTS.md rule 8): difference of the two raw within-group effects = "
          f"{pp(eff[1][0])} − {pp(eff[0][0])} = {raw_int:.6f}; model interaction = {b:.6f}; "
          f"sqrt(SE₁² + SE₀²) = {raw_se:.6f}; HC2 SE = {se_b:.6f}; model N = {fmt(int(m.nobs))} = "
          f"{fmt(eff[1][2] + eff[1][3] + eff[0][2] + eff[0][3])} (sum of the four cells).", ""]

L += ["## Summary of the two confirmatory interactions", "",
      "Numbers only; no verdict.", ""]
L += md_table(["Interaction", "Effect among G = 1", "Effect among G = 0", "Interaction", "95% CI",
               "p (two-sided, unadjusted)", "N"],
              [[f"{s['arm']} × `{s['G']}`", pp(s["e1"][0]), pp(s["e0"][0]), pp(s["b"]),
                f"[{pp(s['lo'])}, {pp(s['hi'])}]", fp(s["p"]), fmt(s["n"])] for s in summary])
L.append("")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
for s in summary:
    print(f"{s['arm']} x {s['G']}: G=1 effect {s['e1'][0]:.6f} (n {s['e1'][2]}+{s['e1'][3]}), "
          f"G=0 effect {s['e0'][0]:.6f} (n {s['e0'][2]}+{s['e0'][3]}), interaction {s['b']:.6f} "
          f"[{s['lo']:.6f}, {s['hi']:.6f}] p {s['p']:.4g} N {s['n']}")
