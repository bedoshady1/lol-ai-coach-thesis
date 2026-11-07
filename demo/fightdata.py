"""Fight windows from Dataset v1 (dataset/raw/*.gz, git-ignored, holds player identifiers): sampling for validation and evaluation.

Nothing yielded here carries an identifier except the match id and participant id, which the callers never write to files that are committed
except as the match id (the eval records already do that).
"""
import gzip, json, pathlib, random, sqlite3
import fights, fightfacts

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"


def match_ids():
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        return sorted(r[0] for r in db.execute("select match_id from matches where status='done'"))
    finally:
        db.close()


def load(mid):
    match = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
    timeline = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    return match, timeline


def sample_players(n, seed):
    """[(match_id, participant_id)]: n random matches, one random participant each (the draw is made for every slot so a resume stays deterministic)."""
    rng = random.Random(seed)
    out = []
    for mid in rng.sample(match_ids(), n):
        match, _ = load(mid)
        out.append((mid, rng.choice(match["info"]["participants"])["participantId"]))
    return out


def fights_of(match, timeline, pid):
    """[(window, facts)] for every fight window of the player; windows with no kills have has_kills False in their facts."""
    return [(w, fightfacts.fight_facts(match, timeline, pid, w)) for w in fights.fight_windows(match, timeline, pid)]
