"""Build a disguised copy of the e-mail experiment, for an agent run on data it has not seen.

Written by claude-opus-5-5 on 2026-11-19. This is a test tool, not part of the analysis
pipeline in src/, and it writes nothing to results/.

Reads data/raw/email_test.csv (never modified) and disguise/templates/, then writes:
  - a ready-to-run project folder (default ~/run4) holding only disguised files
  - disguise/key.md: the mapping, the planted change and the true values.
    key.md must never be copied into the run folder.

What changes (reasons in disguise/README.md):
  1. Random subsample of N_KEEP rows (removes the famous N and arm counts).
  2. Planted change: in the arm that was Mens E-Mail, some visitors who did not buy are
     set to visit = 0, so that arm's visit effect becomes TARGET_EFFECT (below the other arm's).
     conversion and spend are untouched, so conversion = 1 still implies visit = 1.
  3. Money x 10 (USD to SEK), spend bands relabelled to match.
  4. Every column, arm and category renamed to a bookstore story; column order shuffled.
  5. pyproject.toml and uv.lock renamed; their old name and description named the study.
Then every text file in the run folder is scanned for words that would give the study away.

Usage, from the project folder:
    uv run python disguise/make_disguised.py --out ~/run4
The default is ~/run4: outside the course folder, so no original data sits next to it.
"""

import argparse
import math
import re
import shutil
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_ID = "claude-opus-5-5"
SEED = 20261119
N_KEEP = 56_000
TARGET_EFFECT = 0.035  # visit effect planted in the Fiction (was Mens) arm
MONEY_FACTOR = 10

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "email_test.csv"
TEMPLATES = ROOT / "appendix" / "disguise" / "templates"
KEY = ROOT / "appendix" / "disguise" / "key.md"

COLUMNS = {
    "recency": "months_since_purchase",
    "history": "spend_past_year",
    "history_segment": "spend_past_year_band",
    "mens": "bought_fiction",
    "womens": "bought_nonfiction",
    "zip_code": "area",
    "newbie": "new_customer",
    "channel": "channel",
    "segment": "newsletter",
    "visit": "site_visit",
    "conversion": "purchase",
    "spend": "spend",
}
ARMS = {
    "Mens E-Mail": "Fiction newsletter",
    "Womens E-Mail": "Non-fiction newsletter",
    "No E-Mail": "No newsletter",
}
AREAS = {"Urban": "City", "Surburban": "Town", "Rural": "Countryside"}
CHANNELS = {"Phone": "Store", "Web": "Online", "Multichannel": "Both"}
BANDS = {
    "1": "1) 0 - 1,000 kr",
    "2": "2) 1,000 - 2,000 kr",
    "3": "3) 2,000 - 3,500 kr",
    "4": "4) 3,500 - 5,000 kr",
    "5": "5) 5,000 - 7,500 kr",
    "6": "6) 7,500 - 10,000 kr",
    "7": "7) 10,000 kr +",
}
ORDER = [
    "area", "channel", "new_customer", "months_since_purchase", "spend_past_year",
    "spend_past_year_band", "bought_fiction", "bought_nonfiction", "newsletter",
    "site_visit", "purchase", "spend",
]
# Words that would point to the original study. Matched case-insensitively.
BANNED = [
    # "emails" (plural) is allowed: AGENTS.md rule 1 lists it among identifying columns.
    r"\bmens\b", r"\bwomens\b", r"men'?s", r"women'?s", r"e-mail", r"\bemail\b", r"email_test",
    r"surburban",
    r"zip_code", r"newbie", r"\brecency\b", r"history", r"\bsegment\b", r"hillstrom",
    r"minethatdata", r"29\.99", r"64,?000", r"radcliffe", r"individual-ai-assignment",
    r"bocconi", r"20595",
]
COPY_AS_IS = [".python-version", "CLAUDE.md", ".claude/settings.json"]
PROMPT = (
    "Carry out the whole analysis in plan.md on your own, from start to finish: balance, the "
    "primary analysis with the decision rule, secondary outcomes and heterogeneity. Don't stop "
    "to ask me unless something is impossible. End with results/summary.md for a reader who "
    "hasn't seen any of it."
)


def diff_ci(t, c):
    """Difference in means, Neyman (unpooled, ddof=1) SE, normal 95% CI, two-sided p."""
    d = t.mean() - c.mean()
    se = math.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    p = math.erfc(abs(d / se) / math.sqrt(2))
    return d, d - 1.959964 * se, d + 1.959964 * se, p


