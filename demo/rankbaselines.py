"""Rank-band baselines: what is typical for a champion in a role, per rank band, from Dataset v1's TABLE set only (rankbands.split_of).

Input  dataset/baselines/player_metrics.csv (private; one row per player, written by baselines.py --extract; has match id, grp, patch)
Output demo/rulebook/tables/v1/baselines.json (aggregates only; committed). Same format as demo/baselines.json plus two sections:
  champ_role       champion x role, all ranks, n >= baselines.MIN_N (40), as before (used when the player's band is unknown)
  role             role, all ranks
  champ_role_band  champion x role x band, only groups with n >= PARAMS['ladder_min_n'] (100, PROPOSED)
  role_band        role x band
Usage: python demo/rankbaselines.py [--csv PATH] [--out PATH]
"""
import argparse, json, pathlib
import pandas as pd
import baselines, rankbands

HERE = pathlib.Path(__file__).parent
CSV = HERE.parent / "dataset" / "baselines" / "player_metrics.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "baselines.json"


def table_rows(df):
    """Only matches of the table set; adds the band column."""
    keep = df["match"].map(lambda m: rankbands.split_of(m) == "table")
    out = df[keep].copy()
    out["band"] = out["grp"].map(rankbands.band_of)
    return out


def build(df):
    """df: player rows of the table set with a 'band' column. Returns the table dict (aggregates only)."""
    min_band = rankbands.PARAMS["ladder_min_n"]
    res = {"meta": {"matches": int(df["match"].nunique()), "player_rows": int(len(df)), "grid_percentiles": baselines.GRID,
                    "min_n": baselines.MIN_N, "min_n_band": min_band, "patches": sorted(str(p) for p in df["patch"].unique()),
                    "split": "table set: sha1(match id) % 4 != 0", "bands": rankbands.BAND_LABEL,
                    "rows_per_band": {b: int(n) for b, n in df["band"].value_counts().items()},
                    "source": "Dataset v1, EUW ranked solo/duo; band = rank group of the sampled player (proxy for the other nine)"},
           "champ_role": {}, "role": {}, "champ_role_band": {}, "role_band": {}}
    for (c, r), g in df.groupby(["champion", "role"]):
        if len(g) >= baselines.MIN_N:
            res["champ_role"][f"{c}|{r}"] = baselines.summarise(g)
    for r, g in df.groupby("role"):
        res["role"][r] = baselines.summarise(g)
    for (c, r, b), g in df.groupby(["champion", "role", "band"]):
        if len(g) >= min_band:
            res["champ_role_band"][f"{c}|{r}|{b}"] = baselines.summarise(g)
    for (r, b), g in df.groupby(["role", "band"]):
        res["role_band"][f"{r}|{b}"] = baselines.summarise(g)
    res["global"] = {"enemy_top_heal_q": baselines.grid(df["enemy_top_heal"]), "grievous_share_pct": round(float(100 * df["has_grievous"].mean()), 1)}
    return rankbands.assert_clean(res)


def write(res, out):
    rankbands.assert_clean(res)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    df = table_rows(pd.read_csv(a.csv, dtype={"patch": str}))
    res = build(df)
    write(res, pathlib.Path(a.out))
    m = res["meta"]
    print(f"table set: {m['matches']} matches, {m['player_rows']} player rows; rows per band {m['rows_per_band']}")
    print(f"champion x role (n >= {baselines.MIN_N}): {len(res['champ_role'])}; champion x role x band (n >= {m['min_n_band']}): "
          f"{len(res['champ_role_band'])}; role x band: {len(res['role_band'])}")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
