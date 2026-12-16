# T5 replication policy

The dataset contains 30 distinct cultural research records: 10 RO, 10 CN and 10 US Indigenous. Repeating the benchmark does **not** create new cultural evidence and must not be reported as a 90- or 300-record dataset.

Three or ten successive runs are statistical replications over the same frozen dataset. Every replication uses a fixed seed, restarts from the same pretrained OPT-125M checkpoint, randomizes arm order deterministically, applies the same 21/6/3 split and equalizes token exposure across baseline, semantic and scrambled arms.

The December 2026 Colab runtime uses Python 3.13/CUDA 13 and lacks a compatible GPU `bitsandbytes` build. T5 therefore uses OPT-125M in FP16 with LoRA for every arm. These measurements are internally paired but must not be pooled directly with earlier T4 QLoRA energy measurements.

- `--repeats 1`: pipeline and GPU preflight.
- `--repeats 3`: directional pilot.
- `--repeats 10`: primary internal stability experiment.

The primary comparison is semantic CIaaS versus scrambled control. Success requires no worse held-out loss together with lower measured energy. Search-space candidate reduction is a separate endpoint and cannot substitute for accuracy or energy.

Controlled paraphrases or sensor variations may later increase the number of training observations, but they must retain a parent record ID and be described as augmented views, not independent cultural records.
