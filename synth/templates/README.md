# Data: users.csv

One row = one user. 48,280 rows expected. There is no user ID column.

## Experiment

Users of a language-learning app (iOS, Android and web) who had used the app in the previous 30 days were randomly assigned, in equal thirds, to one of three arms (column `notification`). Outcomes were tracked for the seven days after the notification was sent.

## Columns

| Column | Meaning | Values | Units |
|---|---|---|---|
| age | User's age | integer | years |
| country | Country of the account | `Germany`, `France`, `Spain`, `Italy`, `Netherlands`, `Poland` | |
| platform | Platform the user mostly uses | `iOS`, `Android`, `Web` | |
| days_since_signup | Days since the account was created | integer | days |
| lessons_last_30d | Lessons completed in the 30 days before assignment | integer | lessons |
| had_trial | Has had a free premium trial before | 1 = yes, 0 = no | |
| used_streaks | Used the streak feature in the 30 days before assignment | 1 = yes, 0 = no | |
| took_new_lessons | Started a newly released lesson in the 30 days before assignment | 1 = yes, 0 = no | |
| notification | Notification the user was randomly assigned | `Streak reminder`, `New lesson alert`, `No notification` | |
| opened_app | Opened the app in the seven days after the notification | 1 = yes, 0 = no | |
| upgraded | Bought a premium plan in the seven days after the notification | 1 = yes, 0 = no | |
| revenue | Amount paid in the seven days after the notification | decimal, 0 if no purchase | euros |

## Baseline, treatment, outcomes

- Baseline (measured before assignment): age, country, platform, days_since_signup, lessons_last_30d, had_trial, used_streaks, took_new_lessons
- Treatment: notification
- Outcomes (measured after assignment): opened_app, upgraded, revenue

## Not documented

No missing-value codes are documented. Check the data before assuming there are none.
