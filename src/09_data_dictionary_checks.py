"""09_data_dictionary_checks.py — checks the data against the column table in data/README.md.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py; never data/raw/)
Output: results/data_dictionary_checks.md

Reports the count and share of rows that violate each check. Nothing is dropped,
fixed, deduplicated or recoded: every check runs on all rows read. Prints counts
only, never data values. No randomness, so no seed. No between-arm outcome
comparison: outcome checks are on all customers pooled.

Checks
  C1  every row has exactly one arm in `segment`; N per arm
  C2  conversion = 1 implies visit = 1
  C3  spend > 0 if and only if conversion = 1
  C4  history_segment matches the band that history falls in
      (main rule: lower <= history < upper, band 7 has no upper bound;
       also: rows exactly on a band edge, and the count with both ends inclusive)
  C5  rows with mens and womens both 1, and both 0
  C6  every column's values fall within the allowed values in data/README.md
  C7  segment x mens and segment x womens (are the flags the treatment?)
  C8  zip_code values that contain a digit (is it a postal code?)

Model behind this script: claude-opus-5-5.
"""

import re
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
OUT = ROOT / "results" / "data_dictionary_checks.md"
MODEL_ID = "claude-opus-5-5"

ARMS = ["Mens E-Mail", "Womens E-Mail", "No E-Mail"]
BINARY = ["mens", "womens", "newbie", "visit", "conversion"]
ZIP = {"Urban", "Surburban", "Rural"}
CHANNEL = {"Phone", "Web", "Multichannel"}
NA_TOKENS = {"", "NA", "N/A", "NaN", "nan", "null", "NULL", "None", ".", "?", "-"}
LABEL_RANGE = re.compile(r"^(\d+)\) \$([\d,]+) - \$([\d,]+)$")
LABEL_TOP = re.compile(r"^(\d+)\) \$([\d,]+) \+$")


def fmt(n):
    return f"{n:,}"


def pct(n, d):
    return f"{100 * n / d:.2f}%" if d else "n/a"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


# ---------- read: every cell as text, so nothing is coerced before it is checked ----------
s = pd.read_csv(IN, dtype=str, keep_default_na=False)
N = len(s)
print(f"Read {IN.relative_to(ROOT)}: {fmt(N)} rows, {s.shape[1]} columns. No rows dropped (checks only).")

stripped = s.apply(lambda c: c.str.strip())
missing = stripped.isin(NA_TOKENS)
num = {c: pd.to_numeric(stripped[c], errors="coerce") for c in ["recency", "history", "spend"] + BINARY}

rows = []  # (id, check, sample, n_sample, violations)


def add(cid, check, viol, sample="all rows", n_sample=None):
    rows.append((cid, check, sample, N if n_sample is None else n_sample, int(viol)))


# ---------- C1 segment ----------
seg = stripped["segment"]
add("C1", "`segment` is not exactly one of the three arm labels (empty, missing or other)", (~seg.isin(ARMS)).sum())
arm_n = seg.value_counts()

# ---------- C2 / C3 outcomes ----------
conv, vis, spend = num["conversion"], num["visit"], num["spend"]
add("C2", "`conversion` = 1 and `visit` ≠ 1", ((conv == 1) & (vis != 1)).sum())
add("C3a", "`spend` > 0 and `conversion` ≠ 1", ((spend > 0) & (conv != 1)).sum())
add("C3b", "`conversion` = 1 and `spend` not > 0", ((conv == 1) & ~(spend > 0)).sum())

# ---------- C4 history_segment vs history ----------
bands, bad_labels = {}, []
for lab in stripped["history_segment"].unique():
    m1, m2 = LABEL_RANGE.match(lab), LABEL_TOP.match(lab)
    if m1:
        bands[lab] = (int(m1[1]), float(m1[2].replace(",", "")), float(m1[3].replace(",", "")))
    elif m2:
        bands[lab] = (int(m2[1]), float(m2[2].replace(",", "")), float("inf"))
    else:
        bad_labels.append(lab)
order = sorted(bands.values())
contiguous = all(order[i][2] == order[i + 1][1] for i in range(len(order) - 1))
numbers_ok = [b[0] for b in order] == list(range(1, len(order) + 1))

