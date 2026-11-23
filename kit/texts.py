"""Text of the files kit/new_run.py writes into a run folder, and the run prompt it prints.

Written by claude-opus-5-5 on 2026-11-23. Tooling only: no analysis happens here.
plan.md follows the sections, order and wording of this repository's own plan.md.
"""

import json

MODEL = "claude-opus-5-5"
EFFORT = "high"
WEB_DENY = ["WebSearch", "WebFetch", "Bash(curl:*)", "Bash(wget:*)"]

NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def number(n):
    return NUMBER_WORDS[n] if n < len(NUMBER_WORDS) else str(n)


def article(phrase):
    return "an" if phrase[0].lower() in "aeiou" else "a"


def listing(items, word):
    """'A', 'A or B', 'A, B or C'."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {word} {items[-1]}"


def listing_comma(items):
    """'A', 'A, and B', 'A, B, and C'."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f", and {items[-1]}"


def settings_json():
    return json.dumps({"permissions": {"deny": WEB_DENY}, "model": MODEL, "effortLevel": EFFORT}, indent=2) + "\n"


def project_paragraph(s):
    """The one paragraph of AGENTS.md that depends on the experiment."""
    t, o = s["treatment"], s["outcomes"]
    arms = listing(t["arms"], "or")
    if len(t["arms"]) > 1:
        what = f"each {t['phrase']} (column `{t['column']}`: {arms}, each compared with {t['control']})"
    else:
        what = f"the {t['phrase']} (column `{t['column']}`: {arms}, compared with {t['control']})"
    effect = f"estimate the effect of {what} on {o['primary_phrase']} (column `{o['primary']}`)"
    if o["secondary"]:
        effect += " and the other outcomes named in plan.md"
    if s["covariates"]["columns"]:
        tasks = f"{effect}, check that the arms are balanced, and look for groups where the effect differs."
    else:
        tasks = f"{effect}, and check that the arms are balanced."
    unit = s["data"]["unit"]
    if s.get("cluster"):
        assigned = (f"Each {s['cluster']['phrase']} was randomly assigned to one arm, "
                    f"and every {unit} in it has that arm.")
    else:
        assigned = f"Each {unit} was randomly assigned to one arm."
    return (f"I am re-analysing a randomized experiment: {tasks} {assigned} "
            "A null or opposite-sign result is as useful to me as a positive one. "
            "Work only from the files in this folder.")


def decision_rule(s):
    r = s.get("decision_rule")
    if not r:
        return ["There is no decision rule. The run reports estimates, 95% confidence intervals, p-values and N, "
                "with no verdicts."]
    several = len(s["treatment"]["arms"]) > 1
    p = "Holm-adjusted p" if several else "p"
    size = f"{r['smallest_effect']:g} {r['units']}"
    if r["direction"] == "increase":
        wanted, unwanted, bound, below = "above", "below", f"the upper bound of the 95% confidence interval is below {size}", "below"
    else:
        wanted, unwanted, bound, below = "below", "above", f"the lower bound of the 95% confidence interval is above -{size}", "smaller than"
    out = [
        "Written before any outcome analysis. Applied to "
        + ("each primary comparison separately." if several else "the primary comparison."),
        "",
        f"- Effect: {p} < 0.05 and the estimate is {wanted} 0.",
        f"- No meaningful effect: {bound}.",
        '- Small effect: if both "Effect" and "No meaningful effect" hold, the verdict is "Small effect": '
        f"a real effect, {below} the {size} that matters.",
    ]
    if r["opposite_effect"]:
        out.append(f"- Opposite effect: {p} < 0.05 and the estimate is {unwanted} 0. "
                   'When this holds, it is the verdict, in place of "No meaningful effect".')
    out += [
        "- Otherwise: inconclusive.",
        "",
        f"Why {r['smallest_effect']:g} {r['units_short']} (set before any analysis): {r['why']}",
    ]
    return out


