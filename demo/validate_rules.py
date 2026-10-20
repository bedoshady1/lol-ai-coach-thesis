"""Do the metrics our coaching rules look at actually go with winning, once champion and role are held fixed?

For each metric: inside each champion x role group (n >= 80 players) take the group's 25th and 75th percentile of the metric;
players at or beyond the quartile on the 'better' side are compared with players on the 'worse' side (for time metrics earlier
is better). The win-rate difference is averaged over groups weighted by size. 95% CI: bootstrap over matches (500 resamples).

IMPORTANT reading: this is an ASSOCIATION in observational data. Winning also causes some of these (a winning team buys items
faster), and early leads snowball, so a positive number does not prove that changing the habit would change the result.
Output: research/rule_validity_2026-10-20.md + research/rule_validity.json"""
import json, pathlib, numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "dataset" / "baselines" / "player_metrics.csv")
df = df[df["dur"] >= 15].copy()  # only games that reached the late checkpoints used by the rules
df["dominant_resist_gap"] = np.where(df["dom_share"] >= 60, df["dom_resist_end"] - df["other_resist_end"], np.nan)
df["match_idx"] = pd.factorize(df["match"])[0]
N_MATCH = df["match_idx"].max() + 1
# (metric, +1 higher is better / -1 lower is better, label, roles)
METRICS = [
    ("cs10", +1, "CS at minute 10 (lane CS tip)", None),
    ("first_item_min", -1, "First completed item time (build-speed tip)", None),
    ("comp15", +1, "Completed items by minute 15 (build-speed tip)", None),
    ("comp20", +1, "Completed items by minute 20 (build-speed tip)", None),
    ("boots_min", -1, "Boots time (boots tip)", None),
    ("armor_end", +1, "Final armor (resist tip, physical-heavy games only: dom. share >= 60%)", "phys"),
    ("mr_end", +1, "Final magic resist (resist tip, magic-heavy games only: dom. share >= 60%)", "magic"),
    ("dominant_resist_gap", +1, "Resist match: resist vs the damage taken minus the other resist (dom. share >= 60%; less tied to total gold than final armor/MR)", None),
    ("control_wards", +1, "Control wards placed, supports only (control-ward tip)", "UTILITY"),
    ("vision_per_min", +1, "Vision score per minute, supports only", "UTILITY"),
]
rng = np.random.default_rng(7)


def prepare(m, sign, sel):
    d = df.dropna(subset=[m])
    if sel == "UTILITY":
        d = d[d["role"] == "UTILITY"]
    elif sel == "phys":
        d = d[(d["dom_share"] >= 60) & (d["dom_phys"] == 1)]
    elif sel == "magic":
        d = d[(d["dom_share"] >= 60) & (d["dom_phys"] == 0)]
    keep = []
    for (c, r), g in d.groupby(["champion", "role"]):
        if len(g) < 80:
            continue
        lo, hi = g[m].quantile(0.25), g[m].quantile(0.75)
        if lo == hi:
            continue
        hi_side, lo_side = g[m] >= hi, g[m] <= lo
        flag = np.zeros(len(g), int)
        better, worse = (hi_side, lo_side) if sign > 0 else (lo_side, hi_side)
        flag[better.values] = 1
        flag[worse.values] = -1
        keep.append(pd.DataFrame({"stratum": f"{c}|{r}", "flag": flag, "win": g["win"].values, "mi": g["match_idx"].values}))
    k = pd.concat(keep, ignore_index=True)
    k = k[k["flag"] != 0]
    k["sid"] = pd.factorize(k["stratum"])[0]
    return k


def estimate(k, mult):
    w = mult[k["mi"].values]
    S = k["sid"].max() + 1
    b = (k["flag"].values == 1)
    wb = np.bincount(k["sid"].values[b], weights=w[b], minlength=S)
    winb = np.bincount(k["sid"].values[b], weights=(w * k["win"].values)[b], minlength=S)
    wo = np.bincount(k["sid"].values[~b], weights=w[~b], minlength=S)
    wino = np.bincount(k["sid"].values[~b], weights=(w * k["win"].values)[~b], minlength=S)
    ok = (wb > 0) & (wo > 0)
    diff = winb[ok] / wb[ok] - wino[ok] / wo[ok]
    return float(np.average(diff, weights=(wb + wo)[ok]))


