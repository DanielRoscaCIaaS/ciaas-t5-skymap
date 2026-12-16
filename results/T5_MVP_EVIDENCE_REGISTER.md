# T5 SkyMap — MVP evidence register (pre-energy closure)

Status: **GPU RUNNING / MVP NOT YET CLOSED**. This report does not modify frozen V7, V4, V4.1 or T4.

## V7 synthetic CPU
100 distinct synthetic scenarios, 10 paired seeds, 8 arms, 80 combinations, 8,000 rankings. CPU symbolic + lexical ranker; the physical GPU replication uses an added pinned cross-encoder, and its own metrics must be reported independently.
| Arm | Top-1 | MRR | Gold retention | Mean candidates |
|---|---:|---:|---:|---:|
| Flat | 97% | .97125 | 100% | 54 |
| CIaaS | 97% | .97000 | 97% | 12.95 |
| Random matched | 22.9% | .23017 | 23.2% | 12.95 |
| BM25 | 39% | .55679 | 100% | 54 |
| No T5 | 57% | .73667 | 97% | 12.95 |
| Scrambled T5 | 68.2% | .70067 | 72.5% | 12.95 |
| No T3 | 50% | .65833 | 85% | 16 |
| No T4 | 87% | .88938 | 97% | 12.95 |

Candidate reduction: **76.0185%**. Equal descriptive top-1 on this synthetic set, not independently established generalization. Failures: terrain-03, contradiction-01, negated_food-08. Evidence: [V7 CPU](T5_STARMAP_V7_SYNTHETIC_100.json).

## T5 standalone, separate diagnostic
Historical 21 train / 9 eval test: 0% in each arm, held-out class coverage failure. New [T5-only test](T5_STANDALONE_SKY_ONLY_V1.json) executes 60 directed cross-cultural queries over the 30 registry records (10 triads): two records with explicit HIP, zero certified J3 triads, zero comparable queries, 60 abstentions. Verified accuracy cannot be estimated. The synthetic astronomical-season-only test (no T3, T4, or text) runs 2,800 rankings on 20 V6 and 50 V7 cases. On the V7 season subset: Sky-only and flat 100%, random matched 29.4%, no sky 20%; three to one season labels (66.67% reduction), no energy measurement. This is a deterministic synthetic functional proxy, not a cultural constellation benchmark.

## Physical measurement
[Kaggle V7 GPU job](https://www.kaggle.com/code/ciaasi/ciaas-t5-v7-gpu-paired-energy?scriptVersionId=383908021) was observed running, reporting Tesla T4, one visible GPU, 10 seeds and 3 repetitions. No final energy or GPU quality claim is supported until the output archive and raw CodeCarbon data are audited with [finalize_gpu_mvp.py](../bridge_experiment/v7/finalize_gpu_mvp.py). Require positive lower 95% bound for total estimated workload energy, and quality gate; report GPU Wh separately. CPU estimates or historical V3 values must not be substituted.

Post-MVP: independent human-labelled holdout, J3/HIP cultural verification, external replication. 
