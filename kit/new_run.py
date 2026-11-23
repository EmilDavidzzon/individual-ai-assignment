"""Build a folder in which the analysis agent can be run on a randomized experiment.

Written by claude-opus-5-5 on 2026-11-23. Tooling only: it analyses no data and runs no agent.

    uv run python kit/new_run.py --spec <file.toml> --out <folder> [--data <csv>]
                                 [--sample N --seed S] [--filter "<pandas query>"]

Reads the spec, the data (and the data dictionary if the spec names one), kit/, and these files
of this repository: AGENTS.md, CLAUDE.md, pyproject.toml, uv.lock and .python-version.
Every check runs, and every file is built in memory, before anything is written, so a refusal
writes nothing. The data file is only read. Values from the data are never printed, except
treatment labels (at most MAX_LABELS of them) when they do not match the spec.
"""

import argparse
import io
import os
import re
import subprocess
import tomllib
from pathlib import Path

import pandas as pd

import texts

ROOT = Path(__file__).resolve().parents[1]
MIN_PER_ARM = 30
MAX_LABELS = 10  # with more unexpected treatment values than this, only counts are shown

# Field: (type, required). "words" means a list of texts.
SCHEMA = {
    "": {"randomized": (bool, False), "personal_data_removed": (bool, False), "question": (str, True),
         "out_of_scope": (str, False), "data": (dict, True), "treatment": (dict, True), "outcomes": (dict, True),
         "covariates": (dict, True), "columns": (dict, False), "decision_rule": (dict, False),
         "mechanisms": (list, False), "contradictions": (dict, False), "interactions": (list, False),
         "cluster": (dict, False), "forbidden": (dict, False), "subset": (dict, False)},
    "data": {"csv": (str, True), "unit": (str, True), "unit_plural": (str, False), "dictionary": (str, False),
             "background": (str, False)},
    "treatment": {"column": (str, True), "control": (str, True), "arms": ("words", True), "phrase": (str, True),
                  "short": (str, False)},
    "outcomes": {"primary": (str, True), "primary_phrase": (str, True), "primary_measure": (str, False),
                 "secondary": ("words", True), "secondary_notes": (dict, False)},
    "covariates": {"columns": ("words", True), "derived": ("words", False)},
    "decision_rule": {"smallest_effect": ((int, float), True), "units": (str, True), "units_short": (str, False),
                      "direction": (str, True), "why": (str, True), "opposite_effect": (bool, False)},
    "contradictions": {"notes": ("words", True)},
    "cluster": {"column": (str, True), "phrase": (str, True)},
    "forbidden": {"words": ("words", True)},
    "subset": {"sample": (int, False), "seed": (int, False), "filter": (str, False)},
}
COLUMN_FIELDS = {"meaning": (str, True), "units": (str, True), "values": (str, False)}
LIST_FIELDS = {
    "mechanisms": {"name": (str, True), "text": (str, True), "against": (str, False)},
    "interactions": {"arm": (str, True), "covariate": (str, True), "note": (str, False)},
}


class Refusal(Exception):
    def __init__(self, problems):
        self.problems = [problems] if isinstance(problems, str) else list(problems)


# ---------------------------------------------------------------- spec

def check_table(where, table, fields, problems):
    label = f"[{where}] " if where else ""
    for key in table:
        if key not in fields:
            problems.append(f"Spec: {label}unknown field '{key}'.")
    for key, (kind, required) in fields.items():
        if key not in table:
            if required:
                problems.append(f"Spec: {label}'{key}' is missing.")
            continue
        value = table[key]
        if kind == "words":
            ok = isinstance(value, list) and all(isinstance(v, str) and v.strip() for v in value)
            need = "a list of texts in quotes"
        elif kind is str:
            ok, need = isinstance(value, str) and bool(value.strip()), "a text in quotes, not empty"
        elif kind is bool:
            ok, need = isinstance(value, bool), "true or false"
        elif kind in (int, (int, float)):
            ok, need = isinstance(value, kind) and not isinstance(value, bool), "a number"
        else:
            ok, need = isinstance(value, kind), "a list of tables" if kind is list else "a table"
        if not ok:
            problems.append(f"Spec: {label}'{key}' must be {need}.")


