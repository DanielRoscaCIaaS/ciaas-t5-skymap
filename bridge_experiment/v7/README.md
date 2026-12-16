# V7 — frozen synthetic stress test and evaluation harness

V4/V4.1/T4 and V6 are unchanged. This is a new CPU prototype, not a replication
of the V3/V4 cross-encoder task. It uses a newly authored 54-route operational
catalogue and 100 synthetic cases in 10 clusters, including counterfactual
hemisphere/season cases, terrain, ambiguity, and negation. Its solar geometry
prior is not a direct use or validation of the 30 cultural StarMap records.
The same researcher authored the fixture and mechanism; it is not an
independently annotated held-out set. The freeze was committed before the
first execution: 109e45fc2821a8b51fea9d5ab3dfc95f1dce77e7.

## Run

```sh
python bridge_experiment/v7/evaluate.py --out outputs/v7_cpu
python bridge_experiment/v7/adjudicate.py outputs/v7_cpu/summary.json
```

Ten seeds, eight arms, 80/80 arm runs, 8,000 rankings. Random subsets are
exactly size-matched per case and seed. All primary comparison arms share
the same ranker; the CPU mode uses structured signals and bounded BM25,
not a neural model. The fixed prototype weights were not fitted or calibrated.
Ablations remove individual feature contributions; the no-T3/-T4 arms are
mechanism proxies, not actual cultural corpus removal.

| Arm | Top-1 | MRR | Mean candidates |
|---|---:|---:|---:|
| Flat | 97% | .97125 | 54 |
| CIaaS | 97% | .97000 | 12.95 |
| Random matched | 22.9% | .23017 | 12.95 |
| BM25 | 39% | .55679 | 54 |
| No T5 | 57% | .73667 | 12.95 |
| Scrambled T5 | 68.2% | .70067 | 12.95 |
| No T3 | 50% | .65833 | 16 |
| No T4 | 87% | .88938 | 12.95 |

Candidate reduction 76.02%; gold retention 97%. Three misses:
terrain-03, contradiction-01, negated_food-08. These are retained in the
frozen result, not fixed retrospectively. The season-specific contrast is
deliberately constructed on paired synthetic contexts; no-T5 cannot
distinguish otherwise identical seasonal cases from text alone. The result
is a functional demonstration of solar-context information, not evidence
that the cultural StarMap triads improve retrieval in the real world.

No real GPU or energy measurement is available. The optional GPU path
requires torch, transformers and CodeCarbon, CUDA, and a new prospective
manifest with the exact 40-character model commit, fixed repetitions and
dataset hash. It measures the end-to-end loop including text parsing,
pruning, BM25, tokenization and neural inference, excluding shared
one-time initialization/catalogue indexing and model loading; it records
estimated total Wh, GPU Wh and CO2 kg separately plus raw logs. No GPU
execution or independent energy result is claimed here; the path still
requires a hardware smoke test. The neural score is a fixed sigmoid,
not a calibrated probability. On a real experiment, establish adequate
measurement duration and instrumentation cross-check before the run.

## Independent confirmation

Use a separately authored and annotated held-out set, freeze gold
candidate IDs, provenance, independent scenario groupings, dataset,
catalogue, model and scoring before revealing outcomes. Supply a separate
manifest via --manifest, --data, and --catalogue. Do not generate the
held-out annotations from this parser. Include independently verified
astronomical observations and traceable eligible cultural triad priors
if claiming a cultural StarMap-specific effect. Calibrate on dev only.

The gate helper checks point accuracy >=75%, paired noninferiority to
flat (5 percentage-point margin fixed in the manifest), paired cluster
bootstrap superiority to matched random on top-1 and MRR, T5-specific
season-stratum superiority versus both no-T5 and scrambled T5, and
positive paired end-to-end estimated energy interval. Statistical intervals
on this synthetic fixture are descriptive only. Independent provenance
and documented cultural prior review are mandatory; the helper explicitly
refuses to certify V7 as validated. A missing energy result is not a pass.