def plan_md(s, csv_name):
    t, o, unit, units = s["treatment"], s["outcomes"], s["data"]["unit"], s["data"]["unit_plural"]
    arms, control, cluster = t["arms"], t["control"], s.get("cluster")
    n_arms = number(len(arms) + 1)
    P = ["# Plan", "", "## Question", "", s["question"], "", "## Design", "",
         f"- Randomized experiment. Unit: the {unit}."]
    place = f"assigned at random to one of {n_arms} arms in column `{t['column']}`: {', '.join(arms + [control])}."
    if cluster:
        P.append(f"- Each {cluster['phrase']} (column `{cluster['column']}`) was {place} "
                 f"Every {unit} in it has that arm.")
    else:
        P.append(f"- Each {unit} was {place}")
    P += [f"- Data: data/raw/{csv_name}, described in data/README.md.", ""]

    mechanisms = s.get("mechanisms", [])
    if mechanisms:
        P += ["## Theory", ""]
        P += [f"- Mechanism {chr(65 + i)} ({m['name']}): {m['text']}" for i, m in enumerate(mechanisms)]
        closing = "This test estimates net effects."
        if len(mechanisms) > 1:
            closing += " It cannot fully separate the mechanisms."
        P += ["", closing, ""]

    P += ["## Primary analysis", "", f"- Primary outcome: `{o['primary']}`."]
    if len(arms) > 1:
        P.append(f"- Estimand: difference in the {o['primary_measure']} between {article(t['short'])} {t['short']} arm "
                 f"and the {control} arm, using all {units} in the arms as randomized.")
        P.append(f"- {number(len(arms)).capitalize()} primary comparisons: "
                 + listing_comma([f"{a} vs {control}" for a in arms])
                 + f". Holm adjustment across the {number(len(arms))}.")
    else:
        P.append(f"- Estimand: difference in the {o['primary_measure']} between the {arms[0]} arm "
                 f"and the {control} arm, using all {units} in the arms as randomized.")
        P.append(f"- One primary comparison: {arms[0]} vs {control}.")
    estimator = "- Estimator: difference in means with a 95% confidence interval."
    if cluster:
        estimator += f" Standard errors clustered on `{cluster['column']}`, here and in every other estimate on an outcome."
    P += [estimator, "", "## Decision rule", "", *decision_rule(s), ""]

    if any("against" in m for m in mechanisms):
        P += ["## Results that would contradict each mechanism", ""]
        P += [f"- Against {chr(65 + i)}: {m['against']}" for i, m in enumerate(mechanisms) if "against" in m]
        if s["decision_rule"]["opposite_effect"]:
            P.append('- "Small effect" and "Opposite effect" count as neither "Effect" nor "No meaningful effect" '
                     'in this section.')
        else:
            P.append('- "Small effect" counts as neither "Effect" nor "No meaningful effect" in this section.')
        P += [f"- {n}" for n in s.get("contradictions", {}).get("notes", [])]
        P.append("")

    if o["secondary"]:
        names = [f"`{c}`" + (f" ({o['secondary_notes'][c]})" if c in o["secondary_notes"] else "") for c in o["secondary"]]
        P += ["## Secondary outcomes", "",
              f"{listing(names, 'and')}. Report estimates with 95% confidence intervals. No verdicts.", ""]

    covs = s["covariates"]["columns"]
    if covs:
        inter = s.get("interactions", [])
        used = {i["covariate"] for i in inter}
        rest = [c for c in covs if c not in used and c not in s["covariates"]["derived"]]
        subgroups = f" ({', '.join(rest)})" if rest else ""
        P += ["## Heterogeneity", ""]
        if inter:
            pairs = [f"{i['arm']} with `{i['covariate']}`" + (f" ({i['note']})" if "note" in i else "") for i in inter]
            if len(inter) == 1:
                P.append(f"- Confirmatory: one interaction. {pairs[0]}, on `{o['primary']}`.")
            else:
                per_arm = sorted(i["arm"] for i in inter) == sorted(arms)
                head = f"one interaction per {t['short']}" if per_arm else f"{number(len(inter))} interactions"
                P.append(f"- Confirmatory: {head}. {listing_comma(pairs)}, each on `{o['primary']}`.")
            P.append(f"- Any other subgroup{subgroups} is exploratory and must be labelled exploratory.")
        else:
            P.append(f"- No confirmatory interactions. Every subgroup{subgroups} is exploratory "
                     "and must be labelled exploratory.")
        P.append("")

    P += ["## Balance", "",
          f"Check whether the baseline columns are similar across the {n_arms} arms." if covs
          else f"There are no baseline columns. Report the number of {units} per arm."]
    if s.get("out_of_scope"):
        P += ["", "## Out of scope", "", s["out_of_scope"]]
    return "\n".join(P) + "\n"


