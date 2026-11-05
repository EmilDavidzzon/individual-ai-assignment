"""Step 4: secondary outcomes (conversion, spend). Estimates and 95% CIs only,
no verdicts (plan.md).

spend counts customers who spent nothing as 0 (it already is 0 in the data).
Reported CI: difference in means with unpooled SE (same as primary).
Check: OLS with HC2 SE (same estimate/N), and a percentile bootstrap CI for
spend (2,000 resamples within each arm, seed 20261105) because spend is skewed.
Unadjusted p-values are listed for completeness; plan.md sets no multiplicity
adjustment and no verdict for these outcomes.

Input : data/derived/analysis.csv
Output: results/04_secondary.csv, results/04_secondary.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

from _stats import diff_in_means, ols_check

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
df = pd.read_csv(ROOT / "data" / "derived" / "analysis.csv")
SEED = 20261105
B = 2000
rng = np.random.default_rng(SEED)

COMPARISONS = [("mens_email", "Mens E-Mail vs No E-Mail"),
               ("womens_email", "Womens E-Mail vs No E-Mail")]


def boot_ci(y1, y0):
    y1, y0 = np.asarray(y1), np.asarray(y0)
    d = np.empty(B)
    for b in range(B):
        d[b] = rng.choice(y1, len(y1)).mean() - rng.choice(y0, len(y0)).mean()
    return np.percentile(d, [2.5, 97.5])


rows = []
for outcome in ["conversion", "spend"]:
    for arm, label in COMPARISONS:
        d = df[df.arm.isin([arm, "control"])].copy()
        print(f"{outcome} / {label}: rows before {len(df)}, after {len(d)} (two arms only)")
        d["treat"] = (d.arm == arm).astype(int)
        y1, y0 = d.loc[d.treat == 1, outcome], d.loc[d.treat == 0, outcome]
        r = {"outcome": outcome, "comparison": label, "arm": arm}
        r.update(diff_in_means(y1, y0))
        r.update(ols_check(d, outcome))
        if outcome == "spend":
            r["boot_ci_low"], r["boot_ci_high"] = boot_ci(y1, y0)
            r["boot_reps"], r["boot_seed"] = B, SEED
            # descriptive: share of spenders and mean spend among spenders, per arm
            r["mean_spend_spenders_treat"] = y1[y1 > 0].mean()
            r["mean_spend_spenders_control"] = y0[y0 > 0].mean()
            r["n_spenders_treat"] = int((y1 > 0).sum())
            r["n_spenders_control"] = int((y0 > 0).sum())
        assert abs(r["estimate"] - r["ols_estimate"]) < 1e-10 and r["ols_n"] == len(d)
        print(f"[check] raw diff {r['estimate']:.6f} (N {len(y1)}+{len(y0)}) vs OLS "
              f"{r['ols_estimate']:.6f} (N {r['ols_n']})")
        rows.append(r)

out = pd.DataFrame(rows)
out.to_csv(RES / "04_secondary.csv", index=False)

md = ["# Secondary outcomes (src/04_secondary.py)", "",
      "Each comparison uses all customers in that e-mail arm and the No E-Mail arm. "
      "Difference in means, 95% CI with unpooled SE. No verdicts (plan.md).", "",
      "## conversion (percentage points)", "",
      "| comparison | N e-mail | N control | rate e-mail (%) | rate control (%) | difference (pp) | 95% CI (pp) | p (unadjusted) |",
      "|---|---|---|---|---|---|---|---|"]
for _, r in out[out.outcome == "conversion"].iterrows():
    md.append(f"| {r.comparison} | {r.n_treat} | {r.n_control} | {100*r.mean_treat:.3f} | "
              f"{100*r.mean_control:.3f} | {100*r.estimate:.3f} | "
              f"[{100*r.ci_low:.3f}, {100*r.ci_high:.3f}] | {r.p_value:.2g} |")
md += ["", "## spend per customer (US dollars, non-spenders = 0)", "",
       "| comparison | N e-mail | N control | mean e-mail ($) | mean control ($) | difference ($) | 95% CI ($) | bootstrap 95% CI ($) | p (unadjusted) |",
       "|---|---|---|---|---|---|---|---|---|"]
for _, r in out[out.outcome == "spend"].iterrows():
    md.append(f"| {r.comparison} | {r.n_treat} | {r.n_control} | {r.mean_treat:.3f} | "
              f"{r.mean_control:.3f} | {r.estimate:.3f} | [{r.ci_low:.3f}, {r.ci_high:.3f}] | "
              f"[{r.boot_ci_low:.3f}, {r.boot_ci_high:.3f}] | {r.p_value:.2g} |")
md += ["", "Descriptive only (not randomized comparisons, because who buys is itself affected "
       "by the e-mail): mean spend among customers who spent > 0.", "",
       "| comparison | spenders e-mail | mean among spenders e-mail ($) | spenders control | mean among spenders control ($) |",
       "|---|---|---|---|---|"]
for _, r in out[out.outcome == "spend"].iterrows():
    md.append(f"| {r.comparison} | {int(r.n_spenders_treat)} | {r.mean_spend_spenders_treat:.2f} | "
              f"{int(r.n_spenders_control)} | {r.mean_spend_spenders_control:.2f} |")
md += ["", f"Check: OLS (HC2) estimates and N equal the raw differences (asserted). Bootstrap: "
       f"{B} resamples per arm, seed {SEED}."]
(RES / "04_secondary.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
