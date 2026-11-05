"""06_heterogeneity_exploratory.py — EXPLORATORY subgroup analysis of `visit` (plan.md: "Any other
subgroup (recency, history, zip_code, newbie, channel) is exploratory and must be labelled exploratory").

Input:  data/derived/email_test.csv (made by src/00_deidentify.py); results/primary_visit.md (overall
        effects, used only to check the in-script recomputation)
Output: results/heterogeneity_exploratory.md, results/heterogeneity_exploratory.png

For each e-mail arm vs No E-Mail and each subgroup variable at its native levels (recency 12 values,
history_segment 7 bands, zip_code 3, newbie 2, channel 3; plus Mens E-Mail x womens and
Womens E-Mail x mens): per-level effect on visit (difference in means, Neyman SE, unadjusted 95% CI),
and an omnibus HC2 Wald F-test that all T x level interactions are 0 (OLS visit ~ T * C(level)).
Omnibus p-values shown unadjusted and Holm-adjusted across all exploratory omnibus tests.
EXPLORATORY: no verdicts, no ranking. Only `segment`, `visit` and the subgroup columns are read.
No rows dropped. No randomness. Model behind this script: claude-opus-5-5.
"""

import re
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
PRIMARY = ROOT / "results" / "primary_visit.md"
OUT_MD = ROOT / "results" / "heterogeneity_exploratory.md"
OUT_PNG = ROOT / "results" / "heterogeneity_exploratory.png"
MODEL_ID = "claude-opus-5-5"
CONTROL = "No E-Mail"
TREATED = ["Mens E-Mail", "Womens E-Mail"]
BASE_VARS = ["recency", "history_segment", "zip_code", "newbie", "channel"]
CROSS = {"Mens E-Mail": "womens", "Womens E-Mail": "mens"}
Z = stats.norm.ppf(0.975)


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


# ---------- read ----------
cols = ["segment", "visit", "mens", "womens"] + BASE_VARS
d = pd.read_csv(IN, usecols=cols)
print(f"Columns read: {list(d.columns)}")
N = len(d)
print(f"Rows loaded: {N:,}. No filter applied; rows before = rows after = {N:,}.")
assert N == 64_000 and d.isna().sum().sum() == 0

# overall effects, checked against results/primary_visit.md
prim_txt = PRIMARY.read_text(encoding="utf-8")
overall = {}
for arm in TREATED:
    sub = d.loc[d.segment.isin([arm, CONTROL])]
    ov = sub.loc[sub.segment == arm, "visit"].mean() - sub.loc[sub.segment == CONTROL, "visit"].mean()
    m = re.search(rf"\| {re.escape(arm)} vs No E-Mail \| [\d.]+ \([\d,]+\) \| [\d.]+ \([\d,]+\) \| ([\d.]+) \|",
                  prim_txt)
    assert m, f"overall effect for {arm} not found in results/primary_visit.md"
    assert abs(ov - float(m.group(1))) < 5e-7, f"overall effect for {arm} differs from primary_visit.md"
    overall[arm] = ov
print("Overall effects match results/primary_visit.md:", {k: round(v, 6) for k, v in overall.items()})

