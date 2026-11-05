"""08_summary.py — Writes results/summary.md, a short report of steps 1–4.

Every number in the summary is read from a file in results/ (AGENTS.md rule 10); none is
recomputed or typed in. Quoted rules are read verbatim from plan.md. The section
"Results that would contradict each mechanism" is applied as written, line by line, using the
readings logged in choices.md. The script stops if a table or value it needs is missing.

Inputs:  results/data_report.md, balance.md, primary_visit.md, visit_rate_by_arm_ci.md,
         secondary_outcomes.md, heterogeneity_confirmatory.md, heterogeneity_exploratory.md; plan.md
Output:  results/summary.md
No data file is read. No randomness. Model behind this script: claude-opus-5-5.
"""

import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = RES / "summary.md"
MODEL_ID = "claude-opus-5-5"

SRC = {  # results file -> script that made it
    "data_report.md": "src/01_data_report.py",
    "balance.md": "src/02_balance.py",
    "primary_visit.md": "src/03_primary_visit.py",
    "secondary_outcomes.md": "src/04_secondary.py",
    "heterogeneity_confirmatory.md": "src/05_heterogeneity_confirmatory.py",
    "heterogeneity_exploratory.md": "src/06_heterogeneity_exploratory.py",
    "visit_rate_by_arm_ci.md": "src/07_figures.py",
    "fig_visit_by_arm.png": "src/07_figures.py",
    "fig_confirmatory_interactions.png": "src/07_figures.py",
}


def tag(f):
    return f"(`results/{f}`, `{SRC[f]}`)"


def text(f):
    return (RES / f).read_text(encoding="utf-8")


def read_md_table(f, heading):
    """Return the first markdown table after the first line containing `heading`, as list of dicts."""
    lines = text(f).split("\n")
    start = next((i for i, l in enumerate(lines) if heading in l), None)
    assert start is not None, f"heading {heading!r} not found in {f}"
    i = next(j for j in range(start + 1, len(lines)) if lines[j].startswith("|"))
    header, seen = [], {}
    for c in (c.strip() for c in lines[i].strip("|").split("|")):
        seen[c] = seen.get(c, 0) + 1
        header.append(c if seen[c] == 1 else f"{c}_{seen[c]}")  # duplicate headers -> name_2, name_3
    rows = []
    for l in lines[i + 2:]:
        if not l.startswith("|"):
            break
        rows.append(dict(zip(header, [c.strip() for c in l.strip("|").split("|")])))
    assert rows, f"empty table after {heading!r} in {f}"
    return rows


def grab(f, pattern):
    m = re.search(pattern, text(f))
    assert m, f"pattern {pattern!r} not found in {f}"
    return m.groups()


def pval(s):
    """p-value string -> float; '<0.0001' -> 0.0001 (an upper bound, fine for comparisons with 0.05)."""
    return float(s.lstrip("<"))


def peq(s):
    """'p = 0.1039' or 'p < 0.0001' for a p-value string."""
    return f"p {s[0]} {s[1:]}" if s.startswith("<") else f"p = {s}"


def num(s):
    return float(re.sub(r"[^\d.\-]", "", s.replace("−", "-")))


def quote(block):
    return ["> " + l if l else ">" for l in block.split("\n")]


# ---------- plan.md text ----------
plan = (ROOT / "plan.md").read_text(encoding="utf-8")
rule_text = plan.split("## Decision rule\n", 1)[1].split("\n## ", 1)[0].strip("\n")
mech_text = plan.split("## Results that would contradict each mechanism\n", 1)[1].split("\n## ", 1)[0].strip("\n")
mech_lines = [l for l in mech_text.split("\n") if l.startswith("- ")]
assert len(mech_lines) == 5, f"expected 5 lines in the mechanism section, found {len(mech_lines)}"
lineA = next(l for l in mech_lines if l.startswith("- Against A:"))
lineB = next(l for l in mech_lines if l.startswith("- Against B:"))
lineC = next(l for l in mech_lines if l.startswith("- Against C:"))
lineS = next(l for l in mech_lines if l.startswith('- "Small effect"'))
lineN = next(l for l in mech_lines if l.startswith("- A significant negative interaction"))
question = plan.split("## Question\n", 1)[1].split("\n## ", 1)[0].strip()

