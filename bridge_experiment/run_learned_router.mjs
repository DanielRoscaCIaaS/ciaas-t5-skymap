import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const scenarios = JSON.parse(fs.readFileSync(path.join(root, "context_scenarios_sky.json"), "utf8")).cases;
const index = JSON.parse(fs.readFileSync(path.join(root, "candidate_index.json"), "utf8"));
const foodCandidates = index.records.filter((row) => row.eligible_for_bridge_search);
const p8Candidates = foodCandidates.filter((row) => row.primitives.includes("P8"));
const fatCandidates = foodCandidates.filter((row) => row.retrieval_tags.includes("fat_layered_meat"));

const split = {
  train: new Set(["C01","C02","C03","C06","C07","C08","C11","C12","C16","C17","C18","C19"]),
  eval: new Set(["C04","C09","C13","C15"]),
  test: new Set(["C05","C10","C14","C20"])
};
const classes = ["frozen_water", "preserved_food", "ambiguous"];
const cueTokens = (text) => text.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];

function rawFeatures(row) {
  const sky = row.sky_observation;
  const features = [
    `solar_longitude=${sky.solar_ecliptic_longitude_deg >= 255 && sky.solar_ecliptic_longitude_deg <= 285 ? "solstice_window" : "outside_solstice_window"}`,
    `daylight=${sky.daylight_hours < 10 ? "short" : sky.daylight_hours < 12 ? "medium" : "long"}`,
    `solar_noon=${sky.solar_noon_altitude_deg < 30 ? "low" : "high"}`,
    `pleiades_night=${sky.pleiades_visible_during_night}`,
    `temp=${row.temperature_c <= 0 ? "freezing" : row.temperature_c <= 5 ? "cold" : "warm"}`,
    `frozen_surface=${row.frozen_surface}`,
    `food_domain=${row.food_domain}`,
    `meat=${row.meat}`,
    `fat=${row.fat}`,
    `vessel=${row.vessel}`
  ];
  return features.concat(cueTokens(row.utterance_cue).map((token) => `cue=${token}`));
}

function linkedFeatures(row, scrambled = false) {
  const features = rawFeatures(row);
  const cue = row.utterance_cue.toLowerCase();
  const iceEvidence = row.frozen_surface && row.temperature_c <= 1 || /ghea|drum|potec|alunec|râu/.test(cue);
  const foodEvidence = row.food_domain && row.meat && (row.fat || row.vessel) || /vas|serve|rețet|mâncare|cămar|preparat/.test(cue);
  const semantic = [
    row.sky_observation.solar_ecliptic_longitude_deg >= 255 && row.sky_observation.solar_ecliptic_longitude_deg <= 285 ? "T5:P2=winter" : "T5:P2=other",
    iceEvidence ? "T3:LG06=active" : "T3:LG06=inactive",
    foodEvidence ? "T3:LG15=active" : "T3:LG15=inactive",
    foodEvidence ? "T4:P8=active" : "T4:P8=inactive"
  ];
  if (!scrambled) return features.concat(semantic);
  return features.concat(semantic.map((value) => value
    .replace("LG06", "TMP").replace("LG15", "LG06").replace("TMP", "LG15")
    .replace("P8=active", "P8=inactive").replace("P8=inactive", "P8=active")));
}

function scrambledFeatures(row) {
  const features = rawFeatures(row);
  const seed = [...row.id].reduce((sum, char) => sum + char.charCodeAt(0), 0);
  const semantic = [
    seed % 2 === 0 ? "T5:P2=winter" : "T5:P2=other",
    seed % 3 === 0 ? "T3:LG06=active" : "T3:LG06=inactive",
    seed % 5 < 2 ? "T3:LG15=active" : "T3:LG15=inactive",
    seed % 7 < 3 ? "T4:P8=active" : "T4:P8=inactive"
  ];
  return features.concat(semantic);
}