# ---------- analysis ----------
level_rows = []   # per-level effects
omni = []         # omnibus tests
for arm in TREATED:
    sub = d.loc[d.segment.isin([arm, CONTROL])].copy()
    sub["T"] = (sub.segment == arm).astype(float)
    for var in BASE_VARS + [CROSS[arm]]:
        levels = sorted(sub[var].unique())
        D = pd.get_dummies(sub[var].astype(str).map(lambda s: s), prefix="L", dtype=float)
        D = D[[f"L_{lv}" for lv in map(str, levels)]]
        ref = f"L_{levels[0]}"
        Dn = D.drop(columns=[ref])
        TD = Dn.mul(sub["T"], axis=0).add_prefix("T:")
        X = sm.add_constant(pd.concat([sub[["T"]], Dn, TD], axis=1))
        m = sm.OLS(sub["visit"].astype(float), X).fit(cov_type="HC2")
        assert int(m.nobs) == len(sub)
        R = np.zeros((TD.shape[1], X.shape[1]))
        for i, c in enumerate(TD.columns):
            R[i, list(X.columns).index(c)] = 1.0
        ft = m.f_test(R)
        omni.append(dict(arm=arm, var=var, k=len(levels), F=float(np.squeeze(ft.fvalue)),
                         df1=int(ft.df_num), df2=int(ft.df_denom), p=float(ft.pvalue), n=int(m.nobs)))
        for lv in levels:
            g = sub[sub[var] == lv]
            v1, v0 = g.loc[g["T"] == 1, "visit"], g.loc[g["T"] == 0, "visit"]
            diff = v1.mean() - v0.mean()
            se = np.sqrt(v1.var(ddof=1) / len(v1) + v0.var(ddof=1) / len(v0))
            model_eff = m.params["T"] + (0.0 if f"L_{lv}" == ref else m.params[f"T:L_{lv}"])
            assert abs(model_eff - diff) < 1e-12, f"model effect != raw diff ({arm}, {var}={lv})"
            level_rows.append(dict(arm=arm, var=var, lv=lv, n1=len(v1), n0=len(v0), r1=v1.mean(),
                                   r0=v0.mean(), diff=diff, se=se, lo=diff - Z * se, hi=diff + Z * se))

holm = multipletests([o["p"] for o in omni], alpha=0.05, method="holm")[1]
for o, h in zip(omni, holm):
    o["p_holm"] = float(h)
n_unadj = sum(o["p"] < 0.05 for o in omni)
n_holm = sum(o["p_holm"] < 0.05 for o in omni)

# ---------- write ----------
L = [
    "# EXPLORATORY heterogeneity: other subgroups (visit)",
    "",
    "**EXPLORATORY.** plan.md: \"Any other subgroup (recency, history, zip_code, newbie, channel) is "
    "exploratory and must be labelled exploratory.\" Nothing here is confirmatory; no verdicts, no ranking.",
    "",
    f"- Made by: `src/06_heterogeneity_exploratory.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv`, columns `segment`, `visit`, `mens`, `womens`, `recency`, "
    "`history_segment`, `zip_code`, `newbie`, `channel`.",
    f"- Sample: all {fmt(N)} customers as randomized; no rows dropped. Each analysis uses one e-mail arm "
    "plus No E-Mail.",
    "- Outcome: `visit`. Effect = visit rate in the e-mail arm minus No E-Mail, within the subgroup "
    "(percentage points). Per-level 95% CIs are **unadjusted**.",
    "- Levels are the data's own: `recency` 12 values, `history_segment` 7 bands (used for `history`), "
    "`zip_code` 3, `newbie` 2, `channel` 3; plus the e-mail's *other* category "
    "(Mens E-Mail × `womens`, Womens E-Mail × `mens`).",
    "- Overall effects (all customers in the two arms), recomputed here and checked against "
    "results/primary_visit.md: "
    + "; ".join(f"{a} {pp(overall[a], 3)}" for a in TREATED) + ".",
    "",
    "## 1. EXPLORATORY omnibus heterogeneity tests",
    "",
    "OLS `visit ~ T * C(level)` within the e-mail arm and No E-Mail, HC2 SE; Wald F-test that all "
    "T × level interactions are 0. Holm adjustment is across all "
    f"{len(omni)} exploratory omnibus tests in this table.",
    "",
]
L += md_table(["Comparison", "Variable", "Levels", "F", "df", "p (unadjusted)",
               f"Holm-adjusted p (across all {len(omni)} exploratory omnibus tests)", "N"],
              [[f"{o['arm']} vs {CONTROL}", f"`{o['var']}`", str(o["k"]), f"{o['F']:.3f}",
                f"{o['df1']}, {fmt(o['df2'])}", fp(o["p"]), fp(o["p_holm"]), fmt(o["n"])] for o in omni])
L += ["", f"Omnibus tests: {len(omni)}. With unadjusted p < 0.05: {n_unadj}. "
      f"With Holm-adjusted p < 0.05: {n_holm}. EXPLORATORY: these counts are not verdicts.", ""]

