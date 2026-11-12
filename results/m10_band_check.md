# M10 check: run 3's history cut vs history_segment bands

- Made by: `src/10_m10_band_check.py` (model `claude-opus-5-5`), run on 2026-11-12
- Input: `data/derived/email_test.csv`, columns `history` and `history_segment`, all 64,000 rows; none dropped.
- Run 3's grouping: `pd.cut(history, [0, 200, 500, inf], right=False)`, the arguments in `runs/run3/src/05_heterogeneity.py` line 69.
- Comparison: `history_segment` collapsed to bands 1–2 (<$200), 3–4 ($200–$499.99) and 5–7 (≥$500).

## Result

| Item | Sample | Rows |
|---|---|---|
| Rows compared | all rows (N = 64,000) | 64,000 |
| Rows whose run 3 group differs from the collapsed history_segment group | all rows (N = 64,000) | 0 |
| Rows with history exactly 200 or 500 | all rows (N = 64,000) | 3 |
| … of which differ | rows at 200 or 500 (N = 3) | 0 |
| For comparison: rows that would differ with pandas' default right=True | all rows (N = 64,000) | 3 |

## Cross-tab (rows): run 3 group × collapsed history_segment group

| run 3 group | <$200 | $200-$499.99 | >=$500 |
|---|---|---|---|
| <$200 | 37,224 | 0 | 0 |
| $200-$499.99 | 0 | 18,698 | 0 |
| >=$500 | 0 | 0 | 8,078 |