hs = stripped["history_segment"]
h = num["history"]
lo = hs.map(lambda x: bands.get(x, (None, float("nan"), float("nan")))[1])
hi = hs.map(lambda x: bands.get(x, (None, float("nan"), float("nan")))[2])
half_open_ok = (h >= lo) & (h < hi)
inclusive_ok = (h >= lo) & (h <= hi)
edges = sorted({b[1] for b in order} | {b[2] for b in order if b[2] != float("inf")})
on_edge = h.isin(edges)
add("C4", "`history` not in its `history_segment` band, rule lower ≤ history < upper (main rule)", (~half_open_ok).sum())
add("C4-edge", "`history` exactly equal to a band edge (band ambiguous from labels alone)", on_edge.sum())
add("C4-incl", "`history` not in its band with both ends inclusive, lower ≤ history ≤ upper", (~inclusive_ok).sum())
add("C4-label", "`history_segment` label not in the form `k) $low - $high` or `k) $low +`", hs.isin(bad_labels).sum())

# edge rows: which band they carry, versus which band the main rule puts them in
edge_detail = (
    pd.DataFrame({"history": h[on_edge], "label": hs[on_edge], "main_rule_ok": half_open_ok[on_edge]})
    .groupby(["history", "label", "main_rule_ok"]).size().reset_index(name="rows")
)

# ---------- C5 mens / womens ----------
mens, womens = num["mens"], num["womens"]
add("C5a", "`mens` = 1 and `womens` = 1 (count, not a violation of any stated rule)", ((mens == 1) & (womens == 1)).sum())
add("C5b", "`mens` = 0 and `womens` = 0 (count, not a violation of any stated rule)", ((mens == 0) & (womens == 0)).sum())

# ---------- C6 allowed values ----------
allowed = []  # (column, allowed rule, source, missing, outside, extra note)
rec = num["recency"]
allowed.append(("recency", "integer, ≤ 12 (README: last purchase within the previous twelve months)", "README l.7, l.13",
                int(missing["recency"].sum()),
                int((rec.isna() | (rec != rec.round()) | (rec > 12) | (rec < 0)).sum()),
                f"min {rec.min():g}, max {rec.max():g}; values < 1: {fmt(int((rec < 1).sum()))}"))
allowed.append(("history_segment", "7 labels numbered 1–7, `1) $0 - $100` … `7) $1,000 +`", "README l.14",
                int(missing["history_segment"].sum()),
                int((hs.isin(bad_labels) | ~hs.map(lambda x: x in bands and 1 <= bands[x][0] <= 7)).sum()),
                f"{len(bands)} distinct labels; numbered 1..{len(bands)} in order: {numbers_ok}; "
                f"edges contiguous: {contiguous}"))
allowed.append(("history", "decimal USD, > 0 (inferred: README says these customers bought in the past year)",
                "README l.7, l.15", int(missing["history"].sum()), int((h.isna() | (h <= 0)).sum()),
                f"min {h.min():.2f}, max {h.max():.2f}"))
BINARY_SRC = {"mens": "README l.16", "womens": "README l.17", "newbie": "README l.19",
              "visit": "README l.22", "conversion": "README l.23"}
for c in BINARY:
    allowed.append((c, "0 or 1", BINARY_SRC[c], int(missing[c].sum()),
                    int((~stripped[c].isin({"0", "1"})).sum()), ""))
allowed.append(("zip_code", "`Urban`, `Surburban`, `Rural`", "README l.18", int(missing["zip_code"].sum()),
                int((~stripped["zip_code"].isin(ZIP)).sum()), f"{stripped['zip_code'].nunique()} distinct values"))
allowed.append(("channel", "`Phone`, `Web`, `Multichannel`", "README l.20", int(missing["channel"].sum()),
                int((~stripped["channel"].isin(CHANNEL)).sum()), f"{stripped['channel'].nunique()} distinct values"))
allowed.append(("segment", "`Mens E-Mail`, `Womens E-Mail`, `No E-Mail`", "README l.21", int(missing["segment"].sum()),
                int((~seg.isin(ARMS)).sum()), ""))
allowed.append(("spend", "decimal USD, ≥ 0, 0 if no purchase (≥ 0 inferred)", "README l.24", int(missing["spend"].sum()),
                int((spend.isna() | (spend < 0)).sum()), f"min {spend.min():.2f}, max {spend.max():.2f}"))
for col, rule, src, nmiss, nout, note in allowed:
    add(f"C6-{col}", f"`{col}` outside allowed values ({rule})", nout)

# ---------- C7 segment x mens / womens ----------
xt = {f: pd.crosstab(seg, num[f]).reindex(index=ARMS) for f in ["mens", "womens"]}

# ---------- C8 zip_code digits ----------
zip_digit = stripped["zip_code"].str.contains(r"\d", regex=True)
add("C8", "`zip_code` value contains a digit", zip_digit.sum())

