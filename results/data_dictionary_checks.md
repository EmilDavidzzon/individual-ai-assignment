# Data dictionary checks

- Made by: `src/09_data_dictionary_checks.py` (model `claude-opus-5-5`), run on 2026-11-12
- Input: `data/derived/email_test.csv`, all 64,000 rows, every cell read as text, then parsed.
- Nothing dropped, fixed, deduplicated or recoded. Outcome checks use all customers pooled; no outcome is compared between arms.
- Missing = empty/whitespace cell or one of: '-', '.', '?', 'N/A', 'NA', 'NULL', 'NaN', 'None', 'nan', 'null'.

## Summary

Status: **FAIL** = at least one row violates a rule stated in data/README.md (or, for C6, the allowed values in its column table); **count** = a count you asked for that no stated rule forbids.

| ID | Check | Sample | Rows | Share | Status |
|---|---|---|---|---|---|
| C1 | `segment` is not exactly one of the three arm labels (empty, missing or other) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C2 | `conversion` = 1 and `visit` ≠ 1 | all rows (N = 64,000) | 0 | 0.00% | pass |
| C3a | `spend` > 0 and `conversion` ≠ 1 | all rows (N = 64,000) | 0 | 0.00% | pass |
| C3b | `conversion` = 1 and `spend` not > 0 | all rows (N = 64,000) | 0 | 0.00% | pass |
| C4 | `history` not in its `history_segment` band, rule lower ≤ history < upper (main rule) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C4-edge | `history` exactly equal to a band edge (band ambiguous from labels alone) | all rows (N = 64,000) | 5 | 0.01% | count |
| C4-incl | `history` not in its band with both ends inclusive, lower ≤ history ≤ upper | all rows (N = 64,000) | 0 | 0.00% | count |
| C4-label | `history_segment` label not in the form `k) $low - $high` or `k) $low +` | all rows (N = 64,000) | 0 | 0.00% | pass |
| C5a | `mens` = 1 and `womens` = 1 (count, not a violation of any stated rule) | all rows (N = 64,000) | 6,448 | 10.07% | count |
| C5b | `mens` = 0 and `womens` = 0 (count, not a violation of any stated rule) | all rows (N = 64,000) | 0 | 0.00% | count |
| C6-recency | `recency` outside allowed values (integer, ≤ 12 (README: last purchase within the previous twelve months)) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-history_segment | `history_segment` outside allowed values (7 labels numbered 1–7, `1) $0 - $100` … `7) $1,000 +`) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-history | `history` outside allowed values (decimal USD, > 0 (inferred: README says these customers bought in the past year)) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-mens | `mens` outside allowed values (0 or 1) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-womens | `womens` outside allowed values (0 or 1) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-newbie | `newbie` outside allowed values (0 or 1) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-visit | `visit` outside allowed values (0 or 1) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-conversion | `conversion` outside allowed values (0 or 1) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-zip_code | `zip_code` outside allowed values (`Urban`, `Surburban`, `Rural`) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-channel | `channel` outside allowed values (`Phone`, `Web`, `Multichannel`) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-segment | `segment` outside allowed values (`Mens E-Mail`, `Womens E-Mail`, `No E-Mail`) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C6-spend | `spend` outside allowed values (decimal USD, ≥ 0, 0 if no purchase (≥ 0 inferred)) | all rows (N = 64,000) | 0 | 0.00% | pass |
| C8 | `zip_code` value contains a digit | all rows (N = 64,000) | 0 | 0.00% | pass |

Checks failed: 0 of 19.

## C1. Customers per arm (`segment`)

| Arm | Rows | Share of all rows |
|---|---|---|
| Mens E-Mail | 21,307 | 33.29% |
| Womens E-Mail | 21,387 | 33.42% |
| No E-Mail | 21,306 | 33.29% |
| Total | 64,000 | 100.00% |

## C4. `history_segment` bands parsed from the labels

