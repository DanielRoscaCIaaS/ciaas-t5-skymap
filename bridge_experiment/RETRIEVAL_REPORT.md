# T5 multi-query retrieval report

## Question

Does a P2 seasonal context reduce retrieval work in the P8 Slow Food family while preserving the correct result?

## Design

Eleven preservation queries were manually paraphrased from the bounded T4 registry. Every arm receives the same query text and the same candidate representations. The only intervention is candidate gating:

- flat search: all 22 candidates;
- isolated maps: all 22 candidates;
- linked P2-to-P8: 14 P8 candidates;
- scrambled bridge: eight non-P8 candidates.

Retrieval uses dependency-free TF-IDF cosine scoring. The test measures candidates scored, top-1 accuracy, and mean reciprocal rank.

## Results

| Arm | Queries | Mean candidates scored | Top-1 | MRR | Reduction |
|---|---:|---:|---:|---:|---:|
| Flat search | 11 | 22 | 100% | 1.00 | 0% |
| Isolated maps | 11 | 22 | 100% | 1.00 | 0% |
| Linked P2-to-P8 | 11 | 14 | 100% | 1.00 | 36.36% |
| Scrambled bridge | 11 | 8 | 0% | 0.00 | 63.64% |

The linked bridge eliminates eight score operations per query while retaining every top-1 target in this exploratory set. The scrambled bridge performs more pruning but removes every correct target.

## Scientific boundary

The queries were constructed from the same registry used to describe candidates. This is a pipeline and retrieval validation, not an independent confirmatory result. It does not measure training efficiency, GPU energy, robot energy, or human-like awareness. Confirmatory evaluation requires independently authored blinded queries and a preregistered split.

