# T5 GPU pilot — three fixed seeds

Status: private exploratory result. Hardware: Google Colab Tesla T4. Runtime: Python 3.13/CUDA 13. Model: OPT-125M FP16 with LoRA. The current runtime had no compatible GPU `bitsandbytes` build, so this run must not be pooled with earlier QLoRA measurements.

The paired arms used the same 30 records, frozen 21/6/3 split, 15 training steps, and record-level token equalization. Arm order was deterministically randomized per seed.

| Arm | Mean test loss | Mean energy (Wh) |
|---|---:|---:|
| CIaaS semantic | 5.5784 | 0.006304 |
| Baseline flat | 5.2092 | 0.005965 |
| Scrambled control | 3.8689 | 0.005894 |

CIaaS semantic had worse held-out loss than both controls in all three seeds. It also used more mean energy. It therefore fails the preregistered joint quality-and-energy criterion. Ten repetitions are not justified for this encoding; additional repetitions would estimate a consistently unfavorable design more precisely rather than repair it.

The likely problem is representational: the semantic templates repeat abstract primitive prose while the scrambled arm contains shorter, more locally predictable token sequences. Equal token count does not equalize linguistic difficulty. The next revision must preserve the frozen records and test split while redesigning all arms as matched prediction tasks with the same syntax, vocabulary budget and output target.

This negative result does not invalidate Test 4's deterministic constraint cascade. It shows that the current language-model training representation does not yet convert that cascade into better held-out language-model loss or lower measured energy.
