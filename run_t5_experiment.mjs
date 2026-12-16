import fs from 'node:fs';
import path from 'node:path';
import { performance } from 'node:perf_hooks';

const root = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(.:)/, '$1'));
const readJsonl = p => fs.readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const tok = s => new Set(s.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'').match(/[\p{L}\p{N}]+/gu) ?? []);
const sim = (a,b) => { const A=tok(a), B=tok(b); let n=0; for(const x of A) if(B.has(x)) n++; return n / Math.sqrt(Math.max(1,A.size*B.size)); };
const classify = (train, q) => train.map(x=>({x,s:sim(x.text,q.text)})).sort((a,b)=>b.s-a.s)[0].x.configuration;

const armResults = [];
for (const arm of ['baseline','ciaas','scrambled']) {
  const data = readJsonl(path.join(root,'data',`t5_star_maps_${arm}_30_v1.jsonl`));
  const train=data.filter(x=>x.split==='train'), test=data.filter(x=>x.split!=='train');
  const t0=performance.now();
  const predictions=test.map(x=>({id:x.record_id, gold:x.configuration, predicted:classify(train,x)}));
  const elapsed_ms=performance.now()-t0;
  armResults.push({arm, train_n:train.length, test_n:test.length, accuracy:predictions.filter(x=>x.gold===x.predicted).length/test.length, elapsed_ms, predictions});
}

const t3 = readJsonl(path.join(root,'..','ciaas-t4-benchmark','data','linguistic_ciaas_22_v0.jsonl'));
const t4 = readJsonl(path.join(root,'..','ciaas-t4-benchmark','data','slow_food_ciaas_22_v2.jsonl'));
const bridge = JSON.parse(fs.readFileSync(path.join(root,'bridge_experiment','sloi_context_bridge.json'),'utf8'));
const sky = JSON.parse(fs.readFileSync(path.join(root,'bridge_experiment','context_scenarios_sky.json'),'utf8'));
const totalCandidates = t3.length + t4.length + 10;
const test3Cases = [
  {id:'T3-ICE', heard:'sloi', sensors:['frozen_surface_visual','temperature_at_or_below_freezing'], expected:'SLOI_FROZEN_WATER'},
  {id:'T3-FOOD', heard:'sloi', sensors:['food_or_kitchen_domain','meat_or_fat_object_evidence'], expected:'SLOI_PRESERVED_FOOD'},
  {id:'T3-AMB', heard:'sloi', sensors:['winter_context_only'], expected:'ABSTAIN'},
];
const route = c => {
  const scores=bridge.candidate_senses.map(s=>({id:s.sense_id, hit:s.required_context.filter(x=>c.sensors.includes(x)).length}));
  scores.sort((a,b)=>b.hit-a.hit);
  return scores[0].hit===0 || (scores[1] && scores[0].hit===scores[1].hit) ? 'ABSTAIN' : scores[0].id;
};
const routed=test3Cases.map(c=>({...c,predicted:route(c)}));
const connectedCandidates = {SLOI_FROZEN_WATER:1+1+4,SLOI_PRESERVED_FOOD:1+1+1,ABSTAIN:2};
const test3={name:'final_T5_T3_T4_connection', inputs:{t3_records:t3.length,t4_records:t4.length,t5_triads:10,controlled_sky_scenarios:sky.length}, baseline_candidate_space:totalCandidates, cases:routed.map(x=>({...x,candidates_after:connectedCandidates[x.predicted]})), accuracy:routed.filter(x=>x.expected===x.predicted).length/routed.length, mean_candidates_after:routed.reduce((a,x)=>a+connectedCandidates[x.predicted],0)/routed.length, note:'Deterministic routing sanity check; not a trained-model or energy result.'};
const result={experiment:'CIaaS_T5_10_10_10_v1',run_at:new Date().toISOString(),method:'local lexical nearest-neighbor smoke test',arms:armResults,test3,limitations:['30 records are provisional research comparisons, not cleared training records','No GPU training or CodeCarbon measurement in this local smoke test','Sky scenarios are controlled stimuli']};
fs.mkdirSync(path.join(root,'results'),{recursive:true});
fs.writeFileSync(path.join(root,'results','t5_experiment_local_v1.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({arms:armResults.map(({arm,accuracy,elapsed_ms})=>({arm,accuracy,elapsed_ms})),test3:{accuracy:test3.accuracy,baseline_candidate_space:test3.baseline_candidate_space,mean_candidates_after:test3.mean_candidates_after}},null,2));
