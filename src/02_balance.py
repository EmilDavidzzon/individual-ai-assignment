"""02_balance.py — Step "Balance" of plan.md: are the baseline columns similar across arms?

Input:  data/derived/email_test.csv (made by src/00_deidentify.py)
Output: results/balance.md      (all balance tables)
        results/balance_smd.png (standardized mean differences, one dot per indicator and pair)

Only the 8 baseline columns listed in data/README.md and `segment` are read
(pd.read_csv usecols=...). The three outcome columns are never loaded.

plan.md gives no decision rule for balance, so this script reports numbers only
and makes no "balanced / imbalanced" verdict (AGENTS.md rule 11). No p-value
adjustment, no threshold.
Sample: all 64,000 customers as randomized; no rows dropped (duplicates kept).
No randomness is used, so there is no seed.
Model behind this script: claude-opus-5-5.
"""

from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
OUT_MD = ROOT / "results" / "balance.md"
OUT_PNG = ROOT / "results" / "balance_smd.png"
MODEL_ID = "claude-opus-5-5"

BASELINE = ["recency", "history_segment", "history", "mens", "womens",
            "zip_code", "newbie", "channel"]
ARMS = ["Mens E-Mail", "Womens E-Mail", "No E-Mail"]
PAIRS = [("Mens E-Mail", "No E-Mail"), ("Womens E-Mail", "No E-Mail"),
         ("Mens E-Mail", "Womens E-Mail")]
CATS = ["history_segment", "zip_code", "channel"]
EXPECTED_ROWS = 64_000


# ---------- helpers ----------
def fmt(x, dec=2):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    return f"{x:,.{dec}f}"