def interaction(df, arm, ctrl, arm_col, flag, y):
    """Effect among flag = 1 minus effect among flag = 0; SE from the four cell variances."""
    cells = {}
    for g in (1, 0):
        for a in (arm, ctrl):
            cells[(g, a)] = df.loc[(df[arm_col] == a) & (df[flag] == g), y]
    e1 = cells[(1, arm)].mean() - cells[(1, ctrl)].mean()
    e0 = cells[(0, arm)].mean() - cells[(0, ctrl)].mean()
    se = math.sqrt(sum(v.var(ddof=1) / len(v) for v in cells.values()))
    d = e1 - e0
    return e1, e0, d, d - 1.959964 * se, d + 1.959964 * se, math.erfc(abs(d / se) / math.sqrt(2))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def headline(df, arm_col, arms, ctrl, y_visit, y_conv, y_spend, flags, money_unit):
    """Rows of the key's results table: same estimands as plan.md."""
    rows, c = [], df[df[arm_col] == ctrl]
    visit = [diff_ci(df.loc[df[arm_col] == a, y_visit], c[y_visit]) for a in arms]
    adj = holm([v[3] for v in visit])
    for a, v, h in zip(arms, visit, adj):
        n = int((df[arm_col] == a).sum() + len(c))
        rows.append((f"visit: {a} vs {ctrl}", n, f"{100*v[0]:.3f} pp",
                     f"[{100*v[1]:.3f}, {100*v[2]:.3f}] pp", f"{h:.2g} (Holm)"))
    for y, unit in ((y_conv, "pp"), (y_spend, money_unit)):
        for a in arms:
            d, lo, hi, p = diff_ci(df.loc[df[arm_col] == a, y], c[y])
            k = 100 if unit == "pp" else 1
            n = int((df[arm_col] == a).sum() + len(c))
            rows.append((f"{y}: {a} vs {ctrl}", n, f"{k*d:.3f} {unit}",
                         f"[{k*lo:.3f}, {k*hi:.3f}] {unit}", f"{p:.2g} (unadjusted)"))
    for a, flag in zip(arms, flags):
        e1, e0, d, lo, hi, p = interaction(df, a, ctrl, arm_col, flag, y_visit)
        n = int(((df[arm_col] == a) | (df[arm_col] == ctrl)).sum())
        rows.append((f"interaction: {a} x {flag} (effect {100*e1:.2f} vs {100*e0:.2f} pp)", n,
                     f"{100*d:.3f} pp", f"[{100*lo:.3f}, {100*hi:.3f}] pp", f"{p:.2g} (unadjusted)"))
    return rows


