import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const payload = JSON.parse(fs.readFileSync(path.join(root, "bridge_dataset.json"), "utf8"));
const requiredArms = new Set(["RO", "CN", "US"]);
const passStatuses = new Set(["verified", "source_verified", "expert_reviewed"]);
const rightsPass = new Set(["public_domain_verified", "licensed_for_experiment", "permission_verified", "fact_only_cited_internal_experiment"]);
const errors = [];

if (payload.primitive_contract?.source?.primitive !== "P2") errors.push("source primitive must be P2");
if (payload.primitive_contract?.target?.primitive !== "P8") errors.push("target primitive must be P8");

const records = payload.records ?? [];
const arms = new Set(records.map((record) => record.culture_arm));
if (arms.size !== requiredArms.size || [...requiredArms].some((arm) => !arms.has(arm))) {
  errors.push(`culture arms must be exactly RO,CN,US; found ${[...arms].sort().join(",")}`);
}

for (const record of records) {
  const id = record.bridge_record_id ?? "UNKNOWN";
  if (!record.named_community) errors.push(`${id}: named_community missing`);
  const sky = record.sky_calendar_evidence ?? {};
  if (!sky.marker || !sky.source) errors.push(`${id}: sky/calendar marker or source missing`);
  if (!passStatuses.has(sky.verification_status)) errors.push(`${id}: sky/calendar evidence not verified`);
  const process = record.survival_process ?? {};
  if (!process.name || !process.source) errors.push(`${id}: survival process or source missing`);
  if (process.primitive !== "P8") errors.push(`${id}: survival process must map to P8`);
  if (!passStatuses.has(process.verification_status)) errors.push(`${id}: survival process not promoted to a verified T5 status`);
  if (!rightsPass.has(record.rights_status)) errors.push(`${id}: rights gate not passed`);
  if (!new Set(["source_verified", "expert_reviewed"]).has(record.review_status)) errors.push(`${id}: review gate not passed`);
}

const report = {
  dataset_id: payload.dataset_id,
  ready_for_internal_experiment: errors.length === 0,
  ready_for_commercial_release: false,
  rights_policy: payload.rights_policy,
  error_count: errors.length,
  errors
};
console.log(JSON.stringify(report, null, 2));
process.exitCode = errors.length === 0 ? 0 : 2;

