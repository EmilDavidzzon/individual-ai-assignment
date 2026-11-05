"""Step 1: data checks on the de-identified file and construction of the
analysis dataset.

Input : data/derived/email_deid.csv
Output: results/01_data_checks.md      (all checks, counts only)
        data/derived/analysis.csv      (analysis dataset with indicators)

Checks: types, missing values, allowed value sets, ranges, duplicates, and
logical consistency between outcomes (spend > 0 <=> conversion = 1;
conversion = 1 => visit = 1) and between history and history_segment.
No row is dropped unless a check makes it impossible to use; every drop is
printed with before/after counts.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_deid.csv"
OUT_MD = ROOT / "results" / "01_data_checks.md"
OUT_DATA = ROOT / "data" / "derived" / "analysis.csv"

df = pd.read_csv(IN)
lines = ["# Data checks (src/01_data_checks.py)", "",
         f"Input: data/derived/email_deid.csv, N = {len(df)} rows.", ""]

def add(s=""):
    print(s)
    lines.append(s)

# --- types and missing --------------------------------------------------------
add("## Types and missing values")
add("")
add("| column | dtype | n missing | n empty string |")
add("|---|---|---|---|")
for c in df.columns:
    n_empty = int((df[c].astype(str).str.strip() == "").sum())
    add(f"| {c} | {df[c].dtype} | {int(df[c].isna().sum())} | {n_empty} |")
add("")

# --- allowed values -----------------------------------------------------------
add("## Allowed value sets (counts per value)")
add("")
binary = ["mens", "womens", "newbie", "visit", "conversion"]
cats = ["segment", "zip_code", "channel", "history_segment"]
for c in binary + cats:
    vc = df[c].value_counts(dropna=False).sort_index()
    add(f"- **{c}**: " + "; ".join(f"`{k}` = {v}" for k, v in vc.items()))
add("")
bad_binary = {c: int((~df[c].isin([0, 1])).sum()) for c in binary}
add(f"Non-0/1 values in binary columns: {bad_binary}")
expected_sets = {
    "segment": {"Mens E-Mail", "Womens E-Mail", "No E-Mail"},
    "zip_code": {"Urban", "Surburban", "Rural"},
    "channel": {"Phone", "Web", "Multichannel"},
}
for c, s in expected_sets.items():
    extra = set(df[c].unique()) - s
    add(f"Unexpected values in {c}: {sorted(extra) if extra else 'none'}")
add("")

# --- numeric ranges -----------------------------------------------------------
add("## Numeric ranges")
add("")
add("| column | min | p50 | p99 | max | n < 0 |")
add("|---|---|---|---|---|---|")
for c in ["recency", "history", "spend"]:
    s = df[c]
    add(f"| {c} | {s.min():.2f} | {s.median():.2f} | {s.quantile(.99):.2f} | "
        f"{s.max():.2f} | {int((s < 0).sum())} |")
add("")
add(f"recency non-integer values: {int((df.recency % 1 != 0).sum())}; "
    f"recency outside 1-12: {int((~df.recency.between(1, 12)).sum())}")
add("")

# --- logical consistency -------------------------------------------------------
add("## Logical consistency")
add("")
add(f"- spend > 0 but conversion = 0: {int(((df.spend > 0) & (df.conversion == 0)).sum())}")
add(f"- conversion = 1 but spend = 0: {int(((df.spend == 0) & (df.conversion == 1)).sum())}")
add(f"- conversion = 1 but visit = 0: {int(((df.conversion == 1) & (df.visit == 0)).sum())}")
add(f"- mens = 0 and womens = 0: {int(((df.mens == 0) & (df.womens == 0)).sum())}")
add(f"- mens = 1 and womens = 1: {int(((df.mens == 1) & (df.womens == 1)).sum())}")

# history vs history_segment: band bounds parsed from the labels
bands = {
    "1) $0 - $100": (0, 100), "2) $100 - $200": (100, 200),
    "3) $200 - $350": (200, 350), "4) $350 - $500": (350, 500),
    "5) $500 - $750": (500, 750), "6) $750 - $1,000": (750, 1000),
    "7) $1,000 +": (1000, np.inf),
}
unknown_band = set(df.history_segment.unique()) - set(bands)
add(f"- history_segment labels not in the expected 7 bands: {sorted(unknown_band) or 'none'}")
lo = df.history_segment.map(lambda b: bands.get(b, (np.nan, np.nan))[0])
hi = df.history_segment.map(lambda b: bands.get(b, (np.nan, np.nan))[1])
outside = ~((df.history >= lo - 0.01) & (df.history <= hi + 0.01))
add(f"- history outside its history_segment band (0.01 tolerance at edges): {int(outside.sum())}")
add("")

# --- duplicates ---------------------------------------------------------------
n_dup = int(df.duplicated().sum())
add("## Duplicates")
add("")
dup_any = df.duplicated(keep=False)
add(f"Fully duplicated rows (beyond the first of each group): {n_dup}; rows in any "
    f"duplicate group: {int(dup_any.sum())}.")
add(f"Share of rows in duplicate groups with history = 29.99 (the minimum): "
    f"{(df.loc[dup_any, 'history'] == 29.99).mean():.3f}; customers with history = 29.99 "
    f"overall: {int((df.history == 29.99).sum())}.")
add("Duplicated rows by arm: " + "; ".join(
    f"{k} = {v}" for k, v in df.loc[df.duplicated(), 'segment'].value_counts().sort_index().items()))
add("Duplicates come from a floor value of history plus coarse columns. With no customer ID, "
    "identical rows can be distinct customers, so duplicates are kept.")
add("")

# --- analysis dataset -----------------------------------------------------------
n0 = len(df)
df = df.dropna(subset=["segment", "visit"])
add("## Analysis dataset")
add("")
add(f"Drop rows with missing segment or visit: before {n0}, after {len(df)}.")
df["arm"] = df["segment"].map({"No E-Mail": "control", "Mens E-Mail": "mens_email",
                              "Womens E-Mail": "womens_email"})
df["hist_band"] = df["history_segment"].str.slice(0, 1).astype(int)  # 1..7 band order
OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_DATA, index=False)
add(f"Saved data/derived/analysis.csv with {len(df)} rows; added `arm` and `hist_band` "
    "(band number 1-7 from history_segment).")

OUT_MD.parent.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text("\n".join(lines) + "\n")
pd.DataFrame([
    {"metric": "n_rows", "value": len(df)},
    {"metric": "n_columns_input", "value": pd.read_csv(IN, nrows=1).shape[1]},
    {"metric": "n_duplicate_rows", "value": n_dup},
    {"metric": "history_min", "value": float(df.history.min())},
    {"metric": "share_dup_rows_at_history_min", "value": float((df.loc[dup_any, "history"] == df.history.min()).mean())},
    {"metric": "n_missing_total", "value": int(df.isna().sum().sum())},
]).to_csv(ROOT / "results" / "01_data_checks.csv", index=False)
