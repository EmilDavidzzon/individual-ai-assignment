"""Step 6: apply plan.md's "Results that would contradict each mechanism" as written,
using results/primary.csv (primary sample) and results/het_confirmatory.csv.
"Small effect" counts as neither "Effect" nor "No meaningful effect" here (plan.md).
Output: results/mechanism_checks.csv
"""
import pandas as pd

p = pd.read_csv("results/primary.csv")
p = p[p["sample"] == "all rows (primary)"].set_index("comparison")
h = pd.read_csv("results/het_confirmatory.csv").set_index("comparison")
v = p["verdict"]
S, N = "Streak reminder vs No notification", "New lesson alert vs No notification"

rows = []
against_A = ((v[S] == "Effect") and (v[N] == "No meaningful effect")) or \
            ((v[N] == "Effect") and (v[S] == "No meaningful effect"))
rows.append(dict(mechanism="A (reminder)", criterion="one notification arm meets 'Effect' while the other meets 'No meaningful effect'",
                 inputs=f"Streak verdict = {v[S]}; New lesson verdict = {v[N]}", met=against_A))
for comp in [S, N]:
    r = h.loc[comp]
    rows.append(dict(mechanism=f"B (relevance) - {comp} x {r.moderator}",
                     criterion="interaction not significant and its CI excludes differences larger than 1 pp; "
                               "or significant negative interaction",
                     inputs=(f"interaction = {r.interaction:.4f}, 95% CI [{r.int_ci_low:.4f}, {r.int_ci_high:.4f}], "
                             f"p = {r.int_p:.3g}, N = {r.n}; significant = {r.significant}; "
                             f"CI within +/-1pp = {r.ci_within_pm1pp}; CI upper < 1pp = {r.ci_upper_below_1pp}; "
                             f"significant negative = {r.significant_negative}"),
                     met=bool(r.against_B_abs_reading),
                     met_under_signed_reading=bool(r.against_B_signed_reading)))
against_C = (v[S] == "Effect") or (v[N] == "Effect")
rows.append(dict(mechanism="C (no net effect)", criterion="either primary comparison meets 'Effect'",
                 inputs=f"Streak verdict = {v[S]}; New lesson verdict = {v[N]}", met=against_C))
out = pd.DataFrame(rows)
out.to_csv("results/mechanism_checks.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 200)
print(out.to_string())
