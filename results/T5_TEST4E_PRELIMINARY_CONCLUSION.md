# T5 Test 4E v1 — superseded workload calibration

This result used repeated identical prompts rather than 54 distinct candidate hypotheses. It is retained for audit history and is replaced by the Test 4E v2 distinct-candidate benchmark.

Across ten paired seeds on an NVIDIA Tesla T4, the T5→T3→T4 cascade retained
100% routing accuracy while reducing measured compute energy by **86.58%**
(bootstrap 95% CI: **86.18–86.92%**). Mean measured consumption fell from
0.8342 Wh in the flat-search arm to 0.1117 Wh in the cascade arm. Wall time was
reduced by 86.57%, and the frozen contextual cascade discarded 87.04% of the
hypotheses before procedural scoring. The cascade won the energy comparison in
all ten paired runs.

## Comparison with T4 Slow Food

T4 previously reported 54.23% exploratory efficiency for the Slow Food layer.
The new T5 result measures a different, complementary mechanism: seasonal and
spatial T5 cues, followed by T3 linguistic disambiguation, constrain which T4
survival procedure needs to be evaluated. The two percentages describe
successive layers. T5 reduces the work reaching T4; T4 organizes and evaluates the relevant
survival knowledge.

The demonstrated chain is:

`sky/solstice → winter/ice → terrain and battery constraints → heard “sloi” → vessel/meat/fat cues → relevant Slow Food procedure`

Measurement platform: NVIDIA Tesla T4 on Kaggle.
