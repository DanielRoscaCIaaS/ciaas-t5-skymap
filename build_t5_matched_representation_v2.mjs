import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const base=fs.readFileSync(path.join(root,'data','t5_star_maps_baseline_30_v1.jsonl'),'utf8').trim().split(/\r?\n/).map(JSON.parse);
const P=['P1','P2','P4','P5','P6'];
const routes={
  'Orion belt':['P1','P4','P5','P2','P6'], 'Pleiades':['P5','P1','P2','P4','P6'],
  'Big Dipper':['P5','P4','P2','P1','P6'], 'Corona Borealis':['P5','P1','P4','P2','P6'],
  'Hyades':['P5','P2','P1','P4','P6'], 'Delphinus':['P4','P5','P2','P1','P6'],
  'Scorpius core or tail':['P5','P6','P4','P2','P1'], 'Cygnus cross':['P4','P5','P1','P2','P6'],
  'Cancer / Beehive region':['P4','P2','P5','P1','P6'], 'Auriga wagon/chariot region':['P6','P5','P4','P2','P1']
};
function rotate(xs,n){return xs.slice(n).concat(xs.slice(0,n));}
function text(r,route){
  const original=r.original_name??'NONE';
  return `MAP T5. CULTURE ${r.culture}. COMMUNITY ${r.community}. CONFIGURATION ${r.configuration}. NAME ${r.cultural_name}. ORIGINAL ${original}. PRIMITIVES ${P.join(' ')}. ROUTE ${route.join(' ')} END. BOUNDARY RESEARCH COMPARISON NOT IDENTITY.`;
}
const arms={baseline:[],ciaas:[],scrambled:[]};
for(const r of base){
  const common={...r,representation_version:'matched_v2'}; delete common.text; delete common.representation;
  const semantic=routes[r.configuration];
  const shift=([...r.record_id].reduce((a,c)=>a+c.charCodeAt(0),0)%4)+1;
  arms.baseline.push({...common,representation:'matched_flat_order',text:text(r,P)});
  arms.ciaas.push({...common,representation:'matched_semantic_order',text:text(r,semantic)});
  arms.scrambled.push({...common,representation:'matched_scrambled_order',text:text(r,rotate(semantic,shift))});
}
for(const [arm,rows] of Object.entries(arms)) fs.writeFileSync(path.join(root,'data',`t5_star_maps_${arm}_30_v2.jsonl`),rows.map(JSON.stringify).join('\n')+'\n');
const tokenAudit=base.map((r,i)=>({record_id:r.record_id,baseline_whitespace_tokens:arms.baseline[i].text.split(/\s+/).length,ciaas_whitespace_tokens:arms.ciaas[i].text.split(/\s+/).length,scrambled_whitespace_tokens:arms.scrambled[i].text.split(/\s+/).length,identical_token_multiset:[arms.baseline[i],arms.ciaas[i],arms.scrambled[i]].map(x=>x.text.split(/\s+/).sort().join('|')).every((x,_,a)=>x===a[0])}));
const manifest={version:'matched_v2',records:30,cultures:{RO:10,CN:10,US:10},frozen_parent:'t5_star_maps_30_v1',changed_fields:['representation','text','representation_version'],unchanged_evidence:true,all_records_identical_token_multiset:tokenAudit.every(x=>x.identical_token_multiset),audit:tokenAudit};
fs.writeFileSync(path.join(root,'data','t5_matched_v2_manifest.json'),JSON.stringify(manifest,null,2)+'\n');
console.log(JSON.stringify({version:manifest.version,records:manifest.records,all_records_identical_token_multiset:manifest.all_records_identical_token_multiset},null,2));
