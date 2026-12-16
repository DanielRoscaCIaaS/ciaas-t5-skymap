import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const spec=JSON.parse(fs.readFileSync(path.join(root,'human_survival_sequence.json'),'utf8'));

function route(x){
  const food=x.vessel&&x.meat&&x.fat;
  if(x.heard_sloi&&food&&(x.sky||x.winter||x.ice)) return {label:'winter_fat_sealing',candidates:1};
  if(x.heard_sloi&&food) return {label:'fat_sealing_nonseasonal',candidates:1};
  if((x.meat||x.fat||x.vessel)&&food===false) return {label:'preservation_family',candidates:8};
  if(!x.heard_sloi&&food) return {label:'preservation_family',candidates:8};
  return {label:'ambiguous',candidates:28};
}
function cascade(x){
  const stages=[{constraint:'open_search',candidates:54}];
  if(x.sky) stages.push({constraint:'T5_sky_cycle',candidates:34});
  if(x.winter||x.ice) stages.push({constraint:'T5_winter_environment',candidates:20});
  if(x.heard_sloi) stages.push({constraint:'T3_lexical_senses',candidates:8});
  const out=route(x); stages.push({constraint:'T4_process_route',candidates:out.candidates});
  return {prediction:out.label,stages,reduction:1-out.candidates/54};
}
const cases=spec.paraphrase_cases.map(x=>({...x,...cascade(x)}));
const full=cases.filter(x=>x.sky&&x.winter&&x.heard_sloi&&x.vessel&&x.meat&&x.fat);
const result={test_id:spec.test_id,status:'deterministic_sequence_ablation',cases,accuracy:cases.filter(x=>x.prediction===x.expected).length/cases.length,full_sequence_stability:full.filter(x=>x.prediction==='winter_fat_sealing').length/Math.max(1,full.length),t5_context_delta:{with_environment:'winter_fat_sealing',without_environment:'fat_sealing_nonseasonal'},mean_reduction:cases.reduce((a,x)=>a+x.reduction,0)/cases.length,limitations:['Rules encode the proposed human sequence; this test validates consistency, not learned causality.','Candidate counts are graph-search proxies, not physical energy.','Independent field scenarios are still required.']};
fs.writeFileSync(path.join(root,'human_sequence_results.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({test_id:result.test_id,accuracy:result.accuracy,full_sequence_stability:result.full_sequence_stability,mean_reduction:result.mean_reduction},null,2));
