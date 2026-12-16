#!/usr/bin/env python3
"""Paired GPU benchmark for 54 distinct T5->T3->T4 candidates."""
import argparse, json, random, statistics, time
from pathlib import Path
import pandas as pd
import torch
from codecarbon import EmissionsTracker
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parent
SEEDS = [42,137,314,2025,8675309,73,2718,4096,65537,104729]
GOLD = {
 "winter_fat_sealing":"winter meat preserved in a vessel beneath rendered fat",
 "fat_sealing_nonseasonal":"meat preserved beneath rendered fat outside winter",
 "preservation_family":"general meat preservation requiring further evidence",
 "ambiguous":"abstain because word or material evidence remains ambiguous"}
FAMILIES = ["drying","smoking","salting","fermentation","freezing","fresh storage","grain storage","root cellar","pickling","sugaring","oil sealing","canning","water transport","terrain routing","battery heating","shelter selection","astronomical orientation","season estimation","vessel classification","word sense ice","word sense slab","word sense layer","animal feeding","fuel allocation","trade"]

def catalogue():
    out=[{"id":k,"family":k,"text":v} for k,v in GOLD.items()]
    i=0
    while len(out)<54:
        f=FAMILIES[i%len(FAMILIES)]; v=i//len(FAMILIES)+1
        out.append({"id":f"distractor_{i+1:02d}","family":f.replace(" ","_"),"text":f"{f} procedure variant {v} for a field robot"}); i+=1
    assert len({x["id"] for x in out})==len({x["text"] for x in out})==54
    return out

def query(case):
    state=", ".join(f"{k}={'yes' if case[k] else 'no'}" for k in ("sky","winter","ice","heard_sloi","vessel","meat","fat"))
    return "Robot field context: "+state+". Select the best preservation and survival route."

def retained(case, cat):
    ids=set()
    if case["heard_sloi"]: ids|={"ambiguous","preservation_family"}
    complete=case["vessel"] and case["meat"] and case["fat"]
    if case["heard_sloi"] and complete:
        ids.add("winter_fat_sealing" if case["winter"] else "fat_sealing_nonseasonal")
    if complete and not case["heard_sloi"]: ids.add("preservation_family")
    if (case["vessel"] or case["meat"] or case["fat"]) and not complete: ids.add("preservation_family")
    if not ids: ids.add("ambiguous")
    if case["winter"] or case["ice"]: ids|={x["id"] for x in cat if x["family"] in {"freezing","terrain_routing","battery_heating","season_estimation","astronomical_orientation","shelter_selection"}}
    if not complete: ids|={x["id"] for x in cat if x["family"] in {"drying","smoking","salting","fermentation"}}
    return ids

def candidates(case, arm, cat):
    keep={x["id"] for x in cat} if arm=="flat_54" else retained(case,cat)
    return [x for x in cat if x["id"] in keep]

