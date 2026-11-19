"""Step 5: heterogeneity of the effect on opened_app.

Confirmatory (plan.md): Streak reminder x used_streaks; New lesson alert x took_new_lessons.
LPM on the two arms compared: opened_app ~ t * X, HC2. Interaction = effect(X=1) - effect(X=0).
Checked against the difference of subgroup differences in means.
Exploratory (labelled): non-matching feature, age band, country, platform, days_since_signup
quartile, lessons_last_30d quartile, had_trial; plus Streak vs New lesson head-to-head.
Outputs: results/het_confirmatory.csv, results/het_subgroups.csv, results/het_exploratory_tests.csv,
results/head_to_head.csv
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from common import load, diff_in_means, ARM_COL, CONTROL, ARMS

df = load()
print("Rows:", len(df))
df["age_band"] = pd.cut(df.age, [17, 24, 34, 44, 69], labels=["18-24", "25-34", "35-44", "45-69"]).astype(str)
for c, nm in [("days_since_signup", "signup_q"), ("lessons_last_30d", "lessons_q")]:
    q = df[c].quantile([.25, .5, .75]).tolist()
    edges = [-np.inf] + q + [np.inf]
    labs = [f"Q1 (<= {q[0]:g})", f"Q2 ({q[0]:g}-{q[1]:g}]", f"Q3 ({q[1]:g}-{q[2]:g}]", f"Q4 (> {q[2]:g})"]
    df[nm] = pd.cut(df[c], edges, labels=labs).astype(str)
    print(c, "quartile edges:", q, df[nm].value_counts().sort_index().to_dict())

subgroup_rows = []


def subgroup_effects(d, a, var, tier):
    for lev in sorted(d[var].unique(), key=str):
        s = d[d[var] == lev]
        r = diff_in_means(s.loc[s.t == 1, "opened_app"], s.loc[s.t == 0, "opened_app"])
        subgroup_rows.append({"tier": tier, "comparison": f"{a} vs {CONTROL}", "variable": var,
                              "level": str(lev)} | r)


# --- confirmatory
conf = []
for a, x in [("Streak reminder", "used_streaks"), ("New lesson alert", "took_new_lessons")]:
    d = df[df[ARM_COL].isin([a, CONTROL])].copy()
    d["t"] = (d[ARM_COL] == a).astype(int)
    m = smf.ols(f"opened_app ~ t * {x}", d).fit(cov_type="HC2")
    term = f"t:{x}"
    ci = m.conf_int().loc[term]
    subgroup_effects(d, a, x, "confirmatory")
    e1 = diff_in_means(d.loc[(d.t == 1) & (d[x] == 1), "opened_app"], d.loc[(d.t == 0) & (d[x] == 1), "opened_app"])
    e0 = diff_in_means(d.loc[(d.t == 1) & (d[x] == 0), "opened_app"], d.loc[(d.t == 0) & (d[x] == 0), "opened_app"])
    raw_int = e1["estimate"] - e0["estimate"]
    sig = m.pvalues[term] < 0.05
    abs_reading = (ci[0] > -0.01) and (ci[1] < 0.01)
    signed_reading = ci[1] < 0.01
    sig_negative = sig and m.params[term] < 0
    against_B = ((not sig) and abs_reading) or sig_negative
    against_B_signed = ((not sig) and signed_reading) or sig_negative
    row = dict(comparison=f"{a} vs {CONTROL}", moderator=x, n=int(m.nobs),
               n_t_x1=e1["n_t"], n_c_x1=e1["n_c"], n_t_x0=e0["n_t"], n_c_x0=e0["n_c"],
               effect_x1=e1["estimate"], effect_x1_ci_low=e1["ci_low"], effect_x1_ci_high=e1["ci_high"],
               effect_x0=e0["estimate"], effect_x0_ci_low=e0["ci_low"], effect_x0_ci_high=e0["ci_high"],
               interaction=m.params[term], int_se=m.bse[term], int_ci_low=ci[0], int_ci_high=ci[1],
               int_p=m.pvalues[term], raw_diff_of_diffs=raw_int,
               significant=sig, ci_within_pm1pp=abs_reading, ci_upper_below_1pp=signed_reading,
               significant_negative=sig_negative,
               against_B_abs_reading=against_B, against_B_signed_reading=against_B_signed)
    conf.append(row)
    print(f"CONFIRMATORY {a} x {x}: N {int(m.nobs)}; effect if {x}=1: {e1['estimate']:.4f} "
          f"(N {e1['n_t']}/{e1['n_c']}), if 0: {e0['estimate']:.4f} (N {e0['n_t']}/{e0['n_c']}); "
          f"raw diff-of-diffs {raw_int:.5f} vs OLS interaction {m.params[term]:.5f} "
          f"[{ci[0]:.4f}, {ci[1]:.4f}] p={m.pvalues[term]:.3g}")
conf = pd.DataFrame(conf)
conf.to_csv("results/het_confirmatory.csv", index=False)

# --- exploratory
exp_vars = {"Streak reminder": ["took_new_lessons"], "New lesson alert": ["used_streaks"]}
common_vars = ["age_band", "country", "platform", "signup_q", "lessons_q", "had_trial"]
tests = []
for a in ARMS:
    d = df[df[ARM_COL].isin([a, CONTROL])].copy()
    d["t"] = (d[ARM_COL] == a).astype(int)
    for v in exp_vars[a] + common_vars:
        subgroup_effects(d, a, v, "exploratory")
        m = smf.ols(f"opened_app ~ t * C({v})", d).fit(cov_type="HC2")
        terms = [p for p in m.params.index if p.startswith("t:")]
        R = np.zeros((len(terms), len(m.params)))
        for i, tname in enumerate(terms):
            R[i, list(m.params.index).index(tname)] = 1
        w = m.wald_test(R, scalar=True)
        tests.append(dict(tier="exploratory", comparison=f"{a} vs {CONTROL}", variable=v, n=int(m.nobs),
                          n_interaction_terms=len(terms), wald_chi2=float(w.statistic), df=len(terms),
                          p=float(w.pvalue)))
tests = pd.DataFrame(tests)
tests.to_csv("results/het_exploratory_tests.csv", index=False)
sub = pd.DataFrame(subgroup_rows)
sub.to_csv("results/het_subgroups.csv", index=False)

# --- head-to-head (exploratory)
d = df[df[ARM_COL].isin(ARMS)]
h = diff_in_means(d.loc[d[ARM_COL] == "New lesson alert", "opened_app"],
                  d.loc[d[ARM_COL] == "Streak reminder", "opened_app"])
pd.DataFrame([{"tier": "exploratory", "comparison": "New lesson alert vs Streak reminder",
               "outcome": "opened_app"} | h]).to_csv("results/head_to_head.csv", index=False)

pd.set_option("display.width", 250)
print(conf.T.to_string())
print(tests.round(4).to_string())
print(sub[["tier", "comparison", "variable", "level", "n_t", "n_c", "estimate", "ci_low", "ci_high", "p"]].round(4).to_string())
print("Head-to-head:", {k: round(v, 5) if isinstance(v, float) else v for k, v in h.items()})
print("Number of exploratory interaction tests:", len(tests))
