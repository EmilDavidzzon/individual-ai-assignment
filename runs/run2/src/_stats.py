"""Shared helpers (not a results-producing script)."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

Z = stats.norm.ppf(0.975)


def diff_in_means(y1: pd.Series, y0: pd.Series) -> dict:
    """Difference in means (treated - control), unpooled (Welch) SE,
    normal-approximation 95% CI and two-sided p-value."""
    n1, n0 = len(y1), len(y0)
    m1, m0 = y1.mean(), y0.mean()
    se = np.sqrt(y1.var(ddof=1) / n1 + y0.var(ddof=1) / n0)
    est = m1 - m0
    zstat = est / se
    p = 2 * stats.norm.sf(abs(zstat))
    return {"n_treat": n1, "n_control": n0, "mean_treat": m1, "mean_control": m0,
            "estimate": est, "se": se, "ci_low": est - Z * se, "ci_high": est + Z * se,
            "z": zstat, "p_value": p}


def ols_check(d: pd.DataFrame, outcome: str) -> dict:
    """OLS of outcome on a 0/1 treatment indicator `treat`, HC2 SE."""
    fit = smf.ols(f"{outcome} ~ treat", data=d).fit(cov_type="HC2")
    ci = fit.conf_int().loc["treat"]
    return {"ols_estimate": fit.params["treat"], "ols_se": fit.bse["treat"],
            "ols_ci_low": ci[0], "ols_ci_high": ci[1], "ols_p": fit.pvalues["treat"],
            "ols_n": int(fit.nobs)}
