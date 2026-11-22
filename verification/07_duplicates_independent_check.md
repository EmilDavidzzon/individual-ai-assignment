# Duplicates check, independent recomputation

- Date: 2026-11-22, about 15:25 to 15:30 CET, before the prompt that made `src/11_duplicates_sensitivity.py` was sent to Claude Code
- Run by: Claude (claude.ai chat session, not Claude Code), at my request, through a Linux shell on my Mac
- Input: `data/derived/email_test.csv` at commit `727f741`, read only
- Software: system Python 3 with pandas 2.3.3 and numpy, no code from `src/`

Unlike files 01 to 06, this is not a copy of a Claude Code reply. It is the code that was run and its printed output, word for word. Its purpose is an answer key that shares no code with `src/11_duplicates_sensitivity.py`. Its full-sample numbers match the committed results, and its de-duplicated numbers match `results/duplicates_sensitivity.md` to 3 decimals.

## First run

```python
import pandas as pd, numpy as np, math
Z = 1.959963984540054
def p2(z): return math.erfc(abs(z)/math.sqrt(2))
d0 = pd.read_csv("data/derived/email_test.csv")
dup = d0.duplicated(keep="first")
dd = d0.loc[~dup]
C, T = "No E-Mail", ["Mens E-Mail", "Womens E-Mail"]
print("rows", len(d0), "->", len(dd), "| copies", int(dup.sum()))
print("\ncopies by arm (count, share of arm):")
for a in T + [C]:
    n = (d0.segment == a).sum(); k = (dup & (d0.segment == a)).sum()
    print(f"  {a:14s} n {n:6d} copies {k:5d} ({100*k/n:.2f}%)  kept {n-k}")
print("copies by visit:", dup[d0.visit == 0].sum(), "visit=0;", dup[d0.visit == 1].sum(), "visit=1;",
      "conversion=1:", int(dup[d0.conversion == 1].sum()), "| history==29.99:", int(dup[d0.history == 29.99].sum()))
print("visit=1 share among copies %.3f vs all rows %.3f" % (d0.visit[dup].mean(), d0.visit.mean()))
for a in T + [C]:
    m = d0.segment == a
    print(f"  {a:14s} copies visit=0 {int((dup & m & (d0.visit==0)).sum()):5d} visit=1 {int((dup & m & (d0.visit==1)).sum()):4d}")

def diff(df, y, t):
    a = df.loc[df.segment == t, y]; b = df.loc[df.segment == C, y]
    est = a.mean() - b.mean(); se = math.sqrt(a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))
    return est, se, est - Z*se, est + Z*se, p2(est/se), len(a) + len(b)

for name, df in (("FULL", d0), ("DEDUP", dd)):
    print(f"\n=== {name} (N {len(df)})")
    res = [diff(df, "visit", t) for t in T]
    ps = [r[4] for r in res]; order = np.argsort(ps)
    holm = [0, 0]; holm[order[0]] = min(1, 2*ps[order[0]]); holm[order[1]] = min(1, max(holm[order[0]], ps[order[1]]))
    for t, r, h in zip(T, res, holm):
        eff = h < 0.05 and r[0] > 0; nme = r[3] < 0.01
        v = "Small effect" if eff and nme else "Effect" if eff else "No meaningful effect" if nme else "Inconclusive"
        print(f"  visit {t:14s} {100*r[0]:.3f} pp [{100*r[2]:.3f}, {100*r[3]:.3f}] p {r[4]:.2e} holm {h:.2e} N {r[5]} -> {v}")
    for y, sc, u in (("conversion", 100, "pp"), ("spend", 1, "$")):
        for t in T:
            r = diff(df, y, t)
            print(f"  {y:10s} {t:14s} {sc*r[0]:.3f} {u} [{sc*r[2]:.3f}, {sc*r[3]:.3f}] p {r[4]:.4f} N {r[5]}")
    for t, g in (("Mens E-Mail", "mens"), ("Womens E-Mail", "womens")):
        sub = df[df.segment.isin([t, C])]
        effs = []
        for gv in (1, 0):
            s = sub[sub[g] == gv]; a = s.loc[s.segment == t, "visit"]; b = s.loc[s.segment == C, "visit"]
            effs.append((a.mean()-b.mean(), a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b)))
        b_ = effs[0][0]-effs[1][0]; se = math.sqrt(effs[0][1]+effs[1][1])
        print(f"  interaction {t} x {g}: {100*b_:.3f} pp [{100*(b_-Z*se):.3f}, {100*(b_+Z*se):.3f}] p {p2(b_/se):.4f} N {len(sub)}")
```

