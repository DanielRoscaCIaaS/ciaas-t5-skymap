"""Generate a prospective synthetic stress fixture, NOT independent annotations."""
import json
from pathlib import Path
ROOT=Path(__file__).parent
# Catalogue of newly defined operational routes, not the historical 30 sky records.
rows=[
("food_winter","food","preserve","winter","Conservare carne sub grăsime, în vas, procedură sezon rece"),
("food_other","food","preserve","other","Conservare carne sub grăsime, în vas, în afara sezonului rece"),
("food_unspecified","food","preserve","unknown","Conservare carne sub grăsime, în vas, sezon neconfirmat"),
("food_serve","food","serve",None,"Servire mâncare gata preparată din vas"),
("terrain_avoid","terrain","avoid",None,"Evitare obstacol gheață pe drum, ocolire alunecare"),
("clarify","clarify","clarify",None,"Solicitare clarificare obiect, context sau sens ambiguu"),
]
extra={
"food":[("dry","Uscare plante, fructe"),("smoke","Afumare carne"),("salt","Sărare pește"),("ferment","Fermentare varză"),("freeze","Congelare alimente"),("cool","Răcire rapidă"),("heat","Încălzire mâncare"),("boil","Fierbere supă"),("bake","Coacere pâine"),("mill","Măcinare cereale"),("oil","Conservare în ulei vegetal"),("pickle","Murare legume"),("can","Sterilizare conserve"),("inspect","Inspecție integritate vas"),("transport","Transport hrană"),("portion","Porționare carne")],
"terrain":[("survey","Cartografiere traseu"),("cross","Traversare râu"),("clear","Degajare drum"),("climb","Urcare pantă"),("measure","Măsurare adâncime apă"),("locate","Localizare rută"),("mark","Marcare traseu"),("shelter","Identificare adăpost"),("repair","Reparație potecă"),("wait","Așteptare vizibilitate")],
"sky":[("orient","Orientare după stele"),("daylight","Estimare durată lumină"),("sunrise","Observare răsărit"),("moon","Estimare fază lunară"),("position","Poziție solară"),("align","Aliniere instrument"),("cloud","Estimare nebulozitate"),("catalogue","Identificare constelație"),("record","Înregistrare observație"),("calendar","Estimare calendar")],
"language":[("translate","Traducere termen"),("define","Definiție lexicală"),("synonym","Sinonim"),("transcribe","Transcriere"),("compare","Comparație dialectală"),("pronounce","Pronunție")],
"other":[("battery","Încărcare baterie"),("water","Colectare apă"),("fuel","Alocare combustibil"),("signal","Transmitere semnal"),("inventory","Inventar resurse"),("trade","Schimb produse")]
}
for fam, entries in extra.items():
    for intent,desc in entries: rows.append((fam+"_"+intent,fam,intent,None,desc))
assert len(rows)==54
catalogue=[dict(id=i,family=f,intent=a,season=s,text=t) for i,f,a,s,t in rows]
# Ten scenario clusters; explicit expectation specified before first evaluation.
food_phrases=[
"Conservă carnea în vas sub untură.","Pune carnea la păstrare sub grăsime.",
"Acoperă bucățile de carne cu untură pentru conservare.","Vreau carne păstrată în vas, sigilată cu grăsime.",
"Păstrează preparatul de carne sub untură, nu gheața.","Depozitează carnea în vas cu strat de grăsime.",
"Conservăm carnea cu grăsime topită.","Cum păstrăm carnea în recipient sub untură?",
"Aplică păstrarea cărnii cu un strat gras.","Nu congela; conservă carnea sub grăsime."]
groups=[
("north_winter","food_winter",food_phrases,46,300),
("north_other","food_other",food_phrases,46,120),
("south_winter","food_winter",food_phrases,-35,120),
("south_other","food_other",food_phrases,-35,300),
("missing_sky","food_unspecified",food_phrases,None,None),
("terrain","terrain_avoid",["Ocolește gheața de pe drum.","Evită sloiul din potecă.","Nu traversa porțiunea alunecoasă.","Ferește-te de obstacolul de pe traseu.","Drumul este înghețat, caută ocolire.","Sloiul blochează ruta; evită-l.","Nu muta vasul, ocolește gheața.","Atenție, alunecă pe drum.","Evită blocul de gheață de pe traseu.","Nu călca pe gheața din față."],46,280),
("serve","food_serve",["Servește mâncarea din vas.","Adu la masă preparatul.","Dă-mi o porție pentru masă.","Servește carnea, nu gheața.","Scoate porția gata preparată.","Vreau să mănânc conținutul vasului.","Pune preparatul în farfurie.","Adu mâncarea pentru servire.","Împarte preparatul la masă.","Servește porția rece."],46,300),
("ambiguous","clarify",["Sloi.","Ce fel de sloi?","Nu știu care sloi.","Mută-l de acolo.","E cel de ieri?","Nu este clar ce obiect.","Nu e clar dacă e carne sau gheață.","Sloiul acela.","Care dintre ele?","Precizează la ce se referă cuvântul."],46,270),
("contradiction","clarify",["Conservă carnea și evită gheața, ambele.","Servește mâncarea și ocolește obstacolul.","Nu știu dacă trebuie conservată carnea sau evitată gheața.","Vasul sau drumul?","Fie păstrezi carnea, fie ocolești gheața; nu știu.","Nu conserva carnea.","Nu servi mâncarea.","Nu ocoli gheața.","Ce alegem: servire ori evitare?","Conservă și servește, dar nu e clar care."],-35,115),
("negated_food","terrain_avoid",["Evită gheața, nu conserva carnea.","Ocolește drumul înghețat, nu servi mâncarea.","Ferește-te de gheață, nu umbla la vas.","Nu carnea; evită sloiul.","Ocolește obstacolul, nu prepara hrana.","Nu servi porția; evită gheața de pe drum.","Evită alunecarea, nu te ocupa de carne.","Ocolește porțiunea înghețată, nu vasul.","Nu conserva; ocolește obstacolul de pe traseu.","Nu mâncarea, ci gheața de pe potecă trebuie evitată."],46,290),
]
cases=[]
for group,gold,texts,lat,lon in groups:
    for j,t in enumerate(texts):
        cases.append(dict(id=f"{group}-{j+1:02d}",family=group,utterance=t,
            sky=None if lat is None else {"latitude_deg":lat,"solar_longitude_deg":lon+j*.25},
            gold_id=gold,season_relevant=group in {"north_winter","north_other","south_winter","south_other"},
            provenance="internally authored synthetic fixture"))
assert len(cases)==100
for name,data in [("catalogue.json",catalogue),("synthetic_100.json",{"status":"synthetic_not_independent", "cases":cases})]:
    (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
