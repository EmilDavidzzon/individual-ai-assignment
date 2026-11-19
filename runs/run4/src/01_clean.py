"""Step 1: validate codes and build the analysis dataset.

Input : data/derived/customers_deid.csv (from 00_deidentify.py)
Output: data/derived/analysis.csv
Checks every column against the codes in data/README.md, looks for missing values,
and adds treatment indicators and the binned subgroup variables. No rows are dropped
unless a check fails (none does).
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/derived/customers_deid.csv", dtype=str, keep_default_na=False)
n0 = len(df)
print(f"Rows in: {n0}")

# --- missing / blank values -------------------------------------------------
blank = (df.apply(lambda s: s.str.strip()) == "").sum()
na_text = df.isin(["NA", "N/A", "na", "NaN", "nan", "null", "NULL", ".", "-", "-99", "-999", "999"]).sum()
print("Blank cells per column:", blank[blank > 0].to_dict() or "none")
print("NA-like text per column:", na_text[na_text > 0].to_dict() or "none")

# --- documented codes ---------------------------------------------------------
codes = {
    "area": {"City", "Town", "Countryside"},
    "channel": {"Store", "Online", "Both"},
    "newsletter": {"Fiction newsletter", "Non-fiction newsletter", "No newsletter"},
}
for c in ["new_customer", "bought_fiction", "bought_nonfiction", "site_visit", "purchase"]:
    codes[c] = {"0", "1"}
for c, ok in codes.items():
    bad = set(df[c]) - ok
    print(f"{c}: undocumented values -> {len(bad)}")
    assert not bad
bands = sorted(df.spend_past_year_band.unique())
print("spend_past_year_band levels:", len(bands))
assert len(bands) == 7

for c in ["new_customer", "bought_fiction", "bought_nonfiction", "site_visit", "purchase", "months_since_purchase"]:
    df[c] = pd.to_numeric(df[c], errors="raise").astype(int)
for c in ["spend_past_year", "spend"]:
    df[c] = pd.to_numeric(df[c], errors="raise").astype(float)

assert df.months_since_purchase.between(1, 12).all()
assert (df.spend >= 0).all() and (df.spend_past_year > 0).all()
assert ((df.spend > 0) == (df.purchase == 1)).all(), "spend/purchase inconsistent"
print("purchase=1 rows with site_visit=0:", int(((df.purchase == 1) & (df.site_visit == 0)).sum()))
print("rows with neither genre bought:", int(((df.bought_fiction == 0) & (df.bought_nonfiction == 0)).sum()))
print("rows at spend_past_year floor 299.9:", int((df.spend_past_year == 299.9).sum()))
print("exact duplicate rows (kept, see choices.md #2):", int(df.duplicated().sum()))

# --- derived variables --------------------------------------------------------
df["fiction"] = (df.newsletter == "Fiction newsletter").astype(int)
df["nonfiction"] = (df.newsletter == "Non-fiction newsletter").astype(int)
df["control"] = (df.newsletter == "No newsletter").astype(int)
df["months_bin"] = pd.cut(df.months_since_purchase, [0, 3, 6, 9, 12],
                          labels=["1-3", "4-6", "7-9", "10-12"]).astype(str)
df["genre_history"] = "both"
df.loc[(df.bought_fiction == 1) & (df.bought_nonfiction == 0), "genre_history"] = "fiction only"
df.loc[(df.bought_fiction == 0) & (df.bought_nonfiction == 1), "genre_history"] = "non-fiction only"

print(f"Rows before {n0}, after {len(df)}: no rows dropped (all checks passed)")
print(df.newsletter.value_counts().to_string())
df.to_csv(ROOT / "data/derived/analysis.csv", index=False)
print("Saved data/derived/analysis.csv")
