import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const scenarioSet = JSON.parse(fs.readFileSync(path.join(root, "context_scenarios.json"), "utf8"));
const candidateIndex = JSON.parse(fs.readFileSync(path.join(root, "candidate_index.json"), "utf8"));
const foodCandidates = candidateIndex.records.filter((row) => row.eligible_for_bridge_search);
const p8Candidates = foodCandidates.filter((row) => row.primitives.includes("P8"));
const fatCandidates = foodCandidates.filter((row) => row.retrieval_tags.includes("fat_layered_meat"));

const cueHas = (row, words) => words.some((word) => row.utterance_cue.toLowerCase().includes(word));

function decide(row) {
  const explicitFood = cueHas(row, ["vas", "servește", "rețeta", "mâncarea", "cămară", "preparatul", "nu gheața"]);
  const explicitIce = cueHas(row, ["drum", "potecă", "gheață", "alunec", "râu"]);
  const foodEvidence = explicitFood || (row.food_domain && row.meat && (row.fat || row.vessel));
  const iceEvidence = explicitIce || (row.frozen_surface && row.temperature_c <= 1);
  if (foodEvidence && !explicitIce) return { sense: "preserved_food", action: "retrieve_p8_food" };
  if (iceEvidence && !explicitFood) return { sense: "frozen_water", action: "terrain_hazard" };
  return { sense: "ambiguous", action: "acquire_context" };
}

function candidateCount(arm, row, decision) {
  const senses = 2;
  const terrainStates = 4;
  const energyPolicies = 4;
  if (arm === "flat_baseline" || arm === "isolated_maps") return senses + foodCandidates.length + terrainStates + energyPolicies;
  if (arm === "linked_maps") {
    if (decision.sense === "preserved_food") return 1 + (row.fat && row.vessel ? fatCandidates.length : p8Candidates.length) + 2;
    if (decision.sense === "frozen_water") return 1 + 2 + 2;
    return senses + foodCandidates.length + terrainStates;
  }
  if (arm === "scrambled_links") return 1 + foodCandidates.filter((record) => !record.primitives.includes("P8")).length + 2;
  throw new Error(`Unknown arm ${arm}`);
}

const arms = ["flat_baseline", "isolated_maps", "linked_maps", "scrambled_links"];
const results = [];
for (const row of scenarioSet.cases) {
  const correctDecision = decide(row);
  for (const arm of arms) {
    const output = arm === "scrambled_links"
      ? (correctDecision.sense === "ambiguous" ? correctDecision : {
          sense: correctDecision.sense === "preserved_food" ? "frozen_water" : "preserved_food",
          action: correctDecision.action === "retrieve_p8_food" ? "terrain_hazard" : "retrieve_p8_food"
        })
      : correctDecision;
    results.push({
      scenario_id: row.id,
      arm,
      predicted_sense: output.sense,
      predicted_action: output.action,
      target_sense: row.target_sense,
      target_action: row.target_action,
      correct: output.sense === row.target_sense && output.action === row.target_action,
      candidates_evaluated: candidateCount(arm, row, output)
    });
  }
}

const flatMean = results.filter((row) => row.arm === "flat_baseline").reduce((sum, row) => sum + row.candidates_evaluated, 0) / scenarioSet.cases.length;
const summary = arms.map((arm) => {
  const rows = results.filter((row) => row.arm === arm);
  const mean = rows.reduce((sum, row) => sum + row.candidates_evaluated, 0) / rows.length;
  const ambiguous = rows.filter((row) => row.target_sense === "ambiguous");
  return {
    arm,
    scenarios: rows.length,
    task_accuracy: rows.filter((row) => row.correct).length / rows.length,
    abstention_accuracy: ambiguous.filter((row) => row.correct).length / ambiguous.length,
    mean_candidates_evaluated: mean,
    search_space_reduction_vs_flat: 1 - mean / flatMean
  };
});

const output = {
  experiment_id: "T5-T3-T4-CONTEXT-SEARCH-v1",
  status: "exploratory_rule_based_context_benchmark",
  scenario_set_id: scenarioSet.scenario_set_id,
  invariants: ["same scenarios", "same observed variables", "same candidate registry", "only map-link policy differs"],
  results,
  summary,
  limitations: [
    "Decision and routing rules are authored, not learned.",
    "Candidate counts are graph expansions, not GPU-energy measurements.",
    "The scenario set is internally authored and not independently blinded.",
    "The result validates the proposed benchmark mechanics, not human-like consciousness."
  ]
};
fs.writeFileSync(path.join(root, "context_results.json"), JSON.stringify(output, null, 2) + "\n");
console.log(JSON.stringify({ experiment_id: output.experiment_id, summary: output.summary, limitations: output.limitations }, null, 2));

