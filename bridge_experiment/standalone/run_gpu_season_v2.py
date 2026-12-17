#!/usr/bin/env python3
"""Frozen standalone V7 solar-season GPU microbenchmark. No T3/T4, no neural ranker, no cultural records."""
import os
os.environ["CUDA_VISIBLE_DEVICES"]="0"
import argparse, csv, hashlib, json, math, random, statistics, time
from pathlib import Path
import torch
from codecarbon import EmissionsTracker

SEEDS=(42,137,314,2025,8675309,73,2718,4096,65537,104729)
ARMS=("flat","sky_prior","random_matched","no_sky")
LABELS=("other","unknown","winter") # lexical tie-break
GOLD={"north_winter":"winter","south_winter":"winter","north_other":"other","south_other":"other","missing_sky":"unknown"}
DATA_SHA="99b4ce189052f92b9d0c3acbebba2d029ad817fdc7bd4eb2dae02c152587b1f1"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    assert sha(a.data)==DATA_SHA,"Frozen data mismatch"
    assert torch.cuda.is_available(),"Physical CUDA GPU required"
    doc=json.loads(a.data.read_text()); cases=[c for c in doc["cases"] if c["family"] in GOLD]
    assert len(cases)==50
    # Only numerical astronomical input, no utterances or operational gold fields.
    obs=[(c["sky"]["latitude_deg"],c["sky"]["solar_longitude_deg"],1) if c["sky"] is not None else (0,0,0) for c in cases]
    assert all(-90<=x<=90 and 0<=y<360 for x,y,z in obs)
    device="cuda:0"; sky=torch.tensor(obs,device=device,dtype=torch.float32)
    lat,lon,valid=sky.unbind(1)
    all_c=torch.arange(3,device=device).expand(50,3)
    unknown=torch.ones(50,device=device,dtype=torch.long)
    def prior():
        north=(lat>0)&(lon>=270)&(lon<360)
        south=(lat<0)&(lon>=90)&(lon<180)
        known=(valid>0)&(lat.abs()>=23.44)
        return torch.where(known,2*(north|south).long(),unknown)
    def run(arm,rand):
        pred=unknown if arm=="no_sky" else prior()
        candidates=pred[:,None] if arm=="sky_prior" else rand if arm=="random_matched" else all_c
        # Identical candidate relevance rule and stable lexical tie-break; no gold in inference.
        scores=(candidates==pred[:,None]).long()
        order=torch.argsort(scores,dim=1,descending=True,stable=True)
        return candidates.gather(1,order)
    def random_inputs(seed):
        old_order=("winter","other","unknown")
        vals=[LABELS.index(random.Random(f"{seed}:V7_season:{c['id']}").choice(old_order)) for c in cases]
        return torch.tensor(vals,device=device,dtype=torch.long)[:,None]
    def loop(arm,rand,n):
        for _ in range(n): output=run(arm,rand)
        torch.cuda.synchronize()
        return output
    a.out.mkdir(parents=True,exist_ok=False)
    rr=random_inputs(SEEDS[0])
    with torch.inference_mode():
        for arm in ARMS: loop(arm,rr,100)
        # V2 duration-only correction: measure all arms before the energy window.
        # Use the fastest arm's calibration to fix a shared repetition budget targeting 15 seconds minimum.
        calibration={}
        for arm in ARMS:
            times=[]
            for _ in range(3):
                t=time.perf_counter();loop(arm,rr,4000);times.append(time.perf_counter()-t)
            calibration[arm]=min(times)
        fastest=min(calibration.values())
        reps=max(4000,math.ceil(15*4000/max(fastest,1e-6)))
        if reps>1000000:raise RuntimeError("Calibration exceeds safe repetition budget; no measured run")
        print(f"V2 common repetitions={reps}, fastest warmup={fastest:.6f}s",flush=True)
        manifest=dict(status="EXPLORATORY_SYNTHETIC_GPU_MICROBENCHMARK",data_sha256=DATA_SHA,runner_sha256=sha(Path(__file__)),gpu=torch.cuda.get_device_name(0),visible_gpu_count=torch.cuda.device_count(),torch=torch.__version__,repetitions=reps,warmup_4000_seconds_by_arm=calibration,calibration_target_fastest_seconds=15,protocol_revision='v2_duration_only',arms=ARMS,seeds=SEEDS,distinct_cases=50,model="deterministic CUDA tensor implementation of original standalone season rule; no cross-encoder",scope="resident 50-case batch; rule computation, candidate selection, ranking, synchronization; excludes setup, gold checks, data loading and host-device transfers; no artificial model workload",T3_used=False,T4_used=False,independent_validation=False)
        (a.out/"manifest.json").write_text(json.dumps(manifest,indent=2))
        rows=[]; energy=[]
        for i,seed in enumerate(SEEDS):
            rand=random_inputs(seed)
            arm_order=list(ARMS);random.Random(seed).shuffle(arm_order)
            for arm in arm_order:
                # Compute output and verify quality outside measured interval.
                ids=run(arm,rand).cpu().tolist()
                for c,ranking in zip(cases,ids):
                    names=[LABELS[x] for x in ranking]; gold=GOLD[c["family"]]
                    rank=names.index(gold)+1 if gold in names else None
                    rows.append(dict(case=c["id"],seed=seed,arm=arm,predicted=names[0],gold=gold,rank=rank,top1=int(rank==1),mrr=1/rank if rank else 0,retention=int(rank is not None),candidates=len(names)))
                torch.cuda.synchronize()
                tracker=EmissionsTracker(output_dir=str(a.out),output_file=f"{arm}-{seed}.csv",measure_power_secs=1,log_level="error",gpu_ids=[0])
                tracker.start(); start=time.perf_counter()
                loop(arm,rand,reps)
                elapsed=time.perf_counter()-start; co2=tracker.stop(); d=tracker.final_emissions_data
                gpu=float(d.gpu_energy)*1000; total=float(d.energy_consumed)*1000
                assert math.isfinite(gpu) and gpu>0 and math.isfinite(total) and total>0
                energy.append(dict(arm=arm,seed=seed,gpu_wh=gpu,total_estimated_wh=total,elapsed_seconds=elapsed,co2_kg=float(co2),ranking_evaluations=reps*50,short_interval=elapsed<10))
                (a.out/"checkpoint.json").write_text(json.dumps(dict(completed=len(energy),total=40,rows=rows,energy=energy)))
                print(f"{len(energy)}/40 {arm} seed={seed} GPU Wh={gpu:.8f} elapsed={elapsed:.3f}",flush=True)
        quality={arm:{k:statistics.mean(r[k] for r in rows if r["arm"]==arm) for k in ("top1","mrr","retention","candidates")} for arm in ARMS}
        assert quality["flat"]["top1"]==quality["sky_prior"]["top1"]==1
        assert quality["sky_prior"]["candidates"]==quality["random_matched"]["candidates"]==1
        reduction={}
        lookup={(r["arm"],r["seed"]):r for r in energy}
        for field in ("gpu_wh","total_estimated_wh","elapsed_seconds"):
            vals=[1-lookup["sky_prior",s][field]/lookup["flat",s][field] for s in SEEDS]
            rng=random.Random(3107); boots=sorted(statistics.mean(rng.choices(vals,k=10)) for _ in range(10000))
            reduction[field]=dict(mean=statistics.mean(vals),bootstrap95=[boots[249],boots[9749]],pairs=vals)
        result=dict(manifest=manifest,quality=quality,paired_reductions=reduction,energy=energy,short_interval_count=sum(r["short_interval"] for r in energy),energy_gate=reduction["gpu_wh"]["bootstrap95"][0]>0 and not any(r["short_interval"] for r in energy),validation_gate=None,limitations=["Synthetic gold derives from season convention; no cultural validation.","GPU microbenchmark of deterministic rule, not energy saving for a neural AI model.","CodeCarbon estimated energy; resident batch excludes setup and transfer. Short intervals invalidate energy gate."])
        (a.out/"summary.json").write_text(json.dumps(result,indent=2))
        print(json.dumps({k:v for k,v in result.items() if k!="energy"},indent=2),flush=True)
if __name__=="__main__":main()
