"""Fail closed on stale evidence, mismatched dimensions or missing probes."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
def data(name):return json.loads((here/(name+'.json')).read_text())
def check(ok,*error):
    if not ok:raise RuntimeError(error)
def near(a,b):
    check(abs(a-b)<=0.1,a,b)
source='46e32f1bc93c7104065fd005781ef2bae75a9efd734d748954eb7ffcdb2180bf'
step=hashlib.sha256((here.parent/'skeleton.step').read_bytes()).hexdigest()
c,f,p,m,r=[data(name) for name in ('comparison','faces','probes','motion','removal')]
check(c['source_hash']==p['source']==f['source']==m['sha256']==r['source_hash']==source,'source')
check(c['skeleton_hash']==p['skeleton']==f['skeleton']==step,'STEP')
check(len(c['rows'])==148 and all(v['status']=='PASS' for v in c['rows'].values()),'reference')
check(len(f['rows'])==33,'face coverage')
ff=[z for row in f['rows'].values() for z in row.values()]
check(sum(n for n,d in ff)==3859 and max(d for n,d in ff)<=.1,'faces')
g=p['gauge_in_printed_host_mm3']
check(len(g)==96 and all(v==0 for v in g.values()),'intersecting gauge')
for a,b in zip(c['details']['cap_z_max'],[95.333,98.565,95.345],strict=True):near(a,b)
for a,b in zip(p['W03_lip_widths_mm'],[6.878,6.838],strict=True):near(a,b)
for k,v in {'C09 vs G01':8.7757,'C04 vs H11':10.1,'C10 vs C05':.5,'C12 vs E02':1.8271,'C09 vs C12':4.1231,'C09 vs C13':4.1231,'C11 vs C12':3,'C11 vs C13':3,'C07 vs C12':.9}.items():near(p['physical_gaps_mm'][k],v)
check(p['physical_gaps_mm']['C04 vs H11']>=10,'heat rule')
check(c['rows']['OD-G10']['step'][1]-36.9>=95,'cup margin')
check([row[0] for row in m['rows']]==[*range(-55,11,5),11,12],'rotation coverage')
for row in m['rows'][:-2]:
    check(min(row[-2:])>=2,'closest rotation gap',row)
    for a,b in zip(row[1:7],c['details']['motion_samples'][str(row[0])]['manifest'],strict=True):near(a,b)
for row,expected in zip(m['rows'][-3:],[2.511,.796,0],strict=True):near(row[-2],expected)
check([row[0] for row in r['samples']]==list(range(0,151,5)),'removal coverage')
check(all(gap>0 and not inside for advance,gap,inside in r['samples']),'removal')
near(min(row[1] for row in r['samples']),11.689)
print('PASS: reference agreement, sampled gaps and host probes. Controls and leak segregation remain unresolved.')
