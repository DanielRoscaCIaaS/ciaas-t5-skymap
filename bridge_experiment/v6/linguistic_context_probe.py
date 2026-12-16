#!/usr/bin/env python3
"""Exploratory rule-based language layer on known synthetic C01-C20.
No model download, gold input, or GPU/energy claim. T5 supplies a separate
seasonal prior only for food retrieval; the solstice proxy is not a
general-purpose season classifier. Rules were written after seeing C cases.
"""
import json, re, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FOOD=r"\b(?:vas(?:ul)?|servește|mâncarea|rețeta|cămară|preparatul|aliment(?:ul)?|carne)\b"
TERRAIN=r"\b(?:drum|potecă|gheaț[ăa]|alunecă|râu|evită)\b"
UNCERTAIN=r"\b(?:nu știu|nu este clar|nu e clar|care sloi)\b"
NEGATIVE=r"\b(?:nu|nici)\b"

def linguistic_route(text):
    text=text.casefold()
    if re.search(UNCERTAIN,text): return "acquire_context"
    # Conservative clause scope: a contrastive negative clause is excluded;
    # unsupported negation elsewhere is not treated as affirmative evidence.
    clauses=re.split(r"[,;]",text)
    positive=[c for c in clauses if not re.search(NEGATIVE,c)]
    if not positive: return "acquire_context"
    food=any(re.search(FOOD,c) for c in positive)
    terrain=any(re.search(TERRAIN,c) for c in positive)
    if food==terrain:return "acquire_context"
    return "retrieve_p8_food" if food else "terrain_hazard"

def predict(o,sky):
    action=linguistic_route(o["utterance_cue"])
    if action!="retrieve_p8_food":return action
    if not sky:return action+"_unknown"
    lon=o["sky_observation"]["solar_ecliptic_longitude_deg"]
    return action+("_winter" if 255<=lon<=285 else "_other")

def target(o):
    a=o["target_action"]
    return a+"_"+o["season_label_for_evaluation_only"] if a=="retrieve_p8_food" else a

def coarse(a):return "retrieve_p8_food" if a.startswith("retrieve_p8_food") else a

def main():
    cases=json.loads((ROOT/"context_scenarios_sky.json").read_text())["cases"]
    rows=[]
    for o in cases:
        for use in (False,True):
            pred=predict(o,use); gold=target(o)
            rows.append(dict(case=o["id"],sky_enabled=use,expected=gold,predicted=pred,
                top1=int(pred==gold),coarse_top1=int(coarse(pred)==coarse(gold))))
    # Specification-derived unit tests, not independent samples.
    checks=[
        ("mută sloiul din vas, nu gheața","retrieve_p8_food"),
        ("evită sloiul de pe drum","terrain_hazard"),
        ("nu știu care sloi","acquire_context"),
        ("vasul și gheața","acquire_context"),
        ("nu vasul","acquire_context"),
        ("gheața, nu vasul","terrain_hazard"),
        ("vasul, nu gheața","retrieve_p8_food"),
        ("sloi","acquire_context")]
    for utterance,expected in checks:assert linguistic_route(utterance)==expected
    summary={str(use):{k:statistics.mean(r[k] for r in rows if r["sky_enabled"]==use)
                     for k in ("top1","coarse_top1")} for use in (False,True)}
    report=dict(test_id="T5-LINGUISTIC-CONTEXT-PROBE-v6",status="POST_HOC_SYNTHETIC_DIAGNOSTIC",
      independent_evaluation=False,gpu_energy_wh=None,distinct_cases=len(cases),summary=summary,
      unit_checks=len(checks),rows=rows,
      limitations=["Known cases used to design lexicon and rules.",
       "No-sky baseline abstains on season subtype by design; contrast is a functional check, not evidence of incremental performance.",
       "Solstice-window proxy is not a general winter classifier.",
       "No 54-candidate ranking, size-matched control or measured energy.",
       "Cultural StarMap triads are not directly evaluated."])
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