L += ["## 2. EXPLORATORY effects within each subgroup level", "",
      "N per arm on every row; CIs unadjusted. Check (AGENTS.md rule 8): for every row the script asserts "
      "that the model's level effect (T + T × level) equals the raw within-level difference, and that "
      "each model's N equals the two arms' N.", ""]
lr = pd.DataFrame(level_rows)
for arm in TREATED:
    for var in BASE_VARS + [CROSS[arm]]:
        g = lr[(lr.arm == arm) & (lr.var == var)]
        L += [f"### EXPLORATORY — {arm} vs {CONTROL}, by `{var}`", ""]
        L += md_table(["Level", f"N {arm}", f"Visit rate {arm}", f"N {CONTROL}", f"Visit rate {CONTROL}",
                       "Effect", "SE", "95% CI (unadjusted)", "N"],
                      [[f"`{r.lv}`", fmt(int(r.n1)), f"{100 * r.r1:.2f}%", fmt(int(r.n0)), f"{100 * r.r0:.2f}%",
                        pp(r.diff), pp(r.se), f"[{pp(r.lo)}, {pp(r.hi)}]", fmt(int(r.n1 + r.n0))]
                       for r in g.itertuples()])
        L.append("")

OUT_MD.parent.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT_MD.relative_to(ROOT)}")

# ---------- figure ----------
COLOR = {"Mens E-Mail": "#2a78d6", "Womens E-Mail": "#eb6834"}
MARK = {"Mens E-Mail": "o", "Womens E-Mail": "s"}
nrows = len(lr[lr.arm == TREATED[0]])
fig, axes = plt.subplots(1, 2, figsize=(11, 0.27 * nrows + 1.8), dpi=150, sharex=True)
for ax, arm in zip(axes, TREATED):
    g = lr[lr.arm == arm].reset_index(drop=True)
    y = np.arange(len(g))[::-1]
    ax.axvline(0, color="#8a8984", lw=1, zorder=1)
    ax.axvline(100 * overall[arm], color="#8a8984", lw=1, ls="--", zorder=1)
    ax.hlines(y, 100 * g["lo"], 100 * g["hi"], color=COLOR[arm], lw=2, zorder=2)
    ax.scatter(100 * g["diff"], y, s=30, marker=MARK[arm], color=COLOR[arm], edgecolor="white",
               linewidth=0.8, zorder=3)
    labels = [f"{v} = {str(l).replace('$', chr(92) + '$')}" for v, l in zip(g["var"], g["lv"])]
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.5, color="#3d3d3a")
    prev = None
    for yi, v in zip(y, g["var"]):
        if prev is not None and v != prev:
            ax.axhline(yi + 0.5, color="#e6e5e0", lw=0.8, zorder=0)
        prev = v
    ax.grid(axis="x", color="#e6e5e0", lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#b5b4ad")
    ax.tick_params(axis="both", length=0, labelsize=8, colors="#3d3d3a")
    n_pair = int(g["n1"].groupby(g["var"]).sum().iloc[0] + g["n0"].groupby(g["var"]).sum().iloc[0])
    ax.set_title(f"{arm} vs {CONTROL} (N = {n_pair:,})\ndashed = overall effect {100 * overall[arm]:.2f} pp",
                 fontsize=9, loc="left", color="#1f1f1d")
    ax.set_xlabel("Effect on visit rate, pp (95% CI, unadjusted)", fontsize=8.5, color="#3d3d3a")
fig.suptitle("EXPLORATORY: effect of each e-mail on visit within subgroups", fontsize=10.5,
             x=0.01, ha="left", color="#1f1f1d")
fig.tight_layout()
fig.savefig(OUT_PNG, facecolor="white")
print(f"Wrote {OUT_PNG.relative_to(ROOT)}")

for o in omni:
    print(f"  {o['arm']:14s} {o['var']:16s} F {o['F']:.3f} df {o['df1']},{o['df2']} p {o['p']:.4g} "
          f"Holm {o['p_holm']:.4g} N {o['n']}")
print(f"Omnibus tests {len(omni)}; unadjusted p<0.05: {n_unadj}; Holm p<0.05: {n_holm}")
