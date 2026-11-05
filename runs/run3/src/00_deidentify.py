"""00_deidentify.py
Reads data/raw/email_test.csv, keeps only the documented non-identifying columns,
and saves data/derived/email_clean.csv.

Privacy review (from data/README.md and the header row only):
  No column is a name, e-mail, phone, ID or free text. There is no customer ID
  column, so no linking code is needed and none is created. The whitelist below
  makes the script fail if the raw file ever gains an unexpected column.
Prints only shapes/column names, never raw values.
"""
import pandas as pd

RAW = "data/raw/email_test.csv"
OUT = "data/derived/email_clean.csv"
KEEP = ["recency", "history_segment", "history", "mens", "womens", "zip_code",
        "newbie", "channel", "segment", "visit", "conversion", "spend"]

df = pd.read_csv(RAW)
print("rows read:", len(df), "| columns:", list(df.columns))
extra = [c for c in df.columns if c not in KEEP]
missing = [c for c in KEEP if c not in df.columns]
assert not extra, f"unexpected (possibly identifying) columns: {extra}"
assert not missing, f"missing documented columns: {missing}"
n0 = len(df)
df = df[KEEP]
print(f"rows before/after column whitelist: {n0} / {len(df)} (no rows dropped; columns only)")
df.to_csv(OUT, index=False)
print("saved", OUT)
