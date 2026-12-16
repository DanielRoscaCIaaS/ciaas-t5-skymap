# CIaaS T5 SkyMap — Robot Orientation and Contextual Search-Space Reduction

## Experimental Research Protocol

CIaaS T5 is a research dataset and benchmark for studying how a
robot can connect celestial, seasonal, environmental, linguistic and food-
preservation context before selecting an action. The benchmark links three
cognitive maps:

- T5 SkyMap: sky cycles, season, cold, ice, terrain access and battery context;
- T3 Linguistic: the heard Romanian form `sloi` and its competing senses;
- T4 Slow Food: vessel, meat and rendered-fat cues associated with a bounded
  preservation-process family.

The operational sequence is:

`sky/solstice → winter and ice → heard word → vessel/meat/fat evidence → preservation route → robot constraints`

The research question is whether an interconnected contextual cascade allows a
robot to evaluate fewer hypotheses while preserving routing accuracy and
provenance. The flat arm evaluates the complete 54-hypothesis
space. The cascade arm applies frozen T5→T3→T4 constraints before the same model
scores the retained hypotheses.

The dataset includes ten Romanian, ten Chinese and ten US comparative SkyMap
records, development sequences, provenance and rights fields, deterministic
ablation controls, and paired GPU benchmark code. Cultural comparisons are
bounded functional comparisons across celestial, seasonal and material
encodings.

## Reported KPIs

To remain compatible with the earlier T4 methodology, T5 reports energy in Wh
and kWh, elapsed time, task quality, paired percentage change, 95% confidence
intervals and joint accuracy–energy pass rate. T5 additionally reports
hypotheses scored, search-space reduction, routing accuracy, abstention behavior
and full-sequence stability.

Compute energy is measured separately on matched GPU workloads.

**Status:** public experimental research protocol.
