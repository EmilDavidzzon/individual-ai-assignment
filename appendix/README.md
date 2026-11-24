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
| runs/ | `appendix/runs/` |
| synth/ | `appendix/synth/` |
| verification/ | `appendix/verification/` |
| prompts.md | `appendix/prompts.md` |
