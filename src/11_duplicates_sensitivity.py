"""11_duplicates_sensitivity.py — Robustness check: results with and without exact duplicate rows.

Added on 2026-11-22, after all results were known. Not in plan.md; plan.md is unchanged.

Input:  data/derived/email_test.csv (made by src/00_deidentify.py); plan.md (decision rule text);
        results/data_report.md (duplicate count, made by src/01_data_report.py);
        results/primary_visit.md, results/secondary_outcomes.md, results/heterogeneity_confirmatory.md
        (committed values, used only to assert that the full-sample numbers here are identical).
Output: results/duplicates_sensitivity.md

Duplicate: a row equal to an earlier row on all 12 columns, as in results/data_report.md section 7
(src/01 reads every value as text; the same here). De-duplicated sample: keep the first copy of each
set of identical rows. Estimators are exactly those of the original scripts:
  - visit (src/03): difference in means, Neyman SE (ddof = 1), normal 95% CI, two-sided p, Holm across
    the two comparisons, decision rule read from plan.md and applied as written;
  - conversion, spend (src/04): same estimator, unadjusted p, no bootstrap, numbers only;
  - interactions (src/05): OLS visit ~ T + G + T:G with HC2 SE, plain 95% CI, unadjusted p, numbers only.
The "Results that would contradict each mechanism" section of plan.md is not applied.
No randomness, so no seed. Model behind this script: claude-opus-5-5.
"""

import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "derived" / "email_test.csv"
PLAN = ROOT / "plan.md"
DATA_REPORT = ROOT / "results" / "data_report.md"
PRIMARY = ROOT / "results" / "primary_visit.md"
SECONDARY = ROOT / "results" / "secondary_outcomes.md"
HETERO = ROOT / "results" / "heterogeneity_confirmatory.md"
OUT = ROOT / "results" / "duplicates_sensitivity.md"
MODEL_ID = "claude-opus-5-5"

CONTROL = "No E-Mail"
TREATED = ["Mens E-Mail", "Womens E-Mail"]
ARMS = TREATED + [CONTROL]
OUTCOMES = ["conversion", "spend"]
PAIRS = [("Mens E-Mail", "mens"), ("Womens E-Mail", "womens")]
Z = stats.norm.ppf(0.975)
THRESHOLD = 0.01  # 1 percentage point, from plan.md decision rule
ALPHA = 0.05
FULL, DEDUP = "Full", "De-duplicated"
DEDUP_LABEL = "De-duplicated (not a randomized comparison)"

PARAGRAPH = (
    "Robustness check added on 22 Nov 2026, after all results were known. It is not in plan.md, and "
    "plan.md is unchanged. The main results stay those in results/primary_visit.md, "
    "results/secondary_outcomes.md and results/heterogeneity_confirmatory.md, which use all 64,000 rows. "
    "The de-duplicated sample keeps the first copy of each set of identical rows. It treats every copy as "
    "the same customer recorded twice; the data has no customer ID, so it cannot show whether that is true."
)


# ---------- formatting (same as src/03, src/04, src/05) ----------
def fmt(x, dec=2):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    return f"{x:,.{dec}f}"


