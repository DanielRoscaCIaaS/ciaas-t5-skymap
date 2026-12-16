"""Frozen V7 prototype. CPU plug-in only by default; optional CUDA+CodeCarbon.
No validation claim on internally authored synthetic data.
"""
import argparse, hashlib, json, math, random, re, statistics, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).parent
ARMS=("flat","ciaas","random_matched","bm25","no_t5","scrambled_t5","no_t3","no_t4")
SEEDS=(42,137,314,2025,8675309,73,2718,4096,65537,104729)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def normalize(s):return "".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))
def tokens(s):return re.findall(r"\w+",normalize(s))
def season(sky):
    if not sky:return "unknown"
    lat=sky["latitude_deg"]; lon=sky["solar_longitude_deg"]
    if not (-90<=lat<=90 and 0<=lon<360):raise ValueError("invalid sky observation")
    if abs(lat)<23.44:return "unknown"
    return "winter" if (270<=lon<360 if lat>0 else 90<=lon<180) else "other"
def parse(text):
    t=normalize(text)
    if re.search(r"nu (stiu|e clar|este clar)|care (sloi|dintre)|\?\s*$",t) and not re.search(r"cum pastram",t):return "clarify","clarify"
    clauses=re.split(r"[,;]|\bci\b",t)
    pos=" ".join(c for c in clauses if not re.search(r"\bnu\b",c) or re.search(r"nu (traversa|calca)",c))
    terrain=bool(re.search(r"\b(evit\w*|ocol\w*|ferest\w*|alunec\w*|nu traversa|nu calca)\b",pos))
    preserve=bool(re.search(r"\b(conserv\w*|pastr\w*|depozit\w*|sigilat\w*|pastre\w*)\b",pos) and re.search(r"\b(untur\w*|gras\w*)\b",pos))
    serve=bool(re.search(r"\b(serv\w*|farfuri\w*|masa|porti\w*|mananc)\b",pos))
    if sum((terrain,preserve,serve))!=1:return "clarify","clarify"
    return ("terrain","avoid") if terrain else ("food","preserve" if preserve else "serve")
class BM25:
    def __init__(self,cat):
        self.docs={c["id"]:Counter(tokens(c["text"])) for c in cat}
        self.avg=statistics.mean(sum(d.values()) for d in self.docs.values())
        self.df=Counter(w for d in self.docs.values() for w in d)
    def score(self,q,c):
        d=self.docs[c["id"]]; n=len(self.docs); v=0
        for w in set(tokens(q)):
            f=d[w]; df=self.df[w]
            if f:v+=math.log(1+(n-df+.5)/(df+.5))*f*2.2/(f+1.2*(.25+.75*sum(d.values())/self.avg))
        return v/(1+v)
def evidence(c,ctx,arm):
    fam,intent,s=ctx
    if arm=="no_t3":fam,intent=None,None
    score=0
    if fam is not None:score+=2*(c["family"]==fam)-2*(c["family"]!=fam)
    if intent is not None and not (arm=="no_t4" and fam=="food"):
        score+=3*(c["intent"]==intent)-1*(c["intent"]!=intent)
    if c["season"] is not None:score+=2 if c["season"]==s else -2
    return score
def select(cat,q,ctx,arm,bm,rng):
    if arm in ("flat","bm25"):return list(cat)
    effective="ciaas" if arm=="random_matched" else arm
    ordered=sorted(cat,key=lambda c:(-evidence(c,ctx,effective),-bm.score(q,c),c["id"]))
    # Recall-oriented: keep all compatible family candidates up to a fixed cap;
    # always retain at least six candidates, without inspecting gold.
    fam,intent,s=ctx
    compatible=[c for c in ordered if (effective=="no_t3" or c["family"]==fam)
       and (c["season"] is None or s=="unknown" or c["season"]==s)]
    k=max(6,min(16,len(compatible)))
    chosen=(compatible+[c for c in ordered if c not in compatible])[:k]
    return rng.sample(cat,k) if arm=="random_matched" else chosen
