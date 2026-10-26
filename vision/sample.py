"""Sets of fights (EXECUTION_VLM_PLAN.md Section 2): the pilot game, and 20 main-set fights drawn at random before labelling.

  python vision/sample.py pilot --game EUN1_4018767192
  python vision/sample.py main  --pilot EUN1_4018767192        (after every game's fights are recorded)
Reads research/vision_eval/fights/*.json, writes research/vision_eval/sets/pilot.json or main.json.
"""
import argparse, json, random, sys
import config


def draw_main_set(fights_by_game, pilot_game, n=config.MAIN_SET_N, seed=config.SAMPLE_SEED):
    """Shuffle each non-pilot game's fights, then take them round-robin across games, so the draw is spread out."""
    rng = random.Random(seed)
    pools = {g: sorted(ids) for g, ids in sorted(fights_by_game.items()) if g != pilot_game}
    for g in sorted(pools):
        rng.shuffle(pools[g])
    order = sorted(pools)
    rng.shuffle(order)
    out = []
    while len(out) < n and any(pools.values()):
        for g in order:
            if pools[g] and len(out) < n:
                out.append(pools[g].pop())
    return out


def _fights_by_game():
    out = {}
    for f in sorted((config.EVAL / "fights").glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        out[doc["match_id"]] = [x["fight_id"] for x in doc["fights"]]
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pilot")
    p.add_argument("--game", required=True)
    m = sub.add_parser("main")
    m.add_argument("--pilot", required=True)
    m.add_argument("--force", action="store_true")
    a = ap.parse_args()
    by_game = _fights_by_game()
    sets = config.EVAL / "sets"
    sets.mkdir(parents=True, exist_ok=True)
    if a.cmd == "pilot":
        if a.game not in by_game:
            sys.exit(f"no fight file for {a.game}")
        (sets / "pilot.json").write_text(json.dumps({"name": "pilot", "fights": by_game[a.game]}, indent=2), encoding="utf-8")
        print(f"pilot: {len(by_game[a.game])} fights")
        return
    target = sets / "main.json"
    if target.exists() and not a.force:
        sys.exit("main.json exists; it must not be redrawn once labelling has started (--force only if no fight in it was labelled)")
    ids = draw_main_set(by_game, a.pilot)
    doc = {"name": "main", "seed": config.SAMPLE_SEED, "games": sorted(g for g in by_game if g != a.pilot), "fights": ids}
    target.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"main: {len(ids)} fights from {len(doc['games'])} games")


if __name__ == "__main__":
    main()
