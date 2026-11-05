"""01_data_checks.py
Quality checks on data/derived/email_clean.csv. Writes results/01_data_checks.txt.
Checks: dtypes, missing values, value sets, ranges, internal consistency of outcomes.
No rows are dropped here.
"""
import io
import contextlib
import pandas as pd

df = pd.read_csv("data/derived/email_clean.csv")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print(f"Sample: all customers in data/derived/email_clean.csv, N = {len(df)}")
    print("\ndtypes:\n", df.dtypes.to_string())
    print("\nmissing values per column (NaN):\n", df.isna().sum().to_string())
    print("\nempty/whitespace strings per text column:")
    for c in ["history_segment", "zip_code", "channel", "segment"]:
        print(f"  {c}: {(df[c].astype(str).str.strip() == '').sum()}")
    print("\nvalue counts, categorical:")
    for c in ["segment", "zip_code", "channel", "history_segment"]:
        print(f"\n{c}:\n{df[c].value_counts(dropna=False).sort_index().to_string()}")
    print("\nvalue counts, binary columns:")
    for c in ["mens", "womens", "newbie", "visit", "conversion"]:
        print(f"  {c}: {df[c].value_counts(dropna=False).sort_index().to_dict()}")
    print("\nnumeric summaries:")
    print(df[["recency", "history", "spend"]].describe().T.to_string())
    print("\nrecency value counts:", df["recency"].value_counts().sort_index().to_dict())
    print("\nConsistency checks:")
    print("  spend < 0:", int((df.spend < 0).sum()))
    print("  history < 0:", int((df.history < 0).sum()))
    print("  conversion==0 but spend>0:", int(((df.conversion == 0) & (df.spend > 0)).sum()))
    print("  conversion==1 but spend==0:", int(((df.conversion == 1) & (df.spend == 0)).sum()))
    print("  conversion==1 but visit==0:", int(((df.conversion == 1) & (df.visit == 0)).sum()),
          "(a purchase without a recorded visit; possible if purchase was by phone/store)")
    print("  mens==0 & womens==0:", int(((df.mens == 0) & (df.womens == 0)).sum()))
    print("  mens==1 & womens==1:", int(((df.mens == 1) & (df.womens == 1)).sum()))
    print("  newbie==1 with history==0:", int(((df.newbie == 1) & (df.history == 0)).sum()))
    # history_segment consistent with history?
    print("\nhistory range within each history_segment band:")
    print(df.groupby("history_segment")["history"].agg(["min", "max", "count"]).to_string())
    print("\nfully duplicated rows (no ID exists, so identical rows may be different customers; NOT dropped):",
          int(df.duplicated().sum()))
    print("\nN per arm:", df.segment.value_counts().to_dict())
out = buf.getvalue()
print(out)
open("results/01_data_checks.txt", "w").write(out)

# machine-readable facts used by 06_summary.py
pd.DataFrame([dict(
    n_rows=len(df), n_missing_cells=int(df.isna().sum().sum()),
    n_both_categories=int(((df.mens == 1) & (df.womens == 1)).sum()),
    n_neither_category=int(((df.mens == 0) & (df.womens == 0)).sum()),
    n_spend_conv_inconsistent=int((((df.conversion == 0) & (df.spend > 0)) | ((df.conversion == 1) & (df.spend == 0))).sum()),
    n_conv_without_visit=int(((df.conversion == 1) & (df.visit == 0)).sum()),
    n_duplicated_rows=int(df.duplicated().sum()),
    n_buyers=int(df.conversion.sum()),
)]).to_csv("results/01_data_checks.csv", index=False)
