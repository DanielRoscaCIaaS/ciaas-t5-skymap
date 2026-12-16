#!/usr/bin/env python3
"""T5 Test 4E v4.1 (instrumentation correction): flat, CIaaS, and size-matched random candidate ranking."""
import argparse, json, math, random, statistics, time
from pathlib import Path
import pandas as pd
import torch
from codecarbon import EmissionsTracker
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT=Path(__file__).resolve().parent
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

def ranking_metrics(cases,records):
    top1=mrr=r3=r5=loss=brier=0.0; margins=[]; diagnostics=[]
    for i,case in enumerate(cases):
        ranked=sorted(records[i],reverse=True)
        ids=[x[1] for x in ranked]; logits=torch.tensor([x[0] for x in ranked],dtype=torch.float64)
        gold=case["expected"]
        if gold in ids:
            rank=ids.index(gold)+1; probs=torch.softmax(logits,dim=0); gi=rank-1
            top1+=rank==1; mrr+=1/rank; r3+=rank<=3; r5+=rank<=5
            loss+=float(-torch.log(probs[gi].clamp_min(1e-12)))
            target=torch.zeros_like(probs); target[gi]=1; brier+=float(((probs-target)**2).sum())
            other=max(x[0] for x in ranked if x[1]!=gold) if len(ranked)>1 else ranked[0][0]
            margin=ranked[gi][0]-other; margins.append(margin)
        else:
            rank=None; loss+=-math.log(1e-12); brier+=1.0+float((torch.softmax(logits,dim=0)**2).sum()); margin=None
        diagnostics.append({"case_id":case["id"],"gold":gold,"gold_rank":rank,"gold_margin":margin,"top3":[{"id":cid,"logit":score} for score,cid in ranked[:3]]})
    n=len(cases)
    return {"top1":top1/n,"mrr":mrr/n,"recall_at_3":r3/n,"recall_at_5":r5/n,"log_loss":loss/n,"brier":brier/n,"mean_gold_margin":sum(margins)/len(margins) if margins else None,"diagnostics":diagnostics}

def score(model,tok,cases,cat,arm,seed,reps,device):
    pairs=[]; first=[]; retained=[]
    for rep in range(reps):
        for ci,case in enumerate(cases):
            chosen=selected(case,arm,cat,seed); ids={x["id"] for x in chosen}
            if rep==0: retained.append(case["expected"] in ids)
            for candidate in chosen:
                pairs.append((query(case),candidate["text"]))
                if rep==0: first.append((ci,candidate["id"]))
    scores=[]; seen=0; start=time.perf_counter()
    with torch.inference_mode():
        for i in range(0,len(pairs),32):
            part=pairs[i:i+32]
            batch=tok([x[0] for x in part],[x[1] for x in part],padding=True,truncation=True,max_length=96,return_tensors="pt")
            logits=model(**{k:v.to(device) for k,v in batch.items()}).logits.reshape(-1).detach().cpu().tolist()
            needed=max(0,len(first)-seen)
            if needed: scores.extend(logits[:needed])
            seen+=len(logits)
    torch.cuda.synchronize(); elapsed=time.perf_counter()-start
    records={i:[] for i in range(len(cases))}
    for (ci,cid),value in zip(first,scores): records[ci].append((value,cid))
    metrics=ranking_metrics(cases,records); metrics["gold_retention"]=sum(retained)/len(retained)
    return len(pairs),elapsed,metrics

