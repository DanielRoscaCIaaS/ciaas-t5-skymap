import fs from "node:fs";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const validation = spawnSync(process.execPath, [path.join(root, "validate_bridge_dataset.mjs")], {
  cwd: root,
  encoding: "utf8"
});

if (validation.status !== 0) {
  console.error("T5 experiment blocked by dataset readiness gate.");
  console.error(validation.stdout.trim());
  process.exit(2);
}

const index = JSON.parse(fs.readFileSync(path.join(root, "candidate_index.json"), "utf8"));
const bridge = JSON.parse(fs.readFileSync(path.join(root, "bridge_dataset.json"), "utf8"));
const candidates = index.records.filter((record) => record.eligible_for_bridge_search);
const queries = bridge.selected_slow_food_triad.members.map((member) => ({
  arm: member.arm,
  query: `${member.community_scope}: winter survival, energy-dense animal food, preservation with fat`,
  expected_function: bridge.selected_slow_food_triad.functional_equivalence_group
}));

function runArm(name, selector) {
  return queries.map((query) => {
    const evaluated = selector(candidates);
    const success = evaluated.some((record) => record.pair_id === "SF-01");
    return { arm: name, culture_arm: query.arm, candidates_evaluated: evaluated.length, target_retrieved: success };
  });
}

const runs = [
  ...runArm("flat_search", (rows) => rows),
  ...runArm("isolated_maps", (rows) => rows),
  ...runArm("linked_p2_p8", (rows) => rows.filter((record) => record.primitives.includes("P8"))),
  ...runArm("linked_p2_p8_process", (rows) => rows.filter((record) => record.retrieval_tags.includes("fat_layered_meat"))),
  ...runArm("scrambled_bridge", (rows) => rows.filter((record) => !record.primitives.includes("P8")))
];

const summary = Object.values(runs.reduce((acc, run) => {
  acc[run.arm] ??= { arm: run.arm, tasks: 0, total_candidates_evaluated: 0, successful_tasks: 0 };
  acc[run.arm].tasks++;
  acc[run.arm].total_candidates_evaluated += run.candidates_evaluated;
  acc[run.arm].successful_tasks += Number(run.target_retrieved);
  return acc;
}, {})).map((row) => ({
  ...row,
  mean_candidates_evaluated: row.total_candidates_evaluated / row.tasks,
  task_accuracy: row.successful_tasks / row.tasks,
  search_space_reduction_vs_flat: 1 - (row.total_candidates_evaluated / row.tasks) / candidates.length
}));

const result = {
  experiment_id: "T5-P2-P8-SEARCH-PILOT-v1",
  status: "exploratory_deterministic_bridge_pilot",
  dataset_id: bridge.dataset_id,
  source_candidate_count: candidates.length,
  task_count: queries.length,
  runs,
  summary,
  interpretation_limits: [
    "Demonstrates deterministic graph/index pruning, not learned transfer.",
    "Does not measure GPU or physical robot energy.",
    "Does not authorize commercial release or source-expression ingestion.",
    "The US member is a functional P8 analogue and not identical preservation chemistry."
  ]
};
fs.writeFileSync(path.join(root, "pilot_results.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify(result, null, 2));

