"""Step 4: secondary outcomes upgraded and revenue (EUR per user, 0 if no purchase).
Difference in means with unpooled 95% CI; percentile bootstrap check; OLS HC2 check. No verdicts.
Extra (descriptive, not causal): revenue among payers by arm.
Outputs: results/secondary.csv, results/secondary_payers.csv
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from common import load, diff_in_means, ARM_COL, CONTROL, ARMS, SEED

rng = np.random.default_rng(SEED)
B = 2000
rows = []
for label, df in [("all rows (primary)", load()), ("exact duplicates removed (sensitivity)", load(dedup=True))]:
    for a in ARMS:
        d = df[df[ARM_COL].isin([a, CONTROL])].copy()
        d["t"] = (d[ARM_COL] == a).astype(int)
        for y in ["upgraded", "revenue"]:
            yt = d.loc[d.t == 1, y].to_numpy(); yc = d.loc[d.t == 0, y].to_numpy()
            r = diff_in_means(yt, yc)
            m = smf.ols(f"{y} ~ t", d).fit(cov_type="HC2")
            boot = np.empty(B)
            for b in range(B):
                boot[b] = rng.choice(yt, len(yt)).mean() - rng.choice(yc, len(yc)).mean()
            r = {"sample": label, "comparison": f"{a} vs {CONTROL}", "outcome": y} | r | {
                "boot_ci_low": np.percentile(boot, 2.5), "boot_ci_high": np.percentile(boot, 97.5),
                "ols_estimate": m.params["t"], "ols_se": m.bse["t"], "ols_n": int(m.nobs)}
            rows.append(r)
            print(f"[{label}] {a} {y}: N {r['n_t']}/{r['n_c']}, means {r['mean_t']:.4f} vs {r['mean_c']:.4f}, "
                  f"raw diff {r['estimate']:.5f} [{r['ci_low']:.5f}, {r['ci_high']:.5f}] p={r['p']:.3g}; "
                  f"boot [{r['boot_ci_low']:.5f}, {r['boot_ci_high']:.5f}]; OLS {m.params['t']:.5f} N {int(m.nobs)}")
res = pd.DataFrame(rows)
res.to_csv("results/secondary.csv", index=False)

df = load()
pay = df[df.upgraded == 1].groupby(ARM_COL).agg(n_payers=("revenue", "size"), mean_revenue_payers=("revenue", "mean"),
                                                 share_annual_5999=("revenue", lambda s: (s == 59.99).mean()))
pay["n_arm"] = df.groupby(ARM_COL).size()
pay.to_csv("results/secondary_payers.csv")
print(pay)