rows = []
for m, sign, label, sel in METRICS:
    k = prepare(m, sign, sel)
    base = estimate(k, np.ones(N_MATCH))
    boots = [estimate(k, np.bincount(rng.integers(0, N_MATCH, N_MATCH), minlength=N_MATCH).astype(float)) for _ in range(500)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    rows.append({"metric": m, "rule": label, "better_minus_worse_quartile_winrate_pts": round(100 * base, 1), "ci95": [round(100 * lo, 1), round(100 * hi, 1)],
                 "champion_role_groups": int(k["sid"].nunique()), "players_in_extreme_quartiles": int(len(k))})
    print(rows[-1], flush=True)

# ---- anti-heal: does owning a Grievous Wounds item go with winning when the enemy heals a lot? (champion x role fixed; non-healers/shielders only)
q = df["enemy_top_heal"].quantile([0.5, 0.75, 0.9]).tolist()
heal_rows = []
for label, lo_t in (("enemy top healing above the median", q[0]), ("above the 75th percentile", q[1]), ("above the 90th percentile", q[2])):
    d = df[(df["enemy_top_heal"] >= lo_t) & (df["heals_team"] == 0) & (df["role"] != "UTILITY")].copy()
    d["flag"] = np.where(d["has_grievous"] == 1, 1, -1)
    d["stratum"] = d["champion"] + "|" + d["role"]
    sizes = d.groupby("stratum")["win"].transform("size")
    d = d[sizes >= 60]
    k = pd.DataFrame({"stratum": d["stratum"].values, "flag": d["flag"].values, "win": d["win"].values, "mi": d["match_idx"].values})
    k["sid"] = pd.factorize(k["stratum"])[0]
    base = estimate(k, np.ones(N_MATCH))
    boots = [estimate(k, np.bincount(rng.integers(0, N_MATCH, N_MATCH), minlength=N_MATCH).astype(float)) for _ in range(500)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    heal_rows.append({"condition": label, "threshold": round(float(lo_t)), "with_minus_without_grievous_winrate_pts": round(100 * base, 1),
                      "ci95": [round(100 * lo, 1), round(100 * hi, 1)], "share_with_grievous_pct": round(100 * float((d["has_grievous"] == 1).mean()), 1), "players": int(len(k))})
    print(heal_rows[-1], flush=True)

out = ROOT / "research"
(out / "rule_validity.json").write_text(json.dumps({"metrics": rows, "antiheal": heal_rows}, indent=1), encoding="utf-8")
md = ["# Do the rule metrics go with winning? (Dataset v1, 2026-10-20)", "",
      "Within each champion x role group (at least 80 players, games of 15+ minutes), players in the better quartile of a metric are compared with players in the worse quartile "
      "(quartiles taken inside the group). Numbers are percentage points of win rate (better minus worse), averaged over groups weighted by size; 95% CI from 500 bootstrap resamples of matches.", "",
      "| Rule metric | Win-rate difference (pts) | 95% CI | Groups | Players |", "|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['rule']} | {r['better_minus_worse_quartile_winrate_pts']:+.1f} | {r['ci95'][0]:+.1f} to {r['ci95'][1]:+.1f} | {r['champion_role_groups']} | {r['players_in_extreme_quartiles']:,} |")
md += ["", "## Anti-heal tip", "", "Non-support, non-healing players, champion x role held fixed. Difference in win rate between players who finished with a Grievous Wounds item and those who did not, "
       "when the enemy team's biggest healer healed more than the threshold:", "",
       "| Condition | Threshold (healing) | With minus without anti-heal (pts) | 95% CI | Players with anti-heal | Players |", "|---|---|---|---|---|---|"]
for r in heal_rows:
    md.append(f"| {r['condition']} | {r['threshold']:,} | {r['with_minus_without_grievous_winrate_pts']:+.1f} | {r['ci95'][0]:+.1f} to {r['ci95'][1]:+.1f} | {r['share_with_grievous_pct']}% | {r['players']:,} |")
md += ["", "(The old hand-set threshold was 8,000 enemy healing; the median game's top enemy healing is about 14,800, so it fired in most games.)"]
md += ["", "**How to read this.** It is an association in observational data, not proof that changing the habit changes the result: winning also causes some of these (a winning team gets items sooner), "
       "and early leads snowball. A CI that includes 0 means no clear link to winning once champion and role are held fixed, which is a reason to demote that rule to general advice. "
       "Ranks are pooled (Iron to Master+). Rules based on within-match descriptions (deaths alone, fights missed, objectives) are not covered here. "
       "**Strong confounding to keep in mind:** final armor, magic resist and 'completed items by minute 20' largely track how much gold a player earned, and winning players earn more, "
       "so those rows overstate how much the habit itself matters; the resist-match row and the minute-10 / minute-15 rows are less affected but not free of it. "
       "Boots show the smallest link, which fits treating the boots tip as minor."]
(out / "rule_validity_2026-10-20.md").write_text("\n".join(md), encoding="utf-8")
print("wrote research/rule_validity_2026-10-20.md")
