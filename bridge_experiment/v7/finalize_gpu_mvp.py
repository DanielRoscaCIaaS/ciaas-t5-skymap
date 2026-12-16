"""Audit a completed V7 GPU result. Never certifies independent scientific validation."""
import argparse,csv,json,math,random,statistics
from pathlib import Path
from evaluate import ARMS,SEEDS,contrast

def paired(rows,field):
    m={(r["arm"],r["seed"]):r[field] for r in rows}
    values=[1-m[("ciaas",s)]/m[("flat",s)] for s in SEEDS]
    rng=random.Random(3107)
    boots=sorted(statistics.mean(rng.choices(values,k=len(values))) for _ in range(10000))
    return {"mean_reduction":statistics.mean(values),"ci95":[boots[249],boots[9749]],
            "per_seed":dict(zip(map(str,SEEDS),values)),
            "flat_mean":statistics.mean(m[("flat",s)] for s in SEEDS),
            "ciaas_mean":statistics.mean(m[("ciaas",s)] for s in SEEDS)}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();d=a.directory
    if not all((d/n).is_file() for n in ("summary.json","checkpoint.json","gpu_freeze.json")):
        raise SystemExit("Required GPU result files missing; cannot finalize.")
    summary=json.loads((d/"summary.json").read_text())
    ck=json.loads((d/"checkpoint.json").read_text())
    manifest=json.loads((d/"gpu_freeze.json").read_text())
    if not summary["energy_measured"] or ck["completed"]!=ck["total"] or ck["total"]!=80:
        raise SystemExit("Incomplete GPU run; no final report.")
    if ck["energy"]!=summary["energy"] or manifest!=summary["freeze"]:
        raise SystemExit("Summary/checkpoint/manifest mismatch.")
    rows=summary["energy"]
    if len(rows)!=80 or {(r["arm"],r["seed"]) for r in rows}!={(a,s) for a in ARMS for s in SEEDS}:
        raise SystemExit("Missing/duplicate paired measurements.")
    if len(ck["rows"])!=8000:raise SystemExit("Incomplete ranking output.")
    if "T4" not in manifest["runtime"]["gpu"] or manifest["runtime"].get("visible_gpu_count",1)!=1:
        raise SystemExit("Hardware differs from T4, one-visible-GPU protocol.")
    raw_issues=[]
    for r in rows:
        path=d/f'{r["arm"]}-{r["seed"]}.csv'
        if not path.exists():raw_issues.append(f"Missing {path.name}");continue
        with path.open(newline="") as f:raw=list(csv.DictReader(f))
        if len(raw)!=1:raw_issues.append(f"{path.name}: expected 1 completed measurement, got {len(raw)}");continue
        try:
            for field,reported in [("gpu_energy","gpu_wh"),("energy_consumed","total_estimated_wh")]:
                value=float(raw[0][field])*1000
                if not math.isfinite(value) or value<=0 or not math.isclose(value,r[reported],rel_tol=0.005,abs_tol=1e-6):raw_issues.append(f"{path.name}: {field} mismatch")
        except (ValueError,KeyError,TypeError) as e:raw_issues.append(f"{path.name}: {e}")
    for r in rows:
        if not all(math.isfinite(r[k]) and r[k]>0 for k in ("gpu_wh","total_estimated_wh","elapsed")):
            raise SystemExit("Nonpositive/invalid energy or duration.")
        if r["gpu_wh"]>r["total_estimated_wh"]+1e-6:raw_issues.append(f"{r['arm']}-{r['seed']}: GPU exceeds estimated total")
    gpu=paired(rows,"gpu_wh"); total=paired(rows,"total_estimated_wh"); elapsed=paired(rows,"elapsed")
    arms=summary["arms"]
    contrasts={f"{b}_{k}":contrast(ck["rows"],"ciaas",b,k) for b in ("flat","random_matched") for k in ("top1","mrr")}
    f=contrasts["flat_top1"]["cluster_bootstrap95"][0]
    short=[{"arm":r["arm"],"seed":r["seed"],"elapsed":r["elapsed"]} for r in rows if r["elapsed"]<10]
    gate={"accuracy":arms["ciaas"]["top1"]>=.75,"flat_noninferiority":f>-.05,
        "random_top1":contrasts["random_matched_top1"]["cluster_bootstrap95"][0]>0,
        "random_mrr":contrasts["random_matched_mrr"]["cluster_bootstrap95"][0]>0,
        "total_energy_positive":total["ci95"][0]>0,"gpu_energy_positive":gpu["ci95"][0]>0,
        "raw_csv_consistent":not raw_issues,"duration_screen":not any(r["arm"] in ("flat","ciaas") for r in short)}
    result={"scope":"V7 synthetic technical MVP audit, not independent validation",
        "gpu":manifest["runtime"]["gpu"],"n_pairs":len(SEEDS),"arm_metrics":arms,
        "candidate_reduction":summary["candidate_reduction"],"gpu_energy":gpu,
        "end_to_end_estimated_energy":total,"elapsed":elapsed,"quality_contrasts":contrasts,
        "checks":gate,"numeric_mvp_gate":all(gate.values()),"scientific_validation":False,
        "raw_issues":raw_issues,"short_runs":short,"requires_hardware_telemetry_review":True,
        "component_energy_note":"GPU Wh and estimated total Wh are separate. The existing runner does not separately instrument parser/BM25; CPU/RAM residual includes all host work and cannot be called semantic-layer energy.",
        "limitations":["Synthetic development cases; not independently annotated.","Astronomical context uses geometry proxy, not verified cultural triads.","Model differs from CPU-only probe; report this run's own quality.","CodeCarbon estimates energy, not wall-meter readings."]}
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("arm_metrics","quality_contrasts","short_runs")},indent=2))
if __name__=="__main__":main()