# ---------- write ----------
VIOLATION_IDS = {r[0] for r in rows} - {"C4-edge", "C4-incl", "C5a", "C5b"}
L = [
    "# Data dictionary checks",
    "",
    f"- Made by: `src/09_data_dictionary_checks.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    f"- Input: `data/derived/email_test.csv`, all {fmt(N)} rows, every cell read as text, then parsed.",
    "- Nothing dropped, fixed, deduplicated or recoded. Outcome checks use all customers pooled; "
    "no outcome is compared between arms.",
    f"- Missing = empty/whitespace cell or one of: {', '.join(repr(t) for t in sorted(NA_TOKENS) if t)}.",
    "",
    "## Summary",
    "",
    "Status: **FAIL** = at least one row violates a rule stated in data/README.md (or, for C6, the allowed "
    "values in its column table); **count** = a count you asked for that no stated rule forbids.",
    "",
]
tbl = []
for cid, check, sample, n_s, v in rows:
    status = ("FAIL" if v else "pass") if cid in VIOLATION_IDS else "count"
    tbl.append([cid, check, f"{sample} (N = {fmt(n_s)})", fmt(v), pct(v, n_s), status])
L += md_table(["ID", "Check", "Sample", "Rows", "Share", "Status"], tbl)
n_fail = sum(1 for r in rows if r[0] in VIOLATION_IDS and r[4])
L += ["", f"Checks failed: {n_fail} of {len(VIOLATION_IDS)}.", ""]

L += ["## C1. Customers per arm (`segment`)", ""]
L += md_table(["Arm", "Rows", "Share of all rows"],
              [[a, fmt(int(arm_n.get(a, 0))), pct(int(arm_n.get(a, 0)), N)] for a in ARMS]
              + [["Total", fmt(int(arm_n.reindex(ARMS).fillna(0).sum())), pct(int(arm_n.reindex(ARMS).fillna(0).sum()), N)]])

L += ["", "## C4. `history_segment` bands parsed from the labels", ""]
L += md_table(["Band", "Label", "Lower", "Upper", "Rows", "history min", "history max"],
              [[b[0], f"`{lab}`", f"{b[1]:,.2f}", "none" if b[2] == float("inf") else f"{b[2]:,.2f}",
                fmt(int((hs == lab).sum())), f"{h[hs == lab].min():,.2f}", f"{h[hs == lab].max():,.2f}"]
               for lab, b in sorted(bands.items(), key=lambda kv: kv[1][0])])
L += ["", f"- Labels numbered 1..{len(bands)} in order: {numbers_ok}. "
      f"Each band's upper edge equals the next band's lower edge: {contiguous}. Unparsed labels: {len(bad_labels)}.",
      "- The labels share their edges (e.g. $100 ends band 1 and starts band 2), so they do not say which band "
      "an edge value belongs to. Main rule: lower ≤ history < upper. Rows exactly on an edge:", ""]
L += md_table(["history (USD)", "Label carried", "Fits main rule", "Rows"],
              [[f"{r.history:,.2f}", f"`{r.label}`", "yes" if r.main_rule_ok else "no", fmt(int(r.rows))]
               for r in edge_detail.itertuples()] or [["none", "", "", "0"]])

L += ["", "## C6. Allowed values per column", ""]
L += md_table(["Column", "Allowed (README)", "Source", "Missing cells", "Rows outside", "Observed"],
              [[f"`{c}`", rule, src, fmt(m), fmt(o), note] for c, rule, src, m, o, note in allowed])

L += ["", "## C7. `segment` × `mens` and `segment` × `womens` (rows)", "",
      "If `mens`/`womens` were the treatment, each arm would hold a single value of the flag.", ""]
for f, t in xt.items():
    L += md_table(["Arm", f"{f} = 0", f"{f} = 1", f"share {f} = 1"],
                  [[a, fmt(int(t.loc[a].get(0, 0))), fmt(int(t.loc[a].get(1, 0))),
                    pct(int(t.loc[a].get(1, 0)), int(t.loc[a].sum()))] for a in ARMS])
    L += [""]

L += ["## C8. `zip_code`", "",
      f"- Distinct values: {stripped['zip_code'].nunique()}. Values containing a digit: {fmt(int(zip_digit.sum()))} rows.",
      ""]

OUT.write_text("\n".join(L))
print(f"Wrote {OUT.relative_to(ROOT)}. Checks failed: {n_fail} of {len(VIOLATION_IDS)}.")
for cid, check, sample, n_s, v in rows:
    print(f"  {cid:<22} rows {v:>7,}  of {n_s:,}")
