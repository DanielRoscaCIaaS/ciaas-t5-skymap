# CIaaS T5 SkyMap — Experimental Research Protocol

> **Latest result — V7 / physical Tesla T4 (17 Dec 2026): 63.01% lower GPU energy (paired 95% CI 62.66–63.39%), 97% top-1 in both CIaaS and Flat, 76.02% fewer candidates. Original ZIP recovered; all 80 CSVs and 8,000 rankings audited.** [V7 result JSON](results/T5_STARMAP_V7_GPU_PAIRED_RESULT.json) · [80-row CSV evidence extract](results/T5_STARMAP_V7_GPU_CSV_AUDIT_80.csv). [Original GPU ZIP, SHA-256 verified](results/T5_STARMAP_V7_GPU_ORIGINAL.zip). Synthetic benchmark; independent validation remains outstanding.

CIaaS T5 tests whether spatial and seasonal context can reduce the number of candidate procedures evaluated by a robot while retaining the correct route. It connects T5 SkyMap (sky, season, cold, ice, terrain and battery), T3 Linguistic (contextual disambiguation of `sloi`) and T4 Slow Food (vessel, meat and rendered-fat preservation knowledge).

`sky/solstice → winter/ice → terrain constraints → heard “sloi” → vessel/meat/fat cues → preservation route`

## Current experiment

V3 compared two inference arms on the same GPU model; V4 adds a third size-matched random control:

1. **flat search** scores all 54 distinct candidate procedures;
2. **T5→T3→T4 cascade** applies frozen contextual constraints and scores only the retained distinct candidates;
3. **random size-matched** scores a random subset of the same size for each case and seed.

All arms use the same cases, catalogue, cross-encoder, tokenizer, batch size, hardware and repetitions. The model emits a relevance logit for every query–candidate pair and top-1 routing accuracy is calculated from those logits. Gold-route retention, energy, elapsed time and candidate count are reported separately.

The corrected benchmark is [`bridge_experiment/run_test4_energy_validation.py`](bridge_experiment/run_test4_energy_validation.py). It replaces the initial workload calibration, which repeated an identical prompt instead of scoring 54 distinct candidate hypotheses. The earlier 86.58% figure is archived as a calibration result. V3 reported a 70.63% reduction but failed the absolute accuracy gate. The reported energy ratio is not verified GPU energy: see the [instrumentation erratum](results/T5_TEST4E_INSTRUMENTATION_ERRATUM.md). Historical V4 (not V7) GPU results remain pending; the newer V7 GPU result is completed and linked above. A separate [V4.1 runner](bridge_experiment/run_test4_energy_validation_v4_1.py) and [pinned GPU notebook](CIaaS_T5_Test4E_GPU_V4_1.ipynb) correct the measurement units while preserving the original quality gate.

## Experiment separation

The OPT-125M files test whether semantic text serialization improves language-model loss and training energy. That representation did not pass its joint quality–energy gate. It is a different experiment from the Test 4E inference cascade.

| Experiment | Question | Status |
|---|---|---|
| OPT-125M representation | Does semantic serialization improve LM loss and training energy? | Joint gate failed |
| Test 4 deterministic cascade | Do frozen T5→T3→T4 constraints retain the expected route while pruning candidates? | Mechanics test completed |
| Test 4E v3 | Does distinct-candidate pruning reduce GPU inference energy while producing real ranking logits? | Completed: reported 70.63% ratio (energy unverified); failed 75% absolute accuracy gate |
| Controlled Test 4E v4 | Does CIaaS outperform size-matched random pruning at valid task accuracy? | Frozen; no final GPU results published |
| Test 4E v4.1 | Correct the energy units while preserving the V4 gate | Implemented; hardware validation pending |
| V5 typed-constraint diagnostic | Can explicit logic fix the known-case routing? | Exploratory: 8/8 known cases; 13/20 on a different synthetic action task; no independent validation |

## Dataset and files

The repository contains ten Romanian, ten Chinese and ten US comparative records, provenance and rights fields, matched experimental arms, deterministic ablations and the cross-map bridge dataset.

- `triads.json` — ten RO–CN–US comparison records and gate status;
- `provenance.csv` — source and provenance register;
- `data/t5_star_maps_*_30_v1.jsonl` — matched baseline, semantic and scrambled arms;
- `bridge_experiment/human_survival_sequence.json` — frozen Test 4 cases;
- `bridge_experiment/run_test4_energy_validation.py` — corrected paired GPU benchmark;
- `results/` — versioned results from distinct experimental stages.

## Reporting rule

Search-space reduction, task quality and measured GPU energy are independent KPIs. Candidate counts are never treated as measured energy. GPU energy, total estimated energy and emissions are separately identified. No T5-wide AI energy saving is claimed on the basis of these probes.