def fp(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


# ---------- read (baseline + segment only) ----------
d = pd.read_csv(IN, usecols=BASELINE + ["segment"])
print(f"Columns read: {list(d.columns)}")
assert set(d.columns) == set(BASELINE + ["segment"]), "unexpected columns read"
N = len(d)
print(f"Rows loaded: {N:,} (expected {EXPECTED_ROWS:,}). No filter applied; "
      f"rows before = rows after = {N:,}.")
assert N == EXPECTED_ROWS
n_missing = int(d.isna().sum().sum())
if n_missing:
    raise SystemExit(f"{n_missing} missing cells found; stop and review before balance checks.")
assert set(d["segment"].unique()) == set(ARMS)

# Indicator (0/1) and numeric rows used for descriptives and pairwise comparisons
d["history_2999"] = (d["history"] == 29.99).astype(int)
VARS = [("recency", "recency (months)"), ("history", "history (USD)"),
        ("history_2999", "history = 29.99 (share)"),
        ("mens", "mens = 1 (share)"), ("womens", "womens = 1 (share)"),
        ("newbie", "newbie = 1 (share)")]
for c in CATS:
    for lev in sorted(d[c].unique()):
        col = f"{c}={lev}"
        d[col] = (d[c] == lev).astype(int)
        VARS.append((col, f"{c} = `{lev}` (share)"))
CONT = {"recency", "history"}

n_arm = d["segment"].value_counts()
tests = []  # (family, label, p) for the multiplicity count

L = [
    "# Balance of baseline columns across the three arms",
    "",
    f"- Made by: `src/02_balance.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv`. Columns read: the 8 baseline columns in "
    "data/README.md plus `segment`. **No outcome column was loaded.**",
    f"- Sample: all {fmt(N)} customers as randomized. No rows dropped (exact duplicates kept).",
    "- plan.md has no decision rule for balance, so this report gives numbers only, "
    "no verdict. p-values are not adjusted for multiple testing.",
    "",
]

# ---------- 1. Arm sizes vs equal thirds ----------
counts = np.array([n_arm[a] for a in ARMS])
gof = stats.chisquare(counts)
tests.append(("arm sizes", "chi-square vs equal thirds", gof.pvalue))
L += ["## 1. Customers per arm vs equal thirds", "",
      f"Sample: all customers, N = {fmt(N)}. README says arms were assigned in equal thirds.", ""]
L += md_table(["Arm", "N", "Share", "Expected N (N/3)"],
              [[a, fmt(int(n_arm[a])), f"{100 * n_arm[a] / N:.2f}%", fmt(N / 3, 1)] for a in ARMS])
L += ["", f"Chi-square goodness of fit (df = 2): statistic = {gof.statistic:.3f}, "
      f"p = {fp(gof.pvalue)}, N = {fmt(N)}.", ""]

# ---------- 2. Per-arm descriptives ----------
L += ["## 2. Baseline columns by arm", "",
      "Mean for `recency` and `history` (SD and median in brackets); share = 1 for every other row. "
      f"N per arm: Mens E-Mail {fmt(int(n_arm['Mens E-Mail']))}, "
      f"Womens E-Mail {fmt(int(n_arm['Womens E-Mail']))}, No E-Mail {fmt(int(n_arm['No E-Mail']))}; "
      f"all {fmt(N)}.", ""]
rows = []
for col, lab in VARS:
    r = [lab]
    for a in ARMS + ["All"]:
        v = d[col] if a == "All" else d.loc[d.segment == a, col]
        if col in CONT:
            r.append(f"{v.mean():.3f} (SD {v.std(ddof=1):.3f}; median {v.median():.2f})")
        else:
            r.append(f"{100 * v.mean():.2f}%")
    rows.append(r)
L += md_table(["Variable"] + [f"{a} (N = {fmt(int(n_arm[a]))})" for a in ARMS] + [f"All (N = {fmt(N)})"],
              rows)
L.append("")

# ---------- 3. Pairwise comparisons ----------
pair_res = []  # for the figure and rule-8 check
L += ["## 3. Pairwise comparisons", "",
      "Difference = first arm minus second arm (in units of the variable; percentage points for shares). "
      "SMD = difference / sqrt((var1 + var2) / 2), sample variances. p = Welch t-test, unadjusted.", ""]
for a1, a2 in PAIRS:
    x1 = d.loc[d.segment == a1]
    x2 = d.loc[d.segment == a2]
    n1, n2 = len(x1), len(x2)
    L += [f"### {a1} vs {a2}", "",
          f"Sample: customers in these two arms, N = {fmt(n1 + n2)} ({a1} {fmt(n1)}, {a2} {fmt(n2)}).", ""]
    rows = []
    for col, lab in VARS:
        v1, v2 = x1[col].astype(float), x2[col].astype(float)
        diff = v1.mean() - v2.mean()
        smd = diff / np.sqrt((v1.var(ddof=1) + v2.var(ddof=1)) / 2)
        p = stats.ttest_ind(v1, v2, equal_var=False).pvalue
        tests.append((f"pairwise {a1} vs {a2}", lab, p))
        pair_res.append(dict(pair=f"{a1} vs {a2}", col=col, lab=lab, diff=diff, smd=smd, p=p,
                             n1=n1, n2=n2))
        shown = f"{diff:.3f}" if col in CONT else f"{100 * diff:.2f} pp"
        rows.append([lab, shown, f"{smd:.4f}", fp(p), fmt(n1 + n2)])
    L += md_table(["Variable", "Difference", "SMD", "Welch p", "N"], rows)
    L.append("")

# ---------- 4. Omnibus tests across the three arms ----------
L += ["## 4. Tests across all three arms, one variable at a time", "",
      f"Sample: all customers, N = {fmt(N)}. Unadjusted p-values.", ""]
rows = []
for c in ["mens", "womens", "newbie", "history_2999"] + CATS + ["recency"]:
    ct = pd.crosstab(d[c], d["segment"])
    chi2, p, dof, _ = stats.chi2_contingency(ct, correction=False)
    lab = "recency (12 categories)" if c == "recency" else c
    tests.append(("omnibus", f"chi-square {lab}", p))
    rows.append([lab, "chi-square independence", f"{chi2:.3f}", str(dof), fp(p), fmt(int(ct.values.sum()))])
for c in ["recency", "history"]:
    groups = [d.loc[d.segment == a, c] for a in ARMS]
    f = stats.f_oneway(*groups)
    k = stats.kruskal(*groups)
    tests.append(("omnibus", f"ANOVA {c}", f.pvalue))
    tests.append(("omnibus", f"Kruskal-Wallis {c}", k.pvalue))
    rows.append([c, "one-way ANOVA (F)", f"{f.statistic:.3f}", "2, " + fmt(N - 3), fp(f.pvalue), fmt(N)])
    rows.append([c, "Kruskal-Wallis (H)", f"{k.statistic:.3f}", "2", fp(k.pvalue), fmt(N)])
L += md_table(["Variable", "Test", "Statistic", "df", "p", "N"], rows)
L.append("")

# ---------- 5. Joint test per e-mail arm vs No E-Mail ----------
L += ["## 5. Joint test: do the baseline columns together predict assignment?", "",
      "Within each e-mail arm and No E-Mail: OLS of the indicator (1 = e-mail arm, 0 = No E-Mail) on "
      "`recency`, `history` (numeric), `mens`, `womens`, `newbie`, and dummies for `history_segment`, "
      "`zip_code`, `channel` (first category alphabetically = reference). HC2 robust standard errors. "
      "Wald F-test that all slopes are 0.", ""]
rows = []
joint_check = []
for a1 in ["Mens E-Mail", "Womens E-Mail"]:
    sub = d.loc[d.segment.isin([a1, "No E-Mail"])].copy()
    y = (sub.segment == a1).astype(float)
    X = pd.concat([sub[["recency", "history", "mens", "womens", "newbie"]].astype(float),
                   pd.get_dummies(sub[CATS], drop_first=True, dtype=float)], axis=1)
    X = sm.add_constant(X)
    rank = np.linalg.matrix_rank(X.values)
    assert rank == X.shape[1], f"design matrix not full rank ({rank} < {X.shape[1]})"
    res = sm.OLS(y, X).fit(cov_type="HC2")
    R = np.eye(X.shape[1])[1:]
    ft = res.f_test(R)
    fval, pval = float(np.squeeze(ft.fvalue)), float(ft.pvalue)
    df_num, df_den = int(ft.df_num), int(ft.df_denom)
    tests.append(("joint", f"{a1} vs No E-Mail", pval))
    rows.append([f"{a1} vs No E-Mail", str(X.shape[1] - 1), f"{fval:.3f}", f"{df_num}, {fmt(df_den)}",
                 fp(pval), fmt(int(res.nobs))])
    joint_check.append([f"{a1} vs No E-Mail", fmt(int(res.nobs)),
                        fmt(int(n_arm[a1])), fmt(int(n_arm["No E-Mail"])),
                        fmt(int(n_arm[a1] + n_arm["No E-Mail"])),
                        f"{y.mean():.4f}", f"{res.fittedvalues.mean():.4f}"])
    assert int(res.nobs) == n_arm[a1] + n_arm["No E-Mail"]
L += md_table(["Comparison", "Slopes", "F", "df", "p", "N"], rows)
L.append("")

# ---------- 6. Rule 8 check ----------
L += ["## 6. Check: models against simple calculations (AGENTS.md rule 8)", "",
      "For every pairwise row, OLS of the variable on an arm indicator (1 = first arm) in the same "
      "two-arm sample. Its slope must equal the raw difference in means and its N the sum of the two arms.", ""]
max_gap = 0.0
rows = []
for r in pair_res:
    a1, a2 = r["pair"].split(" vs ")
    sub = d.loc[d.segment.isin([a1, a2])]
    t = (sub.segment == a1).astype(float)
    ols = sm.OLS(sub[r["col"]].astype(float), sm.add_constant(t)).fit()
    slope = float(ols.params.iloc[1])
    gap = abs(slope - r["diff"])
    max_gap = max(max_gap, gap)
    assert gap < 1e-9, f"OLS slope differs from raw difference for {r['lab']} ({r['pair']})"
    assert int(ols.nobs) == r["n1"] + r["n2"]
    if r["col"] in ("recency", "history", "mens"):
        rows.append([r["pair"], r["lab"], f"{r['diff']:.6f}", f"{slope:.6f}",
                     f"{fmt(r['n1'])} + {fmt(r['n2'])}", fmt(int(ols.nobs))])
L += md_table(["Pair", "Variable", "Raw difference", "OLS slope", "N per arm", "OLS N"], rows)
L += ["", f"All {len(pair_res)} pairwise rows checked; largest |OLS slope − raw difference| = "
      f"{max_gap:.2e}; every OLS N equals the two arms' N.", "",
      "Joint models (section 5): N and mean of the indicator.", ""]
L += md_table(["Comparison", "Model N", "N e-mail arm", "N No E-Mail", "Sum", "Share e-mail (raw)",
               "Mean fitted value"], joint_check)
L.append("")

# ---------- 7. Multiplicity count ----------
n_tests = len(tests)
n_sig = sum(p < 0.05 for _, _, p in tests)
L += ["## 7. How many tests", "",
      f"Tests run in this report: {n_tests} (sections 1, 3, 4, 5). With p < 0.05 (unadjusted): {n_sig}. "
      "These tests share data and variables (e.g. `history` and its bands), so they are not independent. "
      "No verdict is drawn: plan.md has no balance rule.", ""]
sig_rows = [[fam, lab, fp(p)] for fam, lab, p in tests if p < 0.05]
if sig_rows:
    L += ["Tests with p < 0.05:", ""] + md_table(["Family", "Test", "p"], sig_rows) + [""]
L += ["Largest |SMD| per pair (section 3):", ""]
pr = pd.DataFrame(pair_res)
rows = []
for pair, g in pr.groupby("pair", sort=False):
    i = g["smd"].abs().idxmax()
    rows.append([pair, g.loc[i, "lab"], f"{g.loc[i, 'smd']:.4f}", fmt(int(g.loc[i, 'n1'] + g.loc[i, 'n2']))])
L += md_table(["Pair", "Variable", "SMD", "N"], rows)

OUT_MD.parent.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT_MD.relative_to(ROOT)}")

