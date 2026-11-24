# Run the agent on your own randomized experiment

This kit takes a description of a randomized experiment (a spec) and its data, and builds a folder in which Claude Code works as the analysis agent: the same rules as in this project, a plan written from your spec, your data, and web access switched off in Claude Code. The agent then does the analysis and writes it up in `results/`.

The kit itself analyses nothing. It checks the spec and the data, copies and writes files, and installs the Python packages.

## The three steps

You need [uv](https://docs.astral.sh/uv/) and Claude Code. Run the commands from the folder that holds this repository's `pyproject.toml`.

1. **Write a spec.** Copy `kit/specs/TEMPLATE.toml`, fill it in, and do it before you look at any outcome. `kit/specs/hillstrom.toml` (this project's data) and `kit/specs/example_synthetic.toml` are filled-in examples. Only the first builds as it is: the second is for the made-up test data of run 5, which is not in this repository.
2. **Build the folder.** It must be new or empty, and outside any git repository.

   ```bash
   uv run python kit/new_run.py --spec my_spec.toml --out ~/my_run
   ```

3. **Run the agent.** Open Claude Code in the new folder, check that `/model` shows claude-opus-5-5 at high effort, switch to auto mode (Shift+Tab cycles the modes), and paste the prompt the kit printed.

Options for step 2:

| Option | What it does |
|---|---|
| `--data <csv>` | Uses this CSV instead of the one in the spec |
| `--sample N --seed S` | Keeps N rows at random. The same seed always gives the same rows |
| `--filter "<pandas query>"` | Keeps the rows that match, for example `"region == 'North'"` or `"age <= 40"`. Values must match the data exactly, capitals included. Runs before the sample |

A filter can also drop a whole arm: list only the arms you keep in the spec and add, for example, `--filter "group != 'Arm B'"`.

## The spec

Fields in **bold** are required. Paths are relative to the spec file.

| Table | Field | Meaning |
|---|---|---|
| top of file | **randomized** | Must be `true`: chance decided who got which arm |
| | **personal_data_removed** | Must be `true`: the CSV holds no names, e-mail addresses, phone numbers, IDs or free text |
| | **question** | The question, for plan.md |
| | out_of_scope | What the agent must not do |
| `[data]` | **csv** | Path to the data: a UTF-8 CSV separated by commas |
| | **unit** | What one row is, for example "customer" |
| | unit_plural | Its plural, if it is not unit plus "s" |
| | dictionary | A data dictionary you already have, copied as data/README.md |
| | background | A paragraph on the experiment, for a data/README.md the kit writes |
| `[treatment]` | **column** | The column that holds the arm |
| | **control** | The control's label, exactly as in the data |
| | **arms** | The other arms' labels, exactly as in the data |
| | **phrase** | What the treatment is, for example "marketing e-mail" |
| | short | A shorter word for it, for example "e-mail" |
| `[outcomes]` | **primary** | The primary outcome's column. It must hold numbers |
| | **primary_phrase** | What it is, for example "website visits" |
| | primary_measure | What is compared, for example "visit rate". If left out: the mean of the column |
| | **secondary** | The other outcomes' columns. May be empty |
| | secondary_notes | A note per secondary outcome, shown in plan.md |
| `[covariates]` | **columns** | Columns measured before assignment. May be empty |
| | derived | Those computed from another covariate. They stay in the balance check and leave the list of exploratory subgroups |
| `[columns.<name>]` | **meaning**, **units**, values | One table per column named above. Not needed with `dictionary` |
| `[decision_rule]` | **smallest_effect** | The smallest effect that matters |
| | **units** | Its units, for example "percentage point" |
| | units_short | A shorter form, for example "point" |
| | **direction** | "increase" or "decrease": the direction that counts as an effect |
| | **why** | Why that number |
| | opposite_effect | If true (the default), a significant effect in the other direction gets the verdict "Opposite effect". If false, it is called "No meaningful effect" |
| `[[mechanisms]]` | **name**, **text** | A possible explanation. They are lettered A, B, C in order |
| | against | The result that would contradict it (see below) |
| `[contradictions]` | **notes** | More lines for the same section of plan.md |
| `[[interactions]]` | **arm**, **covariate**, note | A confirmatory interaction. Every other covariate is exploratory |
| `[cluster]` | **column**, **phrase** | If whole groups were randomized: the column for the group, and the word for it, for example "school" |
| `[forbidden]` | **words** | Words that must not appear in the run folder, whole words in any case |
| `[subset]` | sample, seed, filter | Default subset. The command line overrides each field |

An `against` line may name "Opposite effect" directly, for example: one arm meets "Effect" while the other meets "No meaningful effect" or "Opposite effect". If it does not, a harmful arm never contradicts a mechanism, because plan.md says that "Small effect" and "Opposite effect" count as neither "Effect" nor "No meaningful effect" in that section. You decide which way it counts before seeing any results, and the agent applies the line as written.

`[decision_rule]` and everything below it in the table are optional. Inside an optional table, the bold fields are required. With no decision rule the agent reports estimates, confidence intervals, p-values and N, and gives no verdicts.

## What it refuses, and why

The kit writes nothing when it refuses, and it lists every problem it found at that point.

| It refuses when | Why |
|---|---|
| `randomized` is not true | The plan's estimator and wording are only right for a randomized experiment |
| `personal_data_removed` is not true | The agent reads the data, so it must not hold personal data |
| A column the spec names is not in the data | The plan would name something that is not there |
| The treatment column holds anything but the control and the arms (after the filter) | An unlisted arm or an empty cell would be handled by guessing |
| A covariate is also an outcome or the treatment | Covariates must be measured before assignment |
| The primary outcome is not numeric | The analysis is a difference in means, and the decision rule is in its units |
| The filter mentions an outcome | The treatment may have changed the outcome, so choosing rows by it breaks the randomization |
| The filter mentions a column that is not a covariate, the cluster column or the treatment | A column the spec does not describe could be measured after the treatment |
| The filter keeps different rows in different arms | The arms would no longer be comparable. It may drop whole arms |
| An arm has fewer than 30 rows after the subset | Too few for the normal confidence intervals in the plan |
| A group in the cluster column has rows in more than one arm | Then the groups are not what was randomized |
| `--sample` comes without `--seed`, or asks for more rows than there are | The sample could not be drawn again, or at all |
| `against` or `notes` come without a decision rule | They use its terms |
| `--out` is not empty | Files from another run would mix in |
| `--out` is inside this repository or any git repository | The agent would see, and commit to, files that are not part of the run |
| A folder above `--out` has a CLAUDE.md, AGENTS.md or CLAUDE.local.md, or a .claude/CLAUDE.md outside your home folder | Claude Code loads those too, which would mix two sets of rules |
| A forbidden word is in any file | You said it must not be there |
| The spec has an unknown, missing or misspelt field | A typo would otherwise drop part of the plan silently |

It warns, and goes on, when `~/.claude/CLAUDE.md` exists (Claude Code loads it too), when the CSV has columns the spec does not name, when a covariate has only one value after the subset, and when a secondary outcome is not numeric.

## What is in the run folder

| File | Where it comes from |
|---|---|
| `AGENTS.md` | This repository's `AGENTS.md`, with only the paragraph under "Project" rewritten from your spec. The rules are word for word the same |
| `CLAUDE.md` | This repository's, which makes Claude Code load `AGENTS.md` |
| `.claude/settings.json` | Blocks Claude Code's web tools, curl and wget, and sets the starting model and effort |
| `plan.md` | Written from your spec |
| `data/raw/<file>.csv` | Your data. With no subset, a byte-for-byte copy |
| `data/README.md` | Your data dictionary, or one written from `[columns]`. It states the subset |
| `pyproject.toml`, `uv.lock`, `.python-version` | This repository's, with its name taken out, so the agent has the same packages |
| `src/`, `results/`, `data/derived/` | Empty |

## Limits

- **Design.** The kit handles individual or cluster randomization with one control. For a stratified, blocked or factorial design, edit plan.md by hand before you start the agent.
- **The plan is only as good as the spec.** plan.md says the rule was written before any outcome analysis. The kit cannot check that.
- **Web access.** The settings block Claude Code's web tools, curl and wget, but not a Python script that reaches the internet. The agent is told not to look the study up (rule 2).
- **The model setting is a starting choice, not a lock.** Your own Claude Code settings and memory load too, so check `/model` before you start.
- **Reruns vary.** The same folder and prompt will not give exactly the same scripts, wording or choices twice.
- **The output is unchecked.** Nobody has checked the agent's numbers or words until someone does. Compare the main numbers with a calculation of your own.
