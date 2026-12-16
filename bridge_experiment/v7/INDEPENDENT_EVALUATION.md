# Independent evaluation intake — proposed, not completed

V7's frozen 100-case result is a synthetic mechanism test. No new set has
been independently authored or annotated. Do not copy its labels or generate
the external benchmark from the V7 parser.

## 1. Collection and blinding

- Independent collector assembles at least 100 distinct, de-identified,
  real field/robot/operational utterances with contemporaneous context.
  Keep a source reference, collection date, and scenario-family grouping.
  Preserve uncertain/conflicting cases; no exclusion based on predictions.
- Include genuinely close alternatives (e.g. passable route versus actual
  hazard, food portion versus terrain portion, quoted negation versus
  negated command, same utterance with distinct relevant contexts).
  Choose difficulty by real ambiguity, not by targeting a lower flat score.
  If the current catalogue cannot express a real gold route, record
  OUT_OF_CATALOGUE. Any replacement catalogue is fixed before annotation
  and used identically in all arms. No hidden remapping of the 30 sky records.
- Separate a development collection from evaluation, including scenario
  families; record near-duplicates and overlap. Two human annotators
  independently receive only utterance, context and candidate catalogue.
  Do not reveal parser rules, predictions, synthetic labels or energy
  results. They may mark ambiguity/insufficient evidence.
- Resolve disagreements through a third independent adjudicator without
  model results. Record agreement before resolution and the rationale
  for each adjudication. Maintain a signed provenance statement outside
  the runner; hashes confirm bytes, not human independence.

## 2. Intake record format

One JSON record per case in an object with `status: external_review_pending`
and `cases`. Required runner fields:

```json
{
  "id": "EXT-0001",
  "family": "independent scenario cluster identifier",
  "utterance": "source utterance, de-identified",
  "sky": null,
  "gold_id": "candidate_id_after_adjudication",
  "season_relevant": false,
  "provenance": "source reference and collection date"
}
```

If sky is relevant, provide latitude_deg and solar_longitude_deg as
numbers plus UTC timestamp, independently checked ephemeris/source,
observation confidence and applicable season convention. Do not fabricate
observations or default missing values to winter. The current runner's
solar-longitude proxy is not a generally valid seasonal inference; record
whether this convention is applicable. Keep raw context and annotation
records separately. Do not upload sensitive personal data.

## 3. StarMap-specific claim

The operational task and the cultural StarMap evidence are separate.
For any assertion about the 30 cultural records, define a documented
mapping of independently verified, provenance-cleared astronomical
equivalences to computational prior features and candidate relations;
trace each lookup and distinguish geometry-only from cultural evidence.
Test geometry-only, geometry plus eligible cultural priors, and
size-matched/shuffled cultural prior control on the same held-out queries.
V7 currently implements geometry/season only. Its existing no-T5 and
scrambled-T5 controls cannot establish a contribution from actual cultural
triads. Until that separate integration exists, even independently
collected V7 results cannot certify the cultural-specific claim.

## 4. Freeze and energy

Freeze catalogue, gold IDs, evaluation data, group assignments, evidence
mapping, parser/scoring, model revision, repetitions and analysis before
predictions. Keep V4, V4.1, V6 and original V7 untouched. Use the V7
runner only if its task/schema matches; otherwise freeze a new version.
Use one device and counterbalanced paired runs; retain raw energy logs.
Predeclare a practical minimum run duration relative to the power sampling
interval, and verify energy readings against device telemetry or wall
measurement. Measure the complete path; separate component profiling is
a secondary experiment, not an additive substitute for total energy.
Report GPU Wh, estimated system Wh, wall time and uncertainty separately.

No public validation until independent provenance and cultural priors are
reviewed, the accuracy and superiority gates pass, and the paired total
energy interval is positive. No claim is made from the present file.
