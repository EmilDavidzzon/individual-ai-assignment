# Data checks (src/01_data_checks.py)

Input: data/derived/email_deid.csv, N = 64000 rows.

## Types and missing values

| column | dtype | n missing | n empty string |
|---|---|---|---|
| recency | int64 | 0 | 0 |
| history_segment | str | 0 | 0 |
| history | float64 | 0 | 0 |
| mens | int64 | 0 | 0 |
| womens | int64 | 0 | 0 |
| zip_code | str | 0 | 0 |
| newbie | int64 | 0 | 0 |
| channel | str | 0 | 0 |
| segment | str | 0 | 0 |
| visit | int64 | 0 | 0 |
| conversion | int64 | 0 | 0 |
| spend | float64 | 0 | 0 |

## Allowed value sets (counts per value)

- **mens**: `0` = 28734; `1` = 35266
- **womens**: `0` = 28818; `1` = 35182
- **newbie**: `0` = 31856; `1` = 32144
- **visit**: `0` = 54606; `1` = 9394
- **conversion**: `0` = 63422; `1` = 578
- **segment**: `Mens E-Mail` = 21307; `No E-Mail` = 21306; `Womens E-Mail` = 21387
- **zip_code**: `Rural` = 9563; `Surburban` = 28776; `Urban` = 25661
- **channel**: `Multichannel` = 7762; `Phone` = 28021; `Web` = 28217
- **history_segment**: `1) $0 - $100` = 22970; `2) $100 - $200` = 14254; `3) $200 - $350` = 12289; `4) $350 - $500` = 6409; `5) $500 - $750` = 4911; `6) $750 - $1,000` = 1859; `7) $1,000 +` = 1308

Non-0/1 values in binary columns: {'mens': 0, 'womens': 0, 'newbie': 0, 'visit': 0, 'conversion': 0}
Unexpected values in segment: none
Unexpected values in zip_code: none
Unexpected values in channel: none

## Numeric ranges

| column | min | p50 | p99 | max | n < 0 |
|---|---|---|---|---|---|
| recency | 1.00 | 6.00 | 12.00 | 12.00 | 0 |
| history | 29.99 | 158.11 | 1218.66 | 3345.93 | 0 |
| spend | 0.00 | 0.00 | 0.00 | 499.00 | 0 |

recency non-integer values: 0; recency outside 1-12: 0

## Logical consistency

- spend > 0 but conversion = 0: 0
- conversion = 1 but spend = 0: 0
- conversion = 1 but visit = 0: 0
- mens = 0 and womens = 0: 0
- mens = 1 and womens = 1: 6448
- history_segment labels not in the expected 7 bands: none
- history outside its history_segment band (0.01 tolerance at edges): 0

## Duplicates

Fully duplicated rows (beyond the first of each group): 6562; rows in any duplicate group: 7634.
Share of rows in duplicate groups with history = 29.99 (the minimum): 0.992; customers with history = 29.99 overall: 7947.
Duplicated rows by arm: Mens E-Mail = 2124; No E-Mail = 2225; Womens E-Mail = 2213
Duplicates come from a floor value of history plus coarse columns. With no customer ID, identical rows can be distinct customers, so duplicates are kept.

## Analysis dataset

Drop rows with missing segment or visit: before 64000, after 64000.
Saved data/derived/analysis.csv with 64000 rows; added `arm` and `hist_band` (band number 1-7 from history_segment).
