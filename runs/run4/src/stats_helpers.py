"""Shared helpers (imported by the numbered scripts; not run on its own)."""
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

ARMS = {"Fiction": "Fiction newsletter", "Non-fiction": "Non-fiction newsletter"}
CONTROL = "No newsletter"
Z = stats.norm.ppf(0.975)


def two_arm(df, arm_label):
    """Rows in the given newsletter arm or the control arm, with T = 1 for the newsletter arm."""
    d = df[df.newsletter.isin([ARMS[arm_label], CONTROL])].copy()
    d["T"] = (d.newsletter == ARMS[arm_label]).astype(int)
    return d


def diff_means(y1, y0):
    """Difference in means with Neyman (unequal-variance) SE, normal 95% CI, two-sided p."""
    y1, y0 = np.asarray(y1, float), np.asarray(y0, float)
    n1, n0 = len(y1), len(y0)
    m1, m0 = y1.mean(), y0.mean()
    se = np.sqrt(y1.var(ddof=1) / n1 + y0.var(ddof=1) / n0)
    est = m1 - m0
    p = 2 * stats.norm.sf(abs(est / se))
    return dict(mean_treat=m1, mean_control=m0, n_treat=n1, n_control=n0,
                estimate=est, se=se, ci_low=est - Z * se, ci_high=est + Z * se, p=p)


def holm(pvals):
    """Holm step-down adjusted p-values (same order as input)."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj


def ols_hc2(formula, data):
    return smf.ols(formula, data=data).fit(cov_type="HC2")
