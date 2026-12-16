import fs from 'node:fs';
import path from 'node:path';

const root = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(.:)/, '$1'));
const triads = JSON.parse(fs.readFileSync(path.join(root, 'triads.json'), 'utf8'));
const out = path.join(root, 'data');
fs.mkdirSync(out, { recursive: true });

const cultureDefs = [
  ['ro', 'RO', 'Romanian'],
  ['cn', 'CN', 'Chinese'],
  ['us', 'US', 'US Indigenous'],
];
const primitives = ['P1_REPETITION','P2_CYCLE','P4_SPATIAL_CONSTRAINT','P5_FIGURATIVE_ABSTRACTION','P6_TRANSITION'];
const splits = ['train','train','train','train','train','train','train','eval','eval','test'];
const rows = [];

for (let i = 0; i < triads.length; i++) {
  const t = triads[i];
  for (const [key, code, label] of cultureDefs) {
    const c = t[key];
    const record = {
      record_id: `${t.triad_id}-${code}`,
      triad_id: t.triad_id,
      map: 'sky_calendar_spatial',
      culture: code,
      culture_label: label,
      community: c.community,
      configuration: t.configuration,
      cultural_name: c.name,
      original_name: c.original_name ?? null,
      stellar_ids: c.stellar_ids ?? [],
      split: splits[i],
      documentary_status: t.documentary_status,
      geometric_status: t.geometric_status,
      evidence_status: c.status,
      claim_boundary: 'research_comparison_not_cultural_identity',
      training_eligible: false,
    };
    const flat = `SKY MAP RECORD. Culture: ${label}. Community: ${c.community}. Configuration: ${t.configuration}. Cultural name: ${c.name}${c.original_name ? ` (${c.original_name})` : ''}. Evidence status: ${c.status}. This is a research comparison, not a claim of cultural identity.`;
    const semantic = `CIaaS SKY GRAMMAR. P5 figurative abstraction maps the observed ${t.configuration} configuration to the cultural name ${c.name} in ${c.community}. P2 cycle links repeatable seasonal visibility to calendar context. P4 spatial constraint preserves location and geometry. P1 repetition and P6 transition encode recurrence and seasonal state change. Culture: ${label}. Evidence status: ${c.status}. Projection is not cultural identity.`;
    const shift = (i * 2 + cultureDefs.findIndex(x => x[0] === key) + 1) % primitives.length;
    const scrambled = [...primitives.slice(shift), ...primitives.slice(0, shift)];
    rows.push({ ...record, baseline_text: flat, ciaas_text: semantic, scrambled_text: `SCRAMBLED SKY GRAMMAR. ${scrambled.join(' -> ')}. Culture: ${label}. Configuration: ${t.configuration}. Cultural name: ${c.name}. The primitive order is deliberately decorrelated from the semantic rule.` });
  }
}

const arms = {
  baseline: rows.map(({baseline_text, ciaas_text, scrambled_text, ...r}) => ({...r, representation:'baseline_flat', text:baseline_text})),
  ciaas: rows.map(({baseline_text, ciaas_text, scrambled_text, ...r}) => ({...r, representation:'ciaas_semantic', text:ciaas_text})),
  scrambled: rows.map(({baseline_text, ciaas_text, scrambled_text, ...r}) => ({...r, representation:'ciaas_scrambled_control', text:scrambled_text})),
};
for (const [arm, data] of Object.entries(arms)) {
  fs.writeFileSync(path.join(out, `t5_star_maps_${arm}_30_v1.jsonl`), data.map(x => JSON.stringify(x)).join('\n') + '\n');
}
const card = {version:'1.0', generated_at:new Date().toISOString(), records:rows.length, cultures:{RO:10,CN:10,US:10}, splits:{train:21,eval:6,test:3}, rights_assumption:'T4-compatible internal provisional research use; no commercial training permission inferred', commercial_training_eligible:0, cultural_equivalence_claimed:false};
fs.writeFileSync(path.join(out, 't5_star_maps_30_v1_manifest.json'), JSON.stringify(card, null, 2) + '\n');
console.log(JSON.stringify(card, null, 2));
