"""Step 7: figure of effects on opened_app (percentage points, 95% CI):
overall (primary) and by the confirmatory moderators.
Reads results/primary.csv and results/het_subgroups.csv. Output: results/fig_effects_opened_app.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

p = pd.read_csv("results/primary.csv"); p = p[p["sample"] == "all rows (primary)"]
s = pd.read_csv("results/het_subgroups.csv"); s = s[s.tier == "confirmatory"]
rows = []
for _, r in p.iterrows():
    rows.append((f"{r.comparison.split(' vs ')[0]}: all users", r.estimate, r.ci_low, r.ci_high))
for _, r in s.iterrows():
    nm = r.comparison.split(" vs ")[0]
    lab = f"{nm}: {r.variable} = {r.level}"
    rows.append((lab, r.estimate, r.ci_low, r.ci_high))
rows = rows[::-1]
fig, ax = plt.subplots(figsize=(8, 3.8))
for i, (lab, e, lo, hi) in enumerate(rows):
    color = "#2b6cb0" if "Streak" in lab else "#c05621"
    ax.errorbar(e * 100, i, xerr=[[(e - lo) * 100], [(hi - e) * 100]], fmt="o", color=color, capsize=3)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.axvline(0, color="grey", lw=0.8); ax.axvline(1, color="grey", lw=0.8, ls="--")
ax.set_xlabel("Difference in 7-day open rate vs No notification (pp, 95% CI)")
ax.set_title("Effect on opened_app; dashed line = 1 pp threshold from plan.md", fontsize=10)
fig.tight_layout(); fig.savefig("results/fig_effects_opened_app.png", dpi=150)
print("Saved results/fig_effects_opened_app.png with", len(rows), "rows")