def load_spec(path):
    """Read the spec and check its shape. Fills in the defaults."""
    if not path.is_file():
        raise Refusal(f"Spec file not found: {path}")
    try:
        s = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise Refusal(f"The spec is not valid TOML: {e}")

    problems = []
    if s.get("randomized") is not True:
        problems.append("randomized is not true. The kit is only for randomized experiments: "
                        "set it to true only if chance decided who got which arm.")
    if s.get("personal_data_removed") is not True:
        problems.append("personal_data_removed is not true. Remove names, e-mail addresses, phone numbers, IDs and "
                        "free text from the CSV first, then set it to true.")
    check_table("", s, SCHEMA[""], problems)
    for name, fields in SCHEMA.items():
        if name and isinstance(s.get(name), dict):
            check_table(name, s[name], fields, problems)
    for name, fields in LIST_FIELDS.items():
        for i, item in enumerate(s.get(name, []) if isinstance(s.get(name), list) else [], 1):
            if isinstance(item, dict):
                check_table(f"{name} {i}", item, fields, problems)
            else:
                problems.append(f"Spec: [[{name}]] {i} must be a table.")
    for name, item in (s.get("columns", {}) if isinstance(s.get("columns"), dict) else {}).items():
        if isinstance(item, dict):
            check_table(f"columns.{name}", item, COLUMN_FIELDS, problems)
        else:
            problems.append(f"Spec: [columns.{name}] must be a table with meaning and units.")
    if problems:
        raise Refusal(problems)

    s["data"].setdefault("unit_plural", s["data"]["unit"] + "s")
    s["treatment"].setdefault("short", s["treatment"]["phrase"])
    s["outcomes"].setdefault("primary_measure", f"mean of `{s['outcomes']['primary']}`")
    s["outcomes"].setdefault("secondary_notes", {})
    s["covariates"].setdefault("derived", [])
    s.setdefault("columns", {})
    if "decision_rule" in s:
        s["decision_rule"].setdefault("units_short", s["decision_rule"]["units"])
        s["decision_rule"].setdefault("opposite_effect", True)
    return s


def check_spec(s):
    """Checks that need only the spec."""
    problems = []
    t, o, c = s["treatment"], s["outcomes"], s["covariates"]
    outcomes = [o["primary"], *o["secondary"]]
    if not t["arms"]:
        problems.append("Spec: [treatment] 'arms' needs at least one arm besides the control.")
    for label, items in (("arms", t["arms"] + [t["control"]]), ("outcomes", outcomes), ("covariates", c["columns"])):
        doubles = sorted({x for x in items if items.count(x) > 1})
        if doubles:
            problems.append(f"Spec: listed twice among the {label}: {', '.join(doubles)}.")
    for cov in c["columns"]:
        if cov in outcomes:
            problems.append(f"Covariate '{cov}' is also an outcome. Covariates must be measured before assignment.")
        if cov == t["column"]:
            problems.append(f"Covariate '{cov}' is also the treatment column.")
    if t["column"] in outcomes:
        problems.append(f"Outcome '{t['column']}' is also the treatment column.")
    if "cluster" in s and s["cluster"]["column"] in [t["column"], *outcomes]:
        problems.append(f"Cluster column '{s['cluster']['column']}' is also the treatment or an outcome.")
    for d in c["derived"]:
        if d not in c["columns"]:
            problems.append(f"Spec: derived covariate '{d}' is not in [covariates] columns.")
    for name in o["secondary_notes"]:
        if name not in o["secondary"]:
            problems.append(f"Spec: [outcomes.secondary_notes] names '{name}', which is not a secondary outcome.")
        elif not isinstance(o["secondary_notes"][name], str):
            problems.append(f"Spec: the note for '{name}' in [outcomes.secondary_notes] must be a text in quotes.")
    for i in s.get("interactions", []):
        if i["arm"] not in t["arms"]:
            problems.append(f"Spec: interaction arm '{i['arm']}' is not one of the arms.")
        if i["covariate"] not in c["columns"]:
            problems.append(f"Spec: interaction covariate '{i['covariate']}' is not one of the covariates.")
    r = s.get("decision_rule")
    if r:
        if r["direction"] not in ("increase", "decrease"):
            problems.append("Spec: [decision_rule] 'direction' must be \"increase\" or \"decrease\".")
        if not r["smallest_effect"] > 0:
            problems.append("Spec: [decision_rule] 'smallest_effect' must be above 0 (the direction gives the sign).")
    has_against = any("against" in m for m in s.get("mechanisms", []))
    if "contradictions" in s and not has_against:
        problems.append("Spec: [contradictions] needs at least one mechanism with 'against'.")
    if has_against and not r:
        problems.append("Spec: 'against' lines use the decision rule's terms, but there is no [decision_rule].")
    return problems


