"""04_secondary.py — Secondary outcomes of plan.md: `conversion` and `spend`.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py)
Output: results/secondary_outcomes.md

plan.md: "`conversion` and `spend` (per customer, counting customers who spent nothing as 0).
Report estimates with 95% confidence intervals. No verdicts."
Comparisons: Mens E-Mail vs No E-Mail, Womens E-Mail vs No E-Mail (same as primary).
Estimator: difference in means; Neyman unpooled SE (ddof = 1); normal 95% CI; two-sided p,
unadjusted. Checks: OLS with HC2 SE, Welch t-test, percentile bootstrap CI (B = 5,000,
resampling within each arm, seed 20261105).
Only `segment`, `conversion`, `spend` are read. No rows dropped. No verdicts.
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
OUT = ROOT / "results" / "secondary_outcomes.md"
MODEL_ID = "claude-opus-5-5"
SEED = 20261105
B = 5_000
CHUNK = 250

CONTROL = "No E-Mail"
TREATED = ["Mens E-Mail", "Womens E-Mail"]
ARMS = TREATED + [CONTROL]
OUTCOMES = ["conversion", "spend"]
Z = stats.norm.ppf(0.975)


def fmt(x, dec=2):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    return f"{x:,.{dec}f}"


def fp(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def show(outcome, x, dec=3):
    """Format a difference/SE: percentage points for conversion, USD for spend."""
    return f"{100 * x:.{dec}f} pp" if outcome == "conversion" else f"${x:.{dec}f}"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


# ---------- read ----------
d = pd.read_csv(IN, usecols=["segment", "conversion", "spend"])
print(f"Columns read: {list(d.columns)}")
N = len(d)
print(f"Rows loaded: {N:,}. No filter applied; rows before = rows after = {N:,}.")
assert N == 64_000 and d.isna().sum().sum() == 0
assert set(d["conversion"].unique()) <= {0, 1} and (d["spend"] >= 0).all()
assert set(d["segment"].unique()) == set(ARMS)

g = {a: d.loc[d.segment == a] for a in ARMS}
n = {a: len(g[a]) for a in ARMS}

# ---------- estimates ----------
res = []
for y in OUTCOMES:
    for t in TREATED:
        v1, v0 = g[t][y].astype(float), g[CONTROL][y].astype(float)
        diff = v1.mean() - v0.mean()
        se = np.sqrt(v1.var(ddof=1) / n[t] + v0.var(ddof=1) / n[CONTROL])
        p = 2 * stats.norm.sf(abs(diff / se))
        sub = d.loc[d.segment.isin([t, CONTROL])]
        x = sm.add_constant((sub.segment == t).astype(float).rename("arm"))
        ols = sm.OLS(sub[y].astype(float), x).fit(cov_type="HC2")
        welch = stats.ttest_ind(v1, v0, equal_var=False)
        assert abs(ols.params["arm"] - diff) < 1e-10, f"OLS slope != raw diff ({y}, {t})"
        assert abs(ols.bse["arm"] - se) < 1e-10, f"HC2 SE != Neyman SE ({y}, {t})"
        assert int(ols.nobs) == n[t] + n[CONTROL]
        res.append(dict(y=y, t=t, m1=v1.mean(), m0=v0.mean(), diff=diff, se=se, z=diff / se, p=p,
                        lo=diff - Z * se, hi=diff + Z * se, n1=n[t], n0=n[CONTROL],
                        ols_b=float(ols.params["arm"]), ols_se=float(ols.bse["arm"]),
                        ols_n=int(ols.nobs), welch_t=float(welch.statistic), welch_p=float(welch.pvalue)))

# ---------- bootstrap (check for skew) ----------
rng = np.random.default_rng(SEED)
boot = {a: {y: np.empty(B) for y in OUTCOMES} for a in ARMS}
for a in ARMS:  # fixed order -> reproducible
    vals = {y: g[a][y].to_numpy(dtype=float) for y in OUTCOMES}
    for start in range(0, B, CHUNK):
        k = min(CHUNK, B - start)
        idx = rng.integers(0, n[a], size=(k, n[a]), dtype=np.int32)
        for y in OUTCOMES:
            boot[a][y][start:start + k] = vals[y][idx].mean(axis=1)
for r in res:
    dist = boot[r["t"]][r["y"]] - boot[CONTROL][r["y"]]
    r["b_lo"], r["b_hi"] = np.percentile(dist, [2.5, 97.5])
    r["b_se"] = dist.std(ddof=1)

# ---------- write ----------
L = [
    "# Secondary outcomes: `conversion` and `spend`",
    "",
    f"- Made by: `src/04_secondary.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv`, columns `segment`, `conversion`, `spend` only.",
    f"- Sample: all {fmt(N)} customers as randomized; no rows dropped. Each comparison uses the "
    "customers in its two arms. `spend` is per customer, with customers who spent nothing counted as 0.",
    "- Estimator: difference in means (e-mail arm minus No E-Mail); Neyman (unpooled) SE; normal 95% CI; "
    "two-sided p, **not adjusted** for multiple comparisons.",
    "- plan.md: report estimates with 95% confidence intervals, **no verdicts**. None are given here.",
    "",
    "## 1. Outcomes by arm",
    "",
    f"Sample: all customers, N = {fmt(N)}.",
    "",
]
rows = []
for a in ARMS:
    s = g[a]["spend"]
    buyers = int(g[a]["conversion"].sum())
    rows.append([a, fmt(n[a]), fmt(buyers), f"{100 * g[a]['conversion'].mean():.3f}%",
                 f"${s.mean():.4f}", f"${s.std(ddof=1):.3f}", fmt(int((s > 0).sum())),
                 f"${s.sum():,.2f}", f"${s.max():.2f}"])
L += md_table(["Arm", "N", "Buyers (conversion = 1)", "Conversion rate", "Mean spend per customer",
               "SD spend", "Customers with spend > 0", "Total spend", "Max spend"], rows)
L += ["", "All columns use every customer in the arm (N in the second column).", ""]

L += ["## 2. Estimates: e-mail arm minus No E-Mail", "",
      "Conversion in percentage points (pp); spend in USD per customer.", ""]
L += md_table(["Outcome", "Comparison", "N (arm + No E-Mail)", "Estimate", "SE", "95% CI",
               "p (two-sided, unadjusted)"],
              [[f"`{r['y']}`", f"{r['t']} vs {CONTROL}", f"{fmt(r['n1'] + r['n0'])} ({fmt(r['n1'])} + {fmt(r['n0'])})",
                show(r["y"], r["diff"]), show(r["y"], r["se"]),
                f"[{show(r['y'], r['lo'])}, {show(r['y'], r['hi'])}]", fp(r["p"])] for r in res])
L.append("")

L += ["## 3. Check against simple calculations (AGENTS.md rule 8) and other specifications", "",
      "Raw means and N per arm, same sample, next to each model. The script asserts OLS slope = raw "
      "difference and HC2 SE = Neyman SE (to 1e-10).", ""]
L += md_table(["Outcome", "Comparison", "Mean e-mail arm (N)", "Mean No E-Mail (N)", "Raw difference",
               "OLS slope (N)", "OLS HC2 SE", "Welch t", "Welch p"],
              [[f"`{r['y']}`", f"{r['t']} vs {CONTROL}", f"{r['m1']:.6f} ({fmt(r['n1'])})",
                f"{r['m0']:.6f} ({fmt(r['n0'])})", f"{r['diff']:.6f}", f"{r['ols_b']:.6f} ({fmt(r['ols_n'])})",
                f"{r['ols_se']:.6f}", f"{r['welch_t']:.3f}", fp(r["welch_p"])] for r in res])
L.append("")

L += ["## 4. Extra specification: bootstrap 95% CI (check for skew)", "",
      f"Percentile bootstrap, B = {fmt(B)} resamples, resampling customers within each arm, seed {SEED}. "
      "Shown because `spend` is very skewed and few customers buy. Not the plan's estimator.", ""]
L += md_table(["Outcome", "Comparison", "N", "Estimate", "Normal 95% CI", "Bootstrap 95% CI",
               "Neyman SE", "Bootstrap SE"],
              [[f"`{r['y']}`", f"{r['t']} vs {CONTROL}", fmt(r["n1"] + r["n0"]), show(r["y"], r["diff"]),
                f"[{show(r['y'], r['lo'])}, {show(r['y'], r['hi'])}]",
                f"[{show(r['y'], r['b_lo'])}, {show(r['y'], r['b_hi'])}]",
                show(r["y"], r["se"]), show(r["y"], r["b_se"])] for r in res])
L.append("")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
for a in ARMS:
    print(f"{a}: N {n[a]}, buyers {int(g[a]['conversion'].sum())}, total spend {g[a]['spend'].sum():.2f}")
for r in res:
    print(f"{r['y']} {r['t']}: diff {r['diff']:.6f} [{r['lo']:.6f}, {r['hi']:.6f}] p {r['p']:.3g} "
          f"| OLS {r['ols_b']:.6f} N {r['ols_n']} | boot [{r['b_lo']:.6f}, {r['b_hi']:.6f}]")
