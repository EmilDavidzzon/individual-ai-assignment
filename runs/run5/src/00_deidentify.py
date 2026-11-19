"""Step 0: de-identify raw data.

Per data/README.md the file has no names, emails, phones, user IDs or free text.
Columns are checked against the documented list; any undocumented column is dropped
(it could be identifying). No values from data/raw/ are printed.
Output: data/derived/users_deid.csv
"""
import pandas as pd

RAW = "data/raw/users.csv"
OUT = "data/derived/users_deid.csv"
DOCUMENTED = ["age", "country", "platform", "days_since_signup", "lessons_last_30d",
              "had_trial", "used_streaks", "took_new_lessons", "notification",
              "opened_app", "upgraded", "revenue"]
IDENTIFYING = []  # none documented: no ID, name, email, phone or free-text columns

df = pd.read_csv(RAW)
print(f"Read raw: {len(df)} rows, {df.shape[1]} columns")
print("Columns:", list(df.columns))
undocumented = [c for c in df.columns if c not in DOCUMENTED]
missing = [c for c in DOCUMENTED if c not in df.columns]
print("Undocumented columns (dropped):", undocumented)
print("Documented columns missing from file:", missing)
drop = undocumented + IDENTIFYING
n0 = len(df)
df = df.drop(columns=drop)
print(f"Rows before {n0}, after {len(df)} (column drop only; no rows removed)")
df.to_csv(OUT, index=False)
print(f"Saved {OUT}: {len(df)} rows, {df.shape[1]} columns")
