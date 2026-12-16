# T5 — Test 4: Human Survival Sequence / Cascaded Context

Test 4 reconstructs an everyday human sequence as ordered machine context:

`solstice sky → winter/cold → ice and access → heard “sloi” → vessel/meat/fat → fat-sealing preservation → winter storage and robot constraints`

A cultural-memory pre-layer may precede the operational sequence: the Șoimuș Cassiopeia M/W vessel and the Chinese Azure Dragon encode distinct traditions in which sky form, seasonal transition, renewal and material practice are connected. This is tested as a bounded functional prior, never as identical stellar geometry or historical transmission.

The primary cross-cultural triad is **Hopi US / Cassiopeia–Șoimuș RO / Azure Dragon CH**. Its invariant is not stellar identity but the primitive `SKY FORM → HUMAN STRUCTURE`: landscape and settlement memory in the Hopi branch, ceramic M↔W transformation in Romania, and a seasonal dragon-shaped celestial quadrant in China. Diné/Navajo and Tsegi Canyon remain carefully separated territorial and historical context. The proposed regional Hopi–Orion correspondence is stored only as a contested spatial hypothesis and must be tested against geometric null controls before it can become a positive label.

T5 supplies the environmental and seasonal prior. T3 preserves the lexical ambiguity of `sloi`. T4 supplies the food-process graph. The full cascade narrows an open 54-node search through successive constraints rather than asking one model to consider every hypothesis at once.

The decisive ablation distinguishes two valid outcomes:

- vessel + meat + fat without T5 environment: the procedure can be identified as non-seasonal fat sealing;
- the same evidence with T5 sky/winter/ice context: the procedure is routed as winter-survival fat sealing and activates terrain, access and battery constraints.

T5 contributes the temporal-environmental meaning and the action context. Stability is tested by removing one link at a time and checking whether the system degrades to a broader family or abstains.

## Test 4E — measured compute-energy validation

Energy is validated separately with `run_test4_energy_validation.py`. The flat
arm encodes all 54 distinct candidates; the cascade arm encodes only the distinct candidates
retained by the frozen T5→T3→T4 constraints. Both arms use the same GPU model,
cases, query–candidate cross-encoder, batching and accuracy requirement. The
cascade derives its retained set only from input features; it does not read the
expected label. The cross-encoder emits a real relevance logit for every
candidate and top-1 routing accuracy is computed from its argmax. Ten paired seeds alternate
arm order. The primary endpoint is paired measured Wh reduction with a 95%
bootstrap confidence interval strictly above zero. Wall time and hypotheses
scored are secondary endpoints. Search-space reduction, retention quality and
GPU energy are reported as separate KPIs. The measurement platform is NVIDIA Tesla T4.

## V4 controlled decision rule

V4 adds `random_matched`, which samples exactly the same number of candidates
as the CIaaS cascade for each case and seed. The decision gate requires all of:

- mean CIaaS top-1 accuracy ≥ 0.75;
- CIaaS top-1 and MRR greater than the size-matched random control;
- the lower bound of the paired bootstrap 95% CI for energy reduction versus
  flat search greater than zero.

MRR, Recall@3, Recall@5, log-loss, Brier score and gold-logit margin are
reported with per-case top-three diagnostics.
