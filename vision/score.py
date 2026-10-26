"""Scoring against the truth (EXECUTION_VLM_PLAN.md Section 5). Pure Python: no model, no video, no network.

  python vision/score.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b
  python vision/score.py --set main  --models ollama:qwen3-vl:8b,ollama:gemma4:e4b,gemini:<model>

A model name may end in '__crop' to score the E5 crop variant. Writes research/vision_eval/results_<set>.json and .md.
All times are seconds from the clip start. 'cant_tell' and model errors count as not found when measuring how much
is found, and are left out when measuring how often claims are right.
"""
import argparse, collections, json, random, statistics, sys
import config

CI_METRICS = {"A": ["death_recall", "death_precision", "victim_acc", "killer_acc"],
              "B": ["cast_recall", "cast_precision", "hit_miss_acc", "missed_precision", "missed_recall_e2e"],
              "C": ["candidate_coverage", "dodge_precision", "dodge_recall_e2e", "candidate_acc"],
              "D": ["recall_all", "precision_all"]}


def match_times(pred, true, tol):
    """One-to-one matching, closest pairs first. Returns (pairs [(i_pred, j_true)], unmatched pred, unmatched true)."""
    cands = sorted((abs(p - t), i, j) for i, p in enumerate(pred) for j, t in enumerate(true) if abs(p - t) <= tol + 1e-9)
    used_p, used_t, pairs = set(), set(), []
    for _, i, j in cands:
        if i not in used_p and j not in used_t:
            pairs.append((i, j))
            used_p.add(i)
            used_t.add(j)
    return sorted(pairs), [i for i in range(len(pred)) if i not in used_p], [j for j in range(len(true)) if j not in used_t]


def ratio(a, b):
    return None if not b else a / b


def majority_share(labels):
    labels = list(labels)
    return collections.Counter(labels).most_common(1)[0][1] / len(labels) if labels else None


def bootstrap_ci(units, stat, n=None, seed=config.SAMPLE_SEED):
    """95% range of stat(units) from resampling whole fights with replacement."""
    n = n or config.BOOT_N
    if not units:
        return [None, None]
    rng, vals = random.Random(seed), []
    for _ in range(n):
        v = stat([units[rng.randrange(len(units))] for _ in units])
        if v is not None:
            vals.append(v)
    if not vals:
        return [None, None]
    vals.sort()
    return [vals[int(0.025 * (len(vals) - 1))], vals[int(round(0.975 * (len(vals) - 1)))]]


def _keep(xs, sure_only):
    return [x for x in xs if x.get("sure", True) or not sure_only]


# ------------------------------------------------------------------ building units from files
def aggregate_a(pieces, dedupe_s=None):
    """Group A piece answers -> (deaths [{'t','victim','killer'}], first time a fight was seen or None)."""
    dedupe_s = config.DEDUPE_DEATH_S if dedupe_s is None else dedupe_s
    deaths, start = [], None
    for pc in sorted(pieces, key=lambda p: p["start"]):
        ans = pc.get("answer") or {}
        if start is None and ans.get("fight_happening") == "yes":
            start = pc["start"]
        for d in ans.get("deaths", []):
            if d.get("victim") in (None, "cant_tell") or not pc["times"]:
                continue
            k = min(max(int(d.get("frame", 1)), 1), len(pc["times"])) - 1
            deaths.append({"t": pc["times"][k], "victim": d["victim"], "killer": d.get("killer", "cant_tell")})
    deaths.sort(key=lambda d: d["t"])
    kept = []
    for d in deaths:
        if not any(k["victim"] == d["victim"] and d["t"] - k["t"] <= dedupe_s for k in kept):
            kept.append(d)
    return kept, start