def named_columns(s):
    names = [s["treatment"]["column"], s["outcomes"]["primary"], *s["outcomes"]["secondary"], *s["covariates"]["columns"]]
    if "cluster" in s:
        names.append(s["cluster"]["column"])
    return list(dict.fromkeys(names))


# ---------------------------------------------------------------- output folder

def check_out(out):
    problems = []
    if out.exists() and not out.is_dir():
        problems.append(f"--out {out} is a file.")
    elif out.exists() and any(out.iterdir()):
        problems.append(f"--out {out} exists and is not empty. Pick a new or empty folder.")
    if out == ROOT or ROOT in out.parents:
        problems.append(f"--out {out} is inside this repository. Pick a folder outside it.")
    else:
        for p in (out, *out.parents):
            if (p / ".git").exists():
                problems.append(f"--out {out} is inside a git repository ({p}). Pick a folder outside it.")
                break
    home = Path.home().resolve()
    for p in out.parents:
        found = [n for n in ("CLAUDE.md", "AGENTS.md", "CLAUDE.local.md") if (p / n).exists()]
        if p != home and (p / ".claude" / "CLAUDE.md").exists():
            found.append(".claude/CLAUDE.md")
        for n in found:
            problems.append(f"{p / n} is in a parent folder of --out. Claude Code would load it too and mix "
                            "two sets of rules. Pick another folder.")
    return problems


# ---------------------------------------------------------------- data and subset

def read_data(path):
    """The file's bytes, every cell as the text it is, and the same rows with pandas' own types (for the filter)."""
    if not path.is_file():
        raise Refusal(f"Data file not found: {path}")
    blob = path.read_bytes()
    try:
        text = pd.read_csv(io.BytesIO(blob), dtype=str, keep_default_na=False, na_filter=False, encoding="utf-8")
        typed = pd.read_csv(io.BytesIO(blob), low_memory=False, encoding="utf-8")
    except UnicodeDecodeError:
        raise Refusal("The data file is not UTF-8 text. Save it as a UTF-8 CSV.")
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as e:
        raise Refusal(f"The data file could not be read as a comma-separated CSV ({type(e).__name__}).")
    if len(text) != len(typed):
        raise Refusal("The data file reads to different row counts as text and as numbers.")
    return blob, text, typed


NAME = re.compile(r"""'(?:\\.|[^'\\])*' | "(?:\\.|[^"\\])*" | `(?P<tick>[^`]*)`
                      | (?P<attr>\.\s*[^\W\d]\w*) | (?P<at>@) | (?<!\w)(?P<name>[^\W\d]\w*)""", re.X)
WORDS = {"and", "or", "not", "in", "True", "False", "None"}


def filter_names(expr):
    """Column names the filter mentions, the attributes it uses, and whether it has an @ variable."""
    names, attrs, at = [], [], False
    for m in NAME.finditer(expr):
        if m["tick"] is not None:
            names.append(m["tick"])
        elif m["attr"]:
            attrs.append(m["attr"].lstrip(". \t"))
        elif m["at"]:
            at = True
        elif m["name"] and m["name"] not in WORDS:
            names.append(m["name"])
    return list(dict.fromkeys(names)), attrs, at


def check_filter_text(s, expr):
    problems = []
    outcomes = [s["outcomes"]["primary"], *s["outcomes"]["secondary"]]
    allowed = [s["treatment"]["column"], *s["covariates"]["columns"]]
    if "cluster" in s:
        allowed.append(s["cluster"]["column"])
    names, attrs, at = filter_names(expr)
    if at:
        problems.append("The filter uses an @ variable. Only column names and values are allowed.")
    for n in names + [a for a in attrs if a in outcomes]:
        if n in outcomes:
            problems.append(f"The filter mentions the outcome '{n}'. Choosing rows by an outcome breaks the "
                            "randomization, because the treatment may have changed it.")
        elif n not in allowed:
            problems.append(f"The filter mentions '{n}', which the spec does not name as a covariate, the cluster column "
                            "or the treatment. A column the spec does not name could be measured after the treatment.")
    return problems


