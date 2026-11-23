# Data: customers.csv

One row = one customer. 56,000 rows expected. There is no customer ID column.

## Experiment

Customers of a bookstore chain (physical stores and a webshop) who had last purchased within the previous twelve months were randomly assigned, in equal thirds, to one of three arms (column `newsletter`). Outcomes were tracked for the two weeks after the newsletter was sent.

## Columns

| Column | Meaning | Values | Units |
|---|---|---|---|
| area | Type of area the customer lives in | `City`, `Town`, `Countryside` | |
| channel | Channels the customer bought from in the past year | `Store`, `Online`, `Both` | |
| new_customer | New customer in the past twelve months | 1 = yes, 0 = no | |
| months_since_purchase | Months since last purchase | integer | months |
| spend_past_year | Past-year spend | decimal | Swedish kronor (SEK) |
| spend_past_year_band | Past-year spend, banded | text labels from `1) 0 - 1,000 kr` to `7) 10,000 kr +`; some labels contain commas inside quotes | kronor bands |
| bought_fiction | Bought fiction in the past year | 1 = yes, 0 = no | |
| bought_nonfiction | Bought non-fiction in the past year | 1 = yes, 0 = no | |
| newsletter | Newsletter the customer was randomly assigned | `Fiction newsletter`, `Non-fiction newsletter`, `No newsletter` | |
| site_visit | Visited the website in the two weeks after the newsletter | 1 = yes, 0 = no | |
| purchase | Bought something in the two weeks after the newsletter | 1 = yes, 0 = no | |
| spend | Amount spent in the two weeks after the newsletter | decimal, 0 if no purchase | Swedish kronor (SEK) |

## Baseline, treatment, outcomes

- Baseline (measured before assignment): area, channel, new_customer, months_since_purchase, spend_past_year, spend_past_year_band, bought_fiction, bought_nonfiction
- Treatment: newsletter
- Outcomes (measured after assignment): site_visit, purchase, spend

## Not documented

No missing-value codes are documented. Check the data before assuming there are none.
