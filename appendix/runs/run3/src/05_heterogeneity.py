"""05_heterogeneity.py
Heterogeneity in the effect on `visit` (plan.md).
CONFIRMATORY: Mens E-Mail x mens, Womens E-Mail x womens (each vs No E-Mail, two-arm sample).
EXPLORATORY: recency (bins), history (bins), zip_code, newbie, channel; each for both e-mails.
Model: linear probability model visit ~ treat * group, HC1 SEs. Subgroup effects = difference in means within subgroup.
Outputs: results/05_confirmatory.txt/.csv, results/05_exploratory.txt/.csv
"""
import sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "src")
from utils import diff_means, holm, SEED

np.random.seed(SEED)
df = pd.read_csv("data/derived/email_clean.csv")
print("rows in analysis file:", len(df), "(no filtering)")
THRESH = 0.01  # 1 percentage point: the plan's break-even effect (choice #10)

# ---------------- CONFIRMATORY ----------------
conf, lines = [], ["CONFIRMATORY HETEROGENEITY. Outcome: visit. Model: OLS (linear probability), HC1 SEs; "
                   "interaction = (effect among past buyers of that category) minus (effect among non-buyers).",
                   "Sample per test: the e-mail arm plus No E-Mail, as randomized.", ""]
for arm, var in [("Mens E-Mail", "mens"), ("Womens E-Mail", "womens")]:
    sub = df[df.segment.isin([arm, "No E-Mail"])].copy()
    print(f"{arm} x {var}: rows kept {len(sub)} of {len(df)} (reason: two arms compared)")
    sub["treat"] = (sub.segment == arm).astype(int)
    m = smf.ols(f"visit ~ treat * {var}", sub).fit(cov_type="HC1")
    term = f"treat:{var}"
    b, se, p = m.params[term], m.bse[term], m.pvalues[term]
    lo, hi = m.conf_int().loc[term]
    eff = {}
    for g in [0, 1]:
        s = sub[sub[var] == g]
        eff[g] = diff_means(s.loc[s.treat == 1, "visit"], s.loc[s.treat == 0, "visit"])
    # check (rule 8): interaction equals difference of the two raw subgroup differences
    assert np.isclose(b, eff[1]["diff"] - eff[0]["diff"])
    ml = smf.logit(f"visit ~ treat * {var}", sub).fit(disp=0)
    conf.append(dict(arm=arm, var=var, n=len(sub), inter=b, se=se, lo=lo, hi=hi, p=p, logit_inter_p=ml.pvalues[term],
                     eff0=eff[0], eff1=eff[1]))
padj = holm([c["p"] for c in conf])
for c, pa in zip(conf, padj):
    c["p_holm"] = pa
    sig = c["p"] < 0.05
    excl = (c["lo"] > -THRESH) and (c["hi"] < THRESH)   # CI excludes differences larger than 1 pp in either direction
    neg_sig = sig and c["inter"] < 0
    c["not_sig"], c["ci_within_1pp"], c["sig_negative"] = (not sig), excl, neg_sig
    c["against_B"] = ((not sig) and excl) or neg_sig
    e0, e1 = c["eff0"], c["eff1"]
    lines += [
        f"--- {c['arm']} x {c['var']} ---",
        f"N (two arms) = {c['n']}",
        f"{c['var']}=0 (did not buy category): N = {e0['n1']} e-mail vs {e0['n0']} none; visit {e0['mean1']:.5f} vs {e0['mean0']:.5f}; effect {100*e0['diff']:.3f} pp, 95% CI [{100*e0['ci_lo']:.3f}, {100*e0['ci_hi']:.3f}]",
        f"{c['var']}=1 (bought category):     N = {e1['n1']} e-mail vs {e1['n0']} none; visit {e1['mean1']:.5f} vs {e1['mean0']:.5f}; effect {100*e1['diff']:.3f} pp, 95% CI [{100*e1['ci_lo']:.3f}, {100*e1['ci_hi']:.3f}]",
        f"Raw difference of the two effects: {100*(e1['diff']-e0['diff']):.3f} pp | model interaction: {100*c['inter']:.3f} pp (matches)",
        f"Interaction: {100*c['inter']:.3f} pp, SE {100*c['se']:.3f}, 95% CI [{100*c['lo']:.3f}, {100*c['hi']:.3f}] pp, p = {c['p']:.3g} (Holm over the 2 interactions: {c['p_holm']:.3g}; logit-scale interaction p = {c['logit_inter_p']:.3g})",
        f"Plan check, 'against B': interaction not significant = {c['not_sig']}; CI excludes differences larger than 1 pp = {c['ci_within_1pp']}; significant negative interaction = {c['sig_negative']}  ->  counts against B: {c['against_B']}",
        ""]
