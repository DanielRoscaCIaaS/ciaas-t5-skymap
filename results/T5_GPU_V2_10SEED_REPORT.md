# T5 Test 2 — V2 ten-sequence experiment

## Execution

- 10 fixed seeds
- 3 arms per seed: baseline, CIaaS, scrambled
- 30 total trainings on NVIDIA Tesla T4
- 15 training steps per arm
- matched V2 dataset: 30 records, 10 RO / 10 CN / 10 US
- identical records, splits, evidence boundaries and per-record token exposure

| Arm | Mean test loss ± SD | Mean energy Wh ± SD |
|---|---:|---:|
| baseline | **4.144286 ± 0.014826** | 0.006498 ± 0.000999 |
| CIaaS | 4.239970 ± 0.012237 | 0.006488 ± 0.000982 |
| scrambled | 4.241206 ± 0.013956 | **0.006340 ± 0.000949** |

## Result

The ten-sequence result is stable relative to the three-seed pilot. CIaaS has 0.001236 lower mean loss than scrambled (about 0.029%), but 0.095684 higher loss than baseline (about 2.31%). CIaaS uses about 0.17% less measured energy than baseline, but about 2.33% more than scrambled.

The joint gate remains **failed**: CIaaS does not combine baseline-level quality with the lowest measured energy. All 30 rows are retained in `t5_gpu_v2_10seeds.csv`.

The Colab bundle used for this run predates the provenance-label patch and prints `v1` in its `layer` display field even though `--dataset-version v2` loaded the three V2 files. The archived CSV corrects only that display label to `v2`; all numerical values are unchanged.
