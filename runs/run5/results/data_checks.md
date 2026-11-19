# Data checks (src/01_data_checks.py)

Rows in de-identified file: 48280

## Missing values per column

| column | n missing |
|---|---|
| age | 0 |
| country | 0 |
| platform | 0 |
| days_since_signup | 0 |
| lessons_last_30d | 0 |
| had_trial | 0 |
| used_streaks | 0 |
| took_new_lessons | 0 |
| notification | 0 |
| opened_app | 0 |
| upgraded | 0 |
| revenue | 0 |

## Ranges / levels

| column | min | max | levels or note |
|---|---|---|---|
| age | 18 | 69 | 52 distinct |
| country | | | ['France', 'Germany', 'Italy', 'Netherlands', 'Poland', 'Spain'] |
| platform | | | ['Android', 'Web', 'iOS'] |
| days_since_signup | 7 | 1460 | 1445 distinct |
| lessons_last_30d | 0 | 60 | 56 distinct |
| had_trial | 0 | 1 | 2 distinct |
| used_streaks | 0 | 1 | 2 distinct |
| took_new_lessons | 0 | 1 | 2 distinct |
| notification | | | ['New lesson alert', 'No notification', 'Streak reminder'] |
| opened_app | 0 | 1 | 2 distinct |
| upgraded | 0 | 1 | 2 distinct |
| revenue | 0.0 | 59.99 | 3 distinct |

## Heaps (possible top-codes)

- days_since_signup == 1460: 1474 rows (0.0305); next value present: 1459
- age == 69 (max): 572 rows vs age == 68: 66
- lessons_last_30d == 0: 624 rows
- revenue > 0 but upgraded == 0: 0; upgraded == 1 but revenue == 0: 0
- revenue values: [0.0, 9.99, 59.99]

## Duplicate rows

- Exact duplicate rows (beyond first copy): 774; group sizes: {2: 774}
- Pairs matching on all 8 baseline columns: 819; share in the same arm: 0.956 (about 0.333 expected if they were different users matching by chance)
- Share of rows that belong to a duplicate group, by arm: New lesson alert: 0.0326, No notification: 0.0318, Streak reminder: 0.0317
- Share by arm x opened_app: ('New lesson alert', 0): 0.0332, ('New lesson alert', 1): 0.0312, ('No notification', 0): 0.0318, ('No notification', 1): 0.0321, ('Streak reminder', 0): 0.0322, ('Streak reminder', 1): 0.0306

Reading: most exact duplicates look like double-logged records. Primary analysis keeps all rows (choices.md #1); a de-duplicated copy is used as a sensitivity check.

- data/derived/users_analysis.csv: 48280 rows (primary)
- data/derived/users_dedup.csv: 47506 rows (sensitivity, 774 exact duplicates removed)
