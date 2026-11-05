# Data: email_test.csv

One row = one customer. 64,000 rows expected. There is no customer ID column.

## Experiment

Customers who had last purchased within the previous twelve months were randomly assigned, in equal thirds, to one of three arms (column `segment`). Outcomes were tracked for the two weeks after the e-mail was sent.

## Columns

| Column | Meaning | Values | Units |
|---|---|---|---|
| recency | Months since last purchase | integer | months |
| history_segment | Past-year spend, banded | text labels from `1) $0 - $100` to `7) $1,000 +`; some labels contain commas inside quotes | dollar bands |
| history | Past-year spend | decimal | US dollars |
| mens | Bought men's merchandise in the past year | 1 = yes, 0 = no | |
| womens | Bought women's merchandise in the past year | 1 = yes, 0 = no | |
| zip_code | Type of area the customer lives in | `Urban`, `Surburban` (spelled this way in the data), `Rural` | |
| newbie | New customer in the past twelve months | 1 = yes, 0 = no | |
| channel | Channels the customer bought from in the past year | `Phone`, `Web`, `Multichannel` | |
| segment | E-mail the customer was randomly assigned | `Mens E-Mail`, `Womens E-Mail`, `No E-Mail` | |
| visit | Visited the website in the two weeks after the e-mail | 1 = yes, 0 = no | |
| conversion | Bought something in the two weeks after the e-mail | 1 = yes, 0 = no | |
| spend | Amount spent in the two weeks after the e-mail | decimal, 0 if no purchase | US dollars |

## Baseline, treatment, outcomes

- Baseline (measured before assignment): recency, history_segment, history, mens, womens, zip_code, newbie, channel
- Treatment: segment
- Outcomes (measured after assignment): visit, conversion, spend

## Not documented

No missing-value codes are documented. Check the data before assuming there are none.
