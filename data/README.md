# Data: email_test.csv

One row = one customer. 64,000 rows expected. There is no customer ID column.

## Experiment

Customers who had last purchased within the previous twelve months were randomly assigned, in equal thirds, to one of three arms (column `segment`). Outcomes were tracked for the two weeks after the e-mail was sent.

## Unit and timing [added]

- One row: one customer (R3). Unit identifier: none; there is no ID column (R3).
- Covariates: measured before assignment (R28). The date that "past year", "last purchase" and "past twelve months" count back from: **not stated**.
- Treatment: assignment to an arm (R7). Gap between assignment and sending the e-mail: **not stated**. Calendar dates of assignment or sending: **not stated**.
- Outcomes: the two weeks after the e-mail was sent (R7, R22–R24; P5). When those two weeks start for No E-Mail customers, who were sent nothing: **not stated**.
- Whether two identical rows are two customers or one customer recorded twice: **not stated**.

## Columns

Source key: `Rn` = line n of this README before this edit (commit 8bddf0e); `Pn` = line n of plan.md; `Cx` = check Cx in `results/data_dictionary_checks.md` (made by `src/09_data_dictionary_checks.py`); `inferred` = my reading, not stated anywhere; `role words mine` = R28–R30 group the columns, the role wording is mine. Missing codes: the README documents none (R34); the column gives what the check found. The header "Values" became "Allowed values" [changed].

| Column | Meaning | Type | Units | Allowed values | Missing codes | Role |
|---|---|---|---|---|---|---|
| recency | Months since last purchase | integer [added] R13 | months | integer; ≤ 12 [added] R7; min 1, max 12 found [added] C6 | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| history_segment | Past-year spend, banded; pre-treatment [changed] R28 | text label [added] R14 | dollar bands | text labels from `1) $0 - $100` to `7) $1,000 +`; some labels contain commas inside quotes; 7 labels numbered 1–7, each band's upper edge = next band's lower edge [added] C4 | none found [added] C6 | derived from another column (history) [added] C4 |
| history | Past-year spend | decimal [added] R15 | US dollars | decimal; > 0 [added] inferred from R7; checked C6 | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| mens | Bought men's merchandise in the past year | integer 0/1 [added] R16 | none [added] | 1 = yes, 0 = no | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| womens | Bought women's merchandise in the past year | integer 0/1 [added] R17 | none [added] | 1 = yes, 0 = no | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| zip_code | Type of area the customer lives in | text category [added] R18 | none [added] | `Urban`, `Surburban` (spelled this way in the data), `Rural` | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| newbie | New customer in the past twelve months | integer 0/1 [added] R19 | none [added] | 1 = yes, 0 = no | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| channel | Channels the customer bought from in the past year | text category [added] R20 | none [added] | `Phone`, `Web`, `Multichannel` | none found [added] C6 | pre-treatment covariate [added] R28, role words mine |
| segment | E-mail the customer was randomly assigned | text category [added] R21 | none [added] | `Mens E-Mail`, `Womens E-Mail`, `No E-Mail` | none found [added] C6 | treatment assignment [added] R29, role words mine |
| visit | Visited the website in the two weeks after the e-mail | integer 0/1 [added] R22 | none [added] | 1 = yes, 0 = no | none found [added] C6 | outcome [added] R30, role words mine |
| conversion | Bought something in the two weeks after the e-mail | integer 0/1 [added] R23 | none [added] | 1 = yes, 0 = no | none found [added] C6 | outcome [added] R30, role words mine |
| spend | Amount spent in the two weeks after the e-mail | decimal [added] R24 | US dollars | decimal, 0 if no purchase; ≥ 0 [added] inferred from R24; checked C6 | none found [added] C6 | outcome [added] R30, role words mine |

No column is a unit identifier (R3).

## Baseline, treatment, outcomes

- Baseline (measured before assignment): recency, history_segment, history, mens, womens, zip_code, newbie, channel
- Treatment: segment
- Outcomes (measured after assignment): visit, conversion, spend
- [added] history_segment is baseline but is not a separate measurement: it is the band of history (C4).

## Do not confuse [added]

- **segment vs mens / womens.** `segment` is the e-mail the customer was assigned (R21); `mens` and `womens` record what the customer bought in the past year (R16–R17). Each arm holds customers with `mens` = 0 and with `mens` = 1, and likewise for `womens` (C7), so the flags are not the treatment. They are not mutually exclusive: 6,448 rows have both = 1 (C5a). No row has both = 0 (C5b), so in this file `mens` = 0 implies `womens` = 1 and vice versa; the README states no such rule.
- **history vs history_segment.** `history` is past-year spend in dollars; `history_segment` is its band. Every row's `history` lies in its band under lower ≤ history < upper (C4: 0 rows outside). The labels share their edges; 5 rows sit exactly on an edge and all carry the band that starts there (C4-edge).
- **zip_code.** An area type with 3 values, not a postal code: no value contains a digit (C8). Note the spelling `Surburban`.
- **history vs spend.** Both in dollars. `history` is past-year spend before assignment (R15, R28); `spend` is spend in the two weeks after the e-mail (R24, R30).
- **recency vs newbie.** `recency` counts months since the last purchase; `newbie` marks a customer who is new in the past twelve months (R13, R19). `newbie` = 1 occurs at every recency value 1–12 (results/data_report.md §7, `src/01_data_report.py`).
- **channel.** Where the customer bought in the past year (R20), not how the e-mail was delivered.
- **visit, conversion, spend.** Nested: every `conversion` = 1 row has `visit` = 1 (C2), and `spend` > 0 exactly when `conversion` = 1 (C3a, C3b).

## Known issues [added]

- Failed checks: none of the 19 in `results/data_dictionary_checks.md` (`src/09_data_dictionary_checks.py`).
- From `results/data_report.md` (`src/01_data_report.py`). Nothing has been dropped, deduplicated or recoded because of them:
  - 6,562 rows are exact duplicates of an earlier row on all 12 columns (§7).
  - 7,947 rows have `history` = 29.99 (§3).
  - 12 rows have `spend` = 499.00, its maximum (§3).
  - Arm sizes are 21,307 Mens E-Mail, 21,387 Womens E-Mail and 21,306 No E-Mail (§6; also C1), not exactly equal thirds (R7).
  - 5 rows have `history` exactly on a band edge (§7; also C4-edge).

## Not documented

No missing-value codes are documented. Check the data before assuming there are none. [added] Checked: no empty cells or common NA tokens in any column (C6).