def measure(cases,cat,bm,arm,seed,neural=None,rep=1):
    rr=random.Random(seed); sky_blocks=[c["sky"] for c in cases]; rr.shuffle(sky_blocks)
    rows=[]
    for repeat in range(rep):
      for idx,c in enumerate(cases):
        q=c["utterance"]
        sky=sky_blocks[idx] if arm=="scrambled_t5" else None if arm=="no_t5" else c["sky"]
        ctx=(*parse(q),season(sky))
        chosen=select(cat,q,ctx,arm,bm,rr)
        rr.shuffle(chosen)
        model_scores=neural(q,chosen,ctx) if neural is not None and arm!="bm25" else [0]*len(chosen)
        scores=[(bm.score(q,k) if arm=="bm25" else evidence(k,ctx,arm)+bm.score(q,k)+v,k["id"]) for k,v in zip(chosen,model_scores)]
        scores.sort(key=lambda t:(-t[0],t[1]))
        if repeat:continue
        # Gold used only after selection and ranking.
        gold=c["gold_id"]; ids=[x[1] for x in scores]; rank=ids.index(gold)+1 if gold in ids else None
        mx=scores[0][0]; den=sum(math.exp(x[0]-mx) for x in scores)
        prob=math.exp(scores[rank-1][0]-mx)/den if rank else 0
        margin=scores[rank-1][0]-max(x[0] for x in scores if x[1]!=gold) if rank else None
        rows.append(dict(case=c["id"],family=c["family"],season_relevant=c["season_relevant"],arm=arm,seed=seed,
          predicted=ids[0],gold=gold,rank=rank,candidate_count=len(ids),top1=int(rank==1),mrr=1/rank if rank else 0,
          recall3=int(rank is not None and rank<=3),recall5=int(rank is not None and rank<=5),retained=int(rank is not None),
          uncalibrated_log_loss=-math.log(max(prob,1e-12)),margin=margin))
    return rows
def wilson(p,n):
    z=1.95996398454; d=1+z*z/n; center=(p+z*z/(2*n))/d; r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,center-r),min(1,center+r)]
