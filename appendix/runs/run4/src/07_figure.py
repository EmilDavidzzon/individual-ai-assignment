"""Step 7: figure of site_visit effects (primary + confirmatory subgroups).

Input : results/primary.csv, results/heterogeneity_confirmatory.csv
Output: results/fig_site_visit_effects.png
Effects in percentage points with 95% CIs; dashed line = 1 pp (plan.md smallest effect that matters).
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
pri = pd.read_csv(ROOT / "results/primary.csv")
het = pd.read_csv(ROOT / "results/heterogeneity_confirmatory.csv")
COL = {"Fiction": "#2a78d6", "Non-fiction": "#eb6834"}  # validated default palette slots 1-2
INK, MUTED, GRID = "#1f1f1e", "#6b6a63", "#e4e3dd"

rows = []
for lab in ["Fiction", "Non-fiction"]:
    p = pri[pri.comparison.str.startswith(lab + " ")].iloc[0]
    h = het[het.comparison.str.startswith(lab + " ")].iloc[0]
    g = "fiction" if lab == "Fiction" else "non-fiction"
    rows += [(lab, "All customers (primary)", p.estimate, p.ci_low, p.ci_high),
             (lab, f"Bought {g} before", h.bought_effect, h.bought_ci_low, h.bought_ci_high),
             (lab, f"Did not buy {g} before", h.not_bought_effect, h.not_bought_ci_low, h.not_bought_ci_high)]

fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
y, ticks, labels = 0, [], []
for i, (lab, name, est, lo, hi) in enumerate(rows):
    if i == 3:
        y -= 0.8
    ax.plot([100 * lo, 100 * hi], [y, y], color=COL[lab], lw=2, solid_capstyle="round")
    ax.plot(100 * est, y, "o", ms=8, color=COL[lab], mec="white", mew=2)
    ax.text(100 * hi + 0.25, y, f"{100*est:.1f}", va="center", fontsize=8, color=INK)
    ticks.append(y); labels.append(f"{lab} newsletter: {name}")
    y -= 1
ax.axvline(0, color=MUTED, lw=1)
ax.axvline(1, color=MUTED, lw=1, ls="--")
ax.text(1.08, 0.55, "1 pp: smallest effect that matters", fontsize=7.5, color=MUTED, va="bottom")
ax.set_yticks(ticks, labels, fontsize=8.5, color=INK)
ax.set_xlabel("Change in visit rate vs No newsletter (pp, 95% CI)", fontsize=8.5, color=INK)
ax.set_xlim(-1, 10)
ax.set_ylim(y + 0.4, 1.1)
ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(MUTED)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", colors=MUTED, labelsize=8)
fig.suptitle("Newsletter effect on two-week website visits, overall and by past genre purchase", fontsize=10, color=INK, x=0.02, ha="left")
fig.tight_layout()
fig.savefig(ROOT / "results/fig_site_visit_effects.png", facecolor="white")
print("Saved results/fig_site_visit_effects.png")