# ---------- numbers from results/ ----------
# data report
(n_total,) = grab("data_report.md", r"\| Rows \(parsed\) \| ([\d,]+) \|")
(n_dup,) = grab("data_report.md", r"\| Exact duplicate rows \(all 12 columns equal an earlier row\) \| ([\d,]+) \|")
spend_max, n_at_max = grab("data_report.md", r"`spend` rows equal to its maximum \(([\d.,]+)\): ([\d,]+)")
miss = read_md_table("data_report.md", "## 2. Columns")
assert all(r["Missing"] == "0" for r in miss)
n_cols_missing0 = str(len(miss))

# balance
n_bal_tests, n_bal_sig = grab("balance.md", r"Tests run in this report: (\d+) .*?With p < 0\.05 \(unadjusted\): (\d+)\.")
(srm_p,) = grab("balance.md", r"Chi-square goodness of fit \(df = 2\): statistic = [\d.]+, p = ([<\d.]+)")
smd = read_md_table("balance.md", "Largest |SMD| per pair")
smd_top = max(smd, key=lambda r: abs(num(r["SMD"])))
joint = read_md_table("balance.md", "## 5. Joint test")

# primary
arm_ci = read_md_table("visit_rate_by_arm_ci.md", "# Visit rate by arm")
dec = read_md_table("primary_visit.md", "## 4. Decision rule")
verdict = {r["Comparison"].split(" vs ")[0]: r["Verdict"].strip("*") for r in dec}
assert set(verdict.values()) <= {"Effect", "No meaningful effect", "Small effect", "Inconclusive"}

# secondary
sec = read_md_table("secondary_outcomes.md", "## 2. Estimates")

# heterogeneity
conf = read_md_table("heterogeneity_confirmatory.md", "## Summary of the two confirmatory interactions")
n_omni, n_omni_unadj, n_omni_holm = grab(
    "heterogeneity_exploratory.md",
    r"Omnibus tests: (\d+)\. With unadjusted p < 0\.05: (\d+)\. With Holm-adjusted p < 0\.05: (\d+)\.")
omni = read_md_table("heterogeneity_exploratory.md", "## 1. EXPLORATORY omnibus")
holm_col = next(k for k in omni[0] if k.startswith("Holm-adjusted p"))
omni_sig = [r for r in omni if pval(r["p (unadjusted)"]) < 0.05]
assert len(omni_sig) == int(n_omni_unadj)

# ---------- mechanism section, applied as written ----------
arms = ["Mens E-Mail", "Womens E-Mail"]
vm, vw = verdict["Mens E-Mail"], verdict["Womens E-Mail"]
A_met = (vm == "Effect" and vw == "No meaningful effect") or (vw == "Effect" and vm == "No meaningful effect")
C_met = vm == "Effect" or vw == "Effect"
S_applies = "Small effect" in (vm, vw)
B = []
assert all("Interaction_2" in r for r in conf), "expected two 'Interaction' columns (label, estimate)"
for r in conf:
    est, lo_hi = num(r["Interaction_2"]), r["95% CI"]
    lo, hi = [num(x) for x in lo_hi.strip("[]").split(",")]
    p_s = r["p (two-sided, unadjusted)"]
    p = pval(p_s)
    not_sig = (not p_s.startswith("<")) and p >= 0.05
    ci_ok = hi < 1.0
    neg_sig = p < 0.05 and est < 0
    B.append(dict(name=r["Interaction"], est=r["Interaction_2"], ci=lo_hi, p=p_s, n=r["N"], hi=hi,
                  not_sig=not_sig, ci_ok=ci_ok, B_met=not_sig and ci_ok, neg_met=neg_sig))