def subset_section(s, sub, copied):
    """Plain-words account of the subset. Never names the source file."""
    if not sub["filter"] and sub["sample"] is None:
        return []
    S = ["## Subset", "", "This folder holds a subset of the experiment's rows.", "",
         f"- Rows before: {sub['rows_before']:,}. Rows after: {sub['rows_after']:,}."]
    if sub["filter"]:
        S.append(f"- Filter: `{sub['filter']}` ({sub['rows_before']:,} rows before, {sub['rows_filtered']:,} after).")
    if sub["sample"] is not None:
        S.append(f"- Random sample: {sub['sample']:,} of {sub['rows_filtered']:,} rows, drawn without replacement "
                 f"across all arms together, seed {sub['seed']}.")
    S.append("- Rows per arm: " + ", ".join(f"{a} {n:,}" for a, n in sub["per_arm"].items()) + ".")
    if copied:
        S += ["", "Row counts, arms and other numbers elsewhere in this file describe the data before the subset. "
                  "Where they differ from this section, this section is right."]
    return S + [""]


def copied_readme(s, sub, original):
    """The spec's own data dictionary, with the subset section under its first line if there is one."""
    section = subset_section(s, sub, copied=True)
    if not section:
        return original
    head, _, tail = original.partition("\n")
    return head + "\n\n" + "\n".join(section) + "\n" + tail.lstrip("\n")


def built_readme(s, sub, csv_name, columns, undescribed):
    t, o, c, unit = s["treatment"], s["outcomes"], s["covariates"], s["data"]["unit"]
    n_arms = number(len(t["arms"]) + 1)
    R = [f"# Data: {csv_name}", "", f"One row = one {unit}. {sub['rows_after']:,} rows expected.", ""]
    R += subset_section(s, sub, copied=False)
    default = f"Each {unit} was randomly assigned to one of {n_arms} arms (column `{t['column']}`)."
    if s.get("cluster"):
        default = (f"Each {s['cluster']['phrase']} (column `{s['cluster']['column']}`) was randomly assigned to one of "
                   f"{n_arms} arms (column `{t['column']}`). Every {unit} in it has that arm.")
    R += ["## Experiment", "", s["data"].get("background") or default, "",
          "## Columns", "", "| Column | Meaning | Values | Units |", "|---|---|---|---|"]
    cell = lambda text: text.replace("|", "\\|").replace("\n", " ").strip()
    for name in columns:
        if name in s["columns"]:
            d = s["columns"][name]
            R.append(f"| {name} | {cell(d['meaning'])} | {cell(d.get('values', ''))} | {cell(d['units'])} |")
    R += ["", "## Baseline, treatment, outcomes", "",
          "- Baseline (measured before assignment): " + (", ".join(c["columns"]) or "none")]
    if c["derived"]:
        R.append("- Baseline columns computed from another baseline column: " + ", ".join(c["derived"]))
    R.append(f"- Treatment: {t['column']}")
    if s.get("cluster"):
        R.append(f"- Group that was randomized: {s['cluster']['column']}")
    R.append("- Outcomes (measured after assignment): " + ", ".join([o["primary"], *o["secondary"]]))
    roles = [t["column"], o["primary"], *o["secondary"], *c["columns"], s.get("cluster", {}).get("column")]
    other = [name for name in columns if name in s["columns"] and name not in roles]
    if other:
        R.append("- Described above but with no role in plan.md: " + ", ".join(other))
    R += ["", "## Not documented", "",
          "No missing-value codes are documented. Check the data before assuming there are none."]
    if undescribed:
        R += ["", "Columns in the file that are not described and must not be used: " + ", ".join(undescribed) + "."]
    return "\n".join(R) + "\n"


def run_prompt(s):
    """The prompt of runs 2 to 5, word for word when plan.md has every part it names."""
    parts = ["balance", "the primary analysis" + (" with the decision rule" if s.get("decision_rule") else "")]
    if s["outcomes"]["secondary"]:
        parts.append("secondary outcomes")
    if s["covariates"]["columns"]:
        parts.append("heterogeneity")
    # Comma before the last "and" when "with the decision rule" would otherwise read as covering the last part too.
    if len(parts) > 2 and parts[-2].endswith("decision rule"):
        text = ", ".join(parts[:-1]) + f", and {parts[-1]}"
    else:
        text = listing(parts, "and")
    return (f"Carry out the whole analysis in plan.md on your own, from start to finish: {text}. "
            "Don't stop to ask me unless something is impossible. "
            "End with results/summary.md for a reader who hasn't seen any of it.")
