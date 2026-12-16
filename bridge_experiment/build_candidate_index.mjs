import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const source = path.resolve(root, "..", "..", "ciaas-t4-benchmark", "data", "slow_food_pairs_22_ro_cn_us_v2.csv");

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    if (quoted && char === '"' && text[i + 1] === '"') { field += '"'; i++; }
    else if (char === '"') quoted = !quoted;
    else if (char === "," && !quoted) { row.push(field); field = ""; }
    else if ((char === "\n" || char === "\r") && !quoted) {
      if (char === "\r" && text[i + 1] === "\n") i++;
      row.push(field); field = "";
      if (row.some((value) => value.length)) rows.push(row);
      row = [];
    } else field += char;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  const [header, ...data] = rows;
  return data.map((values) => Object.fromEntries(header.map((key, index) => [key, values[index] ?? ""])));
}

const records = parseCsv(fs.readFileSync(source, "utf8"));
const preservationPattern = /preserv|ferment|stored|storage|dried|smoked|brined|recovery|renewal|continuity/i;
const fatLayerPattern = /beneath (rendered )?fat|stored under fat|under fat|fat in a vessel/i;

const indexed = records.map((record) => {
  const evidence = `${record.shared_problem} ${record.shared_process}`;
  const primitives = preservationPattern.test(evidence) ? ["P8"] : [];
  const retrievalTags = [];
  if (primitives.includes("P8")) retrievalTags.push("preservation");
  if (fatLayerPattern.test(evidence)) retrievalTags.push("fat_layered_meat");
  return {
    ...record,
    primitives,
    retrieval_tags: retrievalTags,
    eligible_for_bridge_search: record.validation_status === "provisionally_validated"
  };
});

const output = {
  index_id: "T4-SLOW-FOOD-22-BRIDGE-INDEX-v1",
  source: "ciaas-t4-benchmark/data/slow_food_pairs_22_ro_cn_us_v2.csv",
  source_record_count: records.length,
  records: indexed
};
fs.writeFileSync(path.join(root, "candidate_index.json"), JSON.stringify(output, null, 2) + "\n");

const baseline = indexed.filter((record) => record.eligible_for_bridge_search);
const p8 = baseline.filter((record) => record.primitives.includes("P8"));
const fatLayered = p8.filter((record) => record.retrieval_tags.includes("fat_layered_meat"));
const audit = {
  status: "deterministic_index_audit_not_experimental_result",
  baseline_candidates: baseline.length,
  after_P2_to_P8_filter: p8.length,
  after_preservation_mode_filter: fatLayered.length,
  candidate_ids: fatLayered.map((record) => record.pair_id),
  warning: "Counts describe rule-based indexing of an existing registry. They do not measure model accuracy, compute energy, physical energy, or causal cultural relationships."
};
fs.writeFileSync(path.join(root, "candidate_index_audit.json"), JSON.stringify(audit, null, 2) + "\n");
console.log(JSON.stringify(audit, null, 2));

