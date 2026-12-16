#!/usr/bin/env python3
"""Exploratory V5 typed-constraint ranker; not a trained model or GPU validation.

Preserves V4 catalogue, seeds and candidate selectors. The four task routes
are expressed as explicit predicates; unsupported distractors are not given
invented evidence. The test-set labels are only used in evaluation.
"""
import argparse
import itertools
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS=[42,137,314,2025,8675309,73,2718,4096,65537,104729]
ARMS=["flat_54","ciaas_cascade","random_matched"]
ACCURACY_THRESHOLD=0.75
GOLD={
 "winter_fat_sealing":"winter meat preserved in a vessel beneath rendered fat",
 "fat_sealing_nonseasonal":"meat preserved beneath rendered fat outside winter",
 "preservation_family":"general meat preservation requiring further evidence",
 "ambiguous":"abstain because word or material evidence remains ambiguous"}
FAMILIES=["drying","smoking","salting","fermentation","freezing","fresh storage","grain storage","root cellar","pickling","sugaring","oil sealing","canning","water transport","terrain routing","battery heating","shelter selection","astronomical orientation","season estimation","vessel classification","word sense ice","word sense slab","word sense layer","animal feeding","fuel allocation","trade"]

def catalogue():
    out=[{"id":k,"family":k,"text":v} for k,v in GOLD.items()]; i=0
    while len(out)<54:
        f=FAMILIES[i%len(FAMILIES)]; v=i//len(FAMILIES)+1
        out.append({"id":f"distractor_{i+1:02d}","family":f.replace(" ","_"),"text":f"{f} procedure variant {v} for a field robot"}); i+=1
    assert len({x["id"] for x in out})==len({x["text"] for x in out})==54
    return out

def query(case):
    state=", ".join(f"{k}={'yes' if case[k] else 'no'}" for k in ("sky","winter","ice","heard_sloi","vessel","meat","fat"))
    return "Robot field context: "+state+". Select the best preservation and survival route."

def ciaas_ids(case,cat):
    ids=set(); complete=case["vessel"] and case["meat"] and case["fat"]
    if case["heard_sloi"]: ids|={"ambiguous","preservation_family"}
    if case["heard_sloi"] and complete: ids.add("winter_fat_sealing" if case["winter"] else "fat_sealing_nonseasonal")
    if complete and not case["heard_sloi"]: ids.add("preservation_family")
    if (case["vessel"] or case["meat"] or case["fat"]) and not complete: ids.add("preservation_family")
    if not ids: ids.add("ambiguous")
    if case["winter"] or case["ice"]: ids|={x["id"] for x in cat if x["family"] in {"freezing","terrain_routing","battery_heating","season_estimation","astronomical_orientation","shelter_selection"}}
    if not complete: ids|={x["id"] for x in cat if x["family"] in {"drying","smoking","salting","fermentation"}}
    return ids

def selected(case,arm,cat,seed):
    if arm=="flat_54": return cat
    ids=ciaas_ids(case,cat)
    if arm=="ciaas_cascade": return [x for x in cat if x["id"] in ids]
    rng=random.Random(f"{seed}:{case['id']}:random_matched")
    return rng.sample(cat,len(ids))


FEATURES = ("sky", "winter", "ice", "heard_sloi", "vessel", "meat", "fat")
MATERIALS = ("vessel", "meat", "fat")
ROUTES = set(GOLD)

def rank_score(observation, candidate):
    """Score only typed evidence; no expected label, case ID or arm input."""
    material_count = sum(observation[f] for f in MATERIALS)
    specific = material_count == 3 and observation["heard_sloi"]
    route = candidate["id"]
    if route in ("winter_fat_sealing", "fat_sealing_nonseasonal"):
        season_match = observation["winter"] == (route == "winter_fat_sealing")
        return 3 if specific and season_match else -3
    if route == "preservation_family":
        return 2 if material_count > 0 and not specific else -2
    if route == "ambiguous":
        return 1 if material_count == 0 else -1
    # The current input schema contains no direct evidence for the
    # catalogue's drying, smoking, terrain-routing etc. distractors.
    return 0

def rank(observation, candidates):
    return sorted(((rank_score(observation, c), c["id"]) for c in candidates),
                  key=lambda p: (-p[0], p[1]))

def evaluate(cases):
    cat = catalogue()
    rows = []
    for seed in SEEDS:
        for arm in ARMS:
            for case in cases:
                obs = {f: case[f] for f in FEATURES}
                subset = selected(case, arm, cat, seed)
                ranked = rank(obs, subset)
                pred = ranked[0][1] if ranked[0][0] > 0 else None
                gold = case["expected"]
                rank_gold = next((i for i, (_, cid) in enumerate(ranked, 1)
                                  if cid == gold), None)
                rows.append(dict(seed=seed, arm=arm, case_id=case["id"],
                    candidate_count=len(subset), prediction=pred,
                    gold=gold, gold_rank=rank_gold, top1=int(pred == gold),
                    mrr=1/rank_gold if rank_gold else 0,
                    recall_at_3=int(rank_gold is not None and rank_gold <= 3),
                    recall_at_5=int(rank_gold is not None and rank_gold <= 5),
                    gold_retained=int(rank_gold is not None)))
    means = {}
    for arm in ARMS:
        rr = [r for r in rows if r["arm"] == arm]
        means[arm] = {k: statistics.mean(r[k] for r in rr) for k in
            ("candidate_count", "top1", "mrr", "recall_at_3",
             "recall_at_5", "gold_retained")}
    return means, rows

def invariants():
    cat = catalogue()
    checked = 0
    for bits in itertools.product((False, True), repeat=len(FEATURES)):
        obs = dict(zip(FEATURES, bits))
        ranked = rank(obs, cat)
        positive = [c for s,c in ranked if s > 0]
        assert len(positive) == 1
        # Irrelevant sky/ice bits alone must not alter procedure classification.
        altered = dict(obs, sky=not obs["sky"], ice=not obs["ice"])
        assert rank(altered, cat)[0] == ranked[0]
        # With complete evidence, changing only winter switches the exact route.
        if all(obs[f] for f in MATERIALS) and obs["heard_sloi"]:
            other = dict(obs, winter=not obs["winter"])
            assert {rank(other,cat)[0][1], ranked[0][1]} == {
                "winter_fat_sealing","fat_sealing_nonseasonal"}
        checked += 1
    return checked

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, default=ROOT/"human_survival_sequence.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text())["paraphrase_cases"]
    means, rows = evaluate(cases)
    report = {"test_id":"T5-TEST4E-V5-TYPED-PROBE",
      "status":"EXPLORATORY_IN_SAMPLE_NO_GPU_VALIDATION",
      "distinct_cases":len(cases), "seed_count":len(SEEDS),
      "arm_means":means, "boolean_invariant_checks":invariants(),
      "independent_evaluation":False, "measured_gpu_energy":None,
      "passes_joint_gate":None, "case_results":rows}
    content = json.dumps(report,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(content)
    print(json.dumps({k:v for k,v in report.items() if k != "case_results"},indent=2))

if __name__ == "__main__":
    main()
