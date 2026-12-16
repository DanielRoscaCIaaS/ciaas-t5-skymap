#!/usr/bin/env python3
"""Exploratory StarMap seasonal-context ablation on existing synthetic C cases.
Same multinomial NB ranker, no winter/evaluation label at feature extraction.
The season-aware target is a new derived diagnostic, not independent gold.
No energy or 54-candidate ranking claim.
"""
import argparse, json, math, random, re, statistics
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SEEDS=(42,137,314,2025,8675309,73,2718,4096,65537,104729)
TRAIN=set("C01 C02 C03 C06 C07 C08 C11 C12 C16 C17 C18 C19".split())
EVAL=set("C04 C09 C13 C15".split())
TEST=set("C05 C10 C14 C20".split())
ARMS=("no_sky","raw_sky","semantic_sky","scrambled_sky")
def base(row):
    # Explicitly exclude row['winter'], target_sense, target_action and ID.
    t=row["temperature_c"]
    return [f"temp={'freezing' if t<=0 else 'cold' if t<=5 else 'warm'}"] + [
       f"{key}={row[key]}" for key in ("frozen_surface","food_domain","meat","fat","vessel")
    ]+[f"cue={word}" for word in re.findall(r"[^\W_]+",row["utterance_cue"].lower())]
def sky(row,semantic):
    o=row["sky_observation"]
    lon=o["solar_ecliptic_longitude_deg"]
    day=o["daylight_hours"]; noon=o["solar_noon_altitude_deg"]
    # Thresholds copied from existing learned-router pilot.
    solstice=255<=lon<=285
    features=[f"solar_longitude={'solstice_window' if solstice else 'outside'}",
      f"daylight={'short' if day<10 else 'medium' if day<12 else 'long'}",
      f"solar_noon={'low' if noon<30 else 'high'}",
      f"pleiades_night={o['pleiades_visible_during_night']}"]
    if semantic: features.append(f"T5:P2={'winter' if solstice else 'other'}")
    return features
def target(row,task):
    action=row["target_action"]
    if task=="season_aware_action" and action=="retrieve_p8_food":
        return action+"_"+row["season_label_for_evaluation_only"]
    return action
def run(train,query,arm,seed,task):
    rng=random.Random(seed)
    tr_sky=list(train); q_sky=list(query)
    if arm=="scrambled_sky":
        rng.shuffle(tr_sky)
        if len(query)>1: rng.shuffle(q_sky)
        else: q_sky=[rng.choice(train)]
    def feats(row,source):
        if arm=="no_sky":return base(row)
        return base(row)+sky(source,arm!="raw_sky")
    labels=sorted({target(row,task) for row in train})
    vocab=set(); class_counts=Counter(); counts={label:Counter() for label in labels}
    for row,source in zip(train,tr_sky):
        y=target(row,task); f=feats(row,source)
        class_counts[y]+=1; counts[y].update(f);vocab.update(f)
    results=[]
    for row,source in zip(query,q_sky):
        f=feats(row,source)
        scores=[]
        for label in labels:
            c=counts[label]; den=sum(c.values())+len(vocab)
            score=math.log((class_counts[label]+1)/(len(train)+len(labels)))
            # Ignore unknown features equally in all arms.
            score+=sum(math.log((c[x]+1)/den) for x in f if x in vocab)
            scores.append((score,label))
        ordered=[label for _,label in sorted(scores,reverse=True)]
        gold=target(row,task); rank=ordered.index(gold)+1 if gold in ordered else None
        results.append({"case":row["id"],"arm":arm,"seed":seed,"task":task,
          "target":gold,"prediction":ordered[0],"top1":int(rank==1),
          "mrr":1/rank if rank else 0,"recall3":int(rank is not None and rank<=3)})
    return results
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path)
    a=parser.parse_args()
    cases=json.loads((ROOT/"context_scenarios_sky.json").read_text())["cases"]
    rows=[]; summary={}
    for task in ("original_action","season_aware_action"):
      for split_name,query_ids in (("eval",EVAL),("test",TEST),("leave_one_out",None)):
        for arm in ARMS:
          for seed in SEEDS if arm=="scrambled_sky" else (42,):
            if query_ids is None:
                for q in cases:
                    x=run([r for r in cases if r["id"]!=q["id"]],[q],arm,seed,task)
                    rows.extend(dict(r,split=split_name) for r in x)
            else:
                x=run([r for r in cases if r["id"] in TRAIN],
                      [r for r in cases if r["id"] in query_ids],arm,seed,task)
                rows.extend(dict(r,split=split_name) for r in x)
        summary[f"{task}/{split_name}"]={}
        for arm in ARMS:
            rr=[r for r in rows if r["task"]==task and r["split"]==split_name and r["arm"]==arm]
            summary[f"{task}/{split_name}"][arm]={
              "distinct_cases":len({r["case"] for r in rr}),"runs":len({r["seed"] for r in rr}),
              **{k:statistics.mean(r[k] for r in rr) for k in ("top1","mrr","recall3")}}
    data={"test_id":"T5-STARMAP-SKY-ABLATION-EXPLORATORY-v6",
          "status":"EXPLORATORY_INTERNAL_SYNTHETIC_NO_GPU",
          "source":"T5-T3-T4-SKY-CONTEXT-v2",
          "original_split":{"train":sorted(TRAIN),"eval":sorted(EVAL),"test":sorted(TEST)},
          "model":"multinomial naive Bayes, Laplace smoothing",
          "winter_label_used_as_feature":False,
          "independent_evaluation":False,"gpu_energy_wh":None,
          "limitations":["20 internally authored synthetic scenarios, not real ephemerides.",
              "The seasonal retrieval target is derived from existing action and season labels.",
              "No direct use of cultural triad records in this ablation; tests astronomical context features only.",
              "Class scores are not 54-candidate search or energy measurements.",
              "Repeated random draws are not independent cases."],
          "summary":summary,"rows":rows}
    if a.out:a.out.write_text(json.dumps(data,separators=(",",":"))+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
