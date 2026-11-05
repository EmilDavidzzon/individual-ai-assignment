"""Step 3: primary analysis.

Outcome: visit. Two comparisons, each e-mail arm vs No E-Mail, all customers in
those two arms as randomized. Difference in means, 95% CI (unpooled SE),
Holm adjustment across the two. Decision rule from plan.md applied as written.

Input : data/derived/analysis.csv
Output: results/03_primary.csv, results/03_primary.md
"""
from pathlib import Path

import pandas as pd
from statsmodels.stats.multitest import multipletests

from _stats import diff_in_means, ols_check

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
df = pd.read_csv(ROOT / "data" / "derived" / "analysis.csv")
print(f"Rows in analysis dataset: {len(df)}")

MEANINGFUL = 0.01  # 1 percentage point, from plan.md
COMPARISONS = [("mens_email", "Mens E-Mail vs No E-Mail"),
               ("womens_email", "Womens E-Mail vs No E-Mail")]

rows = []
for arm, label in COMPARISONS:
    d = df[df.arm.isin([arm, "control"])].copy()
    print(f"{label}: keep arms {arm} and control; rows before {len(df)}, after {len(d)} "
          f"(other e-mail arm not part of this comparison)")
    d["treat"] = (d.arm == arm).astype(int)
    r = {"comparison": label, "arm": arm, "outcome": "visit", "n_total": len(d)}
    r.update(diff_in_means(d.loc[d.treat == 1, "visit"], d.loc[d.treat == 0, "visit"]))
    r.update(ols_check(d, "visit"))
    rows.append(r)

out = pd.DataFrame(rows)
out["p_holm"] = multipletests(out.p_value, method="holm")[1]

# ---- check: model vs raw difference -----------------------------------------
for _, r in out.iterrows():
    gap = abs(r.estimate - r.ols_estimate)
    print(f"[check] {r.comparison}: raw diff {r.estimate:.6f} (N {r.n_treat}+{r.n_control}="
          f"{r.n_treat + r.n_control}) vs OLS {r.ols_estimate:.6f} (N {r.ols_n}); "
          f"|gap| = {gap:.2e}; Welch SE {r.se:.6f} vs HC2 SE {r.ols_se:.6f}")
    assert gap < 1e-10 and r.ols_n == r.n_treat + r.n_control

# ---- decision rule (plan.md), applied separately to each comparison ----------
def verdict(r):
    effect = (r.p_holm < 0.05) and (r.estimate > 0)
    no_meaningful = r.ci_high < MEANINGFUL
    if effect and no_meaningful:
        return "Small effect", effect, no_meaningful
    if effect:
        return "Effect", effect, no_meaningful
    if no_meaningful:
        return "No meaningful effect", effect, no_meaningful
    return "Inconclusive", effect, no_meaningful

v = out.apply(verdict, axis=1, result_type="expand")
out["cond_effect"], out["cond_no_meaningful"], out["verdict"] = v[1], v[2], v[0]
out.to_csv(RES / "03_primary.csv", index=False)

pp = lambda x: f"{100 * x:.2f}"
md = ["# Primary analysis: visit (src/03_primary.py)", "",
      "Estimand: difference in visit rate, e-mail arm minus No E-Mail, all customers in the two "
      "arms as randomized. Difference in means; 95% CI with unpooled SE; Holm across the two "
      "comparisons. Values in percentage points (pp) unless stated.", "",
      "| comparison | N e-mail | N control | visit rate e-mail (%) | visit rate control (%) | "
      "difference (pp) | 95% CI (pp) | p | Holm p | OLS (HC2) estimate (pp), N |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for _, r in out.iterrows():
    md.append(f"| {r.comparison} | {r.n_treat} | {r.n_control} | {pp(r.mean_treat)} | "
              f"{pp(r.mean_control)} | {pp(r.estimate)} | [{pp(r.ci_low)}, {pp(r.ci_high)}] | "
              f"{r.p_value:.2g} | {r.p_holm:.2g} | {pp(r.ols_estimate)}, {r.ols_n} |")
md += ["", "## Decision rule (quoted word for word from plan.md)", "",
       "> - Effect: Holm-adjusted p < 0.05 and the estimate is above 0.",
       "> - No meaningful effect: the upper bound of the 95% confidence interval is below 1 percentage point.",
       "> - Small effect: if both \"Effect\" and \"No meaningful effect\" hold, the verdict is \"Small effect\": a real effect, below the 1 percentage point that matters.",
       "> - Otherwise: inconclusive.", "",
       "| comparison | estimate (pp) | 95% CI (pp) | Holm p | N | \"Effect\" holds? | "
       "\"No meaningful effect\" holds? | verdict |", "|---|---|---|---|---|---|---|---|"]
for _, r in out.iterrows():
    md.append(f"| {r.comparison} | {pp(r.estimate)} | [{pp(r.ci_low)}, {pp(r.ci_high)}] | "
              f"{r.p_holm:.2g} | {r.n_total} | {'yes' if r.cond_effect else 'no'} | "
              f"{'yes' if r.cond_no_meaningful else 'no'} | **{r.verdict}** |")
md += ["", "Check (AGENTS.md rule 8): OLS of visit on the treatment indicator gives the same "
       "estimate and N as the raw difference in means (asserted in the script); HC2 and Welch "
       "SEs agree to the precision shown in the console log."]
(RES / "03_primary.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
