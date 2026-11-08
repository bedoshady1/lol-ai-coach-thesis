"""Synthetic briefs and frozen items for the Plan 4 tests: one report brief (section H, from the lesson fixture) and one fight brief
(from the fight fixture), with fake vocabularies. No dataset, no Data Dragon download, no model."""
import json
import coach, ddnames, fightdata, fightrules, lessons, lessontable, fixture_fight as fx
from engine import pick
from fixture_lessons import DB, NAMES, row

R_VOCAB = coach.Vocab({}, {"Ahri": "Ahri", "Zed": "Zed", "Lux": "Lux"}, extra=ddnames.vocab_extra(NAMES, DB))
F_VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def report_brief():
    tab = lessontable.build([row(grp="PLATINUM", win=1, cs10=80) for _ in range(30)] +
                            [row(grp="PLATINUM", win=0, cs10=70, keystone="Summon Aery") for _ in range(30)])
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}}
    lessons.attach(f, row(win=0, cs10=68, keystone="Summon Aery"), "GOLD", tab)
    return coach.make_brief(f, lessons.insights(f), R_VOCAB, pick)


def fight_brief():
    match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})
    window, facts = fightdata.fights_of(match, tl, 1)[0]
    return fightrules.make_fight_brief(facts, F_VOCAB)


def vocab_for_task(task):
    return R_VOCAB if task == "report" else F_VOCAB


def item(task, n, brief=None, patch="16.20"):
    """A frozen item as freeze_briefs.py writes it (the match id is fake)."""
    brief = brief or (report_brief() if task == "report" else fight_brief())
    return {"key": f"k{task[0]}{n:03d}", "match": f"TEST_{n}", "patch": patch, "grp": "GOLD", "task": task,
            "fight_no": "F01" if task == "fight" else None, "brief": json.loads(json.dumps(brief))}
