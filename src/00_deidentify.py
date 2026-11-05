"""00_deidentify.py — privacy step (AGENTS.md rule 1).

Reads data/raw/email_test.csv, checks that the columns are exactly the 12
documented in data/README.md, drops any column that could identify a person,
and writes data/derived/email_test.csv.

No documented column identifies a person (no ID, name, e-mail, phone or free
text; zip_code is an area type, not a postal code), so nothing is dropped and
no linking ID is created. The script stops if an undocumented column appears,
so that an unexpected identifier cannot pass through silently.

Prints row/column counts only; never prints data values.
Model behind this script: claude-opus-5-5.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "email_test.csv"
OUT = ROOT / "data" / "derived" / "email_test.csv"

DOCUMENTED = [
    "recency", "history_segment", "history", "mens", "womens", "zip_code",
    "newbie", "channel", "segment", "visit", "conversion", "spend",
]
IDENTIFYING: list[str] = []  # none among the documented columns

# Read everything as text so the derived file is a faithful copy of the raw values.
df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
print(f"Read raw file: {len(df):,} rows, {df.shape[1]} columns")

extra = [c for c in df.columns if c not in DOCUMENTED]
missing = [c for c in DOCUMENTED if c not in df.columns]
if extra or missing:
    raise SystemExit(
        f"Column set differs from README. Undocumented: {extra}; absent: {missing}. "
        "Stop and review for identifying columns before continuing."
    )
print("Column set matches data/README.md (12 documented columns).")

n_before = len(df)
df = df.drop(columns=IDENTIFYING)
print(
    f"Drop identifying columns: {n_before:,} rows before, {len(df):,} rows after; "
    f"columns dropped: {IDENTIFYING or 'none'} "
    "(reason: no documented column identifies a person)."
)

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {OUT.relative_to(ROOT)}: {len(df):,} rows, {df.shape[1]} columns")
