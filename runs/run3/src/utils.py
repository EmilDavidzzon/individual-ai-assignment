"""Shared helpers (library, produces no results by itself)."""
import numpy as np
from scipy import stats

SEED = 20261105
ARMS = ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]


def diff_means(y1, y0, alpha=0.05):
    """Difference in means (arm 1 minus arm 0), unpooled SE, normal reference."""
    y1 = np.asarray(y1, float)
    y0 = np.asarray(y0, float)
    d = y1.mean() - y0.mean()
    se = np.sqrt(y1.var(ddof=1) / len(y1) + y0.var(ddof=1) / len(y0))
    z = stats.norm.ppf(1 - alpha / 2)
    p = 2 * stats.norm.sf(abs(d / se))
    return dict(n1=len(y1), n0=len(y0), mean1=y1.mean(), mean0=y0.mean(),
                diff=d, se=se, ci_lo=d - z * se, ci_hi=d + z * se, p=p)


def holm(pvals):
    """Holm step-down adjusted p-values, returned in input order."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adj[idx] = min(1.0, running)
    return adj
