"""01_data_report.py — first descriptive report on the de-identified e-mail test data.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py)
Output: results/data_report.md

Covers shape, column types, missing values, ranges / categories with counts,
customers per arm, and checks against data/README.md.

Outcomes (visit, conversion, spend) are summarised for the pooled sample only.
This script makes NO comparison of outcomes between arms.
No rows are dropped; odd rows are counted, not removed. No randomness is used.
Model behind this script: claude-opus-5-5.
"""

import re
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "email_test.csv"
IN = ROOT / "data" / "derived" / "email_test.csv"
OUT = ROOT / "results" / "data_report.md"
MODEL_ID = "claude-opus-5-5"

EXPECTED_ROWS = 64_000
NUMERIC = ["recency", "history", "spend"]
BINARY = ["mens", "womens", "newbie", "visit", "conversion"]
CATEGORICAL = ["history_segment", "zip_code", "channel", "segment"]
OUTCOMES = ["visit", "conversion", "spend"]
DOC_TYPE = {
    "recency": "integer (months)", "history_segment": "text band",
    "history": "decimal (USD)", "mens": "0/1", "womens": "0/1",
    "zip_code": "category", "newbie": "0/1", "channel": "category",
    "segment": "category (treatment)", "visit": "0/1 (outcome)",
    "conversion": "0/1 (outcome)", "spend": "decimal USD (outcome)",
}
EXPECTED_CATS = {
    "zip_code": {"Urban", "Surburban", "Rural"},
    "channel": {"Phone", "Web", "Multichannel"},
    "segment": {"Mens E-Mail", "Womens E-Mail", "No E-Mail"},
}
# Strings that often stand for "missing"; compared after stripping whitespace.
NA_TOKENS = {"", "NA", "N/A", "NaN", "nan", "null", "NULL", "None", ".", "?", "-"}


# ---------- helpers ----------
def fmt(x, dec=2):
    if isinstance(x, (int,)) or (isinstance(x, float) and x.is_integer() and dec == 0):
        return f"{int(x):,}"
    if isinstance(x, float):
        return f"{x:,.{dec}f}"
    return str(x)


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return out


def pct(n, d):
    return f"{100 * n / d:.2f}%"


# ---------- read ----------
with open(RAW, encoding="utf-8") as f:
    raw_lines = sum(1 for _ in f)
with open(IN, encoding="utf-8") as f:
    derived_lines = sum(1 for _ in f)

s = pd.read_csv(IN, dtype=str, keep_default_na=False)   # every value as text
inferred = pd.read_csv(IN)                               # pandas default inference
N, K = s.shape
print(f"Read {IN.relative_to(ROOT)}: {N:,} rows, {K} columns "
      f"(raw file lines incl. header: {raw_lines:,}; derived: {derived_lines:,})")

# Missing values and parsing to the documented type
missing = {c: int(s[c].str.strip().isin(NA_TOKENS).sum()) for c in s.columns}
num = {}
parse_fail = {}
for c in NUMERIC + BINARY:
    stripped = s[c].str.strip()
    v = pd.to_numeric(stripped.where(~stripped.isin(NA_TOKENS)), errors="coerce")
    parse_fail[c] = int(v.isna().sum() - missing[c])
    num[c] = v
for c in CATEGORICAL:
    parse_fail[c] = 0
d = pd.DataFrame(num)
for c in CATEGORICAL:
    d[c] = s[c]

