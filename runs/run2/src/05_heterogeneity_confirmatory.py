"""Step 5: confirmatory heterogeneity (plan.md) and mechanism checks.

Two interactions on visit, each on its own two-arm sample:
  - Mens E-Mail vs No E-Mail, interacted with `mens`  (past men's purchase)
  - Womens E-Mail vs No E-Mail, interacted with `womens` (past women's purchase)
Model: visit ~ treat + X + treat:X, OLS with HC2 SE. The interaction coefficient
equals (effect among X=1) - (effect among X=0); checked against raw subgroup
differences in means.

"Against B" criteria from plan.md, applied as written (readings logged in
choices.md #9, #10):
  (i)  interaction not significant (two-sided p >= 0.05) AND its 95% CI lies
       inside (-1, +1) pp;
  (ii) a significant (p < 0.05) negative interaction.
"Against A" and "Against C" use the primary verdicts from results/03_primary.csv.

Input : data/derived/analysis.csv, results/03_primary.csv
Output: results/05_heterogeneity_confirmatory.csv, results/05_mechanisms.csv,
        results/05_heterogeneity_confirmatory.md
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests

from _stats import diff_in_means

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
df = pd.read_csv(ROOT / "data" / "derived" / "analysis.csv")
MEANINGFUL = 0.01
Z = stats.norm.ppf(0.975)

SPECS = [("mens_email", "mens", "Mens E-Mail vs No E-Mail", "past men's purchase (mens = 1)"),
         ("womens_email", "womens", "Womens E-Mail vs No E-Mail", "past women's purchase (womens = 1)")]

rows, sub_rows = [], []
for arm, x, label, xlabel in SPECS:
    d = df[df.arm.isin([arm, "control"])].copy()
    print(f"{label} x {x}: rows before {len(df)}, after {len(d)} (two arms only)")
    d["treat"] = (d.arm == arm).astype(int)
    fit = smf.ols(f"visit ~ treat * {x}", data=d).fit(cov_type="HC2")
    term = f"treat:{x}"
    est, se, p = fit.params[term], fit.bse[term], fit.pvalues[term]
    ci = fit.conf_int().loc[term]

    sub = {}
    for lev in [0, 1]:
        s = d[d[x] == lev]
        r = diff_in_means(s.loc[s.treat == 1, "visit"], s.loc[s.treat == 0, "visit"])
        r.update({"comparison": label, "moderator": x, "level": lev})
        sub[lev] = r
        sub_rows.append(r)
    raw_int = sub[1]["estimate"] - sub[0]["estimate"]
    raw_se = np.sqrt(sub[1]["se"] ** 2 + sub[0]["se"] ** 2)
    print(f"[check] interaction OLS {est:.6f} (N {int(fit.nobs)}) vs raw difference of subgroup "
          f"differences {raw_int:.6f} (N {sub[0]['n_treat'] + sub[0]['n_control'] + sub[1]['n_treat'] + sub[1]['n_control']}); "
          f"SE HC2 {se:.6f} vs Welch-combined {raw_se:.6f}")
    assert abs(est - raw_int) < 1e-10 and int(fit.nobs) == len(d)

    rows.append({"comparison": label, "arm": arm, "moderator": x, "moderator_label": xlabel,
                 "n": int(fit.nobs), "interaction": est, "se": se, "ci_low": ci[0],
                 "ci_high": ci[1], "p_value": p,
                 "effect_x1": sub[1]["estimate"], "effect_x0": sub[0]["estimate"],
                 "n_x1": sub[1]["n_treat"] + sub[1]["n_control"],
                 "n_x0": sub[0]["n_treat"] + sub[0]["n_control"]})

out = pd.DataFrame(rows)
out["p_holm"] = multipletests(out.p_value, method="holm")[1]
out["significant"] = out.p_value < 0.05
out["ci_inside_pm1pp"] = (out.ci_low > -MEANINGFUL) & (out.ci_high < MEANINGFUL)
out["against_B_i_null_and_precise"] = (~out.significant) & out.ci_inside_pm1pp
out["against_B_ii_sig_negative"] = out.significant & (out.interaction < 0)
out["significant_holm"] = out.p_holm < 0.05
out.to_csv(RES / "05_heterogeneity_confirmatory.csv", index=False)
subs = pd.DataFrame(sub_rows)
subs.to_csv(RES / "05_heterogeneity_confirmatory_subgroups.csv", index=False)

# ---- mechanisms ---------------------------------------------------------------
prim = pd.read_csv(RES / "03_primary.csv").set_index("arm")
v = prim.verdict
against_A = ((v["mens_email"] == "Effect") and (v["womens_email"] == "No meaningful effect")) or \
            ((v["womens_email"] == "Effect") and (v["mens_email"] == "No meaningful effect"))
against_C = (v == "Effect").any()
against_B = out.against_B_i_null_and_precise.any() or out.against_B_ii_sig_negative.any()
mech = pd.DataFrame([
    {"mechanism": "A (reminder)", "criterion": "one e-mail arm meets Effect while the other meets No meaningful effect",
     "met": against_A, "basis": f"Mens verdict = {v['mens_email']}; Womens verdict = {v['womens_email']}"},
    {"mechanism": "B (relevance)", "criterion": "interaction not significant and CI excludes differences larger than 1 pp; or significant negative interaction",
     "met": against_B, "basis": "; ".join(
         f"{r.moderator}: est {100*r.interaction:.2f} pp, CI [{100*r.ci_low:.2f}, {100*r.ci_high:.2f}], p {r.p_value:.2g}"
         for _, r in out.iterrows())},
    {"mechanism": "C (no net effect)", "criterion": "either primary comparison meets Effect",
     "met": against_C, "basis": f"Mens verdict = {v['mens_email']}; Womens verdict = {v['womens_email']}"},
])
mech.to_csv(RES / "05_mechanisms.csv", index=False)

pp = lambda x: f"{100 * x:.2f}"
md = ["# Confirmatory heterogeneity on visit (src/05_heterogeneity_confirmatory.py)", "",
      "Model per e-mail, on that e-mail arm + No E-Mail: visit ~ treat + X + treat:X, OLS, HC2 SE. "
      "Interaction = effect among X = 1 minus effect among X = 0. Percentage points (pp).", "",
      "## Subgroup effects (difference in visit rate, e-mail minus No E-Mail)", "",
      "| comparison | subgroup | N e-mail | N control | visit e-mail (%) | visit control (%) | effect (pp) | 95% CI (pp) |",
      "|---|---|---|---|---|---|---|---|"]
for _, r in subs.iterrows():
    md.append(f"| {r.comparison} | {r.moderator} = {r.level} | {r.n_treat} | {r.n_control} | "
              f"{pp(r.mean_treat)} | {pp(r.mean_control)} | {pp(r.estimate)} | [{pp(r.ci_low)}, {pp(r.ci_high)}] |")
md += ["", "## Interactions", "",
       "| comparison | moderator | N | interaction (pp) | 95% CI (pp) | p | Holm p (2 tests) |",
       "|---|---|---|---|---|---|---|"]
for _, r in out.iterrows():
    md.append(f"| {r.comparison} | {r.moderator} | {r.n} | {pp(r.interaction)} | "
              f"[{pp(r.ci_low)}, {pp(r.ci_high)}] | {r.p_value:.2g} | {r.p_holm:.2g} |")
md += ["", "Check: each interaction equals the raw difference of the two subgroup differences in "
       "means, same N (asserted in the script).", "",
       "## Results that would contradict each mechanism (criteria quoted from plan.md)", "",
       "> - Against A: one e-mail arm meets \"Effect\" while the other meets \"No meaningful effect\".",
       "> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.",
       "> - Against C: either primary comparison meets \"Effect\".",
       "> - \"Small effect\" counts as neither \"Effect\" nor \"No meaningful effect\" in this section.",
       "> - A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B.", "",
       "Readings (choices.md #9, #10): significant = unadjusted p < 0.05; \"excludes differences "
       "larger than the smallest effect that matters\" = 95% CI inside (-1, +1) pp.", "",
       "| moderator | significant (p < 0.05)? | CI inside (-1, +1) pp? | Against B (i)? | Against B (ii) significant negative? | significant after Holm? |",
       "|---|---|---|---|---|---|"]
yn = lambda b: "yes" if b else "no"
for _, r in out.iterrows():
    md.append(f"| {r.moderator} | {yn(r.significant)} | {yn(r.ci_inside_pm1pp)} | "
              f"{yn(r.against_B_i_null_and_precise)} | {yn(r.against_B_ii_sig_negative)} | {yn(r.significant_holm)} |")
md += ["", "| mechanism | contradicting result | observed? | basis |", "|---|---|---|---|"]
for _, r in mech.iterrows():
    md.append(f"| {r.mechanism} | {r.criterion} | **{yn(r.met)}** | {r.basis} |")
(RES / "05_heterogeneity_confirmatory.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