def evaluate(expr, df):
    try:
        mask = df.eval(expr, engine="python")
    except Exception as e:  # the message itself could hold data values, so only its type is shown
        raise Refusal(f"The filter could not be applied ({type(e).__name__}). Check its syntax and the column types.")
    if not (isinstance(mask, pd.Series) and mask.dtype == bool):
        raise Refusal("The filter does not give true or false for each row. Use == to compare.")
    return mask


def check_arms(s, text):
    """After the filter: the treatment column holds exactly the control and the arms."""
    problems, col = [], s["treatment"]["column"]
    expected = [*s["treatment"]["arms"], s["treatment"]["control"]]
    counts = text[col].value_counts()
    extra = [(v, int(n)) for v, n in counts.items() if v not in expected]
    if len(extra) > MAX_LABELS:
        problems.append(f"Column '{col}' has {len(extra):,} values that are neither the control nor an arm "
                        f"({sum(n for _, n in extra):,} rows). With more than {MAX_LABELS} the values are not shown, "
                        "because the column is probably not the treatment.")
    else:
        for v, n in extra:
            problems.append(f"Column '{col}' has a value that is neither the control nor an arm: "
                            f"'{v or '(empty)'}' ({n:,} rows).")
    for a in expected:
        if a not in counts.index:
            problems.append(f"'{a}' is in the spec but not in column '{col}' of the data"
                            + (" after the filter." if s["_filter"] else "."))
    return problems


def check_filter_by_arm(s, expr, text, typed):
    """A filter that names the treatment may drop whole arms, but must treat the arms it keeps alike."""
    col = s["treatment"]["column"]
    first = None
    for a in [*s["treatment"]["arms"], s["treatment"]["control"]]:
        value = typed.loc[text[col] == a, col].iloc[0]
        mask = evaluate(expr, typed.assign(**{col: value}))
        if first is None:
            first = mask
        elif not mask.equals(first):
            return ["The filter keeps different rows in different arms, which breaks the randomization. "
                    "It may drop whole arms, but any other condition must be the same for every arm it keeps."]
    return []


def subset(s, args, text, typed):
    sub = {k: s.get("subset", {}).get(k) for k in ("sample", "seed", "filter")}
    for k in sub:
        if getattr(args, k) is not None:
            sub[k] = getattr(args, k)
    if sub["sample"] is not None and sub["seed"] is None:
        raise Refusal("--sample needs --seed, so that the same rows can be drawn again.")
    if sub["sample"] is not None and sub["sample"] < 1:
        raise Refusal("--sample must be at least 1.")
    s["_filter"] = sub["filter"]
    col = s["treatment"]["column"]

    keep = pd.Series(True, index=text.index)
    if sub["filter"]:
        problems = check_filter_text(s, sub["filter"])
        if problems:
            raise Refusal(problems)
        keep = evaluate(sub["filter"], typed)
    rows = text[keep]
    problems = check_arms(s, rows)
    if not problems and sub["filter"] and col in filter_names(sub["filter"])[0]:
        problems = check_filter_by_arm(s, sub["filter"], text, typed)
    if problems:
        raise Refusal(problems)

    sub["rows_before"], sub["rows_filtered"] = len(text), len(rows)
    if sub["sample"] is not None:
        if sub["sample"] > len(rows):
            raise Refusal(f"--sample {sub['sample']:,} is more than the {len(rows):,} rows there are to draw from.")
        rows = rows.sample(n=sub["sample"], random_state=sub["seed"]).sort_index()  # original row order
    sub["rows_after"] = len(rows)
    counts = rows[col].value_counts()
    sub["per_arm"] = {a: int(counts.get(a, 0)) for a in [*s["treatment"]["arms"], s["treatment"]["control"]]}
    return sub, rows, typed.loc[rows.index]


def non_numeric(series):
    """Non-missing cells that are not numbers, and the number of cells that are."""
    present = series.dropna()
    numbers = pd.to_numeric(present, errors="coerce")
    return int(numbers.isna().sum()), int(numbers.notna().sum())


