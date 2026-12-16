# T5 Test 4E v3 — completed negative quality gate

Ten paired Tesla T4 runs measured a 70.63% mean GPU-energy reduction for the
CIaaS-pruned workload versus flat 54-candidate scoring (bootstrap 95% CI:
70.44–70.80%). Gold retention was 100% in both arms. Logit-derived top-1
routing accuracy was 0% for flat search and 37.5% for the CIaaS cascade.

The result fails the 75% absolute accuracy gate. It demonstrates a lower-energy
workload and a partial ranking signal, not a validated task solution. V4 adds a
size-matched random control, MRR, Recall@3/@5, log-loss, calibration and per-case
score diagnostics.
