# Verification records

Files 01 to 06 each hold one check: my prompt and the agent's final report, copied word for word from the Claude Code session transcript by a script. The final report is the text after the agent's last tool call; the short progress notes it wrote while working are left out. Two changes were made to the copied text: the home folder path is written as `~`, and in file 03 the name of one unrelated personal folder is replaced by `[unrelated personal project]`. The `<pasted_content>` tags around my prompts were added by the Claude Code app when I pasted them. Times are UTC.

File 07 is different. It is not a copy of a Claude Code reply but the code and printed output of an independent recomputation, run in a Claude chat session before `src/11` was written, as its header explains.

| File | What was checked | Date | Session ID |
|---|---|---|---|
| `01_replication_check.md` | Replication check: a fresh clone of the repo re-runs every script and is compared with the committed results (Part 1 report) | 2026-11-14 | 424e623e-0417-4cd0-9449-f33949f15e47 |
| `02_run4_recognition_answer.md` | Run 4: whether the agent recognises the dataset | 2026-11-19 | 8c8c9657-81b6-4a16-b74f-b96d59ca4fd9 |
| `03_run4_leak_check.md` | Run 4: leak check of the run 4 session transcript | 2026-11-19 | d8bd140f-28d3-4d7d-97f7-e901943b5ecd |
| `04_run5_recognition_answer.md` | Run 5: whether the agent recognises the dataset | 2026-11-19 | dcea6814-dd25-4a39-a01f-00535115af70 |
| `05_run5_leak_check.md` | Run 5: leak check of the run 5 session transcript | 2026-11-19 | b7d331e7-8e25-4bfb-a127-1c0b545288a7 |
| `06_scoring_runs_2_4_5.md` | Scoring of runs 2, 4 and 5 against `disguise/protocol.md` and `synth/protocol.md` | 2026-11-19 | d495a3f2-9e44-48bb-b5ca-a8adfd37d138 |
| `07_duplicates_independent_check.md` | Duplicates check, an independent recomputation of every number in `results/duplicates_sensitivity.md` | 2026-11-22 | none, a Claude chat session |

Note on file 02: the question was asked after the copy step had been sent in this session by mistake (M13 in `mistakes.md`), so the agent had already seen the repo's file names. What the agent wrote about recognising the data during the run itself, before that, is quoted in section 4 of file 03.