def check_rows(s, sub, rows, typed_rows):
    problems, warnings = [], []
    for a, n in sub["per_arm"].items():
        if n < MIN_PER_ARM:
            problems.append(f"Arm '{a}' has {n:,} rows after the subset; the kit needs at least {MIN_PER_ARM}.")
    bad, good = non_numeric(typed_rows[s["outcomes"]["primary"]])
    if bad or not good:
        problems.append(f"Primary outcome '{s['outcomes']['primary']}' is not numeric ({bad:,} cells are not numbers, "
                        f"{good:,} are). The primary analysis is a difference in means.")
    for y in s["outcomes"]["secondary"]:
        bad, good = non_numeric(typed_rows[y])
        if bad or not good:
            warnings.append(f"Secondary outcome '{y}' is not numeric ({bad:,} cells are not numbers, {good:,} are).")
    if "cluster" in s:
        arms_per_group = rows.groupby(s["cluster"]["column"])[s["treatment"]["column"]].nunique()
        mixed = int((arms_per_group > 1).sum())
        if mixed:
            problems.append(f"{mixed:,} of {len(arms_per_group):,} groups in cluster column '{s['cluster']['column']}' "
                            "have rows in more than one arm, so the groups were not what was randomized.")
    in_tests = {i["covariate"] for i in s.get("interactions", [])}
    for c in s["covariates"]["columns"]:
        if rows[c].nunique() < 2:
            warnings.append(f"Covariate '{c}' has one value in every row of the run folder"
                            + (", and plan.md names it in a confirmatory interaction, which cannot be estimated."
                               if c in in_tests else "."))
    return problems, warnings


# ---------------------------------------------------------------- files

def agents_md(s):
    root = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    new, n = re.subn(r"(?<=^## Project\n)[^\n]+", lambda _: texts.project_paragraph(s), root, flags=re.M)
    if n != 1:
        raise Refusal("The root AGENTS.md does not have exactly one paragraph under '## Project'.")
    return new


def claude_md():
    paragraphs = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    kept = "\n\n".join(p for p in paragraphs if not p.startswith("appendix/")) + "\n"
    if "appendix" in kept:
        raise Refusal("The root CLAUDE.md mentions the appendix outside the paragraph the kit leaves out.")
    return kept


def project_files():
    """pyproject.toml and uv.lock without the name, description or author of this repository."""
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    name = tomllib.loads(py)["project"]["name"]
    py = py.replace(f'name = "{name}"', 'name = "analysis"')
    py = re.sub(r'description = ".*"', 'description = "Data analysis"', py)
    py = re.sub(r"authors = \[[^\]]*\]\n", "", py)
    py = re.sub(r'readme = "README.md"\n', "", py)
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8").replace(f'name = "{name}"', 'name = "analysis"')
    if name in py or name in lock:
        raise Refusal("The project name is still in pyproject.toml or uv.lock after neutralising them.")
    return py, lock


def build(s, sub, rows, blob, csv_name, dictionary):
    """Every file of the run folder, as {relative path: bytes}."""
    if sub["filter"] or sub["sample"] is not None:
        blob = rows.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if dictionary:
        readme = texts.copied_readme(s, sub, dictionary)
    else:
        undescribed = [c for c in rows.columns if c not in s["columns"]]
        readme = texts.built_readme(s, sub, csv_name, list(rows.columns), undescribed)
    py, lock = project_files()
    files = {
        "AGENTS.md": agents_md(s),
        "CLAUDE.md": claude_md(),
        ".claude/settings.json": texts.settings_json(),
        "plan.md": texts.plan_md(s, csv_name),
        "data/README.md": readme,
        "pyproject.toml": py,
        "uv.lock": lock,
        ".python-version": (ROOT / ".python-version").read_text(encoding="utf-8"),
    }
    files = {k: v.encode("utf-8") for k, v in files.items()}
    files[f"data/raw/{csv_name}"] = blob
    return files


def scan(files, words):
    hits = []
    for word in words:
        pattern = re.compile(r"(?<!\w)" + re.escape(word) + r"(?!\w)", re.IGNORECASE)
        for path, content in files.items():
            n = len(pattern.findall(path)) + len(pattern.findall(content.decode("utf-8", errors="ignore")))
            if n:
                hits.append(f"{path}: '{word}' ({n:,} times)")
    return hits