| Band | Label | Lower | Upper | Rows | history min | history max |
|---|---|---|---|---|---|---|
| 1 | `1) $0 - $100` | 0.00 | 100.00 | 22,970 | 29.99 | 99.99 |
| 2 | `2) $100 - $200` | 100.00 | 200.00 | 14,254 | 100.00 | 199.98 |
| 3 | `3) $200 - $350` | 200.00 | 350.00 | 12,289 | 200.00 | 349.96 |
| 4 | `4) $350 - $500` | 350.00 | 500.00 | 6,409 | 350.01 | 499.95 |
| 5 | `5) $500 - $750` | 500.00 | 750.00 | 4,911 | 500.00 | 749.79 |
| 6 | `6) $750 - $1,000` | 750.00 | 1,000.00 | 1,859 | 750.01 | 999.75 |
| 7 | `7) $1,000 +` | 1,000.00 | none | 1,308 | 1,000.15 | 3,345.93 |

- Labels numbered 1..7 in order: True. Each band's upper edge equals the next band's lower edge: True. Unparsed labels: 0.
- The labels share their edges (e.g. $100 ends band 1 and starts band 2), so they do not say which band an edge value belongs to. Main rule: lower ≤ history < upper. Rows exactly on an edge:

| history (USD) | Label carried | Fits main rule | Rows |
|---|---|---|---|
| 100.00 | `2) $100 - $200` | yes | 2 |
| 200.00 | `3) $200 - $350` | yes | 2 |
| 500.00 | `5) $500 - $750` | yes | 1 |

## C6. Allowed values per column

| Column | Allowed (README) | Source | Missing cells | Rows outside | Observed |
|---|---|---|---|---|---|
| `recency` | integer, ≤ 12 (README: last purchase within the previous twelve months) | README l.7, l.13 | 0 | 0 | min 1, max 12; values < 1: 0 |
| `history_segment` | 7 labels numbered 1–7, `1) $0 - $100` … `7) $1,000 +` | README l.14 | 0 | 0 | 7 distinct labels; numbered 1..7 in order: True; edges contiguous: True |
| `history` | decimal USD, > 0 (inferred: README says these customers bought in the past year) | README l.7, l.15 | 0 | 0 | min 29.99, max 3345.93 |
| `mens` | 0 or 1 | README l.16 | 0 | 0 |  |
| `womens` | 0 or 1 | README l.17 | 0 | 0 |  |
| `newbie` | 0 or 1 | README l.19 | 0 | 0 |  |
| `visit` | 0 or 1 | README l.22 | 0 | 0 |  |
| `conversion` | 0 or 1 | README l.23 | 0 | 0 |  |
| `zip_code` | `Urban`, `Surburban`, `Rural` | README l.18 | 0 | 0 | 3 distinct values |
| `channel` | `Phone`, `Web`, `Multichannel` | README l.20 | 0 | 0 | 3 distinct values |
| `segment` | `Mens E-Mail`, `Womens E-Mail`, `No E-Mail` | README l.21 | 0 | 0 |  |
| `spend` | decimal USD, ≥ 0, 0 if no purchase (≥ 0 inferred) | README l.24 | 0 | 0 | min 0.00, max 499.00 |

## C7. `segment` × `mens` and `segment` × `womens` (rows)

If `mens`/`womens` were the treatment, each arm would hold a single value of the flag.

| Arm | mens = 0 | mens = 1 | share mens = 1 |
|---|---|---|---|
| Mens E-Mail | 9,568 | 11,739 | 55.09% |
| Womens E-Mail | 9,647 | 11,740 | 54.89% |
| No E-Mail | 9,519 | 11,787 | 55.32% |

| Arm | womens = 0 | womens = 1 | share womens = 1 |
|---|---|---|---|
| Mens E-Mail | 9,558 | 11,749 | 55.14% |
| Womens E-Mail | 9,622 | 11,765 | 55.01% |
| No E-Mail | 9,638 | 11,668 | 54.76% |

## C8. `zip_code`

- Distinct values: 3. Values containing a digit: 0 rows.