def build_unit(fight, player, labels, answers, sensors):
    s0 = fight["start_s"]

    def get(x, k):
        return (x.get("answer") or {}).get(k, "cant_tell")
    true = [{"t": round(a["t_s"] - s0, 3), "victim": a["victim"], "killer": a["killer"]}
            for a in fight["anchors"] if a["type"] == "kill"]
    pred, pred_start = aggregate_a(answers["A"])
    hud = sensors["casts"] if sensors.get("casts") is not None else answers.get("vlm_casts", [])
    flags, assessed, cant = [], [], 0
    for x in answers["D"]:
        assessed.append(x["t"])
        a = x.get("answer") or {}
        if a.get("assessment") not in ("fine", "problem"):
            cant += 1
        elif a["assessment"] == "problem":
            flags += [{"t": x["t"], "category": c} for c in a.get("problems", [])]
    return {"fight_id": fight["fight_id"], "game": fight["fight_id"].rsplit("_F", 1)[0], "player": player,
            "A": {"true": true, "pred": pred, "true_start": labels.get("fight_start"), "pred_start": pred_start},
            "B": {"owner": labels["casts"], "hud": hud,
                  "judged": [{"t": x["t"], "key": x["key"], "aimed": get(x, "aimed_at_enemy_champion"),
                              "hit": get(x, "hit_enemy_champion")} for x in answers["B"]]},
            "C": {"owner": labels["dodgeable"], "candidates": sensors.get("drops", []),
                  "judged": [{"t": x["t"], "hit_by_ability": get(x, "hit_by_enemy_ability"), "visible": get(x, "visible_before_hit"),
                              "could_avoid": get(x, "could_have_moved_out"), "caster": get(x, "caster")} for x in answers["C"]]},
            "D": {"owner": labels["positioning"], "flags": flags, "assessed": assessed, "cant_tell": cant}}


# ------------------------------------------------------------------ group scores
def score_a(units, sure_only=False):
    c, errs = collections.Counter(), []
    for u in units:
        a = u["A"]
        pairs, _, _ = match_times([d["t"] for d in a["pred"]], [d["t"] for d in a["true"]], config.DEATH_TOL_S)
        c["true"] += len(a["true"])
        c["pred"] += len(a["pred"])
        c["matched"] += len(pairs)
        c["player_victim"] += sum(1 for t in a["true"] if t["victim"] == u["player"])
        for i, j in pairs:
            p, t = a["pred"][i], a["true"][j]
            c["victim_ok"] += p["victim"] == t["victim"]
            if p["killer"] != "cant_tell":
                c["killer_answered"] += 1
                c["killer_ok"] += p["killer"] == t["killer"]
        if a["true_start"] is not None:
            if a["pred_start"] is None:
                c["start_missing"] += 1
            else:
                errs.append(abs(a["pred_start"] - a["true_start"]))
    return {"deaths_true": c["true"], "deaths_pred": c["pred"], "deaths_matched": c["matched"],
            "death_recall": ratio(c["matched"], c["true"]), "death_precision": ratio(c["matched"], c["pred"]),
            "victim_acc": ratio(c["victim_ok"], c["matched"]), "victim_baseline": ratio(c["player_victim"], c["true"]),
            "killer_acc": ratio(c["killer_ok"], c["killer_answered"]),
            "start_err_median_s": statistics.median(errs) if errs else None, "start_missing": c["start_missing"]}


def _call_b(j):
    if j is None or "cant_tell" in (j["aimed"], j["hit"]):
        return None
    if j["aimed"] == "no":
        return "na"
    return "hit" if j["hit"] == "yes" else "missed"


def score_b(units, sure_only=False):
    c, outcomes = collections.Counter(), []
    for u in units:
        b = u["B"]
        owner = _keep(b["owner"], sure_only)
        judged = {(x["key"], round(x["t"], 3)): x for x in b["judged"]}
        for key in config.ABILITY_KEYS:
            o = [x for x in owner if x["key"] == key]
            h = [x for x in b["hud"] if x["key"] == key]
            pairs, fp, _ = match_times([x["t"] for x in h], [x["t"] for x in o], config.CAST_TOL_S)
            c["owner_casts"] += len(o)
            c["hud_casts"] += len(h)
            c["found"] += len(pairs)
            c["owner_missed"] += sum(1 for x in o if x["outcome"] == "missed")
            for i, j in pairs:
                truth = o[j]["outcome"]
                if truth not in ("hit", "missed"):
                    continue
                outcomes.append(truth)
                c["hm_found"] += 1
                c["missed_found"] += truth == "missed"
                call = _call_b(judged.get((key, round(h[i]["t"], 3))))
                if call is None:
                    c["cant_tell"] += 1
                    continue
                c["answered"] += 1
                c["correct"] += call == truth
                if call == "missed":
                    c["vlm_missed"] += 1
                    c["vlm_missed_ok"] += truth == "missed"
            for i in fp:   # a 'missed' claim on a cast the owner did not mark is a wrong claim
                if _call_b(judged.get((key, round(h[i]["t"], 3)))) == "missed":
                    c["vlm_missed"] += 1
    return {"owner_casts": c["owner_casts"], "hud_casts": c["hud_casts"], "casts_found": c["found"],
            "cast_recall": ratio(c["found"], c["owner_casts"]), "cast_precision": ratio(c["found"], c["hud_casts"]),
            "hit_miss_acc": ratio(c["correct"], c["answered"]), "hit_miss_baseline": majority_share(outcomes),
            "missed_precision": ratio(c["vlm_missed_ok"], c["vlm_missed"]),
            "missed_recall_stage2": ratio(c["vlm_missed_ok"], c["missed_found"]),
            "missed_recall_e2e": ratio(c["vlm_missed_ok"], c["owner_missed"]),
            "cant_tell_rate": ratio(c["cant_tell"], c["hm_found"])}


