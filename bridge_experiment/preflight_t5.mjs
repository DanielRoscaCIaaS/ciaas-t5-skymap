import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const required = [
  "bridge_dataset.json", "bridge_provenance.csv", "candidate_index.json",
  "context_scenarios.json", "context_scenarios_sky.json", "retrieval_queries.json",
  "sloi_context_bridge.json"
];
const errors = [], warnings = [], hashes = {};
for (const name of required) {
  const file = path.join(root, name);
  if (!fs.existsSync(file)) { errors.push(`missing ${name}`); continue; }
  const bytes = fs.readFileSync(file);
  hashes[name] = crypto.createHash("sha256").update(bytes).digest("hex");
  if (name.endsWith(".json")) {
    try { JSON.parse(bytes.toString("utf8")); } catch (error) { errors.push(`${name}: invalid JSON: ${error.message}`); }
  }
}

const bridge = JSON.parse(fs.readFileSync(path.join(root, "bridge_dataset.json"), "utf8"));
const sky = JSON.parse(fs.readFileSync(path.join(root, "context_scenarios_sky.json"), "utf8"));
const index = JSON.parse(fs.readFileSync(path.join(root, "candidate_index.json"), "utf8"));
if (bridge.selected_slow_food_triad?.members?.length !== 3) errors.push("Slow Food tripartite must have three members");
if (new Set(bridge.selected_slow_food_triad?.members?.map((row) => row.arm)).size !== 3) errors.push("Slow Food arms must be distinct");
if (sky.cases.length !== 20) errors.push(`expected 20 context cases; found ${sky.cases.length}`);
if (index.records.length !== 22) errors.push(`expected 22 T4 candidates; found ${index.records.length}`);
for (const row of sky.cases) {
  if (!row.sky_observation) errors.push(`${row.id}: sky observation missing`);
  if (!Number.isFinite(row.sky_observation?.solar_ecliptic_longitude_deg)) errors.push(`${row.id}: solar longitude missing`);
  if (!Number.isFinite(row.sky_observation?.daylight_hours)) errors.push(`${row.id}: daylight missing`);
}

const split = {
  train: ["C01","C02","C03","C06","C07","C08","C11","C12","C16","C17","C18","C19"],
  eval: ["C04","C09","C13","C15"],
  test: ["C05","C10","C14","C20"]
};
const all = Object.values(split).flat();
if (new Set(all).size !== all.length) errors.push("split leakage: scenario ID reused");
if (all.length !== sky.cases.length) errors.push("split does not cover every scenario");
const byId = new Map(sky.cases.map((row) => [row.id, row]));
for (const [splitName, ids] of Object.entries(split)) {
  const classes = new Set(ids.map((id) => byId.get(id)?.target_sense));
  if (classes.size !== 3) errors.push(`${splitName}: does not contain all three target classes`);
}
if (bridge.rights_policy?.commercial_release !== false) errors.push("commercial-release flag must remain false");
if (bridge.rights_policy?.source_expression_ingestion !== false) errors.push("source-expression ingestion must remain false");
warnings.push("Sky values are controlled stimuli, not location-specific ephemeris calculations.");
warnings.push("Holdout scenarios are internal, not independently authored or blinded.");
warnings.push("No compute-energy or robot-energy measurement is present.");

const report = {
  preflight_id: "T5-PREFLIGHT-v1",
  ready_for_exploratory_local_run: errors.length === 0,
  ready_for_confirmatory_claim: false,
  ready_for_commercial_release: false,
  errors,
  warnings,
  counts: { bridge_arms: 3, context_cases: sky.cases.length, t4_candidates: index.records.length },
  sha256: hashes
};
fs.writeFileSync(path.join(root, "preflight_report.json"), JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report, null, 2));
process.exitCode = errors.length ? 2 : 0;