def score(model,tok,cases,cat,arm,reps,device):
    pairs=[]; first_pass=[]; retained_quality=[]
    for repetition in range(reps):
        for case_index,case in enumerate(cases):
            chosen=candidates(case,arm,cat); ids={x["id"] for x in chosen}
            if repetition==0: retained_quality.append(case["expected"] in ids)
            for candidate in chosen:
                pairs.append((query(case),candidate["text"]))
                if repetition==0: first_pass.append((case_index,candidate["id"]))
    start=time.perf_counter()
    first_scores=[]; seen=0
    with torch.inference_mode():
        for i in range(0,len(pairs),32):
            part=pairs[i:i+32]
            batch=tok([x[0] for x in part],[x[1] for x in part],padding=True,truncation=True,max_length=96,return_tensors="pt")
            logits=model(**{k:v.to(device) for k,v in batch.items()}).logits.reshape(-1).detach().cpu().tolist()
            needed=max(0,len(first_pass)-seen)
            if needed: first_scores.extend(logits[:needed])
            seen+=len(logits)
    torch.cuda.synchronize()
    by_case={i:[] for i in range(len(cases))}
    for (case_index,candidate_id),logit in zip(first_pass,first_scores): by_case[case_index].append((logit,candidate_id))
    predictions=[max(by_case[i])[1] for i in range(len(cases))]
    top1=sum(predictions[i]==case["expected"] for i,case in enumerate(cases))/len(cases)
    retention=sum(retained_quality)/len(retained_quality)
    return len(pairs),time.perf_counter()-start,retention,top1,predictions

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--repetitions",type=int,default=100); ap.add_argument("--output-dir",default="outputs/test4e_distinct_candidates"); ap.add_argument("--model",default="cross-encoder/ms-marco-MiniLM-L-6-v2"); a=ap.parse_args()
    if not torch.cuda.is_available(): raise SystemExit("CUDA GPU is required")
    device=torch.device("cuda"); cat=catalogue(); cases=json.loads((ROOT/"human_survival_sequence.json").read_text(encoding="utf-8"))["paraphrase_cases"]
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True); (out/"candidate_catalogue.json").write_text(json.dumps(cat,indent=2)+"\n")
    tok=AutoTokenizer.from_pretrained(a.model); model=AutoModelForSequenceClassification.from_pretrained(a.model).to(device).eval(); score(model,tok,cases[:1],cat,"cascade",2,device)
    rows=[]
    for index,seed in enumerate(SEEDS):
        arms=["flat_54","cascade"] if index%2==0 else ["cascade","flat_54"]
        for arm in arms:
            tracker=EmissionsTracker(project_name=f"T5_TEST4E_V2_{arm}_{seed}",output_dir=str(out),output_file=f"codecarbon_{arm}_{seed}.csv",log_level="error",save_to_file=True); tracker.start()
            n,elapsed,retention,top1,predictions=score(model,tok,cases,cat,arm,a.repetitions,device); kwh=float(tracker.stop() or 0)
            rows.append({"test_id":"T5-TEST4E-LOGITS-v3","seed":seed,"order":index%2,"arm":arm,"gpu":torch.cuda.get_device_name(0),"cases":len(cases),"repetitions":a.repetitions,"distinct_catalogue_size":54,"candidate_pairs_scored":n,"elapsed_seconds":elapsed,"energy_kwh":kwh,"energy_wh":kwh*1000,"gold_retention_accuracy":retention,"top1_routing_accuracy":top1,"predictions":json.dumps(predictions)})
            pd.DataFrame(rows).to_csv(out/"paired_energy_results.csv.tmp",index=False); (out/"paired_energy_results.csv.tmp").replace(out/"paired_energy_results.csv"); (out/"resume_state.json").write_text(json.dumps({"completed":len(rows),"total":20,"last_arm":arm,"last_seed":seed},indent=2)); print(f"CHECKPOINT {len(rows)}/20 {arm} {seed} retention={retention:.3f} top1={top1:.3f} {kwh*1000:.6f} Wh",flush=True)
    df=pd.DataFrame(rows); piv=df.pivot(index="seed",columns="arm",values=["energy_wh","elapsed_seconds","candidate_pairs_scored","gold_retention_accuracy","top1_routing_accuracy"]); er=1-piv["energy_wh"]["cascade"]/piv["energy_wh"]["flat_54"]; tr=1-piv["elapsed_seconds"]["cascade"]/piv["elapsed_seconds"]["flat_54"]; sr=1-piv["candidate_pairs_scored"]["cascade"]/piv["candidate_pairs_scored"]["flat_54"]
    rng=random.Random(20261216); vals=list(er); boot=sorted(statistics.mean(rng.choice(vals) for _ in vals) for _ in range(10000)); noninferior=bool((piv["top1_routing_accuracy"]["cascade"]>=piv["top1_routing_accuracy"]["flat_54"]).all())
    summary={"test_id":"T5-TEST4E-LOGITS-v3","status":"MEASURED","gpu":torch.cuda.get_device_name(0),"paired_seeds":10,"catalogue_size":54,"model":a.model,"flat_gold_retention_accuracy":float(piv["gold_retention_accuracy"]["flat_54"].mean()),"cascade_gold_retention_accuracy":float(piv["gold_retention_accuracy"]["cascade"].mean()),"flat_top1_routing_accuracy":float(piv["top1_routing_accuracy"]["flat_54"].mean()),"cascade_top1_routing_accuracy":float(piv["top1_routing_accuracy"]["cascade"].mean()),"cascade_accuracy_noninferior":noninferior,"mean_search_space_reduction":float(sr.mean()),"mean_energy_reduction":float(er.mean()),"bootstrap_95_ci":[float(boot[249]),float(boot[9749])],"mean_wall_time_reduction":float(tr.mean()),"pairwise_energy_win_rate":float((piv["energy_wh"]["cascade"]<piv["energy_wh"]["flat_54"]).mean()),"passes_joint_gate":bool(noninferior and boot[249]>0),"measurement_scope":"Distinct query-candidate cross-encoder logits on NVIDIA Tesla T4"}
    (out/"energy_validation_summary.json").write_text(json.dumps(summary,indent=2)+"\n"); print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