V4 preregisters top-1 ≥ 75% and requires CIaaS to exceed the size-matched random
control on both top-1 and MRR. It additionally reports Recall@3, Recall@5,
log-loss, Brier score, gold-score margin, paired energy confidence
intervals and per-case top distractors.

The [V5 diagnostic](bridge_experiment/v5/README.md) replaces the neural ranker with explicit task-specific rules; it is not an improvement to the same neural model. See [exploratory metadata](results/T5_TEST4F_CONSTRAINT_ROUTING_EXPLORATORY.json) and [cross-task transfer](results/T5_V5_CROSS_TASK_TRANSFER_DIAGNOSTIC.json). The latter exposes C16/C17, a pair with identical binary inputs and conflicting action labels. Ten astronomical triads (30 comparative records) are a different target schema and none is marked training-eligible; they cannot be silently repurposed as an independent Test 4E evaluation set.

License: [Public Research Evaluation License](PUBLIC_RESEARCH_EVALUATION_LICENSE.md).

### V6 — StarMap and linguistic context (exploratory)

[Reproduction and prospective evaluation plan](bridge_experiment/v6/README.md) | [Sky ablation](results/T5_STARMAP_SKY_ABLATION_V6_SUMMARY.json) | [Language probe](results/T5_LINGUISTIC_CONTEXT_PROBE_V6.json). The original four-case test remains at 75% with or without sky; season-aware leave-one-out gives 85% with sky vs 80% without, while coarse action gives 80% vs 90%. The post-hoc language probe resolves C16/C17 and 20/20 known synthetic coarse action cases; it is not independent validation. No V6 energy measurement or 54-candidate retrieval result. V4/V4.1 and T4 are unchanged.

### V7 — frozen 100-case synthetic operational stress test

[Evaluation harness, freeze and limitations](bridge_experiment/v7/README.md) | [Results](results/T5_STARMAP_V7_SYNTHETIC_100.json). 80/80 runs: flat and CIaaS top-1 97%, random size-matched 22.9%, mean CIaaS candidates 12.95/54 (76.02% fewer), gold retention 97%. No-T5 57%; scrambled T5 68.2%. Synthetic, newly authored operational task and solar-season proxy, not independent evidence for cultural StarMap priors. This CPU result is distinct from the physical GPU result below. No independent validation. V4/V4.1/T4 and V6 remain intact.

### V7 — physical Tesla T4 GPU paired result (17 December 2026)

**63.01% lower GPU energy** (paired mean, bootstrap 95% CI 62.66–63.39%) and **58.61% lower CodeCarbon-estimated total energy** (notebook CI 58.05–59.07%), with **97% top-1 in both the cascade and Flat**. Mean GPU energy 0.115607 Wh → 0.042766 Wh; mean elapsed time 6.01 → 2.14 s; 54 → 12.95 candidates (76.02% reduction); random size-matched top-1 22.9%; no-T5 57%. 100 synthetic scenarios, 10 paired seeds, 8 arms, 80 arm/seed runs, 3 repetitions, one visible Tesla T4. This is a separate successful V7 physical-GPU run, not the historical V3 ratio or a standalone SkyMap energy result.

