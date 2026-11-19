"""Step 3: primary analysis. opened_app, each notification arm vs No notification,
difference in means with 95% CI, Holm adjustment across the two comparisons,
decision rule from plan.md applied as written.

Also (not used for verdicts): OLS check with HC2, covariate-adjusted OLS, de-duplicated sensitivity,
Holm-simultaneous CIs.
Outputs: results/primary.csv, results/primary_checks.csv
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests
from common import load, diff_in_means, ARM_COL, CONTROL, ARMS, MEANINGFUL

COVS = "age + C(country) + C(platform) + days_since_signup + lessons_last_30d + had_trial + used_streaks + took_new_lessons"


def verdict(holm_p, est, ci_high):
    effect = (holm_p < 0.05) and (est > 0)
    no_meaningful = ci_high < MEANINGFUL
    if effect and no_meaningful:
        return "Small effect", effect, no_meaningful
    if effect:
        return "Effect", effect, no_meaningful
    if no_meaningful:
        return "No meaningful effect", effect, no_meaningful
    return "Inconclusive", effect, no_meaningful


def analyse(df, label):
    out, checks = [], []
    for a in ARMS:
        d = df[df[ARM_COL].isin([a, CONTROL])].copy()
        d["t"] = (d[ARM_COL] == a).astype(int)
        r = diff_in_means(d.loc[d.t == 1, "opened_app"], d.loc[d.t == 0, "opened_app"])
        r = {"sample": label, "comparison": f"{a} vs {CONTROL}", "outcome": "opened_app"} | r
        out.append(r)
        # check 1: OLS on the dummy, HC2
        m = smf.ols("opened_app ~ t", d).fit(cov_type="HC2")
        # check 2: covariate-adjusted
        m2 = smf.ols(f"opened_app ~ t + {COVS}", d).fit(cov_type="HC2")
        for name, mm in [("OLS opened_app ~ t, HC2", m), ("OLS + all baseline covariates, HC2", m2)]:
            ci = mm.conf_int().loc["t"]
            checks.append(dict(sample=label, comparison=r["comparison"], model=name,
                               estimate=mm.params["t"], se=mm.bse["t"], ci_low=ci[0], ci_high=ci[1],
                               p=mm.pvalues["t"], n=int(mm.nobs),
                               raw_diff=r["estimate"], raw_n=r["n_t"] + r["n_c"]))
        print(f"[{label}] {r['comparison']}: N treated {r['n_t']}, N control {r['n_c']}; "
              f"means {r['mean_t']:.4f} vs {r['mean_c']:.4f}; raw diff {r['estimate']:.5f} | "
              f"OLS t {m.params['t']:.5f} (N {int(m.nobs)}, SE {m.bse['t']:.5f} vs diff SE {r['se']:.5f}) | "
              f"adjusted {m2.params['t']:.5f} (SE {m2.bse['t']:.5f})")
    out = pd.DataFrame(out)
    out["holm_p"] = multipletests(out.p, method="holm")[1]
    # Holm-simultaneous CIs (step-down levels): smallest p gets alpha/2, next alpha/1
    order = out.p.rank(method="first").astype(int)
    lvl = {1: 0.05 / 2, 2: 0.05 / 1}
    zc = out.index.map(lambda i: stats.norm.isf(lvl[order[i]] / 2))
    out["holm_ci_low"] = out.estimate - zc * out.se
    out["holm_ci_high"] = out.estimate + zc * out.se
    v = [verdict(h, e, u) for h, e, u in zip(out.holm_p, out.estimate, out.ci_high)]
    out["crit_effect"] = [x[1] for x in v]
    out["crit_no_meaningful"] = [x[2] for x in v]
    out["verdict"] = [x[0] for x in v]
    return out, pd.DataFrame(checks)


prim, chk = analyse(load(), "all rows (primary)")
sens, chk2 = analyse(load(dedup=True), "exact duplicates removed (sensitivity)")
res = pd.concat([prim, sens], ignore_index=True)
res.to_csv("results/primary.csv", index=False)
pd.concat([chk, chk2], ignore_index=True).to_csv("results/primary_checks.csv", index=False)
pd.set_option("display.width", 250)
print(res[["sample", "comparison", "n_t", "n_c", "mean_t", "mean_c", "estimate", "ci_low", "ci_high",
           "p", "holm_p", "crit_effect", "crit_no_meaningful", "verdict"]].round(5).to_string())
print(pd.concat([chk, chk2])[["sample", "comparison", "model", "estimate", "se", "ci_low", "ci_high", "p", "n", "raw_diff", "raw_n"]].round(5).to_string())