Output:

```
rows 64000 -> 57438 | copies 6562

copies by arm (count, share of arm):
  Mens E-Mail    n  21307 copies  2124 (9.97%)  kept 19183
  Womens E-Mail  n  21387 copies  2213 (10.35%)  kept 19174
  No E-Mail      n  21306 copies  2225 (10.44%)  kept 19081
copies by visit: 6170 visit=0; 392 visit=1; conversion=1: 0 | history==29.99: 6530
visit=1 share among copies 0.060 vs all rows 0.147
  Mens E-Mail    copies visit=0  1950 visit=1  174
  Womens E-Mail  copies visit=0  2059 visit=1  154
  No E-Mail      copies visit=0  2161 visit=1   64

=== FULL (N 64000)
  visit Mens E-Mail    7.659 pp [6.995, 8.323] p 2.74e-113 holm 5.48e-113 N 42613 -> Effect
  visit Womens E-Mail  4.523 pp [3.889, 5.157] p 1.93e-44 holm 1.93e-44 N 42693 -> Effect
  conversion Mens E-Mail    0.681 pp [0.500, 0.861] p 0.0000 N 42613
  conversion Womens E-Mail  0.311 pp [0.150, 0.472] p 0.0002 N 42693
  spend      Mens E-Mail    0.770 $ [0.485, 1.055] p 0.0000 N 42613
  spend      Womens E-Mail  0.424 $ [0.169, 0.680] p 0.0011 N 42693
  interaction Mens E-Mail x mens: 1.099 pp [-0.225, 2.423] p 0.1039 N 42613
  interaction Womens E-Mail x womens: 6.204 pp [4.951, 7.456] p 0.0000 N 42693

=== DEDUP (N 57438)
  visit Mens E-Mail    7.873 pp [7.153, 8.593] p 6.39e-102 holm 1.28e-101 N 38264 -> Effect
  visit Womens E-Mail  4.565 pp [3.875, 5.255] p 1.74e-38 holm 1.74e-38 N 38255 -> Effect
  conversion Mens E-Mail    0.752 pp [0.552, 0.953] p 0.0000 N 38264
  conversion Womens E-Mail  0.346 pp [0.166, 0.526] p 0.0002 N 38255
  spend      Mens E-Mail    0.851 $ [0.535, 1.168] p 0.0000 N 38264
  spend      Womens E-Mail  0.473 $ [0.188, 0.758] p 0.0012 N 38255
  interaction Mens E-Mail x mens: 1.134 pp [-0.303, 2.571] p 0.1219 N 38264
  interaction Womens E-Mail x womens: 6.314 pp [4.949, 7.680] p 0.0000 N 38255
```

## Second run

```python
import pandas as pd
d = pd.read_csv("data/derived/email_test.csv")
dup = d.duplicated(keep="first")
print("rows with history == 29.99:", int((d.history == 29.99).sum()), "of", len(d))
print("distinct history values:", d.history.nunique(), "| rows with a history value shared by >1 row:", int(d.history.duplicated(keep=False).sum()))
x = d[dup & (d.history != 29.99)]
print("copies with history != 29.99:", len(x)); print(x.history.value_counts().head(8).to_string())
```

Output:

```
rows with history == 29.99: 7947 of 64000
distinct history values: 34833 | rows with a history value shared by >1 row: 42285
copies with history != 29.99: 32
history
56.76     1
33.92     1
220.03    1
131.86    1
221.41    1
37.06     1
83.37     1
75.95     1
```
