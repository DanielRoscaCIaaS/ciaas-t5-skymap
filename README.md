# CIaaS T5 SkyMap — Experimental Research Protocol

CIaaS T5 tests whether spatial and seasonal context can reduce the number of candidate procedures evaluated by a robot while retaining the correct route. It connects T5 SkyMap (sky, season, cold, ice, terrain and battery), T3 Linguistic (contextual disambiguation of `sloi`) and T4 Slow Food (vessel, meat and rendered-fat preservation knowledge).

`sky/solstice → winter/ice → terrain constraints → heard “sloi” → vessel/meat/fat cues → preservation route`

## Current experiment

V3 compared two inference arms on the same GPU model; V4 adds a third size-matched random control:

1. **flat search** scores all 54 distinct candidate procedures;
2. **T5→T3→T4 cascade** applies frozen contextual constraints and scores only the retained distinct candidates;
3. **random size-matched** scores a random subset of the same size for each case and seed.

All arms use the same cases, catalogue, cross-encoder, tokenizer, batch size, hardware and repetitions. The model emits a relevance logit for every query–candidate pair and top-1 routing accuracy is calculated from those logits. Gold-route retention, energy, elapsed time and candidate count are reported separately.

The corrected benchmark is [`bridge_experiment/run_test4_energy_validation.py`](bridge_experiment/run_test4_energy_validation.py). It replaces the initial workload calibration, which repeated an identical prompt instead of scoring 54 distinct candidate hypotheses. The earlier 86.58% figure is archived as a calibration result. V3 measured a 70.63% workload-energy reduction but failed the absolute accuracy gate. V4 GPU results are pending.

## Experiment separation

The OPT-125M files test whether semantic text serialization improves language-model loss and training energy. That representation did not pass its joint quality–energy gate. It is a different experiment from the Test 4E inference cascade.

| Experiment | Question | Status |
|---|---|---|
| OPT-125M representation | Does semantic serialization improve LM loss and training energy? | Joint gate failed |
| Test 4 deterministic cascade | Do frozen T5→T3→T4 constraints retain the expected route while pruning candidates? | Mechanics test completed |
| Test 4E v3 | Does distinct-candidate pruning reduce GPU inference energy while producing real ranking logits? | Completed: 70.63% workload-energy reduction; failed 75% absolute accuracy gate |
| Controlled Test 4E v4 | Does CIaaS outperform size-matched random pruning at valid task accuracy? | Preregistered three-arm run |

## Dataset and files

The repository contains ten Romanian, ten Chinese and ten US comparative records, provenance and rights fields, matched experimental arms, deterministic ablations and the cross-map bridge dataset.

- `triads.json` — ten RO–CN–US comparison records and gate status;
- `provenance.csv` — source and provenance register;
- `data/t5_star_maps_*_30_v1.jsonl` — matched baseline, semantic and scrambled arms;
- `bridge_experiment/human_survival_sequence.json` — frozen Test 4 cases;
- `bridge_experiment/run_test4_energy_validation.py` — corrected paired GPU benchmark;
- `results/` — versioned results from distinct experimental stages.

## Reporting rule

Search-space reduction, task quality and measured GPU energy are independent KPIs. Candidate-count reduction is reported as energy reduction only after paired GPU measurement on the corrected benchmark.

V4 preregisters top-1 ≥ 75% and requires CIaaS to exceed the size-matched random
control on both top-1 and MRR. It additionally reports Recall@3, Recall@5,
log-loss, Brier score, gold-score margin, paired energy confidence
intervals and per-case top distractors.

License: [Public Research Evaluation License](PUBLIC_RESEARCH_EVALUATION_LICENSE.md).
