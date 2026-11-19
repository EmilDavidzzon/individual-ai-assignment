"""Shared helpers (not a pipeline step). Imported by numbered scripts."""
import numpy as np
import pandas as pd
from scipy import stats

ARM_COL = "notification"
CONTROL = "No notification"
ARMS = ["Streak reminder", "New lesson alert"]
BASELINE = ["age", "country", "platform", "days_since_signup", "lessons_last_30d",
            "had_trial", "used_streaks", "took_new_lessons"]
NUMERIC = ["age", "days_since_signup", "lessons_last_30d", "had_trial",
           "used_streaks", "took_new_lessons"]
CATEG = ["country", "platform"]
SEED = 20261119
MEANINGFUL = 0.01  # 1 percentage point, from plan.md


def diff_in_means(y_t, y_c):
    """Difference in means (treated - control), unpooled SE (ddof=1), normal 95% CI, 2-sided p."""
    y_t = np.asarray(y_t, float); y_c = np.asarray(y_c, float)
    n_t, n_c = len(y_t), len(y_c)
    m_t, m_c = y_t.mean(), y_c.mean()
    se = np.sqrt(y_t.var(ddof=1) / n_t + y_c.var(ddof=1) / n_c)
    est = m_t - m_c
    z = est / se
    p = 2 * stats.norm.sf(abs(z))
    return dict(n_t=n_t, n_c=n_c, mean_t=m_t, mean_c=m_c, estimate=est, se=se,
                ci_low=est - 1.959964 * se, ci_high=est + 1.959964 * se, z=z, p=p)


def load(dedup=False):
    df = pd.read_csv("data/derived/users_analysis.csv" if not dedup
                     else "data/derived/users_dedup.csv")
    return df
