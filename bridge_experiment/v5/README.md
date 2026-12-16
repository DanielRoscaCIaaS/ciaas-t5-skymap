# V5 typed-constraint diagnostic (exploratory)

V4 remains frozen and its GPU run has not been completed. This is a separate
engineering probe of the failure mode: a generic text relevance ranker need
not interpret Boolean negation, conjunction and abstention as logical
constraints. The probe explicitly represents those constraints. This
hypothesis about the cross-encoder has not been confirmed with its logits.

Run from repository root (Python standard library only):

    python bridge_experiment/v5/typed_ranker_probe.py --output /tmp/v5_probe.json

The original 8 cases and 10 seeds yield Flat 100% top-1, CIaaS 100% top-1,
and size-matched random 30% top-1; MRR is 1.0, 1.0 and 0.30 respectively.
Mean candidates 54, 15.875 and 15.875. All 128 Boolean input combinations
passed the programmed consistency invariants. These are not 128 independent
labeled examples or 80 independent quality observations.

The rules were authored after seeing the task and labels, encode the four
known task routes and treat distractors as unsupported by the current
feature schema. They are an explicit task-specific solver, not a learned
ranker. No label is read at inference, but rule design is not blind.
Flat achieves the same accuracy as CIaaS; the improvement over V3 is a
change of ranker, not evidence that CIaaS alone improves accuracy. The
random result reflects gold retention; it is not evidence that a learned
semantic representation has generalized. The 70.60% candidate-count
reduction is not a GPU energy measurement. No joint validation is claimed.

## Next validation (proposal, not a completed preregistration)

1. Complete frozen V4 with the original cross-encoder and archive the full
   per-case results and GPU energy; inspect text truncation, margins and
   candidate ordering before attributing the failure.
2. Freeze the typed ranker and the input-evidence extraction separately.
   Obtain independently annotated, blinded scenarios with natural language,
   missing/contradictory evidence, and hard negatives that can be correct
   routes in their own right; expand the schema and catalogue before
   freezing a new evaluation if the task requires that.
3. Compare identical rankers in all three arms, plus an unpruned typed
   baseline and a learned language ranker. Evaluate top-1, MRR, Recall@k
   and retention; quantify case-level uncertainty and random draw
   variability. Keep the 75% minimum top-1 threshold; do not tune on test.
4. Measure end-to-end energy (including feature extraction and routing)
   against a strong task-equivalent baseline; do not substitute the
   number of candidates for energy. Report on distinct hardware where
   feasible. If the typed solver is already inexpensive, show its actual
   cost instead of adding artificial expensive work to create savings.
