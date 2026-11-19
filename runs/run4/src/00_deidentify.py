"""Step 0: de-identification.

Reads data/raw/customers.csv (never modified), checks the columns against the
documented list in data/README.md, drops any column that could identify a person,
and writes data/derived/customers_deid.csv.

Per data/README.md there is no customer ID, name, email, phone or free-text column.
All 12 columns are coded categories, 0/1 flags, integers or amounts, so nothing is
dropped. No linking ID is needed (one table, one row per customer). Only column
names, dtypes and counts are printed; no row values from data/raw/.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/customers.csv"
OUT = ROOT / "data/derived/customers_deid.csv"

EXPECTED = ["area", "channel", "new_customer", "months_since_purchase",
            "spend_past_year", "spend_past_year_band", "bought_fiction",
            "bought_nonfiction", "newsletter", "site_visit", "purchase", "spend"]
# Columns that could identify a person (names, emails, phones, IDs, free text): none documented.
IDENTIFYING = []

# Read everything as string first so no value is silently coerced; keep_default_na=False
# so that empty strings / "NA" text are preserved for the cleaning step to inspect.
df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
print(f"Rows read from raw: {len(df)}; columns: {len(df.columns)}")
print("Columns:", list(df.columns))
unexpected = [c for c in df.columns if c not in EXPECTED]
missing = [c for c in EXPECTED if c not in df.columns]
print("Undocumented columns:", unexpected, "| documented but absent:", missing)
assert not missing, "documented column missing"
drop = IDENTIFYING + unexpected  # drop anything undocumented as a precaution
n_before = len(df.columns)
df = df.drop(columns=drop)
print(f"Columns before {n_before}, after {len(df.columns)}; dropped {drop} (reason: identifying/undocumented)")
print(f"Rows before {len(df)}, after {len(df)} (no row filter in this step)")
df.to_csv(OUT, index=False)
print("Saved", OUT.relative_to(ROOT))
