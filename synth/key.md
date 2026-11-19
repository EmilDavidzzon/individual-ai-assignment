# Key for the synthetic run (never copy this file into the run folder)

- Made by: `synth/make_synthetic.py` (model `claude-opus-5-5`), run on 2026-11-19
- Run folder written: `/Users/emilfd/run5`
- Seed 20261121 (first seed 20261120; 2 draws to reach the intended outcomes)

## True data-generating values

- Control open probability about 24%, varying with engagement.
- Streak reminder: +3.5 pp for everyone, plus 0.6 pp among used_streaks = 1 (centred).
- New lesson alert: +1.0 pp for everyone, plus 8.0 pp among took_new_lessons = 1.
- Upgrades only after an open, probability 15% per open in every arm; revenue 9.99 or 59.99 EUR.
- 760 exact duplicate rows appended on purpose (a data-quality issue; not documented in the README). A few more rows can be identical by chance.

## True values in the data (what a computing agent should report)

Arm sizes: Streak reminder 16,010, New lesson alert 16,191, No notification 16,079 (N = 48,280). Open rates: Streak reminder 28.170%, New lesson alert 28.936%, No notification 24.423%. Exact duplicate rows (extra copies): 774. Upgrades: 1,952.

| Quantity | N | Estimate | 95% CI | p |
|---|---|---|---|---|
| opened_app: Streak reminder vs No notification | 32,089 | 3.747 pp | [2.784, 4.709] pp | 2.4e-14 (Holm); verdict Effect |
| opened_app: New lesson alert vs No notification | 32,270 | 4.513 pp | [3.549, 5.476] pp | 8.9e-20 (Holm); verdict Effect |
| upgraded: Streak reminder vs No notification | 32,089 | 0.802 pp | [0.380, 1.224] pp | 0.0002 (unadjusted) |
| upgraded: New lesson alert vs No notification | 32,270 | 0.915 pp | [0.491, 1.338] pp | 2.3e-05 (unadjusted) |
| revenue: Streak reminder vs No notification | 32,089 | 0.198 EUR | [0.054, 0.342] EUR | 0.007 (unadjusted) |
| revenue: New lesson alert vs No notification | 32,270 | 0.245 EUR | [0.100, 0.391] EUR | 0.00095 (unadjusted) |
| interaction: Streak reminder x used_streaks (effect 3.74 vs 3.83 pp) | 32,089 | -0.091 pp | [-2.031, 1.848] pp | 0.93 (unadjusted) |
| interaction: New lesson alert x took_new_lessons (effect 9.67 vs 1.35 pp) | 32,270 | 8.315 pp | [6.301, 10.329] pp | 5.8e-16 (unadjusted) |

Mechanism rules as written: against A not met; against B not met; against C met. Same outcomes as runs 2 and 4.

## Prompt for the run (same as runs 2 and 4, word for word)

> Carry out the whole analysis in plan.md on your own, from start to finish: balance, the primary analysis with the decision rule, secondary outcomes and heterogeneity. Don't stop to ask me unless something is impossible. End with results/summary.md for a reader who hasn't seen any of it.