def contrast(rows,a,b,metric,season_only=False):
    by=defaultdict(list); fam={}
    for r in rows:
        if season_only and not r["season_relevant"]:continue
        if r["arm"] not in (a,b):continue
        by[(r["arm"],r["case"])].append(r[metric]);fam[r["case"]]=r["family"]
    groups=defaultdict(list)
    for case,f in fam.items():groups[f].append(statistics.mean(by[(a,case)])-statistics.mean(by[(b,case)]))
    g=list(groups.values())
    if not g:return {"mean":None,"cluster_bootstrap95":None,"clusters":0}
    point=statistics.mean(x for l in g for x in l)
    rng=random.Random(3107); boots=[]
    for _ in range(5000):boots.append(statistics.mean(x for l in rng.choices(g,k=len(g)) for x in l))
    boots.sort()
    return dict(mean=point,cluster_bootstrap95=[boots[124],boots[4874]],clusters=len(g))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=ROOT/"synthetic_100.json")
    ap.add_argument("--catalogue",type=Path,default=ROOT/"catalogue.json")
    ap.add_argument("--manifest",type=Path,default=ROOT/"freeze.json")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--gpu",action="store_true"); ap.add_argument("--model",default="cross-encoder/ms-marco-MiniLM-L-6-v2")
    ap.add_argument("--revision"); ap.add_argument("--repetitions",type=int,default=1)
    args=ap.parse_args(); freeze=json.loads(args.manifest.read_text())
    for name,p in (("data",args.data),("catalogue",args.catalogue),("runner",Path(__file__))):
        if sha(p)!=freeze["sha256"][name]:raise SystemExit("Freeze mismatch: "+name)
    doc=json.loads(args.data.read_text()); cases=doc["cases"]; cat=json.loads(args.catalogue.read_text())
    ids={c["id"] for c in cat}
    assert len(cat)==len(ids)==54 and len(cases)>=100 and len({c["id"] for c in cases})==len(cases)
    assert all(c["gold_id"] in ids for c in cases)
    assert len({c["family"] for c in cases})>=10
    bm=BM25(cat); neural=None; energy=[]; rows=[]
    if args.repetitions<1:raise SystemExit("Repetitions must be positive")
    if args.gpu:
        if not args.revision or not re.fullmatch(r"[a-f0-9]{40}",args.revision):raise SystemExit("Pin a 40-character model commit with --revision")
        if freeze.get("gpu_protocol")!={"model":args.model,"revision":args.revision,"repetitions":args.repetitions}:raise SystemExit("GPU configuration not frozen")
        import torch
        from codecarbon import EmissionsTracker
        from transformers import AutoTokenizer,AutoModelForSequenceClassification
        if not torch.cuda.is_available():raise SystemExit("CUDA unavailable")
        tok=AutoTokenizer.from_pretrained(args.model,revision=args.revision)
        model=AutoModelForSequenceClassification.from_pretrained(args.model,revision=args.revision).cuda().eval()
        def neural(q,chosen,ctx):
            # Same query representation in all arms, with ablated fields supplied by caller.
            with torch.inference_mode():
                batch=tok([q]*len(chosen),[c["text"] for c in chosen],padding=True,truncation=True,max_length=128,return_tensors="pt")
                return torch.sigmoid(model(**{k:v.cuda() for k,v in batch.items()}).logits.flatten()).cpu().tolist()
        neural("warmup",cat[:6],None);torch.cuda.synchronize()
    args.out.mkdir(parents=True,exist_ok=True)
    for i,seed in enumerate(SEEDS):
        for arm in ARMS[i%len(ARMS):]+ARMS[:i%len(ARMS)]:
            if args.gpu:
                tracker=EmissionsTracker(output_dir=str(args.out),output_file=f"{arm}-{seed}.csv",measure_power_secs=1,log_level="error")
                tracker.start()
            start=time.perf_counter()
            rr=measure(cases,cat,bm,arm,seed,neural,args.repetitions)
            if args.gpu:torch.cuda.synchronize()
            elapsed=time.perf_counter()-start
            if args.gpu:
                co2=float(tracker.stop()); d=tracker.final_emissions_data
                gpu=float(d.gpu_energy)*1000; total=float(d.energy_consumed)*1000
                if not all(math.isfinite(x) and x>0 for x in [gpu,total]):raise RuntimeError("Invalid energy measurement")
                energy.append(dict(arm=arm,seed=seed,gpu_wh=gpu,total_estimated_wh=total,co2_kg=co2,elapsed=elapsed))
            rows+=rr
            (args.out/"checkpoint.json").write_text(json.dumps(dict(completed=len(rows)//len(cases),total=len(SEEDS)*len(ARMS),rows=rows,energy=energy)))
    means={}
    for a in ARMS:
        rr=[r for r in rows if r["arm"]==a]
        means[a]={k:statistics.mean(r[k] for r in rr) for k in ("top1","mrr","recall3","recall5","retained","candidate_count","uncalibrated_log_loss")}
        if a!="random_matched" and a!="scrambled_t5":means[a]["wilson95_descriptive"]=wilson(means[a]["top1"],len(cases))
    # Assert K is exactly matched case-by-case and seed-by-seed.
    counts={(r["case"],r["seed"]):r["candidate_count"] for r in rows if r["arm"]=="ciaas"}
    assert all(counts[(r["case"],r["seed"])]==r["candidate_count"] for r in rows if r["arm"]=="random_matched")
    comparisons={f"ciaas_vs_{b}_{m}":contrast(rows,"ciaas",b,m,b in ("no_t5","scrambled_t5")) for b in ("flat","random_matched","bm25","no_t5","scrambled_t5") for m in ("top1","mrr")}
    # Synthetic results can never pass the validation gate. External provenance
    # requires human review, not merely a JSON string supplied by the runner.
    result=dict(status="EXPLORATORY_SYNTHETIC" if doc["status"]=="synthetic_not_independent" else "EXTERNAL_PROVENANCE_REVIEW_REQUIRED",
      distinct_cases=len(cases),clusters=len({c["family"] for c in cases}),arms=means,contrasts=comparisons,
      candidate_reduction=1-means["ciaas"]["candidate_count"]/54,energy_measured=bool(energy),energy=energy,
      accuracy_point_gate=means["ciaas"]["top1"]>=.75,validation_gate=None,
      energy_gate=None,freeze=freeze,limitations=["No calibrated probabilities: log-loss is descriptive.",
      "Repeated seeds do not create independent cases. Synthetic cluster bootstrap is descriptive.",
      "Sky feature is an astronomical-season proxy, not verified cultural triad use.",
      "No independent provenance is certified by this program."])
    if energy:
        es={(r["arm"],r["seed"]):r["total_estimated_wh"] for r in energy}
        vals=[1-es[("ciaas",s)]/es[("flat",s)] for s in SEEDS]
        rng=random.Random(3107); b=sorted(statistics.mean(rng.choices(vals,k=len(vals))) for _ in range(10000))
        result["end_to_end_energy_reduction"]=dict(mean=statistics.mean(vals),bootstrap95=[b[249],b[9749]])
        result["energy_gate"]=b[249]>0
    (args.out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("energy","freeze","contrasts")},indent=2))
if __name__=="__main__":main()
