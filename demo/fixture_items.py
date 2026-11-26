"""Synthetic item rows for the item-advice tests (itemrows format; no files, no network)."""


def row(win, champion="Garen", role="TOP", **kw):
    r = {"match": "M", "patch": "16.20", "champion": champion, "form": "", "transform_min": "", "role": role, "opp": "Zed", "win": win, "opp_heal": 1000, "opp_lifesteal": 0, "phys_pct": 50, "magic_pct": 50,
         "dmg": "mixed", "opp_ranged": 0, "antiheal_min": "", "antiheal_early": 0, "armor_early": 0, "mr_early": 0, "resist_first": "none", "armor_items": 0, "mr_items": 0,
         "boots_type": "none", "boots_early": 0, "done_items": ""}
    r.update(kw)
    return r


def side(n, win, **kw):
    return [row(win, **kw) for _ in range(n)]