function trainNaiveBayes(rows, featureFunction) {
  const classCounts = new Map(classes.map((label) => [label, 0]));
  const tokenCounts = new Map(classes.map((label) => [label, new Map()]));
  const totals = new Map(classes.map((label) => [label, 0]));
  const vocabulary = new Set();
  for (const row of rows) {
    classCounts.set(row.target_sense, classCounts.get(row.target_sense) + 1);
    for (const token of featureFunction(row)) {
      vocabulary.add(token);
      const counts = tokenCounts.get(row.target_sense);
      counts.set(token, (counts.get(token) ?? 0) + 1);
      totals.set(row.target_sense, totals.get(row.target_sense) + 1);
    }
  }
  return { classCounts, tokenCounts, totals, vocabulary, totalRows: rows.length, featureFunction };
}

function predict(model, row) {
  const features = model.featureFunction(row);
  const scores = classes.map((label) => {
    let score = Math.log((model.classCounts.get(label) + 1) / (model.totalRows + classes.length));
    const denominator = model.totals.get(label) + model.vocabulary.size;
    for (const token of features) score += Math.log(((model.tokenCounts.get(label).get(token) ?? 0) + 1) / denominator);
    return { label, score };
  }).sort((a, b) => b.score - a.score);
  return { predicted: scores[0].label, margin: scores[0].score - scores[1].score };
}

function candidatesFor(arm, prediction, row) {
  if (arm === "flat_baseline" || arm === "isolated_maps") return 32;
  if (arm === "linked_maps") {
    if (prediction === "frozen_water") return 5;
    if (prediction === "preserved_food") return 1 + (row.fat && row.vessel ? fatCandidates.length : p8Candidates.length) + 2;
    return 28;
  }
  if (arm === "scrambled_links") return 11;
}

const trainRows = scenarios.filter((row) => split.train.has(row.id));
const evalRows = scenarios.filter((row) => split.eval.has(row.id));
const testRows = scenarios.filter((row) => split.test.has(row.id));
const arms = {
  flat_baseline: rawFeatures,
  isolated_maps: rawFeatures,
  linked_maps: (row) => linkedFeatures(row, false),
  scrambled_links: scrambledFeatures
};

const results = [];
for (const [arm, featureFunction] of Object.entries(arms)) {
  const model = trainNaiveBayes(trainRows, featureFunction);
  for (const [splitName, rows] of [["eval", evalRows], ["test", testRows]]) {
    for (const row of rows) {
      const output = predict(model, row);
      results.push({
        scenario_id: row.id,
        split: splitName,
        arm,
        target: row.target_sense,
        predicted: output.predicted,
        correct: output.predicted === row.target_sense,
        score_margin: output.margin,
        candidates_evaluated: candidatesFor(arm, output.predicted, row)
      });
    }
  }
}

const flatTestMean = results.filter((row) => row.arm === "flat_baseline" && row.split === "test")
  .reduce((sum, row) => sum + row.candidates_evaluated, 0) / testRows.length;
const summary = Object.keys(arms).map((arm) => {
  const rows = results.filter((row) => row.arm === arm && row.split === "test");
  const mean = rows.reduce((sum, row) => sum + row.candidates_evaluated, 0) / rows.length;
  return {
    arm,
    train_cases: trainRows.length,
    eval_cases: evalRows.length,
    test_cases: rows.length,
    test_accuracy: rows.filter((row) => row.correct).length / rows.length,
    mean_candidates_evaluated: mean,
    search_space_reduction_vs_flat: 1 - mean / flatTestMean
  };
});

const output = {
  experiment_id: "T5-T3-T4-LEARNED-ROUTER-v1",
  status: "exploratory_learned_router_internal_split",
  model: "multinomial_naive_bayes",
  frozen_split: Object.fromEntries(Object.entries(split).map(([key, value]) => [key, [...value]])),
  results,
  summary,
  limitations: [
    "Only 12 training, 4 evaluation, and 4 test scenarios are available.",
    "Scenarios and semantic features were authored internally.",
    "The test set is not independently blinded.",
    "Candidate counts are graph expansions; compute and physical energy are not measured."
  ]
};
fs.writeFileSync(path.join(root, "learned_router_results.json"), JSON.stringify(output, null, 2) + "\n");
console.log(JSON.stringify({ experiment_id: output.experiment_id, summary: output.summary, limitations: output.limitations }, null, 2));

