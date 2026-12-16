# T5 P2-to-P8 search-space pilot

## Status

Exploratory deterministic bridge pilot. The dataset uses the same experimental-use assumption as T4 Slow Food: provisionally verified sources, minimal factual paraphrases, retained citations, and no ingestion of protected source expression. It is not cleared for commercial release.

## Objective

Test the structural proposition that a P2 seasonal/cyclical state from Sky/Calendar Map can reduce candidate search in the P8 preservation family of Slow Food Map without losing the target record.

## Dataset

- T5 bridge dataset: `T5-P2-P8-BRIDGE-v0.3`.
- T4 search registry: 22 provisionally validated Slow Food pairs.
- Three cultural query arms: Romanian, Chinese, and Blackfeet/US.
- Expected T4 retrieval target: `SF-01`, Sloiu–Hanyuan Tánzi Ròu.
- US member: Blackfeet dried meat with fat/berry patties, used as a functional P8 analogue and not asserted to have identical preservation chemistry.

## Results

| Arm | Mean candidates | Task accuracy | Reduction vs flat |
|---|---:|---:|---:|
| Flat search | 22 | 100% | 0% |
| Isolated maps | 22 | 100% | 0% |
| Linked P2-to-P8 | 14 | 100% | 36.36% |
| Linked P2-to-P8 plus process mode | 1 | 100% | 95.45% |
| Scrambled bridge | 8 | 0% | 63.64% |

The scrambled bridge demonstrates why candidate-count reduction alone is insufficient: it pruned candidates but removed the correct target. Search-space reduction must therefore be reported jointly with task accuracy.

## Interpretation

The pilot validates the cross-map indexing mechanism. It does not yet demonstrate learned primitive transfer, GPU-energy reduction, physical robot-energy reduction, or cultural causation. The next valid stage requires a frozen multi-query evaluation set and a learned or retrieval model that receives equal information across arms.