[Recovered paired measurements and recomputation](results/T5_STARMAP_V7_GPU_PAIRED_RESULT.json) · [Original Kaggle job, version 1](https://www.kaggle.com/code/ciaasi/ciaas-t5-v7-gpu-paired-energy?scriptVersionId=383908021). Job completed successfully (695.1 s). The 80 summary energy rows were inspected and the ten Flat–CIaaS pairs transcribed. All 80 individual original CodeCarbon CSV files were checked against their matching summary entries (80/80, no missing/duplicate arm-seed combinations), including GPU and total energy conversion kWh to Wh and CO2. [80-row audited energy-column extract](results/T5_STARMAP_V7_GPU_CSV_AUDIT_80.csv). Original GPU archive and checkpoint SHA-256 verified; all 80 original CSVs and 8,000 rankings audited. Independent replication remains outstanding. The Kaggle notebook remains private by design for licensing and commercial IP protection. Total energy is estimated, not measured at the wall; no separate parser-energy measurement. The synthetic point quality and energy gates pass; no external validation is claimed. Frozen protocols, CPU result, historical links and T4 remain unchanged.

#### Statistical reconciliation and controls

Primary paired mean of seed-wise fractional reductions: GPU 63.007993%, estimated total 58.608317%, elapsed 64.319603%. Reduction of pooled means: GPU 63.007601%, estimated total 58.629688%, elapsed 64.343673%. The 58.61% and 58.63% figures differ only by estimator, not by experimental run. The GPU random-size-matched control has 22.9% top-1 and MRR 0.22929 versus CIaaS 97% and 0.97; top-1 contrast +74.1 percentage points (descriptive cluster bootstrap 95% CI 70.1–78.1 pp). Flat top-1 contrast 0 pp, descriptive CI [0,0]. These are synthetic clustered results, not independent human-annotated validation. Random pruning is marginally cheaper in GPU energy, but fails accuracy; T5-specific cultural transfer remains unvalidated.

#### Original GPU archive audit

[Original Kaggle-generated ZIP (237,029 bytes)](results/T5_STARMAP_V7_GPU_ORIGINAL.zip) — SHA-256 `811517860f35d5d7f11618729c387fa3647c25ec5d7d709cc659c8ece8d69084`. All 83 members pass ZIP CRC and match the corresponding outer Kaggle export; 80 CSVs match original summary energy and emissions plus the published extract; all 8,000 unique case/arm/seed rankings are present in the checkpoint. The three failure cases are identical in Flat and CIaaS: `contradiction-01`, `negated_food-08`, `terrain-03`. Top-1, MRR, retention, candidate count and paired energy reductions were recomputed from originals. Frozen data, catalogue and runner SHA-256 values match commit `109e45fc2821a8b51fea9d5ab3dfc95f1dce77e7`. Checkpoint SHA-256: `abf9ffd8676a0e57e5b1e3807a4e68592284b3dcc7255e396b32774075419260`. This is an internal source audit, not a new experimental run or independent replication. The original source notebook was private; this public GitHub archive supplies its output directly without relying on Kaggle access.

#### Notebook access and commercial IP licensing

The original Kaggle V7 notebook remains private by design because Kaggle public notebooks use Apache 2.0, whereas this repository retains its [Public Research Evaluation License](PUBLIC_RESEARCH_EVALUATION_LICENSE.md). To support independent research audit without granting additional commercial IP rights, the [original GPU archive](results/T5_STARMAP_V7_GPU_ORIGINAL.zip), its SHA-256, all 80 original CSV files, the checkpoint containing all 8,000 rankings, and the [recomputed results](results/T5_STARMAP_V7_GPU_PAIRED_RESULT.json) are published here, together with the frozen benchmark source. The public evidence is available for non-commercial research evaluation under the existing license; independent replication has not yet been completed. No relicensing of CIaaS, cultural datasets, or prior experiments is implied.

### T5 SkyMap standalone — physical GPU microbenchmark V1 and duration correction V2

V1 (one visible Tesla T4, 50 distinct synthetic seasonal cases, 10 paired seeds, 40 arm/seed runs) achieved 100% top-1 for both Flat and SkyMap, 29.4% for size-matched random, 20% without sky, and 66.67% candidate reduction (3 → 1). Observed GPU reduction **6.36%** (paired bootstrap 95% CI 5.71–7.08%), CodeCarbon-estimated total energy reduction 7.56%, elapsed reduction 4.94%. **Energy gate failed**: all 10 no-sky timed intervals were below the frozen 10 s minimum. These are exploratory microbenchmark observations, not a passed energy result or general neural-model saving. [Original ZIP](results/T5_STANDALONE_GPU_V1_ORIGINAL.zip) (SHA-256 `33964bd03cc63d18fe2e44ab18240ef3de00ff7c49e9e10afd7447992eab5241`), [audited result](results/T5_STANDALONE_GPU_V1_RESULT.json). All 43 archive members, 40 energy CSVs, 2,000 unique rankings, dataset/runner hashes and paired bootstrap estimates were checked against the original export. V2 [duration-only runner](bridge_experiment/standalone/run_gpu_season_v2.py) calibrates shared equal repetitions on the fastest of all arms to target 15 s, preserving the original 10 s gate, task, scoring and seeds. V2 completed successfully on Kaggle (Version 2, run 383979628). **5.87% lower GPU energy** (paired bootstrap 95% CI 4.81–6.88%), **5.36% lower CodeCarbon-estimated total energy** (CI 4.35–6.21%), and **100% top-1** in both Flat and SkyMap on the same 50 synthetic cases. Candidate reduction remains 66.67% (3 → 1). All 40 timed intervals exceeded 10 s (minimum 14.67 s); the frozen microbenchmark energy gate passed. [V2 audit](results/T5_STANDALONE_GPU_V2_AUDIT.md) · [Recomputed result](results/T5_STANDALONE_GPU_V2_RESULT.json) · [Original ZIP](results/T5_STANDALONE_GPU_V2_ORIGINAL.zip). Original archive SHA-256 `22b218061b916699a89558f47da5e549ff48233a76e18ad57cf93ce41a8e9cce`; 40 CSVs and 2,000 rankings verified. This is a deterministic synthetic GPU microbenchmark, not neural-model or industrial energy validation. The notebook stays private. V7 cascade and cultural registry experiments are separate and unchanged.
