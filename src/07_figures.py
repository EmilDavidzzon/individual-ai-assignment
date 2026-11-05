"""07_figures.py — Figures for the summary report.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py);
        results/primary_visit.md and results/heterogeneity_confirmatory.md (for consistency checks)
Output: results/fig_visit_by_arm.png             visit rate by arm with 95% CIs
        results/visit_rate_by_arm_ci.md          the numbers behind that figure
        results/fig_confirmatory_interactions.png the two confirmatory interactions with 95% CIs

Per-arm CI: rate ± 1.959964 × SD/sqrt(N), SD with ddof = 1 (normal approximation).
Interactions: OLS visit ~ T + G + T:G with HC2 SE, as in src/05_heterogeneity_confirmatory.py.
Only `segment`, `visit`, `mens`, `womens` are read. No rows dropped. No randomness.
Model behind this script: claude-opus-5-5.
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

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
PRIMARY = ROOT / "results" / "primary_visit.md"
CONFIRM = ROOT / "results" / "heterogeneity_confirmatory.md"
OUT_FIG1 = ROOT / "results" / "fig_visit_by_arm.png"
OUT_TAB1 = ROOT / "results" / "visit_rate_by_arm_ci.md"
OUT_FIG2 = ROOT / "results" / "fig_confirmatory_interactions.png"
MODEL_ID = "claude-opus-5-5"
CONTROL = "No E-Mail"
ARMS = ["Mens E-Mail", "Womens E-Mail", CONTROL]
PAIRS = [("Mens E-Mail", "mens"), ("Womens E-Mail", "womens")]
COLOR = {"Mens E-Mail": "#2a78d6", "Womens E-Mail": "#eb6834", CONTROL: "#8a8984"}
MARK = {"Mens E-Mail": "o", "Womens E-Mail": "s", CONTROL: "D"}
INK, INK2, GRID, AXIS = "#1f1f1d", "#3d3d3a", "#e6e5e0", "#b5b4ad"
Z = stats.norm.ppf(0.975)


def style(ax):
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(axis="both", length=0, labelsize=9, colors=INK2)


d = pd.read_csv(IN, usecols=["segment", "visit", "mens", "womens"])
print(f"Columns read: {list(d.columns)}")
N = len(d)
print(f"Rows loaded: {N:,}. No filter applied; rows before = rows after = {N:,}.")
assert N == 64_000 and d.isna().sum().sum() == 0

# ---------- Figure 1: visit rate by arm ----------
prim = PRIMARY.read_text(encoding="utf-8")
rows = []
for a in ARMS:
    v = d.loc[d.segment == a, "visit"]
    n, k, r = len(v), int(v.sum()), v.mean()
    se = v.std(ddof=1) / np.sqrt(n)
    m = re.search(rf"\| {re.escape(a)} \| ([\d,]+) \| ([\d,]+) \| ([\d.]+)% \|", prim)
    assert m, f"{a} row not found in results/primary_visit.md"
    assert int(m.group(1).replace(",", "")) == n and int(m.group(2).replace(",", "")) == k
    assert abs(100 * r - float(m.group(3))) < 0.005
    rows.append(dict(arm=a, n=n, k=k, r=r, lo=r - Z * se, hi=r + Z * se))
print("Per-arm rates and N match results/primary_visit.md")

T = ["# Visit rate by arm with 95% confidence intervals", "",
     f"- Made by: `src/07_figures.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
     f"- Sample: all {N:,} customers as randomized; no rows dropped. Columns read: `segment`, `visit` "
     "(plus `mens`, `womens` for the interaction figure).",
     "- CI: rate ± 1.959964 × SD / sqrt(N), sample SD (normal approximation). Numbers behind "
     "`results/fig_visit_by_arm.png`.", "",
     "| Arm | N | Visits | Visit rate | 95% CI |", "|---|---|---|---|---|"]
for x in rows:
    T.append(f"| {x['arm']} | {x['n']:,} | {x['k']:,} | {100 * x['r']:.2f}% | "
             f"[{100 * x['lo']:.2f}%, {100 * x['hi']:.2f}%] |")
OUT_TAB1.write_text("\n".join(T) + "\n", encoding="utf-8")
print(f"Wrote {OUT_TAB1.relative_to(ROOT)}")

fig, ax = plt.subplots(figsize=(7.5, 2.9), dpi=150)
for i, x in enumerate(rows):
    y = len(rows) - 1 - i
    ax.errorbar(100 * x["r"], y, xerr=[[100 * (x["r"] - x["lo"])], [100 * (x["hi"] - x["r"])]],
                fmt="none", ecolor=COLOR[x["arm"]], elinewidth=2, capsize=5, capthick=2, zorder=2)
    ax.scatter(100 * x["r"], y, s=22, marker=MARK[x["arm"]], color=COLOR[x["arm"]], edgecolor="white",
               linewidth=0.8, zorder=3)
    ax.text(100 * x["hi"] + 0.7, y, f"{100 * x['r']:.2f}%  [{100 * x['lo']:.2f}, {100 * x['hi']:.2f}]  "
            f"N = {x['n']:,}", va="center", fontsize=8.5, color=INK2)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([x["arm"] for x in rows][::-1], fontsize=9.5, color=INK)
ax.set_xlim(0, 30)
ax.set_ylim(-0.6, len(rows) - 0.4)
ax.set_xlabel("Share of customers who visited the website within two weeks (%)", fontsize=9, color=INK2)
style(ax)
ax.set_title(f"Visit rate by arm, with 95% CIs (all customers, N = {N:,})", fontsize=10.5, loc="left",
             color=INK)
fig.tight_layout()
fig.savefig(OUT_FIG1, facecolor="white")
print(f"Wrote {OUT_FIG1.relative_to(ROOT)}")

# ---------- Figure 2: confirmatory interactions ----------
conf = CONFIRM.read_text(encoding="utf-8")
inter = []
for arm, G in PAIRS:
    sub = d.loc[d.segment.isin([arm, CONTROL])].copy()
    sub["T"] = (sub.segment == arm).astype(float)
    sub["G"] = sub[G].astype(float)
    sub["TG"] = sub["T"] * sub["G"]
    mdl = sm.OLS(sub["visit"].astype(float), sm.add_constant(sub[["T", "G", "TG"]])).fit(cov_type="HC2")
    b, se = float(mdl.params["TG"]), float(mdl.bse["TG"])
    lo, hi = b - Z * se, b + Z * se
    m = re.search(rf"\| {re.escape(arm)} × `{G}` \| [-\d.]+ pp \| [-\d.]+ pp \| ([-\d.]+) pp \| "
                  r"\[([-\d.]+) pp, ([-\d.]+) pp\] \| [<\d.]+ \| ([\d,]+) \|", conf)
    assert m, f"{arm} x {G} not found in results/heterogeneity_confirmatory.md"
    for val, txt in zip((b, lo, hi), m.groups()[:3]):
        assert abs(100 * val - float(txt)) < 0.0005 + 1e-9, f"mismatch with heterogeneity_confirmatory.md ({arm})"
    assert int(m.group(4).replace(",", "")) == int(mdl.nobs)
    inter.append(dict(arm=arm, G=G, b=b, lo=lo, hi=hi, n=int(mdl.nobs)))
print("Interactions match results/heterogeneity_confirmatory.md")

fig, ax = plt.subplots(figsize=(7.5, 2.6), dpi=150)
ax.axvline(0, color="#8a8984", lw=1, zorder=1)
ax.axvline(1, color="#8a8984", lw=1, ls="--", zorder=1)
ax.text(1.1, 1.45, "1 pp: smallest effect that matters (plan.md)", fontsize=7.5, color=INK2, va="center")
for i, x in enumerate(inter):
    y = len(inter) - 1 - i
    ax.hlines(y, 100 * x["lo"], 100 * x["hi"], color=COLOR[x["arm"]], lw=2.5, zorder=2)
    ax.scatter(100 * x["b"], y, s=60, marker=MARK[x["arm"]], color=COLOR[x["arm"]], edgecolor="white",
               linewidth=1, zorder=3)
    ax.text(100 * x["hi"] + 0.25, y, f"{100 * x['b']:.2f} pp  [{100 * x['lo']:.2f}, {100 * x['hi']:.2f}]  "
            f"N = {x['n']:,}", va="center", fontsize=8.5, color=INK2)
ax.set_yticks(range(len(inter)))
ax.set_yticklabels([f"{x['arm']} × {x['G']}" for x in inter][::-1], fontsize=9.5, color=INK)
ax.set_xlim(-2, 14)
ax.set_ylim(-0.6, len(inter) - 0.3)
ax.set_xlabel("Interaction, pp: effect among past buyers of the category minus effect among non-buyers",
              fontsize=8.5, color=INK2)
style(ax)
ax.set_title("Confirmatory interactions on visit, with 95% CIs", fontsize=10.5, loc="left", color=INK)
fig.tight_layout()
fig.savefig(OUT_FIG2, facecolor="white")
print(f"Wrote {OUT_FIG2.relative_to(ROOT)}")
for x in inter:
    print(f"  {x['arm']} x {x['G']}: {x['b']:.6f} [{x['lo']:.6f}, {x['hi']:.6f}] N {x['n']}")
