from __future__ import annotations

import argparse, json, math, random, time
from pathlib import Path
import numpy as np
import pandas as pd
import torch, yaml
from codecarbon import EmissionsTracker
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import (AutoModelForCausalLM, AutoTokenizer,
    DataCollatorForLanguageModeling, Trainer, TrainerCallback, TrainingArguments)
from transformers.trainer_utils import get_last_checkpoint

ROOT = Path(__file__).resolve().parent
ARMS = ("baseline", "ciaas", "scrambled")
SEEDS = (42, 137, 314, 2025, 8675309, 73, 2718, 4096, 65537, 104729)

def load(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8-sig").splitlines() if x.strip()]

def seed_all(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)

def validate(groups):
    expected = {"train": 21, "eval": 6, "test": 3}
    indexes = {a: {r["record_id"]: r for r in rows} for a, rows in groups.items()}
    if any(len(rows) != 30 for rows in groups.values()): raise ValueError("Every arm must contain 30 rows")
    if len({frozenset(x) for x in (idx.keys() for idx in indexes.values())}) != 1: raise ValueError("Record IDs differ")
    for arm, rows in groups.items():
        if pd.Series([r["split"] for r in rows]).value_counts().to_dict() != expected: raise ValueError(f"{arm}: bad split")
    fields = ("triad_id","map","culture","community","configuration","cultural_name","split","documentary_status","geometric_status","claim_boundary","training_eligible")
    for rid in indexes[ARMS[0]]:
        for field in fields:
            if len({indexes[a][rid].get(field) for a in ARMS}) != 1: raise ValueError(f"{rid}: metadata mismatch {field}")
        if any(indexes[a][rid]["training_eligible"] for a in ARMS): raise ValueError("This research benchmark must not assert commercial eligibility")

def equalize(groups, tokenizer, max_length):
    idx = {a: {r["record_id"]: r for r in rows} for a, rows in groups.items()}; out={a:[] for a in ARMS}; audit=[]
    for rid in sorted(idx[ARMS[0]]):
        ids={a:tokenizer(idx[a][rid]["text"],add_special_tokens=True)["input_ids"] for a in ARMS}
        used=min(max_length,*(len(v) for v in ids.values()))
        if used < 16: raise ValueError(f"{rid}: fewer than 16 equalizable tokens")
        split=idx[ARMS[0]][rid]["split"]
        for a in ARMS: out[a].append({"record_id":rid,"split":split,"input_ids":ids[a][:used]})
        audit.append({"record_id":rid,"split":split,"equalized_tokens_each_arm":used,**{f"{a}_original_tokens":len(ids[a]) for a in ARMS}})
    return out,pd.DataFrame(audit)

def ds(rows, split):
    return Dataset.from_list([{"input_ids":r["input_ids"],"attention_mask":[1]*len(r["input_ids"])} for r in rows if r["split"]==split])

def model_for(cfg):
    # Colab's current Python 3.13/CUDA 13 image has no compatible 4-bit
    # bitsandbytes binary. OPT-125M fits on a T4 in FP16, so all arms use the
    # same full-precision base checkpoint plus identical LoRA adapters.
    m=AutoModelForCausalLM.from_pretrained(cfg["model_name"],torch_dtype=torch.float16,device_map="auto")
    return get_peft_model(m,LoraConfig(task_type="CAUSAL_LM",r=cfg["lora_r"],lora_alpha=cfg["lora_alpha"],lora_dropout=cfg["lora_dropout"],target_modules=["q_proj","v_proj"]))

class Curve(TrainerCallback):
    def __init__(self): self.rows=[]
    def on_log(self,args,state,control,logs=None,**kwargs):
        if logs and "loss" in logs: self.rows.append({"step":int(state.global_step),"train_loss":float(logs["loss"])})

def run_arm(arm, rows, tok, cfg, out, seed, dataset_version, result_label):
    seed_all(seed); model=model_for(cfg); run=out/arm/f"seed_{seed}"; run.mkdir(parents=True,exist_ok=True); curve=Curve()
    checkpoint_dir=run/"checkpoints"
    trainer=Trainer(model=model,args=TrainingArguments(output_dir=str(checkpoint_dir),num_train_epochs=cfg["train_epochs"],per_device_train_batch_size=cfg["batch_size"],per_device_eval_batch_size=cfg["batch_size"],gradient_accumulation_steps=cfg["gradient_accumulation_steps"],learning_rate=cfg["learning_rate"],logging_strategy="steps",logging_steps=1,save_strategy="steps",save_steps=1,save_total_limit=1,report_to="none",fp16=True,seed=seed,data_seed=seed),train_dataset=ds(rows,"train"),eval_dataset=ds(rows,"eval"),data_collator=DataCollatorForLanguageModeling(tokenizer=tok,mlm=False),callbacks=[curve])
    tracker=EmissionsTracker(project_name=f"CIaaS-T5-30-{arm}-{seed}",output_dir=str(run),output_file="emissions.csv",measure_power_secs=1,log_level="error")
    resume=get_last_checkpoint(str(checkpoint_dir)) if checkpoint_dir.exists() else None
    tracker.start(); started=time.perf_counter(); train=trainer.train(resume_from_checkpoint=resume); val=trainer.evaluate(); kwh=float(tracker.stop() or 0); test=trainer.evaluate(ds(rows,"test"),metric_key_prefix="test")
    pd.DataFrame(curve.rows).to_csv(run/"steps_to_target_curve.csv",index=False)
    result={"result_label":result_label,"publication_eligible":False,"layer":f"t5_star_maps_10_10_10_{dataset_version}","arm":arm,"gpu":torch.cuda.get_device_name(0),"seed":seed,"train_steps":train.global_step,"elapsed_seconds":time.perf_counter()-started,"energy_kwh_total":kwh,"energy_wh_total":kwh*1000,"validation_loss":val["eval_loss"],"test_loss":test["test_loss"],"test_perplexity":math.exp(min(test["test_loss"],20))}
    del trainer,model; torch.cuda.empty_cache(); return result

def main():
    p=argparse.ArgumentParser(); p.add_argument("--seed",type=int,default=42); p.add_argument("--repeats",type=int,choices=(1,3,10),default=1); p.add_argument("--dataset-version",choices=("v1","v2"),default="v1"); p.add_argument("--output-dir",default=None); p.add_argument("--result-label",default="PROVISIONAL_RESEARCH_ONLY"); args=p.parse_args()
    files={a:ROOT/"data"/f"t5_star_maps_{a}_30_{args.dataset_version}.jsonl" for a in ARMS}
    cfg=yaml.safe_load((ROOT/"config.yaml").read_text(encoding="utf-8")); groups={a:load(files[a]) for a in ARMS}; validate(groups)
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0): raise RuntimeError("Controlled benchmark requires NVIDIA T4")
    tok=AutoTokenizer.from_pretrained(cfg["model_name"]); tok.pad_token=tok.eos_token; paired,audit=equalize(groups,tok,cfg["max_length"])
    out=(ROOT/args.output_dir).resolve() if args.output_dir else ROOT/"outputs"/f"t5_gpu_{args.dataset_version}"
    if ROOT not in out.parents: raise ValueError("Output directory must remain inside the T5 project")
    out.mkdir(parents=True,exist_ok=True); audit.to_csv(out/"token_equalization_audit.csv",index=False)
    results_file=out/"gpu_results.csv"
    results=pd.read_csv(results_file).to_dict("records") if results_file.exists() else []
    completed={(str(r["arm"]),int(r["seed"])) for r in results}
    seeds=(args.seed,) if args.repeats == 1 else SEEDS[:args.repeats]
    for seed in seeds:
        order=list(ARMS); random.Random(seed).shuffle(order)
        for arm in order:
            if (arm,seed) in completed:
                print(f"SKIP completed checkpoint: {arm} seed={seed}",flush=True); continue
            results.append(run_arm(arm,paired[arm],tok,cfg,out,seed,args.dataset_version,args.result_label))
            tmp=out/"gpu_results.csv.tmp"
            pd.DataFrame(results).to_csv(tmp,index=False); tmp.replace(results_file)
            (out/"resume_state.json").write_text(json.dumps({"result_label":args.result_label,"completed_runs":len(results),"total_runs":len(seeds)*len(ARMS),"last_completed":{"arm":arm,"seed":seed}},indent=2),encoding="utf-8")
            print(f"CHECKPOINT {len(results)}/{len(seeds)*len(ARMS)}: {arm} seed={seed}",flush=True)
    print(pd.DataFrame(results).to_string(index=False))

if __name__ == "__main__": main()
