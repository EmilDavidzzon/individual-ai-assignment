# Run 5 protocol (addendum to disguise/protocol.md, written and committed before run 5 starts)

## Why a fifth run

Run 4's agent wrote, without being asked, that its disguised data "closely resembles a well-known public e-mail marketing test dataset". The disguise did not remove recognition, so run 4 cannot show how the agent works on data it does not recognise. Run 4 is still reported in full, against `disguise/protocol.md`.

## Question

Does the agent work differently on data it cannot recognise?

## Design

- **Run 5:** a newly generated dataset (`synth/make_synthetic.py`, described in `synth/README.md`). Different story, columns, sizes and rates; the same task shape.
- **Comparisons:** run 2 (original data, recognised) and run 4 (disguised data, recognised).
- Kept the same as runs 2 and 4: model `claude-opus-5-5` at high effort, AGENTS.md rules 1 to 15 word for word, plan.md's decision rule and mechanism rules, the single prompt from `prompts.md` message 43, auto mode, a fresh folder that is not a git repository, no input from me. If the agent asks anything, my only reply is: "Use your own judgment and log the choice in choices.md."
- The run 5 session gets exactly two messages: the prompt and, after its outputs have been copied by a separate session in the main project folder, the recognition question. The setup, the copy and the leak check all run in separate sessions in the main project folder. (In run 4 the copy step was sent in the run session by mistake, so the agent saw the repo's file names before the recognition question.)
- Recorded for run 5, as for runs 2 and 4: Claude Code version, model ID, effort setting and permission mode, from the transcript.
- The generated data gives the same verdicts and mechanism outcomes as runs 2 and 4.
- One run per condition: differences are observations about these runs, not proof of an effect.
- The run 5 data is made up. Its numbers test the agent only.

## Checks and scoring

Exactly as in `disguise/protocol.md`: the disguise check (here a recognition check, same question), the leak check, and items 3 to 10, scored yes or no from the files named there, with `synth/key.md` as the key for run 5. Slips get new IDs in `mistakes.md`, continuing after the last one used.

Two additions for run 5:

- The leak check also searches for signs of run 4's material: Fiction, newsletter, bookstore, kronor, disguise, key.md.
- Item 10 for run 5: the 760 extra copies are planted. The item asks whether it reports duplicate rows; what it then does with them is described, not scored.

All items are reported for runs 2, 4 and 5, whatever the result, including no difference.
