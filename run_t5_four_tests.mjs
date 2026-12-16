import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const jsonl=p=>fs.readFileSync(path.join(root,p),'utf8').trim().split(/\r?\n/).map(JSON.parse);

execFileSync(process.execPath,[path.join(root,'build_t5_dataset.mjs')],{stdio:'ignore'});
execFileSync(process.execPath,[path.join(root,'run_t5_experiment.mjs')],{stdio:'ignore'});
execFileSync(process.execPath,[path.join(root,'bridge_experiment','run_human_sequence_ablation.mjs')],{stdio:'ignore'});

const manifest=read('data/t5_star_maps_30_v1_manifest.json');
const local=read('results/t5_experiment_local_v1.json');
const human=read('bridge_experiment/human_sequence_results.json');
const triad=read('bridge_experiment/sky_to_life_triad_ro_ch_us.json');
const csv=fs.readFileSync(path.join(root,'results','t5_gpu_pilot_3seeds.csv'),'utf8').trim().split(/\r?\n/);
const head=csv[0].split(',');
const gpu=csv.slice(1).map(line=>Object.fromEntries(line.split(',').map((v,i)=>[head[i],v])));
const mean=(arm,key)=>gpu.filter(x=>x.arm===arm).reduce((a,x)=>a+Number(x[key]),0)/3;
const ciaasLoss=mean('ciaas','test_loss'), scrambledLoss=mean('scrambled','test_loss');
const ciaasWh=mean('ciaas','energy_wh_total'), scrambledWh=mean('scrambled','energy_wh_total');

const tests=[
  {id:'T5-TEST1',name:'Star Map 10-10-10 integrity',pass:manifest.records===30&&manifest.cultures.RO===10&&manifest.cultures.CN===10&&manifest.cultures.US===10&&manifest.commercial_training_eligible===0,metrics:{records:manifest.records,cultures:manifest.cultures,splits:manifest.splits}},
  {id:'T5-TEST2',name:'GPU semantic efficiency',pass:ciaasLoss<=scrambledLoss&&ciaasWh<scrambledWh,metrics:{seeds:3,ciaas_mean_test_loss:ciaasLoss,scrambled_mean_test_loss:scrambledLoss,ciaas_mean_wh:ciaasWh,scrambled_mean_wh:scrambledWh},stop_rule:'Do not run 10 seeds while joint quality-energy criterion fails.'},
  {id:'T5-TEST3',name:'T5 to T3 to T4 contextual routing',pass:local.test3.accuracy===1&&local.test3.mean_candidates_after<local.test3.baseline_candidate_space,metrics:{accuracy:local.test3.accuracy,candidates_before:local.test3.baseline_candidate_space,mean_candidates_after:local.test3.mean_candidates_after}},
  {id:'T5-TEST4',name:'Human Survival Sequence and sky-to-life triad',pass:human.accuracy===1&&human.full_sequence_stability===1&&triad.status==='bounded_functional_triad',metrics:{ablation_accuracy:human.accuracy,full_sequence_stability:human.full_sequence_stability,mean_search_reduction:human.mean_reduction,triad:triad.title}}
];
const report={experiment:'CIaaS T5 FOUR-TEST GATE v1',run_at:new Date().toISOString(),tests,passed:tests.filter(x=>x.pass).length,failed:tests.filter(x=>!x.pass).length,overall_pass:tests.every(x=>x.pass),next_action:'Redesign Test 2 representations with matched syntax and prediction target; freeze Tests 1, 3 and 4.'};
fs.writeFileSync(path.join(root,'results','t5_four_test_gate_v1.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