L = []
L += [
    "# Data report: email_test.csv",
    "",
    f"- Made by: `src/01_data_report.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "- Input: `data/derived/email_test.csv` (copy of `data/raw/email_test.csv` "
    "made by `src/00_deidentify.py`; no columns dropped)",
    "- Scope: description only. **No outcome is compared between arms in this report.** "
    "Outcomes are summarised for all customers pooled.",
    "- No rows were dropped or changed. Odd rows are counted below, not removed.",
    "",
    "## 1. Shape",
    "",
]
L += md_table(
    ["Item", "Value"],
    [
        ["Rows (parsed)", fmt(N)],
        ["Columns", fmt(K)],
        ["Rows expected by README", fmt(EXPECTED_ROWS)],
        ["Lines in raw file (incl. header)", fmt(raw_lines)],
        ["Lines in derived file (incl. header)", fmt(derived_lines)],
        ["Raw lines − 1 − parsed rows (0 = quoting parsed cleanly)", fmt(raw_lines - 1 - N)],
    ],
)

# ---------- 2. Columns overview ----------
L += ["", "## 2. Columns: type and missing values", "",
      "Missing = empty / whitespace-only cell or a common NA token "
      f"({', '.join(repr(t) for t in sorted(NA_TOKENS) if t)}). "
      "Parse failures = non-missing cells that are not numbers (numeric and 0/1 columns only).",
      ""]
rows = []
for c in s.columns:
    rows.append([f"`{c}`", DOC_TYPE[c], str(inferred[c].dtype), fmt(missing[c]),
                 fmt(parse_fail[c]), fmt(int(s[c].nunique()))])
L += md_table(["Column", "README type", "pandas dtype (default read)", "Missing",
               "Parse failures", "Distinct values"], rows)

# ---------- 3. Numeric ----------
L += ["", "## 3. Numeric columns", ""]
rows = []
for c in NUMERIC:
    v = d[c].dropna()
    rows.append([
        f"`{c}`", fmt(len(v)), fmt(float(v.min())), fmt(float(v.quantile(0.25))),
        fmt(float(v.median())), fmt(float(v.mean())), fmt(float(v.quantile(0.75))),
        fmt(float(v.max())), fmt(int((v == 0).sum())), fmt(int((v < 0).sum())),
    ])
L += md_table(["Column", "N", "Min", "Q1", "Median", "Mean", "Q3", "Max", "= 0", "< 0"], rows)
rec = d["recency"].dropna()
L += ["", f"- `recency` values that are not whole numbers: {fmt(int((rec % 1 != 0).sum()))}"]
for c in ["history", "spend"]:
    txt = s[c].str.strip()
    many_dec = txt.str.contains(r"\.\d{3,}$", regex=True)
    L.append(f"- `{c}` values with more than 2 decimal places (unusual for dollars): "
             f"{fmt(int(many_dec.sum()))}")
for c in ["history", "spend"]:
    v = d[c]
    L.append(f"- `{c}` rows equal to its maximum ({fmt(float(v.max()))}): "
             f"{fmt(int((v == v.max()).sum()))} (many rows at the max can mean top-coding)")
pos = d.loc[d.spend > 0, "spend"]
L.append(f"- `spend` > 0 rows equal to its maximum, as a share of rows with spend > 0: "
         f"{pct(int((pos == pos.max()).sum()), len(pos))}")
L += ["", "### Most frequent `history` values", "",
      "Shown because exact duplicate rows (section 7) need repeated `history` values.", ""]
L += md_table(["history (USD)", "Customers"],
              [[fmt(float(k)), fmt(int(n))] for k, n in d["history"].value_counts().head(5).items()])
dup_mask = s.duplicated(keep=False)
L.append("")
L.append(f"- Rows that share all 12 values with at least one other row: {fmt(int(dup_mask.sum()))}; "
         f"of these, `history` = 29.99: {fmt(int((dup_mask & (d.history == 29.99)).sum()))}")
L += ["", "### `recency` counts", ""]
vc = rec.value_counts().sort_index()
L += md_table(["recency (months)", "Customers", "Share"],
              [[fmt(int(k)) if float(k).is_integer() else k, fmt(int(n)), pct(n, N)]
               for k, n in vc.items()])

# ---------- 4. Binary ----------
L += ["", "## 4. 0/1 columns", ""]
rows = []
for c in BINARY:
    v = d[c]
    n0, n1 = int((v == 0).sum()), int((v == 1).sum())
    other = int(len(v) - n0 - n1 - v.isna().sum())
    rows.append([f"`{c}`", fmt(n0), fmt(n1), pct(n1, N), fmt(other), fmt(int(v.isna().sum()))])
L += md_table(["Column", "= 0", "= 1", "Share = 1", "Other values", "Missing / unparsed"], rows)
L.append("")
L.append("`visit` and `conversion` are outcomes: pooled over all arms here.")

# ---------- 5. Categorical ----------
L += ["", "## 5. Categorical columns", ""]
cat_flags = []
for c in CATEGORICAL:
    vc = s[c].value_counts()
    L += [f"### `{c}`", ""]
    L += md_table(["Category", "Customers", "Share"],
                  [[f"`{k}`", fmt(int(n)), pct(n, N)] for k, n in vc.sort_index().items()])
    L += [f"", f"Total: {fmt(int(vc.sum()))}", ""]
    ws = int((s[c] != s[c].str.strip()).sum())
    if ws:
        cat_flags.append(f"`{c}`: {fmt(ws)} cells with leading/trailing spaces")
    lowered = s[c].str.strip().str.lower()
    if lowered.nunique() != s[c].str.strip().nunique():
        cat_flags.append(f"`{c}`: categories that differ only by upper/lower case")
    if c in EXPECTED_CATS:
        unexpected = sorted(set(vc.index) - EXPECTED_CATS[c])
        absent = sorted(EXPECTED_CATS[c] - set(vc.index))
        if unexpected:
            cat_flags.append(f"`{c}`: labels not in README: {unexpected}")
        if absent:
            cat_flags.append(f"`{c}`: README labels absent from data: {absent}")

# history_segment bands: parse "k) $low - $high" or "k) $low +"
band_re = re.compile(r"^\s*(\d+)\)\s*\$([\d,]+(?:\.\d+)?)\s*(?:-\s*\$([\d,]+(?:\.\d+)?)|\+)\s*$")
bands = {}
for lab in s["history_segment"].unique():
    m = band_re.match(lab)
    if not m:
        cat_flags.append(f"`history_segment`: label not in the documented format: `{lab}`")
        continue
    lo = float(m.group(2).replace(",", ""))
    hi = float(m.group(3).replace(",", "")) if m.group(3) else float("inf")
    bands[lab] = (int(m.group(1)), lo, hi)
nums = sorted(b[0] for b in bands.values())
if nums != list(range(1, 8)):
    cat_flags.append(f"`history_segment`: band numbers found {nums}, README implies 1–7")

L += ["### Category checks", ""]
L += [f"- {x}" for x in cat_flags] if cat_flags else ["- None: all labels match README."]
L.append("- `zip_code` spelling: README warns that `Surburban` is spelled this way. "
         f"`Surburban` cells: {fmt(int((s['zip_code'] == 'Surburban').sum()))}; "
         f"`Suburban` cells: {fmt(int((s['zip_code'] == 'Suburban').sum()))}.")

# ---------- 6. Customers per arm ----------
L += ["", "## 6. Customers per arm (`segment`)", "",
      "Counts only. README says arms were assigned in equal thirds. "
      "No test is run here; balance checks come later in plan.md.", ""]
arm = s["segment"].value_counts()
L += md_table(["Arm", "Customers", "Share", "Expected (N/3)", "Difference"],
              [[k, fmt(int(n)), pct(n, N), fmt(N / 3, 1), fmt(n - N / 3, 1)]
               for k, n in arm.sort_index().items()])
L += ["", f"Sum over arms: {fmt(int(arm.sum()))} (should equal {fmt(N)})."]

# ---------- 7. Checks against README / logic ----------
L += ["", "## 7. Checks against README and internal logic", "",
      "Each line is a count of rows. Nothing was dropped. "
      "Outcome checks are on the pooled sample (not by arm).", ""]
h = d["history"]
in_band = pd.Series(pd.NA, index=d.index, dtype="boolean")
on_edge = pd.Series(False, index=d.index)
for lab, (_, lo, hi) in bands.items():
    m = s["history_segment"] == lab
    in_band[m] = (h[m] >= lo) & (h[m] <= hi)
    on_edge[m] = (h[m] == lo) | (h[m] == hi)
out_band = int((in_band == False).sum())  # noqa: E712
below = above = 0
for lab, (_, lo, hi) in bands.items():
    m = s["history_segment"] == lab
    below += int((h[m] < lo).sum())
    above += int((h[m] > hi).sum())

mw = pd.crosstab(d["mens"], d["womens"])
checks = [
    ["Rows ≠ 64,000 expected", "no" if N == EXPECTED_ROWS else f"yes ({fmt(N)})"],
    ["`recency` outside 1–12 months (README: last purchase within 12 months)",
     fmt(int(((rec < 1) | (rec > 12)).sum()))],
    ["`history` ≤ 0 (README: these customers bought in the past year)",
     fmt(int((h <= 0).sum()))],
    ["`history` outside its `history_segment` band (bounds inclusive)", fmt(out_band)],
    ["… of which below the band's lower bound", fmt(below)],
    ["… of which above the band's upper bound", fmt(above)],
    ["`history` exactly on a band bound (band assignment ambiguous at edges)",
     fmt(int(on_edge.sum()))],
    ["`mens` = 0 and `womens` = 0 (bought neither in past year)",
     fmt(int(((d.mens == 0) & (d.womens == 0)).sum()))],
    ["`mens` = 1 and `womens` = 1", fmt(int(((d.mens == 1) & (d.womens == 1)).sum()))],
    ["`conversion` = 1 and `visit` = 0 (bought without a recorded visit)",
     fmt(int(((d.conversion == 1) & (d.visit == 0)).sum()))],
    ["`spend` > 0 and `conversion` = 0", fmt(int(((d.spend > 0) & (d.conversion == 0)).sum()))],
    ["`conversion` = 1 and `spend` = 0", fmt(int(((d.conversion == 1) & (d.spend == 0)).sum()))],
    ["Exact duplicate rows (all 12 columns equal an earlier row)",
     fmt(int(s.duplicated().sum()))],
]
L += md_table(["Check", "Rows"], checks)

L += ["", "### `mens` × `womens`", ""]
L += md_table(["", "womens = 0", "womens = 1"],
              [[f"mens = {int(i)}", fmt(int(mw.loc[i].get(0, 0))), fmt(int(mw.loc[i].get(1, 0)))]
               for i in mw.index])

L += ["", "### `newbie` × `recency`", "",
      "README does not say how `newbie` relates to `recency`; shown for inspection only.", ""]
nr = pd.crosstab(d["recency"], d["newbie"])
L += md_table(["recency", "newbie = 0", "newbie = 1"],
              [[fmt(int(i)), fmt(int(nr.loc[i].get(0, 0))), fmt(int(nr.loc[i].get(1, 0)))]
               for i in nr.index])

L += ["", "### `history_segment` bands vs `history`", ""]
rows = []
for lab, (k, lo, hi) in sorted(bands.items(), key=lambda kv: kv[1][0]):
    hv = h[s["history_segment"] == lab]
    rows.append([f"`{lab}`", fmt(lo), "∞" if hi == float("inf") else fmt(hi), fmt(len(hv)),
                 fmt(float(hv.min())), fmt(float(hv.max()))])
L += md_table(["Band", "Label lower", "Label upper", "Customers", "history min", "history max"], rows)

# ---------- 8. Outcomes pooled ----------
L += ["", "## 8. Outcomes, all customers pooled", "",
      "Pooled over the three arms. **Not** a comparison between arms.", ""]
sp = d["spend"]
spenders = sp[sp > 0]
n_sp = fmt(int(len(spenders)))
L += md_table(
    ["Outcome", "Sample", "N", "Value"],
    [
        ["`visit`: share = 1", "all customers", fmt(N), pct(int((d.visit == 1).sum()), N)],
        ["`conversion`: share = 1", "all customers", fmt(N),
         pct(int((d.conversion == 1).sum()), N)],
        ["`spend`: mean per customer (USD, zeros included)", "all customers", fmt(N),
         fmt(float(sp.mean()))],
        ["`spend`: customers with spend > 0", "all customers", fmt(N), n_sp],
        ["`spend`: min / median / max (USD)", "only customers with spend > 0", n_sp,
         f"{fmt(float(spenders.min()))} / {fmt(float(spenders.median()))} / {fmt(float(spenders.max()))}"
         if len(spenders) else "n/a"],
        ["`spend`: 99th percentile (USD)", "only customers with spend > 0", n_sp,
         fmt(float(spenders.quantile(0.99))) if len(spenders) else "n/a"],
    ],
)
L += ["", "Among all customers the spend quartiles are in section 3 (N = "
      f"{fmt(N)}); the min / median / max / 99th percentile rows above use only the "
      f"{n_sp} customers with spend > 0."]

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
print("Customers per arm:", {k: int(v) for k, v in arm.items()}, "sum", int(arm.sum()))
print("Missing per column:", missing)
print("Parse failures:", {k: v for k, v in parse_fail.items() if k in NUMERIC + BINARY})
for name, val in checks:
    print(f"  {name}: {val}")