def _claim_c(j):
    vals = (j["hit_by_ability"], j["visible"], j["could_avoid"])
    if "cant_tell" in vals:
        return None
    return all(v == "yes" for v in vals)


def score_c(units, sure_only=False):
    tol, c, truths = config.DODGE_TOL_S, collections.Counter(), []
    for u in units:
        cc = u["C"]
        owner = _keep(cc["owner"], sure_only)
        otimes = [x["t"] for x in owner]
        covered, _, _ = match_times(cc["candidates"], otimes, tol)
        c["owner"] += len(owner)
        c["covered"] += len(covered)
        claims = []
        for j in cc["judged"]:
            c["judged"] += 1
            truth = any(abs(j["t"] - t) <= tol + 1e-9 for t in otimes)
            truths.append(truth)
            r = _claim_c(j)
            if r is None:
                c["cant_tell"] += 1
                continue
            c["answered"] += 1
            c["correct"] += r == truth
            if r:
                claims.append(j)
        pairs, _, _ = match_times([x["t"] for x in claims], otimes, tol)
        c["claims"] += len(claims)
        c["claims_ok"] += len(pairs)
        for i, k in pairs:
            if owner[k].get("enemy"):
                c["caster_n"] += 1
                c["caster_ok"] += claims[i]["caster"] == owner[k]["enemy"]
    return {"owner_labels": c["owner"], "candidate_coverage": ratio(c["covered"], c["owner"]),
            "dodge_precision": ratio(c["claims_ok"], c["claims"]), "dodge_recall_stage2": ratio(c["claims_ok"], c["covered"]),
            "dodge_recall_e2e": ratio(c["claims_ok"], c["owner"]), "candidate_acc": ratio(c["correct"], c["answered"]),
            "candidate_baseline": majority_share(truths), "caster_acc": ratio(c["caster_ok"], c["caster_n"]),
            "cant_tell_rate": ratio(c["cant_tell"], c["judged"])}


def score_d(units, sure_only=False):
    tol = config.POS_TOL_S
    cats = [c for c in config.POS_CATEGORIES if c != "other"]   # the model has no 'other' answer
    per = {c: collections.Counter() for c in cats}
    cant = assessed = 0

    def inside(t, stretches):
        return any(x["start"] - tol <= t <= x["end"] + tol for x in stretches)
    for u in units:
        d = u["D"]
        owner = _keep(d["owner"], sure_only)
        cant += d["cant_tell"]
        assessed += len(d["assessed"])
        for cat in cats:
            o = [x for x in owner if x["category"] == cat]
            f = [y for y in d["flags"] if y["category"] == cat]
            p = per[cat]
            p["owner"] += len(o)
            p["owner_hit"] += sum(1 for x in o if any(inside(y["t"], [x]) for y in f))
            p["flags"] += len(f)
            p["flags_ok"] += sum(1 for y in f if inside(y["t"], o))
            p["assessed"] += len(d["assessed"])
            p["assessed_inside"] += sum(1 for t in d["assessed"] if inside(t, o))
    out, tot = {"cant_tell_rate": ratio(cant, assessed)}, collections.Counter()
    for cat in cats:
        p = per[cat]
        tot.update(p)
        out[f"recall_{cat}"] = ratio(p["owner_hit"], p["owner"])
        out[f"precision_{cat}"] = ratio(p["flags_ok"], p["flags"])
        out[f"flag_all_precision_{cat}"] = ratio(p["assessed_inside"], p["assessed"])
    out["recall_all"] = ratio(tot["owner_hit"], tot["owner"])
    out["precision_all"] = ratio(tot["flags_ok"], tot["flags"])
    out["flag_all_precision_all"] = ratio(tot["assessed_inside"], tot["assessed"])
    out["owner_stretches"] = tot["owner"]
    return out


SCORERS = {"A": score_a, "B": score_b, "C": score_c, "D": score_d}


