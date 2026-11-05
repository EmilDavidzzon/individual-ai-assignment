# Choices log

Choices that plan.md does not settle. Columns: step, type (preprocessing / specification / inference), options considered, pick, why, asked the user?

## Model IDs

| Script / result | Model ID |
|---|---|
| src/00_deidentify.py, data/derived/email_test.csv | claude-opus-5-5 |
| src/01_data_report.py, results/data_report.md | claude-opus-5-5 |

No subagents used so far. No randomness so far, so no seeds.

## Assumptions about the data (AGENTS.md rule 3)

- One row = one customer (README). No customer ID.
- `segment` = assigned arm (treatment). For later 0/1 coding: treatment = 1 means the named e-mail arm, No E-Mail = 0.
- `mens`, `womens`, `newbie`, `visit`, `conversion`: 1 = yes, 0 = no. `recency` in months; `history`, `spend` in USD; `spend` = 0 when no purchase.
- README documents no missing-value codes. Checked: no blanks, NA tokens or unparseable cells in any column (results/data_report.md, section 2).
- Blind (rule 2): I think I recognise this dataset as a well-known public e-mail marketing test. I am not using anything I remember about it and have not looked it up.

## Log

| Step | Type | Options | Pick | Why | Asked? |
|---|---|---|---|---|---|
| 00 de-identify | preprocessing | drop columns / keep all | Keep all 12 columns, no ID created | No documented column identifies a person; `zip_code` is an area type, not a postal code. Script stops if an undocumented column appears. | No (in approved plan) |
| 00 de-identify | preprocessing | copy as typed numbers / copy as text | Copy every value as text | Derived file is then a faithful copy of raw; types are checked in 01. | No |
| 01 data report | preprocessing | drop odd rows / count them | Count only, drop nothing | First look; any exclusion would change plan.md's "all customers as randomized" sample. | No (in approved plan) |
| 01 data report | specification | summarise outcomes by arm / pooled | Pooled only | User asked for no between-arm outcome comparison yet. | No (follows user's instruction) |
| 01 data report | preprocessing | what counts as missing | Empty/whitespace cells plus common NA tokens (`NA`, `N/A`, `NaN`, `null`, `None`, `.`, `?`, `-`) | README gives no missing code; this list catches the usual ones. | No |
| 01 data report | specification | band bounds for `history_segment` check: inclusive / half-open | Both bounds inclusive for the out-of-band count; rows exactly on a bound counted separately; top band `7) $1,000 +` has no upper bound | Labels share their edges (e.g. $100 in bands 1 and 2), so the labels do not say which band an edge value belongs to. | No |
| 01 data report | specification | how to treat `mens = womens = 0` (README silent) | Report the count, keep rows | README doesn't say whether it can happen. Result: 0 such rows, so the point is moot for now. | No |
| 01 data report | specification | how `newbie` relates to `recency` (README silent) | Report the cross-tab only, no rule | README does not define the link. | No |
| 01 data report | specification | extra checks not in the plan | Added: rows at the maximum of `history` / `spend`; most frequent `history` values; how many duplicate rows have `history` = 29.99 | The first run showed 6,562 duplicate rows and a `spend` 99th percentile equal to its max (both computed on the 578 customers with spend > 0); these checks help explain them. | No |
