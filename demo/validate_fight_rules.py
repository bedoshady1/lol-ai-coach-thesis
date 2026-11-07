"""Check each fight rule against Dataset v1: when a rule fires, how often did the player's side get more kills in that fight?

ASSOCIATION ONLY. Two rules overlap with the outcome by construction (the outcome is decided by the kill count; "first kill" and
"outnumbered" are measured at the start of those same kills), so a large difference there is expected and proves nothing causal.
The rules about gold, level, vision and unspent gold are the informative ones. Ties are left out. Ranges are 95% from resampling
whole matches (fights in one match are not independent). No identifiers are written.
Usage: python demo/validate_fight_rules.py [--n 2000] [--seed 5]
"""
import argparse, collections, datetime, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fightdata, fightrules


def collect(players):
    """[(match_id, [(set of (theme, kind) fired, won flag), ...]), ...] for decided fights only."""
    out, errors = [], 0
    for mid, pid in players:
        try:
            match, tl = fightdata.load(mid)
            rows = []
            for _, facts in fightdata.fights_of(match, tl, pid):
                if not facts["fight"]["has_kills"] or facts["fight"]["outcome"] == "even":
                    continue
                fired = {(r["theme"], r["kind"]) for r in fightrules.rules(facts)}
                rows.append((fired, facts["fight"]["outcome"] == "won"))
            out.append((mid, rows))
        except Exception:
            errors += 1
    return out, errors


def rates(matches, key):
    a = [w for _, rows in matches for fired, w in rows if key in fired]
    b = [w for _, rows in matches for fired, w in rows if key not in fired]
    return len(a), len(b), (sum(a) / len(a) if a else None), (sum(b) / len(b) if b else None)


def diff_ci(matches, key, boots, rng):
    ds = []
    for _ in range(boots):
        sample = [matches[rng.randrange(len(matches))] for _ in matches]
        _, _, ra, rb = rates(sample, key)
        if ra is not None and rb is not None:
            ds.append(100 * (ra - rb))
    ds.sort()
    return (ds[int(0.025 * len(ds))], ds[int(0.975 * len(ds))]) if len(ds) > 20 else (None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--boots", type=int, default=500)
    a = ap.parse_args()
    matches, errors = collect(fightdata.sample_players(a.n, a.seed))
    allrows = [x for _, rows in matches for x in rows]
    keys = sorted({k for fired, _ in allrows for k in fired})
    rng = random.Random(a.seed)
    day = datetime.date.today().isoformat()
    lines = [f"# Fight rule check on Dataset v1 ({day})", "",
             f"{len(matches)} matches (one random player each, {errors} skipped with errors), {len(allrows)} decided fights, "
             f"overall share where the player's side got more kills: {100 * sum(w for _, w in allrows) / max(len(allrows), 1):.1f}%.", "",
             "Association only. Rules marked * overlap with the outcome by construction (kill count); see the script header.", "",
             "| rule | kind | fights where it fired | share won when fired | fights not fired | share won when not fired | difference (points) | 95% range |", "|---|---|---|---|---|---|---|---|"]
    for theme, kind in keys:
        na, nb, ra, rb = rates(matches, (theme, kind))
        lo, hi = diff_ci(matches, (theme, kind), a.boots, rng)
        star = "*" if theme in ("tally", "first_kill", "outnumbered") else ""
        d = f"{100 * (ra - rb):+.1f}" if ra is not None and rb is not None else "–"
        rng_s = f"{lo:+.1f} to {hi:+.1f}" if lo is not None else "–"
        lines.append(f"| {theme}{star} | {kind} | {na} | {100 * ra:.1f}% | {nb} | {100 * rb:.1f}% | {d} | {rng_s} |" if ra is not None and rb is not None
                     else f"| {theme}{star} | {kind} | {na} | – | {nb} | – | – | – |")
    out = pathlib.Path(__file__).resolve().parent.parent / "research" / f"fight_rule_validity_{day}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nwrote", out)


if __name__ == "__main__":
    main()