# ---------- figure ----------
COLORS = {"Mens E-Mail vs No E-Mail": "#2a78d6", "Womens E-Mail vs No E-Mail": "#eb6834",
          "Mens E-Mail vs Womens E-Mail": "#1baf7a"}
MARKERS = {"Mens E-Mail vs No E-Mail": "o", "Womens E-Mail vs No E-Mail": "s",
           "Mens E-Mail vs Womens E-Mail": "D"}
labels = [lab.replace("`", "").replace(" (share)", "").replace("$", r"\$") for _, lab in VARS]
ypos = np.arange(len(VARS))[::-1]
fig, ax = plt.subplots(figsize=(7.5, 0.32 * len(VARS) + 1.6), dpi=150)
ax.axvline(0, color="#8a8984", lw=1, zorder=1)
offsets = {p: o for p, o in zip(COLORS, (0.18, 0.0, -0.18))}
for pair, g in pr.groupby("pair", sort=False):
    ax.scatter(g["smd"], ypos + offsets[pair], s=28, marker=MARKERS[pair], color=COLORS[pair],
               edgecolor="white", linewidth=0.8, zorder=3,
               label=f"{pair} (N = {int(g['n1'].iloc[0] + g['n2'].iloc[0]):,})")
ax.set_yticks(ypos)
ax.set_yticklabels(labels, fontsize=8, color="#3d3d3a")
ax.set_xlabel("Standardized mean difference (first arm − second arm)", fontsize=9, color="#3d3d3a")
lim = max(0.05, float(pr["smd"].abs().max()) * 1.2)
ax.set_xlim(-lim, lim)
ax.grid(axis="x", color="#e6e5e0", lw=0.6, zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#b5b4ad")
ax.tick_params(axis="both", length=0, labelsize=8, colors="#3d3d3a")
ax.set_title("Baseline balance by pair of arms (no outcomes read; N per pair in legend)",
             fontsize=9.5, loc="right", color="#1f1f1d")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=1, fontsize=8,
          frameon=False)
fig.tight_layout()
fig.savefig(OUT_PNG, facecolor="white")
print(f"Wrote {OUT_PNG.relative_to(ROOT)}")

# ---------- console summary ----------
print("N per arm:", {a: int(n_arm[a]) for a in ARMS}, "sum", int(n_arm.sum()))
print(f"Rule 8 check: {len(pair_res)} OLS slopes vs raw differences, max gap {max_gap:.2e}")
for r in joint_check:
    print("  joint", r)
print(f"Tests: {n_tests}; p < 0.05: {n_sig}")
for fam, lab, p in tests:
    if p < 0.05:
        print(f"  p<0.05: {fam} | {lab} | {fp(p)}")
