# T5 Test 2 — matched representation v2

V2 does not add, delete or relabel cultural evidence. It changes only the experimental representation after v1 failed.

Every record in all three arms now has the same template, vocabulary, primitive multiset and whitespace-token count. The only manipulated variable is primitive order:

- flat: one fixed canonical order;
- semantic: a configuration-specific order frozen before GPU execution;
- scrambled: a record-dependent rotation of that semantic order.

The 21/6/3 split, cultural names, communities, configurations, rights status and record IDs remain frozen. V1 results remain preserved and are not overwritten. V2 receives a new pilot, beginning with seed 42, then three seeds only if the pipeline is valid. Ten seeds require the same joint held-out-quality and energy gate.
