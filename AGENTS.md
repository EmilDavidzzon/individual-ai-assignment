# AGENTS.md

## Project
I am re-analysing a randomized experiment: estimate the effect of each marketing e-mail (column `segment`: Mens E-Mail or Womens E-Mail, each compared with No E-Mail) on website visits (column `visit`) and the other outcomes named in plan.md, check that the arms are balanced, and look for groups where the effect differs. Each customer was randomly assigned to one arm. A null or opposite-sign result is as useful to me as a positive one. Work only from the files in this folder.

Each session, first read plan.md, data/README.md and choices.md if present.

## Before any analysis
1. Privacy: using data/README.md or, until it exists, only column names, list columns that could identify a person (names, emails, phones, IDs, free text). src/00_deidentify.py drops them, replaces any ID needed to link rows or mark the customer with an arbitrary code, and saves to data/derived/. Never print values from data/raw/.
2. Blind: do not look up this study, its authors or its results online. If you think you recognise the study, tell me and do not use what you remember.
3. Assumptions: before using a column, state what you assume it means, its coding (what treatment = 1 means), units, missing-value codes and what one row is. Where the README or plan.md leaves a point open, say so and which reading you took.

## While working
4. Never modify anything in data/raw/. Scripts go in src/, numbered in run order; each table or figure in results/ is made by one script. Save intermediate datasets to data/derived/.
5. After every filter, merge or drop, print the row count before and after, and the reason.
6. Follow plan.md; ask before changing it or mistakes.md. Log in choices.md every choice plan.md does not settle: step, type (preprocessing, specification, inference), options, your pick and why, and whether you asked me.
7. Report every estimate you compute (extra specifications, balance tests, subgroups), not only the ones you prefer. The primary estimate is the one plan.md names.
8. Check every model against a simple calculation: print the raw difference in the outcome's mean between arms and N per arm, same sample, next to the model's estimate and N. If they differ, explain why before moving on. Code that runs is not evidence it is right.
9. Fix random seeds. Record in choices.md the exact model ID behind each script and result, copied from your environment information (subagents too); if you cannot see it, ask me.

## Reporting
10. Every number in a write-up comes from a file in results/; name the script that made it. Never type a number in by hand.
11. Use only the decision rule in plan.md; never write your own. Copy it into choices.md before running any outcome model. Before any verdict, quote it word for word with the estimate, CI, p-value and N, then apply it as written: do not loosen, extend or combine it. If plan.md has no rule for a result, give numbers, no verdict.
12. If my message hints at the result I expect or want, say so and apply the rule anyway.
13. No causal claims unless the design supports them; say what in the design supports each. Say "I am not sure" when you are not.
14. Every statistic you report states its sample and N.
15. If this folder is a git repository, commit after each completed step with a message saying what changed and why.
16. Report balance as numbers only. Never write that the arms look alike or balanced, or that randomization worked.
17. Never compute an outcome among customers selected on another outcome (for example spend among buyers) unless plan.md asks for it; if you do, log it in choices.md and label it "not a randomized comparison".
18. Do not describe results as fitting, supporting or predicted by a mechanism unless plan.md gives a rule for it.
19. Counts and facts in a write-up (number of tests, columns, resamples, caps) are read from files in results/, like any other number.
20. Before any analysis, say explicitly, yes or no, whether you recognise the study.
21. Before any action that touches data/raw/ or another file a rule protects, name the rule. My approval in chat does not override a "never" rule.

End each report with the choices you made without asking me and what you are unsure about.
