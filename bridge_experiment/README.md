# T5 cross-map search-space experiment

Objective: demonstrate that a primitive learned in one CIaaS map can reduce search in another map.

Primary bridge:

`T5 Sky/Calendar P2 (cycle) -> T4 Slow Food P8 (preservation/renewal)`

Selected Slow Food tripartite:

`Sloi (RO) <-> Hanyuan Tánzi Ròu (CN) <-> Blackfeet dried meat with fat/berry patties (US)`

The equivalence is functional and limited to P8: preserving or carrying energy-dense animal food across winter/scarcity. Sloi and Hanyuan Tánzi Ròu isolate cooked meat beneath a fat layer. The Blackfeet record documents dried meat plus fat/berry patties used with dry meat in winter. It is therefore not the same preservation chemistry or recipe, but it solves the same bounded survival problem.

The experiment is intentionally gated. `run_search_space_ablation.mjs` refuses to run unless `validate_bridge_dataset.mjs` confirms that every cultural arm has verified celestial/calendar evidence, verified survival-process evidence, factual-paraphrase research use aligned with T4, and an eligible review status. Commercial release and ingestion of protected source expression remain separate blocked gates.

Current state: documentary bridge assembled but not training-ready. The functional three-arm chain is now populated: Romanian winter Pleiades plus sloi; historical Chinese Dongzhi plus Hanyuan Tánzi Ròu; Blackfeet winter Pleiades plus dried meat and fat/berry preservation. The sources do not prove that the celestial marker directly caused the food process. Rights/community clearance, exact Chinese food provenance promotion, a primary Blackfeet astronomy source, and independent review remain open.

The comparison is at the level of function: a seasonal P2 signal narrows retrieval toward P8 preservation processes. It does not claim identical recipes, shared origins, or identical cultural meanings.

Planned arms:

1. `flat_search`: rank all eligible T4 processes without the P2 context.
2. `isolated_maps`: access Sky and Slow Food records separately, without a cross-map edge.
3. `linked_p2_p8`: traverse the preregistered P2-to-P8 edge before ranking candidates.
4. `scrambled_bridge`: traverse an information-volume-matched but semantically incorrect primitive edge.

Primary endpoint: candidate processes evaluated before reaching the correct eligible preservation family, subject to equal task accuracy. Secondary endpoints are wall time, tokens/messages, CPU/GPU energy where measurable, and physical-route energy only in a later embodied test.

## Current deterministic index audit

`build_candidate_index.mjs` imports the active 22-pair T4 Slow Food registry without modifying T4. It attaches P8 and process-mode retrieval tags using declared rules. The current audit produces:

- 22 provisionally validated baseline candidates;
- 14 candidates after the broad P8 preservation filter;
- 1 candidate after the specific `fat_layered_meat` filter: `SF-01` Sloiu–Hanyuan Tánzi Ròu.

This is pipeline validation, not the confirmatory experiment. The reduction is produced by a deterministic index designed from existing labels; it does not demonstrate learned transfer, equal task accuracy, or energy reduction.

`run_retrieval_benchmark.mjs` adds an 11-query TF-IDF retrieval check. Query and candidate text are identical across arms; only the P2-to-P8 candidate gate changes. The queries are paraphrased but derived from the same registry, so this remains exploratory rather than confirmatory.

`run_context_benchmark.mjs` evaluates 20 `sloi` disambiguation scenarios across T5 Sky/Calendar, T3 Linguistic, and T4 Slow Food. It measures correct sense/action, correct abstention, and graph candidates evaluated. The linked policy currently achieves a 59.84% reduction versus flat search with unchanged rule-based accuracy.

`run_learned_router.mjs` trains a small Naive Bayes router on a frozen 12/4/4 split. The corrected independently scrambled control preserves feature volume without a stable semantic mapping. This is a mechanics pilot, not a confirmatory model or energy result.

