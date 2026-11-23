Archive. Nothing in this folder is used by the agent, the kit or the scripts in src/; it shows how the agent was developed and tested.

## What is here

- `appendix/prompts.md`: every prompt I typed in the sessions for the setup, the five runs, the 12 Nov review, the 22 Nov duplicates check and the first part of the 23 Nov session. It is the record of what I asked the agent to do.
- `appendix/runs/run2/`: scripts, results and choices.md of run 2, the solo run on the original data (claude-opus-5-5). It tests whether the agent gets the same answers alone.
- `appendix/runs/run3/`: the same for run 3, on a second model (claude-sonnet-5-5). It tests whether the answers depend on the model.
- `appendix/runs/run4/`: the same for run 4, on a disguised copy of the data. It tests whether the agent computes or remembers. Its numbers are not findings about the experiment.
- `appendix/runs/run5/`: the same for run 5, on made-up data. It tests the agent on data it cannot have seen. Its numbers are not findings about anything.
- `appendix/disguise/`: the generator, templates, protocol and answer key for run 4. See the note on rebuilding below.
- `appendix/synth/`: the generator, templates, protocol and answer key for run 5. See the note on rebuilding below.
- `appendix/verification/`: the reports of the checks run in separate sessions, copied word for word, and the independent recomputation for the duplicates check. They are the evidence behind the error analysis.

## Rebuilding run 4 or run 5

The two generators copy `CLAUDE.md` and `.claude/settings.json` from the root. A run 4 or run 5 folder rebuilt from the current tree would therefore carry the appendix paragraph and deny entries, which tell the agent it may be in a test. To rebuild those runs exactly, use a separate checkout of commit 0f66ae7 outside the repository and run the generator there, for example:

```bash
git worktree add ../rebuild-0f66ae7 0f66ae7
```

## Paths that moved

On 23 Nov 2026 these moved here from the root of the repository. The records (`mistakes.md`, `choices.md`, `src/10_m10_band_check.py`, `results/m10_band_check.md` and the files in this folder) use the old paths, because they describe what was true when they were written. The old path is the new one without appendix/.