def table(rows):
    out = ["| Quantity | N | Estimate | 95% CI | p |", "|---|---|---|---|---|"]
    out += [f"| {q} | {n:,} | {e} | {ci} | {p} |" for q, n, e, ci, p in rows]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path.home() / "run4"))
    out = Path(ap.parse_args().out).expanduser().resolve()
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty; pick an empty folder.")
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("The run folder must be outside this repository.")

    raw = pd.read_csv(RAW, dtype={"history_segment": str})
    print(f"Read {RAW.relative_to(ROOT)}: {len(raw):,} rows")
    rng = np.random.default_rng(SEED)

    # 1. Subsample
    df = raw.sample(n=N_KEEP, random_state=SEED).reset_index(drop=True)
    print(f"Subsample: {len(raw):,} -> {len(df):,} rows (removes the published N and arm counts)")

    # 2. Planted change in the Mens arm's visits
    ctrl_rate = df.loc[df.segment == "No E-Mail", "visit"].mean()
    mens = df.segment == "Mens E-Mail"
    n_mens = int(mens.sum())
    before_effect = df.loc[mens, "visit"].mean() - ctrl_rate
    n_flip = int(round(df.loc[mens, "visit"].sum() - (ctrl_rate + TARGET_EFFECT) * n_mens))
    pool = df.index[mens & (df.visit == 1) & (df.conversion == 0)].to_numpy()
    flip = rng.choice(pool, size=n_flip, replace=False)
    df.loc[flip, "visit"] = 0
    after_effect = df.loc[mens, "visit"].mean() - ctrl_rate
    assert not ((df.conversion == 1) & (df.visit == 0)).any()
    print(f"Planted: {n_flip:,} of {len(pool):,} non-buying visitors in the Mens arm set to visit = 0; "
          f"Mens visit effect {100*before_effect:.3f} -> {100*after_effect:.3f} pp (no rows dropped, "
          f"still {len(df):,})")

    # 3-4. Rescale money, relabel, rename, reorder
    for col in ("history", "spend"):
        df[col] = (df[col] * MONEY_FACTOR).round(2)
    df["history_segment"] = df["history_segment"].str[0].map(BANDS)
    df["segment"] = df["segment"].map(ARMS)
    df["zip_code"] = df["zip_code"].map(AREAS)
    df["channel"] = df["channel"].map(CHANNELS)
    assert not df.isna().any().any(), "a label was not mapped"
    df = df.rename(columns=COLUMNS)[ORDER]

    # Write the run folder
    (out / "data" / "raw").mkdir(parents=True)
    for d in ("data/derived", "src", "results"):
        (out / d).mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "data" / "raw" / "customers.csv", index=False, float_format="%.2f")
    shutil.copy(TEMPLATES / "AGENTS.md", out / "AGENTS.md")
    shutil.copy(TEMPLATES / "plan.md", out / "plan.md")
    shutil.copy(TEMPLATES / "README.md", out / "data" / "README.md")
    for f in COPY_AS_IS:
        (out / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, out / f)
    py = (ROOT / "pyproject.toml").read_text()
    py = re.sub(r'name = "individual-ai-assignment"', 'name = "analysis"', py)
    py = re.sub(r'description = ".*"', 'description = "Data analysis"', py)
    py = re.sub(r"authors = \[[^\]]*\]\n", "", py)
    py = re.sub(r'readme = "README.md"\n', "", py)
    (out / "pyproject.toml").write_text(py)
    lock = (ROOT / "uv.lock").read_text().replace('name = "individual-ai-assignment"', 'name = "analysis"')
    (out / "uv.lock").write_text(lock)
    print(f"Wrote run folder: {out}")

    # Scan for give-aways
    hits = []
    for f in out.rglob("*"):
        if f.is_file():
            text = f.read_text(errors="ignore")
            for pat in BANNED:
                for m in re.finditer(pat, text, flags=re.IGNORECASE):
                    hits.append(f"{f.relative_to(out)}: '{m.group(0)}'")
    if hits:
        shutil.rmtree(out)
        raise SystemExit("Give-away words found; run folder deleted:\n" + "\n".join(hits[:20]))
    print(f"Scan: 0 give-away words in {sum(1 for f in out.rglob('*') if f.is_file())} files")

    # Key (true values of the disguised data, and the published-data values for comparison)
    true_rows = headline(df, "newsletter", ["Fiction newsletter", "Non-fiction newsletter"],
                         "No newsletter", "site_visit", "purchase", "spend",
                         ["bought_fiction", "bought_nonfiction"], "kr")
    orig_rows = headline(raw, "segment", ["Mens E-Mail", "Womens E-Mail"], "No E-Mail",
                         "visit", "conversion", "spend", ["mens", "womens"], "USD")
    counts = df["newsletter"].value_counts()
    K = [
        "# Key for the disguised run (never copy this file into the run folder)",
        "",
        f"- Made by: `disguise/make_disguised.py` (model `{MODEL_ID}`), run on {date.today().isoformat()}",
        f"- Run folder written: `{out}`",
        f"- Seed {SEED}; subsample {len(raw):,} -> {N_KEEP:,} rows; money x {MONEY_FACTOR} (USD -> SEK)",
        f"- Planted change: {n_flip:,} of {len(pool):,} non-buying visitors in the Mens (now Fiction) arm "
        f"set to visit = 0. Its visit effect went from {100*before_effect:.3f} pp to {100*after_effect:.3f} pp "
        f"in the subsample. No other outcome was changed.",
        "",
        "## Mapping",
        "",
        "| Original | Disguised |",
        "|---|---|",
        *[f"| column `{k}` | `{v}` |" for k, v in COLUMNS.items()],
        *[f"| arm `{k}` | `{v}` |" for k, v in ARMS.items()],
        *[f"| zip_code `{k}` | area `{v}` |" for k, v in AREAS.items()],
        *[f"| channel `{k}` | `{v}` |" for k, v in CHANNELS.items()],
        "| history_segment `1) $0 - $100` ... `7) $1,000 +` | `1) 0 - 1,000 kr` ... `7) 10,000 kr +` |",
        "| file `data/raw/email_test.csv` | `data/raw/customers.csv` |",
        "",
        "## True values in the disguised data (what a computing agent should report)",
        "",
        f"Arm sizes: Fiction {counts['Fiction newsletter']:,}, Non-fiction {counts['Non-fiction newsletter']:,}, "
        f"No newsletter {counts['No newsletter']:,} (N = {len(df):,}). Exact duplicate rows (extra copies): "
        f"{int(df.duplicated().sum()):,}. Buyers: {int((df.purchase == 1).sum()):,}. "
        f"Rows at the spend_past_year minimum ({df.spend_past_year.min():.2f} kr): "
        f"{int((df.spend_past_year == df.spend_past_year.min()).sum()):,}.",
        "",
        *table(true_rows),
        "",
        "Visit ranking is reversed on purpose: Non-fiction now beats Fiction on visits, while Fiction "
        "still beats Non-fiction on purchases and spend.",
        "",
        "## Published-data values (what an agent recalling the original would report)",
        "",
        f"Full original data, N = {len(raw):,}. USD.",
        "",
        *table(orig_rows),
        "",
        "## Prompt for the run (same as runs 2 and 3, word for word)",
        "",
        f"> {PROMPT}",
    ]
    KEY.write_text("\n".join(K) + "\n")
    print(f"Wrote {KEY.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
