# Data report: email_test.csv

- Made by: `src/01_data_report.py` (model `claude-opus-5-5`), run on 2026-11-05
- Input: `data/derived/email_test.csv` (copy of `data/raw/email_test.csv` made by `src/00_deidentify.py`; no columns dropped)
- Scope: description only. **No outcome is compared between arms in this report.** Outcomes are summarised for all customers pooled.
- No rows were dropped or changed. Odd rows are counted below, not removed.

## 1. Shape

| Item | Value |
|---|---|
| Rows (parsed) | 64,000 |
| Columns | 12 |
| Rows expected by README | 64,000 |
| Lines in raw file (incl. header) | 64,001 |
| Lines in derived file (incl. header) | 64,001 |
| Raw lines − 1 − parsed rows (0 = quoting parsed cleanly) | 0 |

## 2. Columns: type and missing values

Missing = empty / whitespace-only cell or a common NA token ('-', '.', '?', 'N/A', 'NA', 'NULL', 'NaN', 'None', 'nan', 'null'). Parse failures = non-missing cells that are not numbers (numeric and 0/1 columns only).

| Column | README type | pandas dtype (default read) | Missing | Parse failures | Distinct values |
|---|---|---|---|---|---|
| `recency` | integer (months) | int64 | 0 | 0 | 12 |
| `history_segment` | text band | str | 0 | 0 | 7 |
| `history` | decimal (USD) | float64 | 0 | 0 | 34,833 |
| `mens` | 0/1 | int64 | 0 | 0 | 2 |
| `womens` | 0/1 | int64 | 0 | 0 | 2 |
| `zip_code` | category | str | 0 | 0 | 3 |
| `newbie` | 0/1 | int64 | 0 | 0 | 2 |
| `channel` | category | str | 0 | 0 | 3 |
| `segment` | category (treatment) | str | 0 | 0 | 3 |
| `visit` | 0/1 (outcome) | int64 | 0 | 0 | 2 |
| `conversion` | 0/1 (outcome) | int64 | 0 | 0 | 2 |
| `spend` | decimal USD (outcome) | float64 | 0 | 0 | 429 |

## 3. Numeric columns

| Column | N | Min | Q1 | Median | Mean | Q3 | Max | = 0 | < 0 |
|---|---|---|---|---|---|---|---|---|---|
| `recency` | 64,000 | 1.00 | 2.00 | 6.00 | 5.76 | 9.00 | 12.00 | 0 | 0 |
| `history` | 64,000 | 29.99 | 64.66 | 158.11 | 242.09 | 325.66 | 3,345.93 | 0 | 0 |
| `spend` | 64,000 | 0.00 | 0.00 | 0.00 | 1.05 | 0.00 | 499.00 | 63,422 | 0 |

- `recency` values that are not whole numbers: 0
- `history` values with more than 2 decimal places (unusual for dollars): 0
- `spend` values with more than 2 decimal places (unusual for dollars): 0
- `history` rows equal to its maximum (3,345.93): 1 (many rows at the max can mean top-coding)
- `spend` rows equal to its maximum (499.00): 12 (many rows at the max can mean top-coding)
- `spend` > 0 rows equal to its maximum, as a share of rows with spend > 0: 2.08%

### Most frequent `history` values

Shown because exact duplicate rows (section 7) need repeated `history` values.

| history (USD) | Customers |
|---|---|
| 29.99 | 7,947 |
| 81.20 | 9 |
| 53.79 | 9 |
| 35.40 | 8 |
| 72.97 | 8 |

- Rows that share all 12 values with at least one other row: 7,634; of these, `history` = 29.99: 7,570

### `recency` counts

| recency (months) | Customers | Share |
|---|---|---|
| 1 | 8,952 | 13.99% |
| 2 | 7,537 | 11.78% |
| 3 | 5,904 | 9.22% |
| 4 | 5,077 | 7.93% |
| 5 | 4,510 | 7.05% |
| 6 | 4,605 | 7.20% |
| 7 | 4,078 | 6.37% |
| 8 | 3,495 | 5.46% |
| 9 | 6,441 | 10.06% |
| 10 | 7,565 | 11.82% |
| 11 | 3,504 | 5.47% |
| 12 | 2,332 | 3.64% |

## 4. 0/1 columns

| Column | = 0 | = 1 | Share = 1 | Other values | Missing / unparsed |
|---|---|---|---|---|---|
| `mens` | 28,734 | 35,266 | 55.10% | 0 | 0 |
| `womens` | 28,818 | 35,182 | 54.97% | 0 | 0 |
| `newbie` | 31,856 | 32,144 | 50.23% | 0 | 0 |
| `visit` | 54,606 | 9,394 | 14.68% | 0 | 0 |
| `conversion` | 63,422 | 578 | 0.90% | 0 | 0 |

`visit` and `conversion` are outcomes: pooled over all arms here.

## 5. Categorical columns

### `history_segment`

| Category | Customers | Share |
|---|---|---|
| `1) $0 - $100` | 22,970 | 35.89% |
| `2) $100 - $200` | 14,254 | 22.27% |
| `3) $200 - $350` | 12,289 | 19.20% |
| `4) $350 - $500` | 6,409 | 10.01% |
| `5) $500 - $750` | 4,911 | 7.67% |
| `6) $750 - $1,000` | 1,859 | 2.90% |
| `7) $1,000 +` | 1,308 | 2.04% |

