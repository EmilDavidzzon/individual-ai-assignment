"""10_m10_band_check.py — evidence for mistakes.md entry M10.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py; never data/raw/)
Output: results/m10_band_check.md

Run 3 (runs/run3/src/05_heterogeneity.py line 69) grouped customers with
    pd.cut(df.history, [0, 200, 500, np.inf], right=False, labels=[...])
while its choices.md describes the groups as history_segment bands collapsed to 3.
This script applies the same pd.cut arguments and compares the result row by row
with history_segment collapsed to bands 1–2, 3–4 and 5–7. It also reports the rows at
exactly $200 or $500 (band edges) and, for comparison only, the count that would
differ under pandas' default right=True.

Reads only `history` and `history_segment`. No rows dropped, fixed or recoded in the
file. No randomness, so no seed. Prints counts only.
Model behind this script: claude-opus-5-5.
"""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
OUT = ROOT / "results" / "m10_band_check.md"
MODEL_ID = "claude-opus-5-5"

EDGES = [0, 200, 500, np.inf]          # exactly as in run 3's code
LABELS = ["<$200", "$200-$499.99", ">=$500"]

d = pd.read_csv(IN, usecols=["history", "history_segment"])
N = len(d)
print(f"Read {IN.relative_to(ROOT)}: {N:,} rows (columns history, history_segment). "
      f"No filter applied; rows before = rows after = {N:,}.")
assert d.isna().sum().sum() == 0

# run 3's grouping, same arguments as runs/run3/src/05_heterogeneity.py line 69
g_run3 = pd.cut(d["history"], EDGES, right=False, labels=LABELS).astype(str)

# history_segment collapsed: band number is the label's leading digit (1..7)
band = d["history_segment"].str.extract(r"^(\d+)\)")[0].astype(int)
assert band.between(1, 7).all()
g_seg = pd.Series(np.select([band <= 2, band <= 4], LABELS[:2], LABELS[2]), index=d.index)

differ = g_run3 != g_seg
edge = d["history"].isin([200.0, 500.0])
g_default = pd.cut(d["history"], EDGES, labels=LABELS).astype(str)   # right=True (pandas default)
differ_default = g_default != g_seg

n_diff, n_edge = int(differ.sum()), int(edge.sum())
n_edge_diff, n_diff_default = int((differ & edge).sum()), int(differ_default.sum())
xt = pd.crosstab(g_run3, g_seg).reindex(index=LABELS, columns=LABELS, fill_value=0)

L = [
    "# M10 check: run 3's history cut vs history_segment bands",
    "",
    f"- Made by: `src/10_m10_band_check.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    f"- Input: `data/derived/email_test.csv`, columns `history` and `history_segment`, all {N:,} rows; none dropped.",
    "- Run 3's grouping: `pd.cut(history, [0, 200, 500, inf], right=False)`, the arguments in "
    "`runs/run3/src/05_heterogeneity.py` line 69.",
    "- Comparison: `history_segment` collapsed to bands 1–2 (<$200), 3–4 ($200–$499.99) and 5–7 (≥$500).",
    "",
    "## Result",
    "",
    "| Item | Sample | Rows |",
    "|---|---|---|",
    f"| Rows compared | all rows (N = {N:,}) | {N:,} |",
    f"| Rows whose run 3 group differs from the collapsed history_segment group | all rows (N = {N:,}) | {n_diff:,} |",
    f"| Rows with history exactly 200 or 500 | all rows (N = {N:,}) | {n_edge:,} |",
    f"| … of which differ | rows at 200 or 500 (N = {n_edge:,}) | {n_edge_diff:,} |",
    f"| For comparison: rows that would differ with pandas' default right=True | all rows (N = {N:,}) | {n_diff_default:,} |",
    "",
    "## Cross-tab (rows): run 3 group × collapsed history_segment group",
    "",
    "| run 3 group | " + " | ".join(LABELS) + " |",
    "|---|" + "---|" * len(LABELS),
]
L += [f"| {r} | " + " | ".join(f"{int(xt.loc[r, c]):,}" for c in LABELS) + " |" for r in LABELS]
L.append("")
OUT.write_text("\n".join(L))

print(f"Wrote {OUT.relative_to(ROOT)}")
print(f"Rows compared {N:,}; differ {n_diff:,}; at 200 or 500: {n_edge:,} (differ {n_edge_diff:,}); "
      f"differ under right=True: {n_diff_default:,}")
