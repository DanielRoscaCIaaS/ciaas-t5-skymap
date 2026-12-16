# Research log

## 2026-12-16 — handoff ingestion and first audit

- Read the cumulative handoff as leads, not certified data.
- Kept T3/T4 directories read-only and created a separate local T5 workspace.
- Verified the Otescu 1907 scan contains: Carul Mare as four wheel stars plus three shaft stars (printed pp.5–8); Pleiades explicitly named Cloșca cu pui/Găinușa/Găina (pp.21–24); Hyades explicitly distinguished as Vierii/Porcii/Scroafa cu purcei (p.22); Auriga identified as a separate heavenly Car (p.7); and the broader sky legend (pp.45–47).
- Reconciled the handoff's Otescu pagination conflict: printed p.45 corresponds to the scan/OCR segment headed journal p.469, while the Pleiades passage is printed pp.21–24. The earlier single-page reference cannot support all Romanian candidates.
- Verified Pamfile's 1915 bibliographic record: 202 pages plus preliminaries; the BCU record and Wikimedia copy mark it public domain. Exact candidate passages remain to be extracted.
- Verified the Smithsonian bibliographic record for Murie and Parks, 1981, DOI 10.5479/si.00810223.27.1, and its relationship to Murie's 1910–1921 work. Figure-level star identities are not yet verified.
- Verified the Havasupai Habitat stable chapter explicitly identifies Orion's belt as three stars, called a flock of bighorn sheep (Amu’u’) or three animals; its table also pairs Hyades with Heca’a’/Wives of the Bat and Corona Borealis with Tavacuta/Hoop. These labels do not by themselves establish complete membership.
- Assembled ten local comparison records without declaring them training eligible.

## Exclusions and cautions

- Polaris is excluded because the protocol requires at least three common stars.
- Cassiopeia remains excluded because the Chinese Wang Liang scope does not match the conventional W and the Romanian archaeological continuity claim is only a hypothesis.
- Cancer and the Beehive are represented by a single unresolved record until the historical scopes can be separated; they must never be double-counted.
- Diné restricted or ceremonial details will not be reconstructed.
- No J3 is emitted from names, modern constellation labels, or incomplete star sets.

## Completion status

Ten comparison records now exist, satisfying the requested breadth at the research-registry level. Scientific corpus qualification remains 0/10 because no record has all five gates. The irreducible external gates are community clearance and independent review; neither can be manufactured locally.

## 2026-12-16 — T5 cross-map P2-to-P8 bridge

