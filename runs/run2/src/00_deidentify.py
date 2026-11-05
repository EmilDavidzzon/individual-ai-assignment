"""Step 0: de-identification.

Reads data/raw/email_test.csv (never modified, values never printed) and writes
data/derived/email_deid.csv.

Identifying-column review (based on data/README.md):
  - No names, e-mails, phones, customer IDs or free-text columns exist.
  - zip_code holds an area *type* (Urban/Surburban/Rural), not a postal code.
  - No ID is needed to link rows (one file, one row per customer).
So no column is dropped. The script still enforces this: it stops if any column
outside the documented list appears, so an unexpected identifier cannot slip
through silently.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "email_test.csv"
OUT = ROOT / "data" / "derived" / "email_deid.csv"

DOCUMENTED = [
    "recency", "history_segment", "history", "mens", "womens", "zip_code",
    "newbie", "channel", "segment", "visit", "conversion", "spend",
]
IDENTIFYING = []  # none found in README review

df = pd.read_csv(RAW, quotechar='"')
print(f"Rows read from raw file: {len(df)}")
print(f"Columns: {list(df.columns)}")

unexpected = [c for c in df.columns if c not in DOCUMENTED]
missing = [c for c in DOCUMENTED if c not in df.columns]
if unexpected or missing:
    raise SystemExit(f"Column mismatch. Unexpected: {unexpected}; missing: {missing}")

n_before = len(df)
df = df.drop(columns=IDENTIFYING)
print(f"Dropped identifying columns: {IDENTIFYING or 'none'}; "
      f"rows before {n_before}, after {len(df)} (no rows dropped)")

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Saved {len(df)} rows x {df.shape[1]} columns to {OUT.relative_to(ROOT)}")
