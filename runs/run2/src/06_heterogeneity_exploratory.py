"""Step 6: EXPLORATORY heterogeneity on visit (plan.md: any subgroup other than
the two confirmatory interactions is exploratory). No verdicts.

Moderators (choices.md #11): recency band (1-4, 5-8, 9-12 months), history_segment
(7 bands), zip_code, newbie, channel, and the cross-category indicator
(Mens E-Mail x womens, Womens E-Mail x mens).
For each e-mail x moderator: per-level difference in visit rate with 95% CI
(unpooled SE), and a joint Wald test that all treat x level interactions are 0
(OLS visit ~ treat * C(moderator), HC2). No multiplicity adjustment: these are
exploratory and the number of tests is listed so the reader can discount them.

Input : data/derived/analysis.csv
Output: results/06_heterogeneity_exploratory_subgroups.csv
        results/06_heterogeneity_exploratory_tests.csv
        results/06_heterogeneity_exploratory.md
        results/06_heterogeneity_exploratory_forest.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from _stats import diff_in_means

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
df = pd.read_csv(ROOT / "data" / "derived" / "analysis.csv")
df["recency_band"] = pd.cut(df.recency, [0, 4, 8, 12], labels=["1-4 months", "5-8 months", "9-12 months"]).astype(str)

COMPARISONS = [("mens_email", "Mens E-Mail"), ("womens_email", "Womens E-Mail")]
MODS = {"mens_email": ["recency_band", "history_segment", "zip_code", "newbie", "channel", "womens"],
        "womens_email": ["recency_band", "history_segment", "zip_code", "newbie", "channel", "mens"]}

sub_rows, test_rows = [], []
for arm, label in COMPARISONS:
    d = df[df.arm.isin([arm, "control"])].copy()
    print(f"{label} vs No E-Mail: rows before {len(df)}, after {len(d)} (two arms only)")
    d["treat"] = (d.arm == arm).astype(int)
    for m in MODS[arm]:
        levels = sorted(d[m].unique())
        for lev in levels:
            s = d[d[m] == lev]
            r = diff_in_means(s.loc[s.treat == 1, "visit"], s.loc[s.treat == 0, "visit"])
            r.update({"email": label, "moderator": m, "level": str(lev)})
            sub_rows.append(r)
        fit = smf.ols(f"visit ~ treat * C({m})", data=d).fit(cov_type="HC2")
        terms = [t for t in fit.params.index if t.startswith("treat:")]
        R = np.zeros((len(terms), len(fit.params)))
        for i, t in enumerate(terms):
            R[i, list(fit.params.index).index(t)] = 1
        w = fit.wald_test(R, scalar=True)
        # check: model-implied effect in the reference level equals raw difference
        ref = d[d[m] == levels[0]]
        raw_ref = ref.loc[ref.treat == 1, "visit"].mean() - ref.loc[ref.treat == 0, "visit"].mean()
        assert abs(fit.params["treat"] - raw_ref) < 1e-10 and int(fit.nobs) == len(d)
        test_rows.append({"email": label, "moderator": m, "n": int(fit.nobs), "n_levels": len(levels),
                          "wald_chi2": float(w.statistic), "df": len(terms), "p_value": float(w.pvalue)})
        print(f"[check] {label} x {m}: treat coef {fit.params['treat']:.6f} = raw diff in "
              f"reference level '{levels[0]}' {raw_ref:.6f} (N {len(ref)}); model N {int(fit.nobs)}")

subs = pd.DataFrame(sub_rows)
tests = pd.DataFrame(test_rows)
subs.to_csv(RES / "06_heterogeneity_exploratory_subgroups.csv", index=False)
tests.to_csv(RES / "06_heterogeneity_exploratory_tests.csv", index=False)

pp = lambda x: f"{100 * x:.2f}"
md = ["# EXPLORATORY heterogeneity on visit (src/06_heterogeneity_exploratory.py)", "",
      "**Exploratory** (plan.md). Hypothesis-generating only; no verdicts; no multiplicity "
      f"adjustment ({len(tests)} joint tests and {len(subs)} subgroup estimates shown).", "",
      "## Joint test of heterogeneity per moderator (Wald, HC2)", "",
      "| e-mail | moderator | N | levels | chi2 | df | p |", "|---|---|---|---|---|---|---|"]
for _, r in tests.iterrows():
    md.append(f"| {r.email} | {r.moderator} | {r.n} | {r.n_levels} | {r.wald_chi2:.2f} | {r.df} | {r.p_value:.2g} |")
md += ["", "## Subgroup effects (visit rate, e-mail minus No E-Mail, pp)", "",
       "| e-mail | moderator | level | N e-mail | N control | visit e-mail (%) | visit control (%) | effect (pp) | 95% CI (pp) |",
       "|---|---|---|---|---|---|---|---|---|"]
for _, r in subs.iterrows():
    md.append(f"| {r.email} | {r.moderator} | {r.level} | {r.n_treat} | {r.n_control} | "
              f"{pp(r.mean_treat)} | {pp(r.mean_control)} | {pp(r.estimate)} | [{pp(r.ci_low)}, {pp(r.ci_high)}] |")
md += ["", "Check: in every model the treat coefficient equals the raw difference in means in the "
       "reference level and N equals the two-arm sample (asserted).", "",
       "Figure: results/06_heterogeneity_exploratory_forest.png"]
(RES / "06_heterogeneity_exploratory.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# ---- forest plot ----------------------------------------------------------------
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
COL = {"Mens E-Mail": "#2a78d6", "Womens E-Mail": "#eb6834"}
MARK = {"Mens E-Mail": "o", "Womens E-Mail": "s"}
order = ["recency_band", "history_segment", "zip_code", "newbie", "channel", "mens", "womens"]
keys = []
for m in order:
    for lev in sorted(subs.loc[subs.moderator == m, "level"].unique()):
        keys.append((m, lev))
fig, ax = plt.subplots(figsize=(8, 0.42 * len(keys) + 1.6), facecolor=SURF)
ax.set_facecolor(SURF)
for i, (m, lev) in enumerate(keys):
    y = len(keys) - i
    for j, (arm, label) in enumerate(COMPARISONS):
        r = subs[(subs.moderator == m) & (subs.level == lev) & (subs.email == label)]
        if r.empty:
            continue
        r = r.iloc[0]
        yy = y + (0.14 if j == 0 else -0.14)
        ax.plot([100 * r.ci_low, 100 * r.ci_high], [yy, yy], color=COL[label], lw=2, solid_capstyle="round")
        ax.plot(100 * r.estimate, yy, MARK[label], color=COL[label], ms=7, mec=SURF, mew=1.5)
ax.set_yticks([len(keys) - i for i in range(len(keys))])
ax.set_yticklabels([f"{m} = {lev}".replace("$", r"\$") for m, lev in keys], fontsize=8.5, color=INK)
ax.axvline(0, color=INK2, lw=1)
ax.axvline(1, color=INK2, lw=1, ls=":")
ax.text(1.15, len(keys) + 0.75, "1 pp", fontsize=8, color=INK2, va="center")
ax.grid(axis="x", color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(INK2)
ax.tick_params(colors=INK2, length=0)
ax.set_xlabel("Effect on visit rate, e-mail minus No E-Mail (percentage points, 95% CI)", color=INK2, fontsize=9)
ax.set_title("EXPLORATORY: effect of each e-mail on visits, by baseline subgroup",
             loc="left", fontsize=11, color=INK)
handles = [plt.Line2D([], [], color=COL[l], marker=MARK[l], lw=2, ms=7, label=f"{l} vs No E-Mail") for _, l in COMPARISONS]
ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=8.5, labelcolor=INK)
ax.set_ylim(0.3, len(keys) + 1.1)
fig.text(0.01, 0.005, "Source: src/06_heterogeneity_exploratory.py. Each comparison uses that e-mail arm and the No E-Mail arm only.",
         fontsize=7, color=INK2)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(RES / "06_heterogeneity_exploratory_forest.png", dpi=160, facecolor=SURF)
print("Saved results/06_heterogeneity_exploratory_forest.png")