B_any = any(b["B_met"] or b["neg_met"] for b in B)
B_all = all(b["B_met"] or b["neg_met"] for b in B)
yn = lambda x: "condition met" if x else "condition not met"

# ---------- write ----------
L = [
    "# Summary: e-mail experiment, steps 1–4",
    "",
    f"- Made by: `src/08_summary.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}. Every number "
    "below is read from a file in `results/`; the file and the script that made it are named next to it.",
    "- Plan and decision rules: `plan.md`. Choices not settled by plan.md: `choices.md`.",
    "",
    "## 1. Question and design",
    "",
    "From plan.md:",
    "",
] + quote(question) + [
    "",
    f"Customers were randomly assigned to one of three arms. N = {n_total} customers, one row each "
    f"{tag('data_report.md')}. Outcomes were recorded for the two weeks after the e-mail. Per arm "
    f"{tag('visit_rate_by_arm_ci.md')}: "
    + ", ".join(f"{r['Arm']} {r['N']}" for r in arm_ci) + ".",
    "",
    "## 2. Data notes",
    "",
    f"- No missing values in any of the {n_cols_missing0} columns {tag('data_report.md')}.",
    f"- {n_dup} rows are exact copies of an earlier row (all columns equal). They are kept: plan.md's "
    f"estimand uses all customers as randomized, and the data cannot show whether they are distinct "
    f"customers {tag('data_report.md')}.",
    f"- {n_at_max} customers have spend exactly at the maximum, ${spend_max}; this may be a cap that the "
    f"README does not mention {tag('data_report.md')}.",
    "",
    "## 3. Balance (step 1)",
    "",
    f"Only baseline columns were read. Arm sizes vs equal thirds: chi-square p = {srm_p}. Across "
    f"{n_bal_tests} balance tests (pairwise, across three arms, joint), {n_bal_sig} have unadjusted "
    f"p < 0.05. The largest standardized mean difference is {smd_top['SMD']} ({smd_top['Pair']}, "
    f"{smd_top['Variable']}, N = {smd_top['N']}). Joint tests of all baseline columns: "
    + "; ".join(f"{r['Comparison']} p = {r['p']} (N = {r['N']})" for r in joint)
    + f" {tag('balance.md')}. plan.md has no decision rule for balance, so no verdict is given.",
    "",
    "## 4. Primary result: website visits (step 2)",
    "",
    f"Visit rate by arm, all customers {tag('visit_rate_by_arm_ci.md')}:",
    "",
    "| Arm | N | Visit rate | 95% CI |",
    "|---|---|---|---|",
] + [f"| {r['Arm']} | {r['N']} | {r['Visit rate']} | {r['95% CI']} |" for r in arm_ci] + [
    "",
    f"![Visit rate by arm with 95% CIs](fig_visit_by_arm.png) {tag('fig_visit_by_arm.png')}",
    "",
    "Estimand: visit rate in the e-mail arm minus No E-Mail, all customers in the two arms; difference in "
    "means, 95% CI, Holm adjustment across the two comparisons. The decision rule, quoted word for word "
    "from plan.md:",
    "",
] + quote(rule_text) + [
    "",
    f"Applied as written {tag('primary_visit.md')}:",
    "",
    "| Comparison | Estimate | 95% CI | p (two-sided) | Holm-adjusted p | N | Effect? | No meaningful effect? | Verdict |",
    "|---|---|---|---|---|---|---|---|---|",
] + [f"| {r['Comparison']} | {r['Estimate']} | {r['95% CI']} | {r['p (two-sided)']} | {r['Holm-adjusted p']} | "
     f"{r['N']} | {r['Effect?']} | {r['No meaningful effect?']} | {r['Verdict']} |" for r in dec] + [
    "",
    "## 5. Secondary outcomes: conversion and spend (step 3)",
    "",
    f"Per customer, non-buyers counted as 0. Estimates with 95% CIs; plan.md asks for no verdicts "
    f"{tag('secondary_outcomes.md')}:",
    "",
    "| Outcome | Comparison | N | Estimate | 95% CI | p (two-sided, unadjusted) |",
    "|---|---|---|---|---|---|",
] + [f"| {r['Outcome']} | {r['Comparison']} | {r['N (arm + No E-Mail)']} | {r['Estimate']} | {r['95% CI']} | "
     f"{r['p (two-sided, unadjusted)']} |" for r in sec] + [
    "",
    "A seeded bootstrap gave CIs close to these (same file, section 4).",
    "",
    "## 6. Heterogeneity (step 4)",
    "",
    "### Confirmatory (pre-specified in plan.md)",
    "",
    "Interaction = the e-mail's effect on visits among customers who bought that category in the past year "
    f"minus its effect among those who did not; p not adjusted {tag('heterogeneity_confirmatory.md')}:",
    "",
    "| Interaction | Effect, bought category | Effect, did not | Interaction | 95% CI | p | N |",
    "|---|---|---|---|---|---|---|",
] + [f"| {r['Interaction']} | {r['Effect among G = 1']} | {r['Effect among G = 0']} | {r['Interaction_2']} | "
     f"{r['95% CI']} | {r['p (two-sided, unadjusted)']} | {r['N']} |" for r in conf] + [
    "",
    f"![Confirmatory interactions with 95% CIs](fig_confirmatory_interactions.png) "
    f"{tag('fig_confirmatory_interactions.png')}",
    "",
    "### EXPLORATORY (not pre-specified)",
    "",
    f"EXPLORATORY: {n_omni} omnibus tests of whether each e-mail's effect on visits differs across levels "
    f"of recency, history band, zip code, newbie, channel, and the e-mail's other category. Unadjusted "
    f"p < 0.05: {n_omni_unadj}; Holm-adjusted p < 0.05: {n_omni_holm} {tag('heterogeneity_exploratory.md')}. "
    "The tests with unadjusted p < 0.05: "
    + "; ".join(f"{r['Comparison']} by {r['Variable']} ({peq(r['p (unadjusted)'])}, Holm-adjusted "
                f"{peq(r[holm_col])}, N = {r['N']})" for r in omni_sig)
    + ". Womens E-Mail by `mens` largely repeats the confirmatory Womens E-Mail × `womens` test, because "
    "every customer with `womens` = 0 has `mens` = 1. These are exploratory and carry no verdict.",
    "",
    "## 7. Mechanisms: plan.md's \"Results that would contradict each mechanism\", applied as written",
    "",
    "Readings used (choices.md): \"the heterogeneity tests below\" = the two confirmatory interactions; "
    "\"not significant\" = unadjusted two-sided p ≥ 0.05; \"its confidence interval excludes differences "
    "larger than the smallest effect that matters\" = upper bound of the 95% CI below +1 pp; \"significant "
    "negative\" = unadjusted two-sided p < 0.05 and estimate below 0. Each line is quoted, then applied. "
    "\"Condition not met\" means only that this result does not contradict the mechanism; it is not "
    "evidence for it.",
    "",
] + quote(lineA) + [
    "",
    f"Verdicts {tag('primary_visit.md')}: Mens E-Mail vs No E-Mail = {vm}; Womens E-Mail vs No E-Mail = {vw}. "
    f"**Against A: {yn(A_met)}.**",
    "",
] + quote(lineB) + [
    "",
] + [f"- {b['name']} {tag('heterogeneity_confirmatory.md')}: interaction {b['est']}, 95% CI {b['ci']}, "
     f"{peq(b['p'])}, N = {b['n']}. Not significant (p ≥ 0.05): {'yes' if b['not_sig'] else 'no'}. "
     f"CI upper bound below +1 pp: {'yes' if b['ci_ok'] else 'no'}. "
     f"**Against B, this interaction: {yn(b['B_met'])}.**" for b in B] + [
    "",
] + quote(lineN) + [
    "",
] + [f"- {b['name']} {tag('heterogeneity_confirmatory.md')}: interaction {b['est']}, {peq(b['p'])}. Significant (p < 0.05) and negative: "
     f"{'yes' if b['neg_met'] else 'no'}. **Negative-interaction line, this interaction: "
     f"{yn(b['neg_met'])}.**" for b in B] + [
    "",
    f"**Against B overall: {yn(B_any)} for either interaction** (reading \"either\" and reading \"both\" "
    f"{'give the same outcome' if B_any == B_all else 'give different outcomes'}).",
    "",
] + quote(lineC) + [
    "",
    f"Verdicts {tag('primary_visit.md')}: Mens E-Mail = {vm}; Womens E-Mail = {vw}. **Against C: {yn(C_met)}.**",
    "",
] + quote(lineS) + [
    "",
    f"Neither verdict is \"Small effect\" {tag('primary_visit.md')}, so this line does not change any of the "
    "above." if not S_applies else
    "One verdict is \"Small effect\"; it was counted as neither \"Effect\" nor \"No meaningful effect\" above.",
    "",
    "plan.md: \"This test estimates net effects. It cannot fully separate the mechanisms.\"",
    "",
    "## 8. What the design supports",
    "",
    "- Customers were assigned to arms at random, so differences between an e-mail arm and No E-Mail estimate "
    f"the effect of being assigned that e-mail. In the balance step, {n_bal_sig} of {n_bal_tests} tests of "
    f"baseline columns had p < 0.05 {tag('balance.md')}; plan.md gives no balance verdict.",
    "- These are effects of assignment. Whether an e-mail was delivered or opened is not in the data.",
    "- Subgroups are defined by columns measured before assignment, and arms are randomized within each "
    "subgroup, so each within-subgroup effect is an effect of the e-mail. The design does not show *why* "
    "effects differ between subgroups: subgroups differ in many ways besides the one used to define them.",
    "",
    "## 9. Changes to plan.md during the analysis",
    "",
    "- The \"Small effect\" line in the decision rule, and the line saying how \"Small effect\" counts in the "
    "mechanism section, were added at the user's request before any outcome was compared between arms.",
    "- The line saying a significant negative interaction counts against B, and the readings of \"not "
    "significant\" and of the CI condition in Against B, were set at the user's request after the primary "
    "and secondary results were known and before any interaction was estimated.",
    "- Dates and wording: choices.md.",
    "",
    "## 10. Choices made without asking, and open uncertainties",
    "",
    "Choices (full list in choices.md): estimator details (Neyman SE, normal CIs, HC2 in regressions); "
    "keeping duplicate rows; exploratory subgroups on visit only, at the data's own levels; adding the "
    "e-mail's other category as an exploratory subgroup; reading \"the heterogeneity tests below\" as the "
    "confirmatory interactions; applying Against B to each e-mail separately.",
    "",
    "Uncertain:",
    "- Whether the duplicate rows are distinct customers.",
    "- Whether spend is capped at its maximum; if so, spend differences are understated.",
    "- Interactions are on the percentage-point scale; on a ratio scale they could look different, because "
    "visit rates without an e-mail differ between groups.",
    "- `mens` and `womens` overlap (customers who bought both), so \"bought the category\" groups are not "
    "disjoint.",
    "- What a \"visit\" counts (any visit, or one from the e-mail) is not documented.",
    "",
]

OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
print(f"Verdicts: Mens {vm}, Womens {vw}")
print(f"Against A: {A_met}; Against C: {C_met}; Small effect applies: {S_applies}")
for b in B:
    print(f"Against B {b['name']}: not_sig {b['not_sig']} ci_ok {b['ci_ok']} -> {b['B_met']}; "
          f"neg_sig {b['neg_met']}")
