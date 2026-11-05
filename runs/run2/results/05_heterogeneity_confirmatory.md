# Confirmatory heterogeneity on visit (src/05_heterogeneity_confirmatory.py)

Model per e-mail, on that e-mail arm + No E-Mail: visit ~ treat + X + treat:X, OLS, HC2 SE. Interaction = effect among X = 1 minus effect among X = 0. Percentage points (pp).

## Subgroup effects (difference in visit rate, e-mail minus No E-Mail)

| comparison | subgroup | N e-mail | N control | visit e-mail (%) | visit control (%) | effect (pp) | 95% CI (pp) |
|---|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | mens = 0 | 9568 | 9519 | 16.64 | 9.58 | 7.06 | [6.11, 8.01] |
| Mens E-Mail vs No E-Mail | mens = 1 | 11739 | 11787 | 19.61 | 11.45 | 8.16 | [7.24, 9.08] |
| Womens E-Mail vs No E-Mail | womens = 0 | 9622 | 9638 | 11.09 | 9.98 | 1.11 | [0.24, 1.97] |
| Womens E-Mail vs No E-Mail | womens = 1 | 11765 | 11668 | 18.45 | 11.14 | 7.31 | [6.41, 8.22] |

## Interactions

| comparison | moderator | N | interaction (pp) | 95% CI (pp) | p | Holm p (2 tests) |
|---|---|---|---|---|---|---|
| Mens E-Mail vs No E-Mail | mens | 42613 | 1.10 | [-0.23, 2.42] | 0.1 | 0.1 |
| Womens E-Mail vs No E-Mail | womens | 42693 | 6.20 | [4.95, 7.46] | 2.8e-22 | 5.7e-22 |

Check: each interaction equals the raw difference of the two subgroup differences in means, same N (asserted in the script).

## Results that would contradict each mechanism (criteria quoted from plan.md)

> - Against A: one e-mail arm meets "Effect" while the other meets "No meaningful effect".
> - Against B: in the heterogeneity tests below, the interaction is not significant and its confidence interval excludes differences larger than the smallest effect that matters.
> - Against C: either primary comparison meets "Effect".
> - "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.
> - A significant negative interaction (the e-mail works better on customers who did not buy that category before) also counts against B.

Readings (choices.md #9, #10): significant = unadjusted p < 0.05; "excludes differences larger than the smallest effect that matters" = 95% CI inside (-1, +1) pp.

| moderator | significant (p < 0.05)? | CI inside (-1, +1) pp? | Against B (i)? | Against B (ii) significant negative? | significant after Holm? |
|---|---|---|---|---|---|
| mens | no | no | no | no | no |
| womens | yes | no | no | no | yes |

| mechanism | contradicting result | observed? | basis |
|---|---|---|---|
| A (reminder) | one e-mail arm meets Effect while the other meets No meaningful effect | **no** | Mens verdict = Effect; Womens verdict = Effect |
| B (relevance) | interaction not significant and CI excludes differences larger than 1 pp; or significant negative interaction | **no** | mens: est 1.10 pp, CI [-0.23, 2.42], p 0.1; womens: est 6.20 pp, CI [4.95, 7.46], p 2.8e-22 |
| C (no net effect) | either primary comparison meets Effect | **yes** | Mens verdict = Effect; Womens verdict = Effect |