def write(out, files):
    for d in ("data/raw", "data/derived", "src", "results", ".claude"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for path, content in files.items():
        (out / path).write_bytes(content)


def uv_sync(out):
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    try:
        done = subprocess.run(["uv", "sync"], cwd=out, env=env, capture_output=True, text=True)
    except FileNotFoundError:
        raise SystemExit(f"The folder {out} is written, but uv was not found. Install uv, then run 'uv sync' there.")
    if done.returncode:
        raise SystemExit(f"The folder {out} is written, but 'uv sync' failed there:\n{done.stderr}")


# ---------------------------------------------------------------- main

def prepare(args):
    """All checks. Returns everything needed to write, or raises Refusal."""
    out = Path(args.out).expanduser().resolve()
    spec_path = Path(args.spec).expanduser().resolve()
    problems = check_out(out)
    try:
        s = load_spec(spec_path)
    except Refusal as e:
        raise Refusal(problems + e.problems)
    problems += check_spec(s)
    here = spec_path.parent
    data_path = (Path(args.data).expanduser() if args.data else here / Path(s["data"]["csv"]).expanduser()).resolve()
    dictionary = None
    if "dictionary" in s["data"]:
        path = (here / Path(s["data"]["dictionary"]).expanduser()).resolve()
        try:
            dictionary = path.read_bytes().decode("utf-8")
        except OSError:
            problems.append(f"Data dictionary not found: {path}")
        except UnicodeDecodeError:
            problems.append(f"Data dictionary is not UTF-8 text: {path}")
    else:
        for c in named_columns(s):
            if c not in s["columns"]:
                problems.append(f"Spec: column '{c}' has no [columns.{c}] with its meaning and units "
                                "(or give [data] 'dictionary').")
    try:
        blob, text, typed = read_data(data_path)
    except Refusal as e:
        raise Refusal(problems + e.problems)
    for c in dict.fromkeys([*named_columns(s), *s["columns"]]):
        if c not in text.columns:
            problems.append(f"Column '{c}' is in the spec but not in the data.")
    if problems:
        raise Refusal(problems)

    sub, rows, typed_rows = subset(s, args, text, typed)
    problems, warnings = check_rows(s, sub, rows, typed_rows)
    if problems:
        raise Refusal(problems)
    unnamed = [c for c in text.columns if c not in named_columns(s)]
    if unnamed:
        warnings.append("Columns in the CSV that the spec does not name (the agent will see them): " + ", ".join(unnamed))
    if (Path.home() / ".claude" / "CLAUDE.md").exists():
        warnings.append("~/.claude/CLAUDE.md exists. Claude Code loads it in the run folder too.")

    files = build(s, sub, rows, blob, data_path.name, dictionary)
    hits = scan(files, s.get("forbidden", {}).get("words", []))
    if hits:
        raise Refusal(["Words the spec forbids are in the run folder's files:"] + hits[:20])
    return out, s, sub, files, warnings


def main():
    ap = argparse.ArgumentParser(description="Build a run folder for the analysis agent from a spec.")
    ap.add_argument("--spec", required=True, help="the experiment's spec, a TOML file")
    ap.add_argument("--out", required=True, help="the folder to write, new or empty, outside any git repository")
    ap.add_argument("--data", help="CSV to use instead of the one in the spec")
    ap.add_argument("--sample", type=int, help="keep this many rows at random")
    ap.add_argument("--seed", type=int, help="seed for --sample")
    ap.add_argument("--filter", help="pandas query on pre-treatment columns, or on the treatment to drop an arm")
    args = ap.parse_args()
    try:
        out, s, sub, files, warnings = prepare(args)
    except Refusal as e:
        raise SystemExit("Refused, nothing written:\n" + "\n".join(f"- {p}" for p in e.problems))

    write(out, files)
    uv_sync(out)

    for w in warnings:
        print(f"Warning: {w}")
    print(f"Rows: {sub['rows_before']:,} in the data, {sub['rows_after']:,} in the run folder")
    if sub["filter"]:
        print(f"  filter {sub['filter']}: {sub['rows_before']:,} -> {sub['rows_filtered']:,}")
    if sub["sample"] is not None:
        print(f"  random sample, seed {sub['seed']}: {sub['rows_filtered']:,} -> {sub['rows_after']:,}")
    print("Rows per arm:")
    for a, n in sub["per_arm"].items():
        print(f"  {a}: {n:,}" + (" (control)" if a == s["treatment"]["control"] else ""))
    print(f"Files written in {out}:")
    for path in sorted(files):
        print(f"  {path}")
    print("  src/, results/, data/derived/ (empty), .venv/ (from uv sync)")
    print(f"""
Next steps:
1. Read plan.md and data/README.md in the folder. Change them now or not at all.
2. Open Claude Code in {out}
3. Type /model and check that it shows {texts.MODEL} at {texts.EFFORT} effort.
4. Switch to auto mode.
5. Paste this prompt:

{texts.run_prompt(s)}

The agent's output is unchecked, and a rerun of the agent will not match exactly.""")


if __name__ == "__main__":
    main()
