import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const index = JSON.parse(fs.readFileSync(path.join(root, "candidate_index.json"), "utf8"));
const querySet = JSON.parse(fs.readFileSync(path.join(root, "retrieval_queries.json"), "utf8"));
const records = index.records.filter((record) => record.eligible_for_bridge_search);

const tokenize = (text) => (text.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? []).filter((token) => token.length > 2);
const documents = records.map((record) => ({
  id: record.pair_id,
  text: `${record.shared_problem} ${record.shared_process} ${record.critical_difference}`
}));
const documentFrequency = new Map();
for (const document of documents) {
  for (const token of new Set(tokenize(document.text))) documentFrequency.set(token, (documentFrequency.get(token) ?? 0) + 1);
}
const idf = (token) => Math.log((documents.length + 1) / ((documentFrequency.get(token) ?? 0) + 1)) + 1;

function vector(text) {
  const counts = new Map();
  for (const token of tokenize(text)) counts.set(token, (counts.get(token) ?? 0) + 1);
  const length = [...counts.values()].reduce((sum, value) => sum + value, 0) || 1;
  return new Map([...counts].map(([token, count]) => [token, (count / length) * idf(token)]));
}

function cosine(a, b) {
  let dot = 0, aa = 0, bb = 0;
  for (const value of a.values()) aa += value * value;
  for (const value of b.values()) bb += value * value;
  for (const [token, value] of a) dot += value * (b.get(token) ?? 0);
  return aa && bb ? dot / Math.sqrt(aa * bb) : 0;
}

const documentVectors = new Map(documents.map((document) => [document.id, vector(document.text)]));
const selectors = {
  flat_search: (rows) => rows,
  isolated_maps: (rows) => rows,
  linked_p2_p8: (rows) => rows.filter((record) => record.primitives.includes("P8")),
  scrambled_bridge: (rows) => rows.filter((record) => !record.primitives.includes("P8"))
};

const perQuery = [];
for (const query of querySet.queries) {
  const queryVector = vector(query.text);
  for (const [arm, selector] of Object.entries(selectors)) {
    const candidates = selector(records);
    const ranking = candidates
      .map((record) => ({ pair_id: record.pair_id, score: cosine(queryVector, documentVectors.get(record.pair_id)) }))
      .sort((a, b) => b.score - a.score || a.pair_id.localeCompare(b.pair_id));
    const rank = ranking.findIndex((item) => item.pair_id === query.target_pair_id) + 1;
    perQuery.push({
      query_id: query.query_id,
      target_pair_id: query.target_pair_id,
      arm,
      candidates_scored: candidates.length,
      target_rank: rank || null,
      top1_correct: rank === 1,
      reciprocal_rank: rank ? 1 / rank : 0
    });
  }
}

const summary = Object.keys(selectors).map((arm) => {
  const rows = perQuery.filter((row) => row.arm === arm);
  const meanCandidates = rows.reduce((sum, row) => sum + row.candidates_scored, 0) / rows.length;
  return {
    arm,
    query_count: rows.length,
    mean_candidates_scored: meanCandidates,
    top1_accuracy: rows.filter((row) => row.top1_correct).length / rows.length,
    mean_reciprocal_rank: rows.reduce((sum, row) => sum + row.reciprocal_rank, 0) / rows.length,
    search_space_reduction_vs_flat: 1 - meanCandidates / records.length
  };
});

const result = {
  experiment_id: "T5-P2-P8-RETRIEVAL-v1",
  status: "exploratory_multi_query_retrieval",
  query_set_id: querySet.query_set_id,
  candidate_index_id: index.index_id,
  representation: "TF-IDF cosine; identical query and candidate text across arms; only candidate gating differs",
  per_query: perQuery,
  summary,
  limitations: [
    "Queries were manually paraphrased from the same bounded registry used to construct candidate descriptions.",
    "This evaluates retrieval and pruning, not model training or energy consumption.",
    "A confirmatory test requires independently authored blinded queries and frozen splits."
  ]
};
fs.writeFileSync(path.join(root, "retrieval_results.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify({ experiment_id: result.experiment_id, summary: result.summary, limitations: result.limitations }, null, 2));

