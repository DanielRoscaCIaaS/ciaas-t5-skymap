# StarMap corpus qualification protocol — distinct from Test 4E

This is the original astronomical corpus qualification protocol, not the current Test 4E retrieval benchmark. The following design is retained only for use after ten records pass every eligibility gate. It does not assert that other T5 exploratory experiments have not been run.

The three arms are Geometric Baseline, CIaaS Semantic, and CIaaS Randomized. The randomized arm must use independent permutations while preserving information volume. Before any run, preregister the qualified corpus hash, J3 thresholds, splits, seeds, primary accuracy/noninferiority endpoint, stopping rule, matched compute budget, energy instrumentation, hardware identity, uncertainty method, and failure criteria. Run multiple seeds on two genuinely distinct GPU environments and distinguish separate devices from separate architectures.

The semantic and randomized representations must be token- and information-volume audited. Corpus qualification and test-set membership are frozen before training. No star may be removed after evaluation to improve J3. Report accuracy and energy separately; search-space reduction is not automatically computational or energy efficiency.

Earlier T4 results are motivation only. They are not T5 measurements and cannot be carried forward as a T5 energy claim.


## Current retrieval research

See [Test 4E protocol](bridge_experiment/T5_TEST4_PROTOCOL.md) and [repository status](README.md) for the separate 54-candidate retrieval experiment. V3 failed the absolute accuracy gate. Frozen V4 has no published final GPU results; V4.1 corrects the instrumentation without changing the conjunctive gate. The V5 typed-constraint diagnostic is exploratory, not an independent validation of StarMap or GPU energy.