def read_energy(tracker):
    """Stop once, distinguish kgCO2eq from GPU and total estimated kWh."""
    emissions_kg = float(tracker.stop())
    data = tracker.final_emissions_data
    gpu_kwh = float(data.gpu_energy)
    total_kwh = float(data.energy_consumed)
    if not all(math.isfinite(x) for x in (emissions_kg, gpu_kwh, total_kwh)):
        raise RuntimeError("Non-finite energy or emissions measurement")
    if gpu_kwh <= 0 or total_kwh <= 0 or emissions_kg < 0:
        raise RuntimeError("Missing or invalid energy measurement; cannot evaluate gate")
    return gpu_kwh, total_kwh, emissions_kg

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--repetitions",type=int,default=100); ap.add_argument("--output-dir",default="outputs/test4e_v4_1"); ap.add_argument("--model",default="cross-encoder/ms-marco-MiniLM-L-6-v2"); a=ap.parse_args()
    if not torch.cuda.is_available(): raise SystemExit("CUDA GPU is required")
    device=torch.device("cuda"); cat=catalogue(); cases=json.loads((ROOT/"human_survival_sequence.json").read_text(encoding="utf-8"))["paraphrase_cases"]
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True); (out/"candidate_catalogue.json").write_text(json.dumps(cat,indent=2)+"\n")
    prereg={"test_id":"T5-TEST4E-CONTROLLED-v4.1","arms":ARMS,"accuracy_threshold":ACCURACY_THRESHOLD,"primary_quality":"top1","energy_field":"CodeCarbon final_emissions_data.gpu_energy (kWh)","ranking_metrics":["MRR","Recall@3","Recall@5","log_loss","Brier","gold_margin"],"seeds":SEEDS,"model":a.model}
    (out/"preregistration.json").write_text(json.dumps(prereg,indent=2)+"\n")
    tok=AutoTokenizer.from_pretrained(a.model); model=AutoModelForSequenceClassification.from_pretrained(a.model).to(device).eval(); score(model,tok,cases[:1],cat,"ciaas_cascade",SEEDS[0],2,device)
    rows=[]; all_diagnostics=[]
    for index,seed in enumerate(SEEDS):
        order=ARMS[index%3:]+ARMS[:index%3]
        for arm in order:
            tracker=EmissionsTracker(project_name=f"T5_TEST4E_V4_1_{arm}_{seed}",output_dir=str(out),output_file=f"codecarbon_{arm}_{seed}.csv",log_level="error",save_to_file=True,measure_power_secs=1); tracker.start()
            count,elapsed,m=score(model,tok,cases,cat,arm,seed,a.repetitions,device); kwh,total_kwh,emissions_kg=read_energy(tracker)
            row={"test_id":"T5-TEST4E-CONTROLLED-v4.1","seed":seed,"order":order.index(arm),"arm":arm,"gpu":torch.cuda.get_device_name(0),"candidate_pairs_scored":count,"elapsed_seconds":elapsed,"energy_wh":kwh*1000,"gpu_energy_wh":kwh*1000,"total_energy_wh":total_kwh*1000,"emissions_kg_co2eq":emissions_kg,"gold_retention":m["gold_retention"],"top1":m["top1"],"mrr":m["mrr"],"recall_at_3":m["recall_at_3"],"recall_at_5":m["recall_at_5"],"log_loss":m["log_loss"],"brier":m["brier"],"mean_gold_margin":m["mean_gold_margin"]}
            rows.append(row); all_diagnostics.append({"seed":seed,"arm":arm,"cases":m["diagnostics"]})
            pd.DataFrame(rows).to_csv(out/"paired_results.csv.tmp",index=False); (out/"paired_results.csv.tmp").replace(out/"paired_results.csv"); (out/"diagnostics.json").write_text(json.dumps(all_diagnostics,indent=2)+"\n"); (out/"resume_state.json").write_text(json.dumps({"completed":len(rows),"total":30,"last_arm":arm,"last_seed":seed},indent=2)); print(f"CHECKPOINT {len(rows)}/30 {arm} seed={seed} top1={m['top1']:.3f} mrr={m['mrr']:.3f} R@3={m['recall_at_3']:.3f} {kwh*1000:.6f}Wh",flush=True)
    df=pd.DataFrame(rows); piv=df.pivot(index="seed",columns="arm",values=["energy_wh","elapsed_seconds","candidate_pairs_scored","top1","mrr"])
    er=1-piv["energy_wh"]["ciaas_cascade"]/piv["energy_wh"]["flat_54"]; sr=1-piv["candidate_pairs_scored"]["ciaas_cascade"]/piv["candidate_pairs_scored"]["flat_54"]
    rng=random.Random(20261216); vals=list(er); boot=sorted(statistics.mean(rng.choice(vals) for _ in vals) for _ in range(10000))
    means=df.groupby("arm").mean(numeric_only=True).to_dict(orient="index"); accuracy_gate=means["ciaas_cascade"]["top1"]>=ACCURACY_THRESHOLD; specificity=means["ciaas_cascade"]["top1"]>means["random_matched"]["top1"] and means["ciaas_cascade"]["mrr"]>means["random_matched"]["mrr"]
    summary={"test_id":"T5-TEST4E-CONTROLLED-v4.1","status":"MEASURED","measurement_scope":"CodeCarbon GPU energy estimate from final_emissions_data.gpu_energy; not total machine energy","gpu":torch.cuda.get_device_name(0),"paired_seeds":10,"absolute_top1_threshold":ACCURACY_THRESHOLD,"arm_means":means,"mean_search_space_reduction":float(sr.mean()),"mean_energy_reduction_vs_flat":float(er.mean()),"energy_bootstrap_95_ci":[float(boot[249]),float(boot[9749])],"accuracy_gate_pass":bool(accuracy_gate),"specificity_vs_random_pass":bool(specificity),"energy_gate_pass":bool(boot[249]>0),"passes_joint_gate":bool(accuracy_gate and specificity and boot[249]>0)}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n"); print("V4_1SUMMARY",json.dumps(summary,separators=(",",":")))

if __name__=="__main__": main()
