# CIaaS T5 SkyMap Standalone GPU V2: source audit

Kaggle Version 2, run 383979628, finished successfully in 1,929.2 seconds on 17 December 2026. The job pinned source commit `74d362759051238f634a7ff9db5da3eb8210c640` and CodeCarbon 3.1.0. The private notebook was not republished. The run used one visible Tesla T4 (the Kaggle accelerator pool label can list two).

| Metric | Flat | SkyMap prior | Paired reduction (95% bootstrap CI) |
|---|---:|---:|---:|
| GPU energy, Wh per timed arm/seed batch loop | 0.408801 | 0.384756 | 5.87% (4.81–6.88%) |
| CodeCarbon-estimated total energy, Wh | 0.570545 | 0.539891 | 5.36% (4.35–6.21%) |
| Elapsed time, seconds per timed loop | 51.45 | 49.59 | 3.61% (3.06–4.03%) |
| Top-1 accuracy / MRR | 100% / 1.0 | 100% / 1.0 | No loss on these cases |
| Candidates per case | 3 | 1 | 66.67% |

Random size-matched top-1: 29.4%, with 0.382460 Wh mean GPU energy and 1 candidate; it is slightly cheaper than SkyMap but much less accurate. No-sky top-1: 20%; it is not an equal-quality energy comparator. All 40 timed intervals exceeded the 10-second floor (shortest 14.67 s). The lower paired GPU confidence bound was positive, so **V2 passed its frozen microbenchmark energy gate**. This does not change V1's failed duration gate or V7's separate cascade result.

## Evidence and how to verify

- [Original notebook-generated ZIP](T5_STANDALONE_GPU_V2_ORIGINAL.zip), 41,598 bytes. SHA-256: `22b218061b916699a89558f47da5e549ff48233a76e18ad57cf93ce41a8e9cce`.
- [Recomputed result and member hashes](T5_STANDALONE_GPU_V2_RESULT.json). The 43 members passed ZIP CRC and byte-for-byte comparison with the unpacked members from the outer Kaggle export. The 40 CodeCarbon CSVs reconcile with the matching summary and checkpoint rows; all 2,000 unique rankings were rebuilt algebraically from the pinned synthetic cases, labels and seed controls. The data and runner hashes match the frozen commit.
- [Offline verifier](audit_t5_standalone_gpu_v2.py). From the repository root: `python3 results/audit_t5_standalone_gpu_v2.py results/T5_STANDALONE_GPU_V2_ORIGINAL.zip .`. Optionally pass the original full Kaggle export ZIP as the third positional argument to also reproduce the byte-level outer export check. The verifier never starts the experiment.
- Effect size is the mean of ten paired fractional reductions, not a ratio of pooled means; interval is the frozen 10,000-draw seed-pair bootstrap.

## Scope

50 distinct synthetic seasonal cases, ten seeds, four arms, one GPU. Equal per-arm repetition count, 183,353 loops over the resident 50-case batch. Seeds pair timing/energy observations; repetition and 2,000 ranking records do not make 2,000 independent test samples. The deterministic numerical season rule is not a neural model and the synthetic labels use the same season convention. No cultural corpus, T3 or T4 was used. GPU energy comes from CodeCarbon device telemetry, not a wall meter or an independently reintegrated power trace. Estimated total energy excludes setup and transfer by protocol; no claim about industrial energy, carbon savings, or independently validated cultural or AI generalization. Existing repository license and prior results are unchanged.
