# Learned router v1 — status

The learned-router experiment compares four frozen arms over the same 12 train, 4 validation and 4 test scenarios: flat baseline, isolated maps, semantically linked T5–T3–T4 maps, and scrambled links.

This is a multinomial Naive Bayes routing probe. It does not receive a direct `winter` target label. T5 contributes controlled sky and seasonal observations; T3 contributes linguistic anchors; T4 contributes preservation-process links.

The result is exploratory because the scenarios and semantic features were authored internally, the test set is not independently blinded, and graph candidate counts are not physical energy measurements. Accuracy and search-space reduction must therefore be reported separately from GPU energy.
