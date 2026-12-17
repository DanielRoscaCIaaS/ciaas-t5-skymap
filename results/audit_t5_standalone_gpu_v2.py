"""Audit stored CIaaS T5 Standalone GPU V2 artifacts. No experiment or GPU imports."""
import csv, io, json, math, sys, re, hashlib, random, zipfile, subprocess
from pathlib import Path
from statistics import mean
P='74d362759051238f634a7ff9db5da3eb8210c640'
def sha(b): return hashlib.sha256(b).hexdigest()
archive=Path(sys.argv[1])
repo=sys.argv[2]
def tracked(p): return subprocess.check_output(['git','-C',repo,'show',P+':'+p])
data=tracked('bridge_experiment/v7/synthetic_100.json')
runner=tracked('bridge_experiment/standalone/run_gpu_season_v2.py')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(set(z.namelist()))==len(z.namelist())==43
    content={n:z.read(n) for n in z.namelist()}
    if len(sys.argv)>3:
        with zipfile.ZipFile(sys.argv[3]) as outer:
            assert outer.testzip() is None
            assert set(outer.namelist())=={'standalone_gpu_v2_results.zip'}|{'standalone_gpu_v2_results/'+x for x in content}
            assert outer.read('standalone_gpu_v2_results.zip')==archive.read_bytes()
            assert all(outer.read('standalone_gpu_v2_results/'+n)==b for n,b in content.items())
assert not any(re.search(rb'github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|BEGIN [A-Z ]*PRIVATE KEY|eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|/home/',b) for b in content.values())
m,s,c=[json.loads(content[x+'.json']) for x in ('manifest','summary','checkpoint')]
assert m==s['manifest'] and c['completed']==c['total']==40
assert sha(data)==m['data_sha256'] and sha(runner)==m['runner_sha256']
assert m['protocol_revision']=='v2_duration_only' and m['gpu']=='Tesla T4' and m['visible_gpu_count']==1
assert all(m[k] is False for k in ('T3_used','T4_used','independent_validation'))
seeds=(42,137,314,2025,8675309,73,2718,4096,65537,104729)
arms=('flat','sky_prior','random_matched','no_sky')
assert tuple(m['seeds'])==seeds and tuple(m['arms'])==arms
assert m['calibration_target_fastest_seconds']==15 and set(m['warmup_4000_seconds_by_arm'])==set(arms)
assert m['repetitions']==max(4000, math.ceil(15*4000/min(m['warmup_4000_seconds_by_arm'].values())))
labels=('other','unknown','winter')
gold={'north_winter':'winter','south_winter':'winter','north_other':'other','south_other':'other','missing_sky':'unknown'}
cases={x['id']:x for x in json.loads(data)['cases'] if x['family'] in gold}
assert len(cases)==m['distinct_cases']==50
pairs={(a,t) for a in arms for t in seeds}
assert set(content)=={'summary.json','checkpoint.json','manifest.json'}|{f'{a}-{t}.csv' for a,t in pairs}
assert c['energy']==s['energy'] and len(c['energy'])==40
expected_order=[]
for t in seeds:
    shuffled=list(arms); random.Random(t).shuffle(shuffled); expected_order.extend((a,t) for a in shuffled)
assert [(r['arm'],r['seed']) for r in c['energy']]==expected_order
energy={}
csv_ids=set()
def close(x,y): return math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-12)
for e in c['energy']:
    a,t=e['arm'],e['seed']
    raw=list(csv.DictReader(io.StringIO(content[f'{a}-{t}.csv'].decode())))
    assert len(raw)==1
    r=raw[0]
    assert r['run_id'] not in csv_ids
    csv_ids.add(r['run_id'])
    assert r['codecarbon_version']=='3.1.0' and r['gpu_count']=='1' and 'Tesla T4' in r['gpu_model']
    assert all(close(e[k], float(r[col])*scale) for k,col,scale in [('gpu_wh','gpu_energy',1000),('total_estimated_wh','energy_consumed',1000),('co2_kg','emissions',1)])
    assert all(math.isfinite(e[k]) and e[k]>0 for k in ('gpu_wh','total_estimated_wh','elapsed_seconds'))
    assert e['total_estimated_wh']>=e['gpu_wh'] and close(float(r['energy_consumed']),sum(float(r[x+'_energy']) for x in ('gpu','cpu','ram')))
    assert e['ranking_evaluations']==m['repetitions']*50 and e['short_interval']==(e['elapsed_seconds']<10)
    energy[a,t]=e
assert set(energy)==pairs
rows=c['rows']
assert len(rows)==len({(r['arm'],r['seed'],r['case']) for r in rows})==2000
assert {(r['arm'],r['seed'],r['case']) for r in rows}=={(a,t,i) for a,t in pairs for i in cases}
for r in rows:
    a,t,i=r['arm'],r['seed'],r['case']; case=cases[i]; sky=case['sky']; g=gold[case['family']]
    pred='unknown'
    if a!='no_sky' and sky is not None and abs(sky['latitude_deg'])>=23.44:
        lat,lon=sky['latitude_deg'],sky['solar_longitude_deg']
        pred='winter' if ((lat>0 and 270<=lon<360) or (lat<0 and 90<=lon<180)) else 'other'
    eligible=[pred] if a=='sky_prior' else [random.Random(f'{t}:V7_season:{i}').choice(('winter','other','unknown'))] if a=='random_matched' else labels
    ordered=sorted(eligible,key=lambda x:x!=pred)
    rank=ordered.index(g)+1 if g in ordered else None
    assert (r['predicted'],r['gold'],r['rank'],r['top1'],r['retention'],r['candidates'])==(ordered[0],g,rank,int(rank==1),int(rank is not None),len(eligible))
    assert close(r['mrr'],1/rank if rank else 0)
quality={a:{k:mean(r[k] for r in rows if r['arm']==a) for k in ('top1','mrr','retention','candidates')} for a in arms}
assert quality==s['quality']
reductions={}
for k in ('gpu_wh','total_estimated_wh','elapsed_seconds'):
    vals=[1-energy['sky_prior',t][k]/energy['flat',t][k] for t in seeds]
    rng=random.Random(3107)
    bs=sorted(mean(rng.choices(vals,k=len(seeds))) for _ in range(10000))
    reductions[k]={'mean':mean(vals),'bootstrap95':[bs[249],bs[9749]],'pairs':vals}
    assert reductions[k]==s['paired_reductions'][k]
short=sum(e['elapsed_seconds']<10 for e in energy.values())
passed=short==0 and reductions['gpu_wh']['bootstrap95'][0]>0
assert s['short_interval_count']==short and s['energy_gate']==passed and s['validation_gate'] is None
report=dict(kaggle_version=2,kaggle_run_id=383979628,source_commit=P,archive_bytes=archive.stat().st_size,archive_sha256=sha(archive.read_bytes()),member_sha256={k:sha(v) for k,v in sorted(content.items())},outer_sha256=sha(Path(sys.argv[3]).read_bytes()) if len(sys.argv)>3 else None,manifest=m,energy_csv_verified=len(energy),rankings_verified=len(rows),short_interval_count=short,energy_gate=passed,validation_gate=None,quality=quality,paired_reductions=reductions,mean_by_arm={a:{k:mean(energy[a,t][k] for t in seeds) for k in reductions} for a in arms},elapsed_min_by_arm={a:min(energy[a,t]['elapsed_seconds'] for t in seeds) for a in arms},candidate_reduction=1-quality['sky_prior']['candidates']/quality['flat']['candidates'],limitations=s['limitations'])
print(json.dumps(report,indent=2))
