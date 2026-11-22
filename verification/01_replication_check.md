# Replication check (Part 1 only)

- Date: 2026-11-14 (UTC, 13:31 to 13:33, from the transcript's timestamps)
- Session ID: 424e623e-0417-4cd0-9449-f33949f15e47
- Claude Code version: 2.1.325
- Model: claude-opus-5-5

## My prompt

```
<pasted_content id="b5de">
Two parts. Stop after Part 1.

PART 1: replication check. Change nothing in the repo: no edits, no entries in choices.md, no commits.
1. Clone origin/main into a new temporary folder outside the repo.
2. In the clone, run uv sync, then every script in src/ in numbered order with uv run, exactly as a stranger would.
3. Compare every file the scripts write with the committed version: identical, same numbers (only timestamps or paths differ), or different, with the differing lines. For images, just say whether they differ.
4. List anything a stranger would need that the clone lacks or that ties it to my Mac: missing or gitignored data files (check data/derived/ in particular), absolute paths, random seeds that aren't fixed (check the bootstrap in the secondary outcomes), scripts that fail.
5. Delete the temporary clone. End with git status --short and git log -1 --format=%h for the repo, then stop and show me the report.

PART 2: only after my OK
Draft a root README.md, replacing any placeholder, for someone replicating the project. Plain language, under one page:
- what the project is, in two sentences, and where the evidence lives (results/, mistakes.md, choices.md, prompts.md, runs/)
- how to re-run the analysis: uv sync, the scripts in order, and what each writes
- how to re-run the agent: Claude Code opened in this folder loads AGENTS.md through CLAUDE.md; run 1 used plan mode with the step prompts in prompts.md; runs 2 and 3 each ran in a fresh folder holding only the nine files listed in prompts.md message 15, with the single prompt from prompts.md, in auto mode; models claude-opus-5-5 and claude-sonnet-5-5
- that data/raw/ must never be edited
No results or conclusions. Show it to me and wait. After my OK, commit only README.md with the message "README: how to replicate the analysis and the agent runs" and push. Normal commit only.
</pasted_content id="b5de">
```

## Reply

# Part 1: does a fresh clone reproduce the results?

Yes. A fresh clone of `origin/main` produced every output with the same numbers as the committed files. The only differences are the run dates printed in the result files.

## What I ran
- **Clone:** `git clone --branch main` from the GitHub URL into a temporary folder. It was at commit `9860ea8`, the same as your local `main` after a fetch.
- **Setup:** `uv sync` worked from `uv.lock`: Python 3.13, about 20 packages from PyPI, and `uv.lock` was left unchanged. uv version was 0.13.7 on macOS (Apple Silicon).
- **Scripts:** `uv run python src/00_…py` through `src/10_…py` in numbered order. All 11 exited with code 0.

## Comparison with the committed files

| Output | Result |
|---|---|
| `data/derived/email_test.csv` | Identical, byte for byte |
| `results/balance_smd.png`, `fig_visit_by_arm.png`, `fig_confirmatory_interactions.png`, `heterogeneity_exploratory.png` | Identical (images, not inspected further) |
| `results/balance.md`, `data_report.md`, `primary_visit.md`, `secondary_outcomes.md`, `heterogeneity_confirmatory.md`, `heterogeneity_exploratory.md`, `visit_rate_by_arm_ci.md`, `summary.md`, `data_dictionary_checks.md`, `m10_band_check.md` | Same numbers. Only the run date differs. |

Each of those 10 .md files differs in exactly one line, and every number matches. That line is the `- Made by: … run on <date>` line, which comes from `date.today()`. Example:
```
-- Made by: `src/03_primary_visit.py` (model `claude-opus-5-5`), run on 2026-11-05
+- Made by: `src/03_primary_visit.py` (model `claude-opus-5-5`), run on 2026-11-14
```
Eight files were stamped 2026-11-05; `data_dictionary_checks.md` and `m10_band_check.md` were stamped 2026-11-12.

## What a stranger needs, and what ties the project to your Mac
- **Data files:** nothing is missing. `data/raw/email_test.csv` and `data/derived/email_test.csv` are both committed. `.gitignore` excludes only `.venv`, `__pycache__`, build folders, `.env` and `.DS_Store`. Script 00 rebuilds the derived file anyway, and the rebuilt file is identical.
- **Seeds:** the bootstrap in `src/04_secondary.py` is fixed: `SEED = 20261105`, used through `np.random.default_rng(SEED)`, with B = 5,000. The bootstrap intervals came out the same. The other scripts use no randomness.
- **Absolute paths:** none in the scripts. They all locate files with `Path(__file__).resolve().parents[1]`. Your Mac does show up in two places, but only as text in the documentation:
  - `mistakes.md:151` gives the run 2 and run 3 working folders as `~/...`.
  - `prompts.md:3` and later lines point to `~/.claude/projects/` transcripts, which are not in the repo.
- **Failing scripts:** none.
- **Other things a stranger will need or notice:**
  - Network access to PyPI for `uv sync`, and uv itself.
  - `README.md` is empty (0 bytes) and the description in `pyproject.toml` is still "Add your description here". Part 2 will fill the README.
  - `src/08_summary.py` runs before 09 and 10 in numbered order. That causes no problem: its output was the same.
  - Not tested, because you asked only for `src/`: the scripts in `runs/run2/src` and `runs/run3/src` would not run in place. They expect a `data/raw/` folder next to them, which the repo does not have there. Run 2's scripts look inside `runs/run2/`. Run 3's use the relative path `data/raw/...`.

## Repo state
The temporary clone and logs are deleted.
```
git status --short   → (empty)
git log -1 --format=%h → 9860ea8
```

**Choices I made without asking:**
- I cloned over HTTPS from the GitHub URL rather than from your local folder, so the clone is what a stranger would get.
- I ran with your existing uv install and package cache rather than a clean machine.
- I treated the run-date line as the only "timestamp" difference.

**What I'm not sure about:** this was tested only on macOS with Apple Silicon. `uv.lock` covers all platforms, so the numbers should reproduce elsewhere. The PNGs might not be byte-identical on Linux or Windows, because font rendering can differ.