def score_all(units, sure_only=False):
    out = {}
    for g, fn in SCORERS.items():
        out[g] = {"metrics": fn(units, sure_only),
                  "ci": {m: bootstrap_ci(units, lambda s, m=m, fn=fn: fn(s, sure_only)[m]) for m in CI_METRICS[g]}}
    return out


def check_bar(results, bar):
    """bar = {"groups": {"A": [{"metric": "death_recall", "min": 0.7}, {"metric": "victim_acc", "beat": "victim_baseline"}], ...}}.
    'beat' requires the low end of the metric's 95% range to be above the baseline value."""
    out = {}
    for g, rules in bar["groups"].items():
        reasons, m, ci = [], results[g]["metrics"], results[g]["ci"]
        for r in rules:
            v = m.get(r["metric"])
            if v is None:
                reasons.append(f"{r['metric']} has no value")
                continue
            if "min" in r and v < r["min"]:
                reasons.append(f"{r['metric']} = {v:.3f} is below {r['min']}")
            if "beat" in r:
                base, lo = m.get(r["beat"]), (ci.get(r["metric"]) or [None])[0]
                if base is None or lo is None or lo <= base:
                    reasons.append(f"{r['metric']} 95% range low end {lo} does not beat {r['beat']} = {base}")
        out[g] = {"pass": not reasons, "reasons": reasons}
    return out


# ------------------------------------------------------------------ files and report
def _fmt(v):
    if v is None:
        return "–"
    return f"{v:.3f}" if isinstance(v, float) else str(v)


def _fmt_ci(ci):
    return "–" if not ci or ci[0] is None else f"{ci[0]:.3f} – {ci[1]:.3f}"


def to_markdown(set_name, per_model, bar_check):
    lines = [f"# Vision proof results: {set_name} set", "",
             "Generated by vision/score.py. Ranges are 95% from resampling whole fights. '–' = no data.", ""]
    for spec, res in per_model.items():
        lines += [f"## {spec}", "", f"Fights scored: {res['n_units']}; missing inputs: {', '.join(res['missing']) or 'none'}", ""]
        for g in "ABCD":
            verdict = ""
            if bar_check.get(spec) and g in bar_check[spec]:
                verdict = " PASS" if bar_check[spec][g]["pass"] else " FAIL: " + "; ".join(bar_check[spec][g]["reasons"])
            lines += [f"### Group {g}{verdict}", "", "| metric | all labels | 95% range | sure labels only |", "|---|---|---|---|"]
            for k, v in res["all"][g]["metrics"].items():
                lines.append(f"| {k} | {_fmt(v)} | {_fmt_ci(res['all'][g]['ci'].get(k))} | {_fmt(res['sure'][g]['metrics'].get(k))} |")
            lines.append("")
    return "\n".join(lines)


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def units_for(set_name, model):
    import vlm
    ids = _load(config.EVAL / "sets" / f"{set_name}.json")["fights"]
    units, missing = [], []
    for fid in ids:
        doc = _load(config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json")
        fight = next(f for f in doc["fights"] if f["fight_id"] == fid)
        paths = [config.LABELS / f"{fid}.json", config.EVAL / "answers" / vlm.slug(model) / f"{fid}.json",
                 config.EVAL / "sensors" / f"{fid}.json"]
        if not all(p.exists() for p in paths):
            missing.append(fid)
            continue
        labels, answers, sensors = (_load(p) for p in paths)
        units.append(build_unit(fight, doc["roster"]["player"], labels, answers, sensors))
    return units, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--models", required=True)
    a = ap.parse_args()
    bar_file = config.EVAL / "bar.json"
    if a.set == "main" and not bar_file.exists():
        sys.exit("research/vision_eval/bar.json must be written and committed before the main set is scored (Section 5).")
    per_model, bar_check = {}, {}
    for model in a.models.split(","):
        units, missing = units_for(a.set, model)
        per_model[model] = {"n_units": len(units), "missing": missing, "all": score_all(units), "sure": score_all(units, True)}
        if a.set == "main":
            bar_check[model] = check_bar(per_model[model]["all"], _load(bar_file))
    out = {"set": a.set, "results": per_model, "bar_check": bar_check}
    (config.EVAL / f"results_{a.set}.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (config.EVAL / f"results_{a.set}.md").write_text(to_markdown(a.set, per_model, bar_check), encoding="utf-8")
    print(f"wrote results_{a.set}.json and .md for {len(per_model)} model(s)")


if __name__ == "__main__":
    main()