- Froze the T5 objective: test whether a P2 seasonal/cyclical primitive learned in Sky/Calendar Map reduces retrieval over P8 preservation processes in Slow Food Map.
- Romanian arm: Otescu printed pp. 21–24 documents Cloșca cu pui/Pleiades as a night clock in winter months. Slow Food documents sloi as an autumn pastoral preparation in which meat is fully covered by fat and kept cool. The evidence is regional Romanian; a Momârlani-specific celestial marker is not yet demonstrated.
- Chinese arm: Book of the Later Han vol. 13 states that the calendar begins at the winter solstice. The existing T4 audit retains Hanyuan Tánzi Ròu as a functional meat-under-lard analogue. No direct historical link between Dongzhi and preparation of that Hanyuan product is claimed.
- US arm: University of Calgary educational material describes the Blackfoot/Blackfeet Pleiades or Bunched Stars as a winter seasonal marker. *Ahwahsiin: The Land Where We Get Our Food*, p. 30, documents Blackfeet use of fat mixed with berries and dried into patties, sometimes called pemmican, and consumption with dry meat in winter.
- The three arms support a functional retrieval bridge, not a causal cultural claim: `P2 seasonal context -> prioritize P8 preservation family`.
- Dataset version advanced to `T5-P2-P8-BRIDGE-v0.2`. It remains blocked from training/confirmatory experiment by rights and cultural clearance, primary-source gaps, and independent review.
- Added a six-row bridge provenance register: one P2 and one P8 evidence row for each of RO, CN, and US/Blackfeet.
- Built a read-only index over the active T4 22-pair Slow Food registry. The deterministic pipeline narrows 22 eligible registry candidates to 14 broad P8 candidates and then to one `fat_layered_meat` candidate, SF-01. This validates the indexing path only; it is not evidence that a trained model learned the transfer or used less energy.
- The readiness validator improved from 17 failures to three. All remaining failures are rights/cultural-clearance gates for the three arms. No licence or community authorization was inferred from public access.
- Selected `SF-P8-TRIAD-001` as the Slow Food tripartite: Sloi (RO), Hanyuan Tánzi Ròu (CN), and Blackfeet dried meat with fat/berry patties (US). The accepted comparison level is `functional_P8_analogy`: energy-dense animal food remains available across winter or scarcity. The dataset explicitly rejects recipe identity, identical preservation chemistry, shared origin, direct transmission, or a common celestial trigger.
- Audited the T4 rights threshold. T4 Slow Food records use `provisionally_verified_sources`; its audit status is `provisional_sources_verified_not_open_verified`. T5 now applies the same threshold for the local internal experiment: minimal factual paraphrases plus citations, without ingesting protected source expression. Commercial release and community-clearance gates remain separate and unpassed.
- Advanced the bridge dataset to `T5-P2-P8-BRIDGE-v0.3`; the internal-experiment validator passes with zero errors while commercial-release eligibility remains false.
- Ran `T5-P2-P8-SEARCH-PILOT-v1` over three cultural query arms. Flat and isolated-map arms evaluated 22 candidates at 100% target retrieval. P2-to-P8 reduced the mean to 14 candidates (36.36% reduction) with 100% retrieval. Adding the documented fat-preservation process reduced the mean to one candidate (95.45%) with 100% retrieval. The scrambled bridge evaluated eight candidates but had 0% retrieval, confirming that pruning must be paired with accuracy.
- The pilot is deterministic graph/index traversal, not learned transfer or an energy measurement.
- Ran `T5-P2-P8-RETRIEVAL-v1` with eleven paraphrased preservation queries and identical TF-IDF representations across arms. Flat and isolated arms scored 22 candidates with 100% top-1 accuracy and MRR 1.00. The linked P2-to-P8 arm scored 14 candidates, retained 100% top-1 accuracy and MRR 1.00, and reduced scoring operations by 36.36%. The scrambled bridge scored eight candidates but achieved 0% top-1 and MRR 0.00.
- This strengthens the mechanism check across multiple queries, but remains exploratory because queries were derived from the same registry. Independent blinded query authorship is an external review task.
- Corrected the cross-test hierarchy at user direction: linguistic interpretation belongs to T3, procedural Slow Food knowledge to T4, and Sky/Calendar contextual routing to T5.
- Added `T5-T3-T4-SLOI-001`. The Romanian acoustic/lexical form `sloi` branches through T3 into a frozen-water sense anchored by `LG-06` (apă / 水 / tó) or a preserved-food sense anchored by `LG-15` (oaie / 羊 / dibé). The food branch routes into T4 P8 and `SF-P8-TRIAD-001`; the ice branch routes into T5 terrain, traction, route, and battery constraints.
- Winter context is a prior, not sufficient evidence for either sense. The routing design requires visual, temperature, object, or task-domain confirmation and otherwise abstains.
- Ran `T5-T3-T4-CONTEXT-SEARCH-v1` on 20 internally authored scenarios. Flat and isolated-map policies evaluated 32 candidates on average with 100% task and abstention accuracy. Linked maps evaluated 12.85 candidates with the same accuracy, a 59.84% search-space reduction. Scrambled links evaluated 11 candidates but task accuracy fell to 30%, while abstention remained 100% on the ambiguous subset.
- This result validates rule-based benchmark mechanics only. A learned router, independently authored holdout scenarios, and measured compute/robot energy remain future stages.
- Trained `T5-T3-T4-LEARNED-ROUTER-v1`, a multinomial Naive Bayes pilot with 12 train, four evaluation, and four frozen test scenarios. Flat and isolated representations achieved 75% test accuracy while evaluating 32 candidates. Stable linked-map features achieved 100% on the four-case test and evaluated 13.75 candidates, a 57.03% reduction. Independently scrambled semantic features achieved 75% accuracy while evaluating 11 candidates; their greater pruning did not meet the accuracy condition.
- The initial scrambled control used a consistent permutation and was learnable, producing an invalid 100% result. It was corrected to independent per-record scrambling, matching the preregistered intent. The corrected result is retained; the invalid intermediate outcome is documented here rather than hidden.
- Test case C20 (`gheața numită sloi`) was misclassified as ambiguous by flat, isolated, and scrambled arms but correctly routed to frozen water by stable linked features. The sample is too small for confirmatory inference.
- Corrected the learned-router input to remove the explicit `winter` feature. T5 now receives controlled astronomical variables: solar ecliptic longitude, daylight hours, solar-noon altitude, and Pleiades night visibility. On the same four-case test, flat, isolated, linked, and scrambled arms all achieved 75% accuracy; linked maps reduced mean candidates from 32 to 19.5 (39.06%). This supersedes the earlier preferred accuracy comparison because the earlier run leaked the derived seasonal label directly.
- The controlled sky values are synthetic mechanics stimuli around or away from the solstice state, not location-specific ephemeris calculations. They must be replaced with versioned ephemeris data for a confirmatory experiment.

