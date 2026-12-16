# T5–T3–T4 contextual search benchmark

## Objective

Evaluate whether T5 Sky/Calendar context can reduce search across T3 Linguistic and T4 Slow Food while preserving correct interpretation and action for the ambiguous Romanian form `sloi`.

## Scenarios

Twenty cases cover:

- frozen-water terrain contexts;
- preserved-food contexts;
- insufficient-evidence contexts requiring abstention;
- summer food contexts that oppose a simplistic winter-to-ice shortcut;
- winter scenes containing both food and ice evidence, resolved by utterance cues.

Every arm receives the same utterance, season flag, temperature, frozen-surface observation, domain, and detected objects.

## Results

| Arm | Accuracy | Abstention accuracy | Mean candidates | Reduction vs flat |
|---|---:|---:|---:|---:|
| Flat baseline | 100% | 100% | 32.00 | 0% |
| Isolated maps | 100% | 100% | 32.00 | 0% |
| Linked T5–T3–T4 | 100% | 100% | 12.85 | 59.84% |
| Scrambled links | 30% | 100% | 11.00 | 65.63% |

The linked policy evaluates 19.15 fewer candidates per scenario than the flat and isolated policies. The scrambled policy prunes more aggressively but destroys task accuracy, again demonstrating that search reduction is valid only when conditioned on accuracy and safety.

## Interpretation boundary

This is a rule-based mechanics test. Its decisions and routing policy were authored, the scenarios were created internally, and candidate count is a graph-expansion measure. It is not evidence of learned transfer, GPU-energy reduction, physical robot-energy reduction, or consciousness. The next stage must freeze these cases as development data and evaluate a learned router on independently authored holdout cases.

