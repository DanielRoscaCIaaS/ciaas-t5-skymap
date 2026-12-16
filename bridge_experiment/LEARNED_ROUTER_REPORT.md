# T5–T3–T4 learned-router pilot

## Design

A dependency-free multinomial Naive Bayes router was trained on 12 scenarios, tuned only by inspection of four evaluation scenarios, and evaluated on four frozen test scenarios. All arms received the same raw observations. The linked arm additionally received stable T5–T3–T4 semantic features; the randomized arm received independently scrambled semantic features with the same field count.

## Test results — first version with explicit winter label

| Arm | Test accuracy | Mean candidates | Reduction vs flat |
|---|---:|---:|---:|
| Flat baseline | 75% | 32.00 | 0% |
| Isolated maps | 75% | 32.00 | 0% |
| Linked maps | 100% | 13.75 | 57.03% |
| Independently scrambled links | 75% | 11.00 | 65.63% |

The flat, isolated, and randomized arms misclassified test case C20—an explicit frozen-water utterance—as ambiguous. Stable linked features correctly routed it through T3 `LG-06 water` into the T5 terrain-hazard branch.

The randomized arm again demonstrates that lower candidate count is not sufficient: it pruned more than the linked arm but did not satisfy accuracy noninferiority.

## T5 correction — raw astronomical stimulus

The explicit `winter` input was removed from the model representation and replaced by controlled sky variables: solar ecliptic longitude, daylight duration, solar-noon altitude, and Pleiades night visibility. With this harder and more appropriate T5 input, the corrected result is:

| Arm | Test accuracy | Mean candidates | Reduction vs flat |
|---|---:|---:|---:|
| Flat baseline | 75% | 32.00 | 0% |
| Isolated maps | 75% | 32.00 | 0% |
| Linked maps | 75% | 19.50 | 39.06% |
| Independently scrambled links | 75% | 11.00 | 65.63% |

The earlier 100% linked accuracy depended on an explicit seasonal label and is not the preferred T5 result. The corrected astronomical-input result retains equal accuracy and demonstrates only a 39.06% reduction in graph expansions. Because the randomized arm also retains accuracy on four test cases while pruning more, this tiny holdout does not yet demonstrate superiority of correct semantic links.

## Limitations

The test set has only four cases and was authored in the same project. Semantic features were engineered, not learned from raw audio, images, ephemeris data, or full source texts. Candidate expansions are not energy measurements. The result is a software-mechanics pilot and must not be reported as a confirmatory scientific effect.

