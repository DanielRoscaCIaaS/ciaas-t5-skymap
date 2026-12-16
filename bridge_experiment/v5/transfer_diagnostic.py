#!/usr/bin/env python3
"""Frozen typed ranker, exploratory cross-task transfer to earlier C01-C20.
No fit, no label consultation during prediction. Coarse route mapping is
documented and is not the original Test4E target schema.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path
from typed_ranker_probe import catalogue, rank, FEATURES

root=Path(__file__).resolve().parents[1]
data=json.loads((root/"context_scenarios.json").read_text())
route_to_action={
    "winter_fat_sealing":"retrieve_p8_food",
    "fat_sealing_nonseasonal":"retrieve_p8_food",
    "preservation_family":"retrieve_p8_food",
    "ambiguous":"acquire_context",
}
rows=[]; clusters=defaultdict(list)
for c in data["cases"]:
    # This older dataset contains no sky observation. The V5 ranker ignores
    # sky and ice for procedure selection; false encodes unavailable sky.
    obs={"sky":False,"winter":c["winter"],"ice":c["frozen_surface"],
         "heard_sloi":data["heard_form"]=="sloi",
         **{k:c[k] for k in ("vessel","meat","fat")}}
    assert set(obs)==set(FEATURES)
    route=rank(obs,catalogue())[0][1]
    pred=route_to_action.get(route)
    gold=c["target_action"]
    row={"case_id":c["id"],"observation":obs,"predicted_route":route,
         "predicted_action":pred,"expected_action":gold,"correct":pred==gold}
    rows.append(row)
    clusters[tuple(obs[k] for k in FEATURES)].append(row)
collisions=[{"cases":[r["case_id"] for r in group],
             "expected_actions":dict(Counter(r["expected_action"] for r in group))}
            for group in clusters.values()
            if len({r["expected_action"] for r in group})>1]
ceiling=sum(max(Counter(r["expected_action"] for r in group).values())
            for group in clusters.values())/len(rows)
report={"test_id":"T5-V5-CROSS_TASK-TRANSFER-DIAGNOSTIC",
        "status":"EXPLORATORY_NOT_VALIDATION",
        "source":data["scenario_set_id"],"distinct_cases":len(rows),
        "independent_real_data":False,"ranker_unchanged":True,
        "task_changed":True,"coarse_action_mapping":route_to_action,
        "top1_coarse_action":sum(r["correct"] for r in rows)/len(rows),
        "representation_ceiling_on_this_set":ceiling,
        "conflicting_feature_groups":collisions,"rows":rows}
print(json.dumps(report,indent=2))
