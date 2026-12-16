import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const manifest=read('data/t5_matched_v2_manifest.json');
const local=read('results/t5_experiment_local_v1.json');
const human=read('bridge_experiment/human_sequence_results.json');
const triad=read('bridge_experiment/sky_to_life_triad_ro_ch_us.json');
const lines=fs.readFileSync(path.join(root,'results','t5_gpu_v2_10seeds.csv'),'utf8').trim().split(/\r?\n/);
const head=lines[0].split(',');
const gpu=lines.slice(1).map(line=>Object.fromEntries(line.split(',').map((v,i)=>[head[i],v])));
const rows=arm=>gpu.filter(x=>x.arm===arm);
const mean=(arm,key)=>rows(arm).reduce((sum,x)=>sum+Number(x[key]),0)/rows(arm).length;
const stats=Object.fromEntries(['baseline','ciaas','scrambled'].map(arm=>[arm,{
  mean_test_loss:mean(arm,'test_loss'),
  mean_energy_wh:mean(arm,'energy_wh_total')
}]));

const tests=[
  {id:'T5-TEST1',name:'Matched Star Map 10-10-10 integrity',pass:manifest.records===30&&manifest.cultures.RO===10&&manifest.cultures.CN===10&&manifest.cultures.US===10&&manifest.unchanged_evidence&&manifest.all_records_identical_token_multiset,metrics:{records:manifest.records,cultures:manifest.cultures,unchanged_evidence:manifest.unchanged_evidence,identical_token_multiset:manifest.all_records_identical_token_multiset}},
  {id:'T5-TEST2',name:'GPU matched-representation semantic efficiency',pass:stats.ciaas.mean_test_loss<=stats.baseline.mean_test_loss&&stats.ciaas.mean_energy_wh<stats.baseline.mean_energy_wh,metrics:{seeds:10,trainings:30,...stats}},
  {id:'T5-TEST3',name:'T5 to T3 to T4 contextual routing',pass:local.test3.accuracy===1&&local.test3.mean_candidates_after<local.test3.baseline_candidate_space,metrics:{accuracy:local.test3.accuracy,candidates_before:local.test3.baseline_candidate_space,mean_candidates_after:local.test3.mean_candidates_after}},
  {id:'T5-TEST4',name:'Human Survival Sequence and sky-to-life triad',pass:human.accuracy===1&&human.full_sequence_stability===1&&triad.status==='bounded_functional_triad',metrics:{ablation_accuracy:human.accuracy,full_sequence_stability:human.full_sequence_stability,mean_search_reduction:human.mean_reduction,triad:triad.title}}
];
const report={experiment:'CIaaS T5 FOUR-TEST GATE v2',dataset:'matched_v2',run_at:new Date().toISOString(),tests,passed:tests.filter(x=>x.pass).length,failed:tests.filter(x=>!x.pass).length,overall_pass:tests.every(x=>x.pass),decision:'Dataset correction validated and the requested ten-seed experiment completed. The GPU joint quality-energy gate remains failed. Continue with a preregistered search-space benchmark using frozen holdout scenarios.'};
fs.writeFileSync(path.join(root,'results','t5_four_test_gate_v2.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
