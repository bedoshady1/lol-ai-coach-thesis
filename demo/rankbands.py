"""Rank groups, rank bands, the comparison ladder and the leakage split (pure logic, no files, no network).

Dataset v1 labels every match with the rank group of the ONE player it was sampled from (dataset/state.db, matches.grp). For the other
nine players that label is a proxy: where their rank is known, 84% are in the same group and 99% within one group (CLAUDE.md S-043).
Every threshold here is PROPOSED (our choice, S-040 spec 3.2 and 3.4), not a finding.
"""
import hashlib, re

GROUPS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER_PLUS"]
BAND_OF = {"IRON": "iron_silver", "BRONZE": "iron_silver", "SILVER": "iron_silver",
           "GOLD": "gold_emerald", "PLATINUM": "gold_emerald", "EMERALD": "gold_emerald",
           "DIAMOND": "diamond_plus", "MASTER_PLUS": "diamond_plus"}
BAND_LABEL = {"iron_silver": "Iron to Silver", "gold_emerald": "Gold to Emerald", "diamond_plus": "Diamond and above"}
GROUP_LABEL = {"IRON": "Iron", "BRONZE": "Bronze", "SILVER": "Silver", "GOLD": "Gold", "PLATINUM": "Platinum", "EMERALD": "Emerald",
               "DIAMOND": "Diamond", "MASTER_PLUS": "Master"}
PARAMS = {  # all PROPOSED
    "ladder_min_n": 100,      # first comparison group with at least this many players (S-040 spec 3.2)
    "lesson_min_side": 30,    # winners and losers needed on EACH side of a lesson group (S-040 spec 3.4)
    "lesson_iqr_frac": 0.25,  # numeric lesson: medians differ by at least this share of the group's interquartile range
    "lesson_choice_pp": 15,   # choice lesson: share differs by at least this many percentage points
    "max_lessons": 2,         # brief section H holds at most this many findings
    "brief_split_mod": 4,     # leakage split: a match is in the BRIEF set when sha1(match id) % 4 == 0, else in the TABLE set
}
FORBIDDEN = re.compile(r"puuid|riotid|summoner|account|gamename|tagline", re.I)   # any dict key containing one of these words is refused
ID_LIKE = re.compile(r"^[A-Za-z0-9_-]{60,}$")   # a puuid is 78 characters of [A-Za-z0-9_-]; no aggregate key or value looks like that


def band_of(grp):
    return BAND_OF.get(grp)


def tier_to_group(tier):
    """league-v4 tier ('GOLD', 'GRANDMASTER', ...) -> our rank group; None for unknown or unranked."""
    t = (tier or "").upper()
    if t in ("MASTER", "GRANDMASTER", "CHALLENGER"):
        return "MASTER_PLUS"
    return t if t in GROUPS else None


def lesson_source(grp):
    """Lessons for a player in grp come from games of every group ABOVE grp; Master+ players are compared with Master+.
    Returns the lowest source group (the table key), or None for an unknown group."""
    if grp not in GROUPS:
        return None
    return GROUPS[min(GROUPS.index(grp) + 1, len(GROUPS) - 1)]


def groups_from(start):
    """All groups at or above start (the games a lesson table keyed by start was built from)."""
    return GROUPS[GROUPS.index(start):]


def split_of(match_id, mod=None):
    """'brief' or 'table'. Tables are built only from the table set; briefs (training data and the 300-brief test) come only from the
    brief set, so no brief is ever compared with statistics that contain its own match."""
    mod = mod or PARAMS["brief_split_mod"]
    return "brief" if int(hashlib.sha1(match_id.encode()).hexdigest(), 16) % mod == 0 else "table"


def first_enough(candidates, enough):
    """Ladder: candidates = [(level, label, group or None), ...] in order; returns the first (level, label, group) whose group passes
    enough(group), else None."""
    for level, label, group in candidates:
        if group is not None and enough(group):
            return level, label, group
    return None


def set_rank(f, grp):
    """Store the player's rank on the facts. grp may be None (unknown): then nothing is stored and lookups fall back as before."""
    if grp in GROUPS:
        f["player"]["rank_group"] = grp
        f["player"]["rank_band"] = BAND_OF[grp]
    return f


def assert_clean(obj, path="table"):
    """Raise ValueError if any dict key anywhere in obj looks like a player identifier (a key containing puuid, riotid, summoner, account,
    gamename or tagline), or if any key or string value looks like a puuid (60 or more characters of letters, digits, '_' and '-')."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if FORBIDDEN.search(str(k)) or ID_LIKE.match(str(k)):
                raise ValueError(f"identifier field {k!r} at {path}: tables hold aggregates only")
            assert_clean(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            assert_clean(v, f"{path}[{i}]")
    elif isinstance(obj, str) and ID_LIKE.match(obj):
        raise ValueError(f"identifier-like value at {path}: tables hold aggregates only")
    return obj
