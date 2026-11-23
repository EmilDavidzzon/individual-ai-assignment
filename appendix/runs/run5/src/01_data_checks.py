"""Step 1: data checks on the de-identified file.

Checks missing values, value ranges, coding, heaps (possible top-codes) and duplicate rows.
Writes the analysis files to data/derived/ and results/data_checks.md.
"""
import pandas as pd
from common import BASELINE

df = pd.read_csv("data/derived/users_deid.csv")
lines = ["# Data checks (src/01_data_checks.py)", ""]
n0 = len(df)
lines.append(f"Rows in de-identified file: {n0}")
print("Rows:", n0)

lines += ["", "## Missing values per column", "", "| column | n missing |", "|---|---|"]
for c in df.columns:
    lines.append(f"| {c} | {int(df[c].isna().sum())} |")

lines += ["", "## Ranges / levels", "", "| column | min | max | levels or note |", "|---|---|---|---|"]
for c in df.columns:
    if df[c].dtype == object or str(df[c].dtype) == "str":
        lines.append(f"| {c} | | | {sorted(df[c].unique().tolist())} |")
    else:
        lines.append(f"| {c} | {df[c].min()} | {df[c].max()} | {df[c].nunique()} distinct |")

lines += ["", "## Heaps (possible top-codes)", ""]
lines.append(f"- days_since_signup == 1460: {(df.days_since_signup == 1460).sum()} rows "
             f"({(df.days_since_signup == 1460).mean():.4f}); next value present: 1459")
lines.append(f"- age == 69 (max): {(df.age == 69).sum()} rows vs age == 68: {(df.age == 68).sum()}")
lines.append(f"- lessons_last_30d == 0: {(df.lessons_last_30d == 0).sum()} rows")
lines.append(f"- revenue > 0 but upgraded == 0: {((df.revenue > 0) & (df.upgraded == 0)).sum()}; "
             f"upgraded == 1 but revenue == 0: {((df.revenue == 0) & (df.upgraded == 1)).sum()}")
lines.append(f"- revenue values: {sorted(df.revenue.unique().tolist())}")

# duplicates
dup_mask = df.duplicated(keep="first")
n_dup = int(dup_mask.sum())
grp = df.groupby(list(df.columns)).size()
two = df[df.groupby(BASELINE)["age"].transform("size") == 2].sort_values(BASELINE)
a = two.iloc[::2].reset_index(drop=True); b = two.iloc[1::2].reset_index(drop=True)
same_arm = (a.notification == b.notification).mean()
dup_any = df.duplicated(keep=False)
lines += ["", "## Duplicate rows", "",
          f"- Exact duplicate rows (beyond first copy): {n_dup}; group sizes: {grp[grp > 1].value_counts().to_dict()}",
          f"- Pairs matching on all 8 baseline columns: {len(a)}; share in the same arm: {same_arm:.3f} "
          f"(about 0.333 expected if they were different users matching by chance)",
          "- Share of rows that belong to a duplicate group, by arm: "
          + ", ".join(f"{k}: {v:.4f}" for k, v in df.assign(d=dup_any).groupby('notification').d.mean().items()),
          "- Share by arm x opened_app: "
          + ", ".join(f"{k}: {v:.4f}" for k, v in df.assign(d=dup_any).groupby(['notification', 'opened_app']).d.mean().items()),
          "",
          "Reading: most exact duplicates look like double-logged records. Primary analysis keeps all rows "
          "(choices.md #1); a de-duplicated copy is used as a sensitivity check."]

df.to_csv("data/derived/users_analysis.csv", index=False)
print(f"Analysis file: rows before {n0}, after {len(df)} (no rows removed)")
dd = df[~dup_mask]
print(f"De-duplicated file: rows before {n0}, after {len(dd)}; removed {n_dup} exact duplicate rows "
      "(reason: likely double-logged records; sensitivity check only)")
dd.to_csv("data/derived/users_dedup.csv", index=False)
lines += ["", f"- data/derived/users_analysis.csv: {len(df)} rows (primary)",
          f"- data/derived/users_dedup.csv: {len(dd)} rows (sensitivity, {n_dup} exact duplicates removed)"]
open("results/data_checks.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