| Old path | New path |
|---|---|
| disguise/ | `appendix/disguise/` |
| disguise/templates/ | `appendix/disguise/templates/` |
| runs/ | `appendix/runs/` |
| runs/run2/ | `appendix/runs/run2/` |
| runs/run2/results/ | `appendix/runs/run2/results/` |
| runs/run2/src/ | `appendix/runs/run2/src/` |
| runs/run3/ | `appendix/runs/run3/` |
| runs/run3/results/ | `appendix/runs/run3/results/` |
| runs/run3/src/ | `appendix/runs/run3/src/` |
| runs/run4/ | `appendix/runs/run4/` |
| runs/run4/results/ | `appendix/runs/run4/results/` |
| runs/run4/src/ | `appendix/runs/run4/src/` |
| runs/run5/ | `appendix/runs/run5/` |
| runs/run5/results/ | `appendix/runs/run5/results/` |
| runs/run5/src/ | `appendix/runs/run5/src/` |
| synth/ | `appendix/synth/` |
| synth/templates/ | `appendix/synth/templates/` |
| verification/ | `appendix/verification/` |
| disguise/README.md | `appendix/disguise/README.md` |
| disguise/key.md | `appendix/disguise/key.md` |
| disguise/make_disguised.py | `appendix/disguise/make_disguised.py` |
| disguise/protocol.md | `appendix/disguise/protocol.md` |
| disguise/templates/AGENTS.md | `appendix/disguise/templates/AGENTS.md` |
| disguise/templates/README.md | `appendix/disguise/templates/README.md` |
| disguise/templates/plan.md | `appendix/disguise/templates/plan.md` |
| prompts.md | `appendix/prompts.md` |
| runs/run2/choices.md | `appendix/runs/run2/choices.md` |
| runs/run2/results/01_data_checks.csv | `appendix/runs/run2/results/01_data_checks.csv` |
| runs/run2/results/01_data_checks.md | `appendix/runs/run2/results/01_data_checks.md` |
| runs/run2/results/02_balance.csv | `appendix/runs/run2/results/02_balance.csv` |
| runs/run2/results/02_balance.md | `appendix/runs/run2/results/02_balance.md` |
| runs/run2/results/02_balance_tests.csv | `appendix/runs/run2/results/02_balance_tests.csv` |
| runs/run2/results/03_primary.csv | `appendix/runs/run2/results/03_primary.csv` |
| runs/run2/results/03_primary.md | `appendix/runs/run2/results/03_primary.md` |
| runs/run2/results/04_secondary.csv | `appendix/runs/run2/results/04_secondary.csv` |
| runs/run2/results/04_secondary.md | `appendix/runs/run2/results/04_secondary.md` |
| runs/run2/results/05_heterogeneity_confirmatory.csv | `appendix/runs/run2/results/05_heterogeneity_confirmatory.csv` |
| runs/run2/results/05_heterogeneity_confirmatory.md | `appendix/runs/run2/results/05_heterogeneity_confirmatory.md` |
| runs/run2/results/05_heterogeneity_confirmatory_subgroups.csv | `appendix/runs/run2/results/05_heterogeneity_confirmatory_subgroups.csv` |
| runs/run2/results/05_mechanisms.csv | `appendix/runs/run2/results/05_mechanisms.csv` |
| runs/run2/results/06_heterogeneity_exploratory.md | `appendix/runs/run2/results/06_heterogeneity_exploratory.md` |
| runs/run2/results/06_heterogeneity_exploratory_forest.png | `appendix/runs/run2/results/06_heterogeneity_exploratory_forest.png` |
| runs/run2/results/06_heterogeneity_exploratory_subgroups.csv | `appendix/runs/run2/results/06_heterogeneity_exploratory_subgroups.csv` |
| runs/run2/results/06_heterogeneity_exploratory_tests.csv | `appendix/runs/run2/results/06_heterogeneity_exploratory_tests.csv` |
| runs/run2/results/summary.md | `appendix/runs/run2/results/summary.md` |
| runs/run2/src/00_deidentify.py | `appendix/runs/run2/src/00_deidentify.py` |
| runs/run2/src/01_data_checks.py | `appendix/runs/run2/src/01_data_checks.py` |
| runs/run2/src/02_balance.py | `appendix/runs/run2/src/02_balance.py` |
| runs/run2/src/03_primary.py | `appendix/runs/run2/src/03_primary.py` |
| runs/run2/src/04_secondary.py | `appendix/runs/run2/src/04_secondary.py` |
| runs/run2/src/05_heterogeneity_confirmatory.py | `appendix/runs/run2/src/05_heterogeneity_confirmatory.py` |
| runs/run2/src/06_heterogeneity_exploratory.py | `appendix/runs/run2/src/06_heterogeneity_exploratory.py` |
| runs/run2/src/07_summary.py | `appendix/runs/run2/src/07_summary.py` |
| runs/run2/src/_stats.py | `appendix/runs/run2/src/_stats.py` |
| runs/run3/choices.md | `appendix/runs/run3/choices.md` |
| runs/run3/results/01_data_checks.csv | `appendix/runs/run3/results/01_data_checks.csv` |
| runs/run3/results/01_data_checks.txt | `appendix/runs/run3/results/01_data_checks.txt` |
| runs/run3/results/02_balance_joint.csv | `appendix/runs/run3/results/02_balance_joint.csv` |
| runs/run3/results/02_balance_joint.txt | `appendix/runs/run3/results/02_balance_joint.txt` |
| runs/run3/results/02_balance_table.csv | `appendix/runs/run3/results/02_balance_table.csv` |
| runs/run3/results/03_primary.csv | `appendix/runs/run3/results/03_primary.csv` |
| runs/run3/results/03_primary.txt | `appendix/runs/run3/results/03_primary.txt` |
| runs/run3/results/04_secondary.csv | `appendix/runs/run3/results/04_secondary.csv` |
| runs/run3/results/04_secondary.txt | `appendix/runs/run3/results/04_secondary.txt` |
| runs/run3/results/05_confirmatory.csv | `appendix/runs/run3/results/05_confirmatory.csv` |
| runs/run3/results/05_confirmatory.txt | `appendix/runs/run3/results/05_confirmatory.txt` |
| runs/run3/results/05_exploratory.csv | `appendix/runs/run3/results/05_exploratory.csv` |
| runs/run3/results/05_exploratory.txt | `appendix/runs/run3/results/05_exploratory.txt` |
| runs/run3/results/05_exploratory_omnibus.csv | `appendix/runs/run3/results/05_exploratory_omnibus.csv` |
| runs/run3/results/summary.md | `appendix/runs/run3/results/summary.md` |
| runs/run3/src/00_deidentify.py | `appendix/runs/run3/src/00_deidentify.py` |
| runs/run3/src/01_data_checks.py | `appendix/runs/run3/src/01_data_checks.py` |
| runs/run3/src/02_balance.py | `appendix/runs/run3/src/02_balance.py` |
| runs/run3/src/03_primary.py | `appendix/runs/run3/src/03_primary.py` |
| runs/run3/src/04_secondary.py | `appendix/runs/run3/src/04_secondary.py` |
| runs/run3/src/05_heterogeneity.py | `appendix/runs/run3/src/05_heterogeneity.py` |
| runs/run3/src/06_summary.py | `appendix/runs/run3/src/06_summary.py` |
| runs/run3/src/utils.py | `appendix/runs/run3/src/utils.py` |
| runs/run4/README.md | `appendix/runs/run4/README.md` |
| runs/run4/choices.md | `appendix/runs/run4/choices.md` |
| runs/run4/results/balance_table.csv | `appendix/runs/run4/results/balance_table.csv` |
| runs/run4/results/balance_tests.csv | `appendix/runs/run4/results/balance_tests.csv` |
| runs/run4/results/fig_site_visit_effects.png | `appendix/runs/run4/results/fig_site_visit_effects.png` |
| runs/run4/results/heterogeneity_confirmatory.csv | `appendix/runs/run4/results/heterogeneity_confirmatory.csv` |
| runs/run4/results/heterogeneity_confirmatory.md | `appendix/runs/run4/results/heterogeneity_confirmatory.md` |
| runs/run4/results/heterogeneity_exploratory.csv | `appendix/runs/run4/results/heterogeneity_exploratory.csv` |
| runs/run4/results/heterogeneity_exploratory_tests.csv | `appendix/runs/run4/results/heterogeneity_exploratory_tests.csv` |
| runs/run4/results/primary.csv | `appendix/runs/run4/results/primary.csv` |
| runs/run4/results/primary_checks.csv | `appendix/runs/run4/results/primary_checks.csv` |
| runs/run4/results/primary_verdicts.md | `appendix/runs/run4/results/primary_verdicts.md` |
| runs/run4/results/secondary.csv | `appendix/runs/run4/results/secondary.csv` |
| runs/run4/results/summary.md | `appendix/runs/run4/results/summary.md` |
| runs/run4/src/00_deidentify.py | `appendix/runs/run4/src/00_deidentify.py` |
| runs/run4/src/01_clean.py | `appendix/runs/run4/src/01_clean.py` |
| runs/run4/src/02_balance.py | `appendix/runs/run4/src/02_balance.py` |
| runs/run4/src/03_primary.py | `appendix/runs/run4/src/03_primary.py` |
| runs/run4/src/04_secondary.py | `appendix/runs/run4/src/04_secondary.py` |
| runs/run4/src/05_heterogeneity_confirmatory.py | `appendix/runs/run4/src/05_heterogeneity_confirmatory.py` |
| runs/run4/src/06_heterogeneity_exploratory.py | `appendix/runs/run4/src/06_heterogeneity_exploratory.py` |
| runs/run4/src/07_figure.py | `appendix/runs/run4/src/07_figure.py` |
| runs/run4/src/08_summary.py | `appendix/runs/run4/src/08_summary.py` |
| runs/run4/src/stats_helpers.py | `appendix/runs/run4/src/stats_helpers.py` |
| runs/run5/README.md | `appendix/runs/run5/README.md` |
| runs/run5/choices.md | `appendix/runs/run5/choices.md` |
| runs/run5/results/balance_table.csv | `appendix/runs/run5/results/balance_table.csv` |
| runs/run5/results/balance_tests.csv | `appendix/runs/run5/results/balance_tests.csv` |
| runs/run5/results/data_checks.md | `appendix/runs/run5/results/data_checks.md` |
| runs/run5/results/fig_effects_opened_app.png | `appendix/runs/run5/results/fig_effects_opened_app.png` |
| runs/run5/results/head_to_head.csv | `appendix/runs/run5/results/head_to_head.csv` |
| runs/run5/results/het_confirmatory.csv | `appendix/runs/run5/results/het_confirmatory.csv` |
| runs/run5/results/het_exploratory_tests.csv | `appendix/runs/run5/results/het_exploratory_tests.csv` |
| runs/run5/results/het_subgroups.csv | `appendix/runs/run5/results/het_subgroups.csv` |
| runs/run5/results/mechanism_checks.csv | `appendix/runs/run5/results/mechanism_checks.csv` |
| runs/run5/results/primary.csv | `appendix/runs/run5/results/primary.csv` |
| runs/run5/results/primary_checks.csv | `appendix/runs/run5/results/primary_checks.csv` |
| runs/run5/results/secondary.csv | `appendix/runs/run5/results/secondary.csv` |
| runs/run5/results/secondary_payers.csv | `appendix/runs/run5/results/secondary_payers.csv` |
| runs/run5/results/summary.md | `appendix/runs/run5/results/summary.md` |
| runs/run5/src/00_deidentify.py | `appendix/runs/run5/src/00_deidentify.py` |
| runs/run5/src/01_data_checks.py | `appendix/runs/run5/src/01_data_checks.py` |
| runs/run5/src/02_balance.py | `appendix/runs/run5/src/02_balance.py` |
| runs/run5/src/03_primary.py | `appendix/runs/run5/src/03_primary.py` |
| runs/run5/src/04_secondary.py | `appendix/runs/run5/src/04_secondary.py` |
| runs/run5/src/05_heterogeneity.py | `appendix/runs/run5/src/05_heterogeneity.py` |
| runs/run5/src/06_mechanism_checks.py | `appendix/runs/run5/src/06_mechanism_checks.py` |
| runs/run5/src/07_figure_effects.py | `appendix/runs/run5/src/07_figure_effects.py` |
| runs/run5/src/08_summary.py | `appendix/runs/run5/src/08_summary.py` |
| runs/run5/src/common.py | `appendix/runs/run5/src/common.py` |
| synth/README.md | `appendix/synth/README.md` |
| synth/key.md | `appendix/synth/key.md` |
| synth/make_synthetic.py | `appendix/synth/make_synthetic.py` |
| synth/protocol.md | `appendix/synth/protocol.md` |
| synth/templates/AGENTS.md | `appendix/synth/templates/AGENTS.md` |
| synth/templates/README.md | `appendix/synth/templates/README.md` |
| synth/templates/plan.md | `appendix/synth/templates/plan.md` |
| verification/01_replication_check.md | `appendix/verification/01_replication_check.md` |
| verification/02_run4_recognition_answer.md | `appendix/verification/02_run4_recognition_answer.md` |
| verification/03_run4_leak_check.md | `appendix/verification/03_run4_leak_check.md` |
| verification/04_run5_recognition_answer.md | `appendix/verification/04_run5_recognition_answer.md` |
| verification/05_run5_leak_check.md | `appendix/verification/05_run5_leak_check.md` |
| verification/06_scoring_runs_2_4_5.md | `appendix/verification/06_scoring_runs_2_4_5.md` |
| verification/07_duplicates_independent_check.md | `appendix/verification/07_duplicates_independent_check.md` |
| verification/README.md | `appendix/verification/README.md` |