def fp(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def pp(x, dec=3):
    return f"{100 * x:.{dec}f} pp"


def show(outcome, x, dec=3):
    return f"{100 * x:.{dec}f} pp" if outcome == "conversion" else f"${x:.{dec}f}"


def pct(k, n, dec=2):
    return f"{100 * k / n:.{dec}f}%"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


# ---------- reading committed markdown tables ----------
def section(text, heading):
    """Text from the line `heading` to the next heading of level 2 (or end)."""
    start = text.index(heading + "\n") + len(heading) + 1
    nxt = text.find("\n## ", start)
    return text[start:] if nxt == -1 else text[start:nxt]


def table_rows(sec):
    rows = []
    for line in sec.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows[1:]  # drop the header row


def find_row(rows, *keys):
    hits = [r for r in rows if r[: len(keys)] == list(keys)]
    assert len(hits) == 1, f"expected one row for {keys}, found {len(hits)}"
    return hits[0]


def split_ci(cell):
    m = re.fullmatch(r"\[(.+), (.+)\]", cell)
    assert m, f"cannot parse CI cell {cell!r}"
    return m.group(1), m.group(2)


# ---------- estimators (copied from src/03, src/04, src/05) ----------
def primary(df):
    arm = df.groupby("segment")["visit"].agg(n="size", visits="sum", rate="mean",
                                             var=lambda v: v.var(ddof=1))
    res = []
    for t in TREATED:
        n1, n0 = int(arm.loc[t, "n"]), int(arm.loc[CONTROL, "n"])
        m1, m0 = arm.loc[t, "rate"], arm.loc[CONTROL, "rate"]
        diff = m1 - m0
        se = np.sqrt(arm.loc[t, "var"] / n1 + arm.loc[CONTROL, "var"] / n0)
        p = 2 * stats.norm.sf(abs(diff / se))
        sub = df.loc[df.segment.isin([t, CONTROL])]
        x = sm.add_constant((sub.segment == t).astype(float).rename("arm"))
        ols = sm.OLS(sub["visit"].astype(float), x).fit(cov_type="HC2")
        assert abs(ols.params["arm"] - diff) < 1e-12, "OLS slope != raw difference"
        assert abs(ols.bse["arm"] - se) < 1e-12, "HC2 SE != Neyman SE"
        assert int(ols.nobs) == n1 + n0
        res.append(dict(t=t, n1=n1, n0=n0, m1=m1, m0=m0, diff=diff, se=se, p=p,
                        lo=diff - Z * se, hi=diff + Z * se,
                        ols_b=float(ols.params["arm"]), ols_n=int(ols.nobs)))
    holm = multipletests([r["p"] for r in res], alpha=ALPHA, method="holm")[1]
    for r, ph in zip(res, holm):
        r["p_holm"] = float(ph)
        r["effect"] = bool(r["p_holm"] < ALPHA and r["diff"] > 0)
        r["nme"] = bool(r["hi"] < THRESHOLD)
        if r["effect"] and r["nme"]:
            r["verdict"] = "Small effect"
        elif r["effect"]:
            r["verdict"] = "Effect"
        elif r["nme"]:
            r["verdict"] = "No meaningful effect"
        else:
            r["verdict"] = "Inconclusive"
    return res


def secondary(df):
    g = {a: df.loc[df.segment == a] for a in ARMS}
    n = {a: len(g[a]) for a in ARMS}
    res = []
    for y in OUTCOMES:
        for t in TREATED:
            v1, v0 = g[t][y].astype(float), g[CONTROL][y].astype(float)
            diff = v1.mean() - v0.mean()
            se = np.sqrt(v1.var(ddof=1) / n[t] + v0.var(ddof=1) / n[CONTROL])
            p = 2 * stats.norm.sf(abs(diff / se))
            sub = df.loc[df.segment.isin([t, CONTROL])]
            x = sm.add_constant((sub.segment == t).astype(float).rename("arm"))
            ols = sm.OLS(sub[y].astype(float), x).fit(cov_type="HC2")
            assert abs(ols.params["arm"] - diff) < 1e-10, f"OLS slope != raw diff ({y}, {t})"
            assert abs(ols.bse["arm"] - se) < 1e-10, f"HC2 SE != Neyman SE ({y}, {t})"
            assert int(ols.nobs) == n[t] + n[CONTROL]
            res.append(dict(y=y, t=t, m1=v1.mean(), m0=v0.mean(), diff=diff, se=se, p=p,
                            lo=diff - Z * se, hi=diff + Z * se, n1=n[t], n0=n[CONTROL],
                            ols_b=float(ols.params["arm"]), ols_n=int(ols.nobs)))
    return res


def interactions(df):
    res = []
    for arm, G in PAIRS:
        sub = df.loc[df.segment.isin([arm, CONTROL])].copy()
        sub["T"] = (sub.segment == arm).astype(float)
        sub["G"] = sub[G].astype(float)
        sub["TG"] = sub["T"] * sub["G"]
        eff = {}
        for g in (1, 0):
            c1 = sub.loc[(sub["T"] == 1) & (sub["G"] == g), "visit"]
            c0 = sub.loc[(sub["T"] == 0) & (sub["G"] == g), "visit"]
            diff = c1.mean() - c0.mean()
            se = np.sqrt(c1.var(ddof=1) / len(c1) + c0.var(ddof=1) / len(c0))
            eff[g] = (diff, se, len(c1), len(c0))
        m = sm.OLS(sub["visit"].astype(float), sm.add_constant(sub[["T", "G", "TG"]])).fit(cov_type="HC2")
        b, se_b, p_b = float(m.params["TG"]), float(m.bse["TG"]), float(m.pvalues["TG"])
        raw_int = eff[1][0] - eff[0][0]
        raw_se = np.sqrt(eff[1][1] ** 2 + eff[0][1] ** 2)
        assert abs(b - raw_int) < 1e-12, "interaction != difference of raw subgroup differences"
        assert abs(se_b - raw_se) < 1e-10, "HC2 SE != sqrt(SE1^2 + SE0^2)"
        assert abs(float(m.params["T"]) - eff[0][0]) < 1e-12, "T coefficient != effect among G = 0"
        assert int(m.nobs) == len(sub)
        res.append(dict(arm=arm, G=G, b=b, se=se_b, lo=b - Z * se_b, hi=b + Z * se_b, p=p_b,
                        n=int(m.nobs), e1=eff[1], e0=eff[0], raw=raw_int,
                        ncell=eff[1][2] + eff[1][3] + eff[0][2] + eff[0][3]))
    return res


# ---------- decision rule, read verbatim from plan.md ----------
plan = PLAN.read_text(encoding="utf-8")
rule_text = plan.split("## Decision rule\n", 1)[1].split("\n## ", 1)[0].strip("\n")
assert 'Small effect: if both "Effect" and "No meaningful effect" hold' in rule_text

# ---------- read ----------
s = pd.read_csv(IN, dtype=str, keep_default_na=False)  # as text, as in src/01 (duplicate definition)
d = pd.read_csv(IN)                                     # typed, for the estimators
assert list(s.columns) == list(d.columns) and len(s.columns) == 12
N = len(d)
print(f"Rows loaded: {N:,} ({len(d.columns)} columns).")
assert N == 64_000 and d.isna().sum().sum() == 0
assert set(d["segment"].unique()) == set(ARMS)

# ---------- duplicates ----------
is_copy = s.duplicated(keep="first")  # True = equal to an earlier row on all 12 columns
assert (is_copy == d.duplicated(keep="first")).all(), "text and typed reads disagree on duplicates"
n_copies = int(is_copy.sum())
m = re.search(r"\| Exact duplicate rows \(all 12 columns equal an earlier row\) \| ([\d,]+) \|",
              DATA_REPORT.read_text(encoding="utf-8"))
assert m, "duplicate count not found in results/data_report.md"
n_report = int(m.group(1).replace(",", ""))
print(f"Copies found: {n_copies:,}; results/data_report.md section 7: {n_report:,}.")
assert n_copies == n_report, "copy count differs from results/data_report.md"

dd = d.loc[~is_copy].copy()
print(f"Filter: drop rows equal to an earlier row on all 12 columns (keep the first copy). "
      f"Rows before: {N:,}; after: {len(dd):,}; dropped: {N - len(dd):,}.")
assert len(dd) == N - n_copies
assert not dd.duplicated().any()

samples = {FULL: d, DEDUP: dd}
P = {k: primary(v) for k, v in samples.items()}
S = {k: secondary(v) for k, v in samples.items()}
H = {k: interactions(v) for k, v in samples.items()}

# ---------- assert full sample = committed results to 3 decimals ----------
n_checked = 0
prim_rows = table_rows(section(PRIMARY.read_text(encoding="utf-8"), "## 2. Primary comparisons"))
for r in P[FULL]:
    row = find_row(prim_rows, f"{r['t']} vs {CONTROL}")
    lo, hi = split_ci(row[4])
    for mine, theirs in [(pp(r["diff"]), row[2]), (pp(r["lo"]), lo), (pp(r["hi"]), hi),
                         (fmt(r["n1"] + r["n0"]), row[1].split(" ")[0])]:
        assert mine == theirs, f"primary {r['t']}: {mine} != committed {theirs}"
        n_checked += 1
sec_rows = table_rows(section(SECONDARY.read_text(encoding="utf-8"),
                              "## 2. Estimates: e-mail arm minus No E-Mail"))
for r in S[FULL]:
    row = find_row(sec_rows, f"`{r['y']}`", f"{r['t']} vs {CONTROL}")
    lo, hi = split_ci(row[5])
    for mine, theirs in [(show(r["y"], r["diff"]), row[3]), (show(r["y"], r["lo"]), lo),
                         (show(r["y"], r["hi"]), hi), (fmt(r["n1"] + r["n0"]), row[2].split(" ")[0])]:
        assert mine == theirs, f"secondary {r['y']} {r['t']}: {mine} != committed {theirs}"
        n_checked += 1
het_rows = table_rows(section(HETERO.read_text(encoding="utf-8"),
                              "## Summary of the two confirmatory interactions"))
for r in H[FULL]:
    row = find_row(het_rows, f"{r['arm']} × `{r['G']}`")
    lo, hi = split_ci(row[4])
    for mine, theirs in [(pp(r["e1"][0]), row[1]), (pp(r["e0"][0]), row[2]), (pp(r["b"]), row[3]),
                         (pp(r["lo"]), lo), (pp(r["hi"]), hi), (fmt(r["n"]), row[6])]:
        assert mine == theirs, f"interaction {r['arm']}: {mine} != committed {theirs}"
        n_checked += 1
print(f"Full sample matches committed results/ values: {n_checked} values checked "
      f"(estimates, CI bounds, N) to 3 decimals.")

# ---------- write ----------
L = [
    "# Robustness check: exact duplicate rows",
    "",
    f"- Made by: `src/11_duplicates_sensitivity.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
    "",
    PARAGRAPH,
    "",
    "- Input: `data/derived/email_test.csv`, all 12 columns.",
    "- Copy: a row equal to an earlier row on all 12 columns (definition of results/data_report.md "
    f"section 7). Copies found: {fmt(n_copies)}, equal to the count in results/data_report.md "
    "(asserted by the script).",
    f"- Samples: Full = all {fmt(N)} rows. De-duplicated = {fmt(len(dd))} rows ({fmt(N)} minus "
    f"{fmt(n_copies)} copies).",
    "- AGENTS.md rule 17: a row is dropped only if it matches an earlier row on every column, "
    "including the outcomes `visit`, `conversion` and `spend`, so the de-duplicated sample is selected "
    "on outcomes. Its estimates are labelled \"not a randomized comparison\".",
    f"- Full-sample estimates, CI bounds and N are asserted equal, to 3 decimals, to the committed values "
    f"in results/primary_visit.md, results/secondary_outcomes.md and "
    f"results/heterogeneity_confirmatory.md ({n_checked} values).",
    "- Estimators: the same as src/03, src/04 (normal CIs, no bootstrap) and src/05.",
    "",
    "## 1. The copies",
    "",
    f"Sample: all {fmt(N)} rows. A copy is counted in the arm of its own row.",
    "",
]
rows = []
for a in ARMS + ["Total"]:
    mask = (d.segment == a) if a != "Total" else pd.Series(True, index=d.index)
    n_a, c_a = int(mask.sum()), int((mask & is_copy).sum())
    rows.append([a, fmt(n_a), fmt(c_a), pct(c_a, n_a), fmt(n_a - c_a)])
L += md_table(["Arm", "Rows (full)", "Copies", "Copies as share of the arm", "Rows kept (de-duplicated)"],
              rows)
L += ["", f"Sample: the {fmt(n_copies)} copies, except the last column (all {fmt(N)} rows).", ""]
rows = []
h2999 = d["history"] == 29.99
for a in ARMS + ["Total"]:
    mask = (d.segment == a) if a != "Total" else pd.Series(True, index=d.index)
    c = mask & is_copy
    rows.append([a, fmt(int(c.sum())), fmt(int((c & (d.visit == 0)).sum())), fmt(int((c & (d.visit == 1)).sum())),
                 fmt(int((c & (d.conversion == 1)).sum())), fmt(int((c & h2999).sum())),
                 fmt(int((mask & h2999).sum()))])
L += md_table(["Arm", "Copies", "Copies with `visit` = 0", "Copies with `visit` = 1",
               "Copies with `conversion` = 1", "Copies with `history` = 29.99",
               "Rows with `history` = 29.99 (full data)"], rows)

# section 2
L += ["", "## 2. Primary outcome `visit`", "",
      "Difference = e-mail arm minus No E-Mail, in percentage points (pp). Two-sided p; Holm adjustment "
      "across the two comparisons, within each sample. N = customers in the e-mail arm plus No E-Mail.", "",
      "Decision rule, quoted word for word from plan.md:", ""]
L += ["> " + l if l else ">" for l in rule_text.split("\n")]
L += ["", "Conditions evaluated exactly as written: Effect = (Holm-adjusted p < 0.05 and estimate > 0); "
      "No meaningful effect = (upper bound of the 95% CI < 1 pp). plan.md's estimand is the full sample; "
      "the de-duplicated verdict applies the same rule to the de-duplicated rows, as asked for this check.", ""]
rows = []
for i, t in enumerate(TREATED):
    for k in (FULL, DEDUP):
        r = P[k][i]
        rows.append([f"{t} vs {CONTROL}", FULL if k == FULL else DEDUP_LABEL, pp(r["diff"]),
                     f"[{pp(r['lo'])}, {pp(r['hi'])}]", fp(r["p"]), fp(r["p_holm"]),
                     f"{fmt(r['n1'] + r['n0'])} ({fmt(r['n1'])} + {fmt(r['n0'])})",
                     "yes" if r["effect"] else "no", "yes" if r["nme"] else "no", f"**{r['verdict']}**"])
L += md_table(["Comparison", "Sample", "Estimate", "95% CI", "p (two-sided)", "Holm-adjusted p", "N",
               "Effect?", "No meaningful effect?", "Verdict"], rows)
L.append("")
for i, t in enumerate(TREATED):
    f, g = P[FULL][i], P[DEDUP][i]
    same = "yes" if f["verdict"] == g["verdict"] else "no"
    L.append(f"- {t} vs {CONTROL}: verdict the same in both samples: {same} ({f['verdict']} / {g['verdict']}). "
             f"Change in the estimate, de-duplicated minus full: {pp(g['diff'] - f['diff'])}.")

# section 3
L += ["", "## 3. Secondary outcomes `conversion` and `spend`", "",
      "Numbers only, no verdicts (plan.md). Conversion in pp; spend in USD per customer, zeros included. "
      "Two-sided p, not adjusted. N = customers in the e-mail arm plus No E-Mail.", ""]
rows = []
for i in range(len(S[FULL])):
    for k in (FULL, DEDUP):
        r = S[k][i]
        rows.append([f"`{r['y']}`", f"{r['t']} vs {CONTROL}", FULL if k == FULL else DEDUP_LABEL,
                     show(r["y"], r["diff"]), show(r["y"], r["se"]),
                     f"[{show(r['y'], r['lo'])}, {show(r['y'], r['hi'])}]", fp(r["p"]),
                     f"{fmt(r['n1'] + r['n0'])} ({fmt(r['n1'])} + {fmt(r['n0'])})"])
L += md_table(["Outcome", "Comparison", "Sample", "Estimate", "SE", "95% CI", "p (two-sided, unadjusted)", "N"],
              rows)

# section 4
L += ["", "## 4. Confirmatory interactions on `visit`", "",
      "Numbers only, no verdict. OLS `visit ~ T + G + T:G`, HC2 SE, plain 95% CI, two-sided p not adjusted. "
      "Interaction = effect of the e-mail among G = 1 minus effect among G = 0 (pp). "
      "N = customers in the e-mail arm plus No E-Mail.", ""]
rows = []
for i in range(len(PAIRS)):
    for k in (FULL, DEDUP):
        r = H[k][i]
        rows.append([f"{r['arm']} × `{r['G']}`", FULL if k == FULL else DEDUP_LABEL, pp(r["e1"][0]),
                     pp(r["e0"][0]), pp(r["b"]), pp(r["se"]), f"[{pp(r['lo'])}, {pp(r['hi'])}]", fp(r["p"]),
                     fmt(r["n"])])
L += md_table(["Interaction", "Sample", "Effect among G = 1", "Effect among G = 0", "Interaction", "SE (HC2)",
               "95% CI", "p (two-sided, unadjusted)", "N"], rows)

# section 5: rule 8 checks
L += ["", "## 5. Check against simple calculations (AGENTS.md rule 8)", "",
      "Raw means and N per arm, same sample, next to each model. The script asserts OLS slope = raw "
      "difference and HC2 SE = Neyman SE for every comparison, and, for the interactions, model interaction "
      "= difference of the two raw within-group effects and model N = sum of the four cells.", ""]
rows = []
for k in (FULL, DEDUP):
    for r in P[k]:
        rows.append([FULL if k == FULL else DEDUP_LABEL, "`visit`", f"{r['t']} vs {CONTROL}",
                     f"{r['m1']:.6f} ({fmt(r['n1'])})", f"{r['m0']:.6f} ({fmt(r['n0'])})",
                     f"{r['diff']:.6f}", f"{r['ols_b']:.6f} ({fmt(r['ols_n'])})"])
    for r in S[k]:
        rows.append([FULL if k == FULL else DEDUP_LABEL, f"`{r['y']}`", f"{r['t']} vs {CONTROL}",
                     f"{r['m1']:.6f} ({fmt(r['n1'])})", f"{r['m0']:.6f} ({fmt(r['n0'])})",
                     f"{r['diff']:.6f}", f"{r['ols_b']:.6f} ({fmt(r['ols_n'])})"])
L += md_table(["Sample", "Outcome", "Comparison", "Mean e-mail arm (N)", "Mean No E-Mail (N)",
               "Raw difference", "OLS slope (N)"], rows)
L.append("")
rows = []
for k in (FULL, DEDUP):
    for r in H[k]:
        rows.append([FULL if k == FULL else DEDUP_LABEL, f"{r['arm']} × `{r['G']}`",
                     f"{r['e1'][0]:.6f} ({fmt(r['e1'][2])} + {fmt(r['e1'][3])})",
                     f"{r['e0'][0]:.6f} ({fmt(r['e0'][2])} + {fmt(r['e0'][3])})",
                     f"{r['raw']:.6f}", f"{r['b']:.6f} ({fmt(r['n'])})", fmt(r["ncell"])])
L += md_table(["Sample", "Interaction", "Raw effect G = 1 (N e-mail + N No E-Mail)",
               "Raw effect G = 0 (N e-mail + N No E-Mail)", "Raw difference of effects", "Model interaction (N)",
               "Sum of the four cells"], rows)
L.append("")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
for k in (FULL, DEDUP):
    for r in P[k]:
        print(f"[{k}] visit {r['t']}: means {r['m1']:.6f} (n {r['n1']}) - {r['m0']:.6f} (n {r['n0']}) = "
              f"{r['diff']:.6f} | OLS {r['ols_b']:.6f} N {r['ols_n']} | CI [{r['lo']:.6f}, {r['hi']:.6f}] "
              f"Holm p {r['p_holm']:.3g} -> {r['verdict']}")
    for r in S[k]:
        print(f"[{k}] {r['y']} {r['t']}: {r['m1']:.6f} (n {r['n1']}) - {r['m0']:.6f} (n {r['n0']}) = "
              f"{r['diff']:.6f} | OLS {r['ols_b']:.6f} N {r['ols_n']}")
    for r in H[k]:
        print(f"[{k}] {r['arm']} x {r['G']}: raw {r['raw']:.6f} | model {r['b']:.6f} N {r['n']} "
              f"(cells sum {r['ncell']})")