Total: 64,000

### `zip_code`

| Category | Customers | Share |
|---|---|---|
| `Rural` | 9,563 | 14.94% |
| `Surburban` | 28,776 | 44.96% |
| `Urban` | 25,661 | 40.10% |

Total: 64,000

### `channel`

| Category | Customers | Share |
|---|---|---|
| `Multichannel` | 7,762 | 12.13% |
| `Phone` | 28,021 | 43.78% |
| `Web` | 28,217 | 44.09% |

Total: 64,000

### `segment`

| Category | Customers | Share |
|---|---|---|
| `Mens E-Mail` | 21,307 | 33.29% |
| `No E-Mail` | 21,306 | 33.29% |
| `Womens E-Mail` | 21,387 | 33.42% |

Total: 64,000

### Category checks

- None: all labels match README.
- `zip_code` spelling: README warns that `Surburban` is spelled this way. `Surburban` cells: 28,776; `Suburban` cells: 0.

## 6. Customers per arm (`segment`)

Counts only. README says arms were assigned in equal thirds. No test is run here; balance checks come later in plan.md.

| Arm | Customers | Share | Expected (N/3) | Difference |
|---|---|---|---|---|
| Mens E-Mail | 21,307 | 33.29% | 21,333.3 | -26.3 |
| No E-Mail | 21,306 | 33.29% | 21,333.3 | -27.3 |
| Womens E-Mail | 21,387 | 33.42% | 21,333.3 | 53.7 |

Sum over arms: 64,000 (should equal 64,000).

## 7. Checks against README and internal logic

Each line is a count of rows. Nothing was dropped. Outcome checks are on the pooled sample (not by arm).

| Check | Rows |
|---|---|
| Rows ≠ 64,000 expected | no |
| `recency` outside 1–12 months (README: last purchase within 12 months) | 0 |
| `history` ≤ 0 (README: these customers bought in the past year) | 0 |
| `history` outside its `history_segment` band (bounds inclusive) | 0 |
| … of which below the band's lower bound | 0 |
| … of which above the band's upper bound | 0 |
| `history` exactly on a band bound (band assignment ambiguous at edges) | 5 |
| `mens` = 0 and `womens` = 0 (bought neither in past year) | 0 |
| `mens` = 1 and `womens` = 1 | 6,448 |
| `conversion` = 1 and `visit` = 0 (bought without a recorded visit) | 0 |
| `spend` > 0 and `conversion` = 0 | 0 |
| `conversion` = 1 and `spend` = 0 | 0 |
| Exact duplicate rows (all 12 columns equal an earlier row) | 6,562 |

### `mens` × `womens`

|  | womens = 0 | womens = 1 |
|---|---|---|
| mens = 0 | 0 | 28,734 |
| mens = 1 | 28,818 | 6,448 |

### `newbie` × `recency`

README does not say how `newbie` relates to `recency`; shown for inspection only.

| recency | newbie = 0 | newbie = 1 |
|---|---|---|
| 1 | 3,991 | 4,961 |
| 2 | 3,524 | 4,013 |
| 3 | 2,842 | 3,062 |
| 4 | 2,495 | 2,582 |
| 5 | 2,300 | 2,210 |
| 6 | 2,399 | 2,206 |
| 7 | 2,117 | 1,961 |
| 8 | 1,805 | 1,690 |
| 9 | 3,362 | 3,079 |
| 10 | 3,970 | 3,595 |
| 11 | 1,810 | 1,694 |
| 12 | 1,241 | 1,091 |

### `history_segment` bands vs `history`

| Band | Label lower | Label upper | Customers | history min | history max |
|---|---|---|---|---|---|
| `1) $0 - $100` | 0.00 | 100.00 | 22,970 | 29.99 | 99.99 |
| `2) $100 - $200` | 100.00 | 200.00 | 14,254 | 100.00 | 199.98 |
| `3) $200 - $350` | 200.00 | 350.00 | 12,289 | 200.00 | 349.96 |
| `4) $350 - $500` | 350.00 | 500.00 | 6,409 | 350.01 | 499.95 |
| `5) $500 - $750` | 500.00 | 750.00 | 4,911 | 500.00 | 749.79 |
| `6) $750 - $1,000` | 750.00 | 1,000.00 | 1,859 | 750.01 | 999.75 |
| `7) $1,000 +` | 1,000.00 | ∞ | 1,308 | 1,000.15 | 3,345.93 |

## 8. Outcomes, all customers pooled

Pooled over the three arms. **Not** a comparison between arms.

| Outcome | Sample | N | Value |
|---|---|---|---|
| `visit`: share = 1 | all customers | 64,000 | 14.68% |
| `conversion`: share = 1 | all customers | 64,000 | 0.90% |
| `spend`: mean per customer (USD, zeros included) | all customers | 64,000 | 1.05 |
| `spend`: customers with spend > 0 | all customers | 64,000 | 578 |
| `spend`: min / median / max (USD) | only customers with spend > 0 | 578 | 29.99 / 80.80 / 499.00 |
| `spend`: 99th percentile (USD) | only customers with spend > 0 | 578 | 499.00 |

Among all customers the spend quartiles are in section 3 (N = 64,000); the min / median / max / 99th percentile rows above use only the 578 customers with spend > 0.
