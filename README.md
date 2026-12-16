# CIaaS T5 SkyMap — local research dataset

License: [Public Research Evaluation License](PUBLIC_RESEARCH_EVALUATION_LICENSE.md) — non-commercial; no model-training or dataset-redistribution rights. Commercial licensing is available only under a separate written agreement.

Status date: 2026-12-16 (Europe/Bucharest)

This directory is an exploratory research workspace. The 10–10–10 package is prepared for reproducible execution in GitHub, Colab and Kaggle. No email or community contact has been made.

The dataset currently contains ten RO–CN–US comparison records. They are **research equivalents**, not ten training-eligible records. A record becomes eligible only after documentary, geometric, legal, cultural-clearance, and independent-review gates all pass. None currently passes all five gates. This distinction prevents a geometric resemblance from being misrepresented as cultural equivalence or permission to train.

Files:

- `triads.json`: ten comparison records and their gate status.
- `provenance.csv`: one row per tradition/source lead.
- `METHODOLOGY.md`: fixed acceptance protocol and J3 rule.
- `RESEARCH_LOG.md`: evidence added and unresolved conflicts.
- `RIGHTS_AND_CLEARANCE.md`: copyright and cultural-clearance register.
- `EXPERIMENT_PROTOCOL.md`: frozen post-qualification design; no experiment has been run.
- `WEBSITE_CHAPTER_DRAFT.md`: unpublished English narrative.
- `data/t5_star_maps_*_30_v1.jsonl`: matched baseline, semantic and scrambled-control arms (10 RO, 10 CN, 10 US).
- `build_t5_dataset.mjs`: deterministic dataset builder.
- `run_t5_experiment.mjs`: local smoke test plus final T5–T3–T4 routing test.
- `CIaaS_T5_StarMap_10_10_10.ipynb`: Colab/Kaggle entry notebook.
- `results/t5_experiment_local_v1.json`: machine-readable local result.
- `bridge_experiment/T5_TEST4_PROTOCOL.md`: Test 4 human-survival sequence and ablation boundary.
- `bridge_experiment/human_sequence_results.json`: eight-case deterministic Test 4 result.
- `results/t5_gpu_pilot_3seeds.csv`: private three-seed Tesla T4 pilot.
- `results/T5_GPU_PILOT_REPORT.md`: negative-result analysis and next representation threshold.

Current honest count:

- 10/10 local comparison records assembled.
- 1/10 has a conditional exact three-star geometry (Orion belt), pending source-level identity confirmation.
- 0/10 is eligible for commercial AI training.
- 0/10 has independent review.

## First local run

The standalone lexical nearest-neighbour control scored 0% on three entirely held-out configurations in every arm. This is a useful negative result: text templates alone did not transfer unseen geometry. The final deterministic routing sanity check linked the Romanian form `sloi` through T3 and T4 and reduced 54 global candidates to a mean of 3.67 for the three controlled cases, with 3/3 expected routes. This is not yet a learned-model or energy result.