pd.DataFrame([{k: v for k, v in c.items() if k not in ("eff0", "eff1")} | {
    "eff_group0": c["eff0"]["diff"], "eff_group1": c["eff1"]["diff"],
    "n0_arm": c["eff0"]["n1"], "n0_ref": c["eff0"]["n0"], "n1_arm": c["eff1"]["n1"], "n1_ref": c["eff1"]["n0"]} for c in conf]
).to_csv("results/05_confirmatory.csv", index=False)
txt = "\n".join(lines); print(txt)
open("results/05_confirmatory.txt", "w").write(txt)

# ---------------- EXPLORATORY ----------------
df["recency_bin"] = pd.cut(df.recency, [0, 3, 6, 9, 12], labels=["1-3", "4-6", "7-9", "10-12"]).astype(str)
df["history_bin"] = pd.cut(df.history, [0, 200, 500, np.inf], right=False, labels=["<$200", "$200-$499.99", ">=$500"]).astype(str)
df["newbie_g"] = df.newbie.map({0: "not new", 1: "new"})
subgroups = ["recency_bin", "history_bin", "zip_code", "newbie_g", "channel"]
exp_rows, elines = [], ["EXPLORATORY SUBGROUP ANALYSES (not planned as confirmatory; no verdicts; multiple comparisons: 10 omnibus tests).",
                        "Outcome: visit. Per-subgroup effect = difference in means e-mail arm vs No E-Mail within the subgroup, unpooled 95% CI.",
                        "Omnibus test = Wald test that all treat x subgroup interaction terms are zero (OLS, HC1).", ""]
omni = []
for arm in ["Mens E-Mail", "Womens E-Mail"]:
    sub0 = df[df.segment.isin([arm, "No E-Mail"])].copy()
    sub0["treat"] = (sub0.segment == arm).astype(int)
    for sg in subgroups:
        m = smf.ols(f"visit ~ treat * C({sg})", sub0).fit(cov_type="HC1")
        names = [n for n in m.params.index if n.startswith("treat:")]
        R = np.zeros((len(names), len(m.params)))
        for i, n in enumerate(names):
            R[i, list(m.params.index).index(n)] = 1
        w = m.wald_test(R, scalar=True)
        omni.append(dict(arm=arm, subgroup=sg, df=len(names), chi2=float(w.statistic), p=float(w.pvalue), n=len(sub0)))
        for lvl, s in sub0.groupby(sg):
            d = diff_means(s.loc[s.treat == 1, "visit"], s.loc[s.treat == 0, "visit"])
            exp_rows.append(dict(arm=arm, subgroup=sg, level=lvl, n_arm=d["n1"], n_ref=d["n0"], mean_arm=d["mean1"],
                                 mean_ref=d["mean0"], diff=d["diff"], ci_lo=d["ci_lo"], ci_hi=d["ci_hi"], p=d["p"]))
om = pd.DataFrame(omni)
om["p_holm_10"] = holm(om.p.values)
ex = pd.DataFrame(exp_rows)
ex.to_csv("results/05_exploratory.csv", index=False)
om.to_csv("results/05_exploratory_omnibus.csv", index=False)
for _, o in om.iterrows():
    elines.append(f"{o.arm} x {o.subgroup}: Wald chi2({o.df}) = {o.chi2:.2f}, p = {o.p:.3g} (Holm over the 10 exploratory omnibus tests: {o.p_holm_10:.3g}); sample N = {o.n}")
    for _, r in ex[(ex.arm == o.arm) & (ex.subgroup == o.subgroup)].iterrows():
        elines.append(f"    {r.level:>14}: N = {r.n_arm} vs {r.n_ref}; visit {r.mean_arm:.4f} vs {r.mean_ref:.4f}; effect {100*r['diff']:.2f} pp, 95% CI [{100*r.ci_lo:.2f}, {100*r.ci_hi:.2f}]")
elines.append(f"\nOmnibus tests with p < 0.05 (unadjusted): {(om.p < 0.05).sum()} of {len(om)}; with Holm-adjusted p < 0.05: {(om.p_holm_10 < 0.05).sum()} of {len(om)}.")
txt = "\n".join(elines); print(txt)
open("results/05_exploratory.txt", "w").write(txt)
