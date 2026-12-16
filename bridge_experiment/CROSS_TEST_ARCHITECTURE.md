# T5 cross-test architecture

## Test hierarchy

- T3 Linguistic Map: resolves words, concepts, ambiguity, and independent semantic alignments.
- T4 Slow Food Map: resolves ingredients, transformations, preservation processes, and recipes.
- T5 Sky/Calendar Map: supplies spatial, temporal, seasonal, and environmental context and uses it to route search into T3 and T4.

The T5 claim under test is not that all knowledge belongs to T5. T5 demonstrates that context learned from one map can activate and constrain retrieval in earlier maps.

## Sloi ambiguity bridge

When a robot hears Romanian `sloi`, T3 must not immediately equate it with the food. The lexical signal is routed to competing senses:

1. frozen-water/ice-mass sense -> T3 `LG-06 water` -> P6 freezing transition -> terrain hazard and battery constraints;
2. preserved-food sense -> T3 `LG-15 sheep` plus food-domain evidence -> T4 P8 preservation -> `SF-P8-TRIAD-001`.

T3 provides independent semantic anchors rather than cognate claims:

- `LG-06`: Romanian `apă`, Chinese `水`, Navajo `tó`;
- `LG-15`: Romanian `oaie`, Chinese `羊`, Navajo `dibé`.

Both T3 records remain provisional because their oracle-bone primary catalogue and Romanian etymology gates are incomplete. They are permitted only under the same non-claiming provisional pipeline rule already present in the linguistic benchmark.

## Routing rule

`utterance + T5 seasonal context + multimodal observations -> T3 sense -> T4 process or terrain action`

Examples:

- `sloi` + visible frozen surface + sub-zero sensor reading -> frozen-water branch;
- `sloi` + food vessel + meat/fat objects + preparation instruction -> preserved-food branch;
- `sloi` + winter context alone -> ambiguity remains; request or collect additional evidence.

The winter prior changes ranking but cannot replace sensor evidence.

