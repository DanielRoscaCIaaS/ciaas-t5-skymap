# T5 Test 2 — matched-representation V2, three-seed GPU result

## Decision

**FAIL — do not escalate to ten seeds.** The preregistered joint gate requires CIaaS to improve both quality and measured energy. It improves neither against the baseline mean.

## Controlled run

- Hardware: NVIDIA Tesla T4
- Model: OPT-125M FP16 with identical LoRA configuration for every arm
- Seeds: 42, 137, 314
- Records: 30 per arm (10 RO / 10 CN / 10 US)
- Split: 21 train / 6 validation / 3 test
- Token budget equalized per matched record across baseline, CIaaS, and scrambled
- V2 changes representation only; evidence, IDs, labels, splits, rights boundaries, and source records remain frozen

| Arm | Mean test loss | Mean energy (Wh) |
|---|---:|---:|
| baseline | 4.153895 | 0.005836 |
| CIaaS | 4.248917 | 0.007171 |
| scrambled | 4.251140 | 0.006345 |

Lower is better for both metrics. CIaaS is only 0.002223 loss better than scrambled (about 0.052%), but is 0.095022 loss worse than baseline (about 2.29%). Its measured energy is about 22.88% above baseline and 13.02% above scrambled.

## Interpretation boundary

This is a small exploratory benchmark, not evidence that the underlying T3–T4–T5 search-space hypothesis is false. It shows that the current text serialization plus causal-language-model objective does not demonstrate the proposed efficiency effect. Tests 3 and 4 remain deterministic routing/search-reduction demonstrations; they must not be presented as trained-model energy evidence.

The Colab output mislabeled the `layer` field as `v1` because the runner used a hard-coded display string. The CSV in this folder corrects only that provenance label to `v2`; all nine numerical measurements are transcribed unchanged. The runner is patched so future outputs derive the label from `--dataset-version`.
