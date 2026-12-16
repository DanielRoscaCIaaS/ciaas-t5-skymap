"""Audit the immutable V7 checkpoint without altering the evaluator or data."""
import argparse, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
from evaluate import ROOT, ARMS, parse, season, wilson, sha
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--checkpoint",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    freeze=json.loads((ROOT/"freeze.json").read_text())
    for key,name in (("data","synthetic_100.json"),("catalogue","catalogue.json"),("runner","evaluate.py")):
        if sha(ROOT/name)!=freeze["sha256"][key]:raise SystemExit("Freeze mismatch "+key)
    doc=json.loads(a.checkpoint.read_text()); rows=doc["rows"]
    assert doc["completed"]==doc["total"]==80 and len(rows)==8000
    assert len({(r["arm"],r["seed"],r["case"]) for r in rows})==8000
    cases={r["id"]:r for r in json.loads((ROOT/"synthetic_100.json").read_text())["cases"]}
    by=defaultdict(list)
    for r in rows:by[r["arm"]].append(r)
    metrics={}
    for arm in ARMS:
        rr=by[arm]; counts=[r["candidate_count"] for r in rr]
        case_scores=defaultdict(list)
        for r in rr:case_scores[r["case"]].append(r["top1"])
        deterministic=all(len(set(v))==1 for v in case_scores.values())
        season_rows=[r for r in rr if r["season_relevant"]]
        metrics[arm]={k:statistics.mean(r[k] for r in rr) for k in ("top1","mrr","recall3","recall5","retained","uncalibrated_log_loss")}
        metrics[arm].update(candidate_count={"min":min(counts),"median":statistics.median(counts),"max":max(counts),"mean":statistics.mean(counts),"histogram":dict(sorted(Counter(counts).items()))},
          wilson95_descriptive=wilson(metrics[arm]["top1"],len(case_scores)) if deterministic else None,
          wilson_note="Descriptive only; synthetic queries are clustered. Not computed for varying seed outcomes.",
          season_relevant_top1=statistics.mean(r["top1"] for r in season_rows),distinct_cases=len(case_scores))
    flat={r["case"]:r for r in by["flat"] if r["seed"]==42}
    casc={r["case"]:r for r in by["ciaas"] if r["seed"]==42}
    pair_table=Counter((flat[k]["top1"],casc[k]["top1"]) for k in flat)
    outcomes={}
    for key in flat:
        for arm,ref in (("flat",flat[key]),("ciaas",casc[key])):
            assert {(r["predicted"],r["rank"],r["retained"]) for r in by[arm] if r["case"]==key}=={(ref["predicted"],ref["rank"],ref["retained"])}
        if not flat[key]["top1"] or not casc[key]["top1"]:
            c=cases[key]
            outcomes[key]={"utterance":c["utterance"],"gold":c["gold_id"],"parsed":parse(c["utterance"]),
              "season":season(c["sky"]),"flat":flat[key],"ciaas":casc[key]}
    diagnosis={
      "terrain-03":"Ambiguous token 'porțiunea' matches the food-serving porti* prefix despite an explicit negative traversal instruction; two intents trigger fallback.",
      "contradiction-01":"Conservation action is recognized as preservation only if fat is mentioned. Thus a real dual-action conflict collapses to terrain-only.",
      "negated_food-08":"The same broad porti* prefix interprets terrain 'porțiunea' as food portion; terrain and food flags trigger fallback despite correct clause-level negation."
    }
    for k,v in outcomes.items():v["source_code_diagnosis"]=diagnosis.get(k,"Manual analysis required.")
    result={"status":"AUDIT_OF_FROZEN_SYNTHETIC_V7","case_count":100,"ranking_count":len(rows),
       "metrics":metrics,"paired_outcomes":{"both_correct":pair_table[(1,1)],"both_wrong":pair_table[(0,0)],"flat_only_correct":pair_table[(1,0)],"ciaas_only_correct":pair_table[(0,1)]},
       "same_error_ids_all_seeds":True,"failure_cases":outcomes,"gpu_energy_measured":False,
       "notes":["Shared representation errors; cascade additionally removes the gold candidate in all three failures.",
          "No independent validation; do not lower flat accuracy deliberately. Use independently selected difficult, realistic distractors.",
          "No correction to V7 was made."]}
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result["paired_outcomes"],indent=2))
if __name__=="__main__":main()
