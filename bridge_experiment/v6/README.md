# StarMap + linguistic context: V6 exploratory diagnostics

V4/V4.1 and T4 remain unchanged. V6 investigates the representation bottleneck,
not a new validated energy saving.

## Reproducible results

Run from the repository root:

```sh
python bridge_experiment/v6/starmap_ablation.py --out sky-ablation.json
python bridge_experiment/v6/linguistic_context_probe.py
```

The existing synthetic C01–C20 scenarios contain utterances, material context
and astronomical observations. The tests do not train on or certify the 30
cultural StarMap records; those are a separate source of astronomical priors.

Same multinomial naive Bayes model, original 12/4/4 split: on the four test
cases, semantic T5 and no-sky both achieve 75% top-1, MRR .875. Scrambled sky
achieves 92.5% action top-1 and 85% season-aware top-1 across ten permutations.
For the 20-case leave-one-out season-aware diagnostic, no-sky is 80%,
raw and semantic sky are 85%, and scrambled sky is 64.5%.
For coarse action leave-one-out, no-sky is 90%, semantic sky is 80%.
These are mixed, non-independent results. Scrambling reassigns sky feature
blocks; on singleton leave-one-out queries, a training sky block is sampled.
It is not the size-matched candidate control.

The separate post-hoc deterministic language probe recognizes explicit food
and terrain cues, ambiguity and limited clause-level negation: 20/20 known
cases on coarse action, including C16 and C17, and 20/20 on the derived
season-aware target when given the synthetic solstice-window observation.
The no-sky version abstains on food's season subtype by design (13/20 on the
derived exact target, 20/20 coarse), so this is a functional check, not an
estimate of incremental StarMap performance. The prototype's lexical rules
are incomplete, RO-only, and designed on these known cases. The solar
longitude range 255–285 is a dataset proxy, not a general winter definition.
Eight specification-derived checks pass. No gold labels enter prediction.
Neither diagnostic measures energy or 54-candidate retrieval.

## Proposed next independent experiment (not a completed preregistration)

1. Freeze a common catalogue, explicit terrain hazard route, candidate-level
   gold IDs and scenario grouping, including polarity, ambiguity and hard
   distractors. Preserve all known development cases separately. Use an
   independently authored/annotated held-out evaluation set (target at least
   100 distinct scenarios; final size and statistical plan fixed before
   any held-out outcomes are available). Freeze data SHA-256, feature
   definitions, model revision, weights, seeds and all gates. Use actual
   independently checked sky observations or label them synthetic, provide
   latitude/hemisphere/season convention where relevant, and record provenance
   of any cultural prior; do not treat unverified equivalences as gold.
2. Same utterance and ranker in flat, CIaaS, and size-matched random arms
   with multiple independent draws; no forced gold retention. Add lexical/BM25
   and no-T5, shuffled-T5, no-T3, no-T4 ablations; report effective candidate
   counts and gold retention. Compare no-T5 against T5 on the same task and
   inputs, with a predeclared season-relevant stratum. A loss caused by
   pruning is an error, not an excluded case.
3. Score candidates using a fixed hybrid of structured context, lexical and
   small cross-encoder signals, calibrated on dev only. Randomize candidate
   presentation; same ranker across controlled arms. Report top-1, MRR,
   Recall@3/5, gold retention, margins, calibrated log-loss, paired
   differences and 95% Wilson interval for top-1. Resample distinct queries
   (grouped by scenario family), not repetitions. A gate of 75% top-1 does
   not imply a 75% lower confidence bound; predeclare a separate precision
   requirement if desired.
4. Measure end-to-end parsing, prior/graph lookup, selection, tokenization,
   and inference under identical hardware and repetitions. Record GPU Wh
   and estimated whole-machine Wh separately; raw CodeCarbon logs and
   elapsed time; use GPU telemetry or wall power where available. Do not
   add noncomparable estimates or treat carbon kg as Wh. Separate profiling
   from the end-to-end primary energy result.
5. The proposed joint gate: top-1 >= .75; superiority versus size-matched
   random on top-1 and MRR (paired 95% lower bounds > 0); positive lower
   bound for paired end-to-end energy reduction vs flat. Require
   non-inferiority vs flat with margin fixed prospectively and a positive
   paired T5-specific effect on the declared season-relevant task before
   claiming StarMap contribution. Do not promulgate energy savings on
   failure or missing measurements.

V4.1 remains a separate instrumentation-corrected replication of the
original V4. It does not become this new mechanism retroactively.
