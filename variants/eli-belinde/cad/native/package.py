"""Consolidate the disconnected study from the exported STEP and dry audit."""
from pathlib import Path
from collections import Counter
import csv,hashlib
root=Path(__file__).resolve().parents[2]
def rows(file):
    with (root/file).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def index(file,key='id'):
    data=rows(file)
    assert len({row[key] for row in data})==len(data)
    return {row[key]:row for row in data}
def write(file,data):
    with (root/file).open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
for name in ['service','routed']:
    digest=(root/f'validation/{name}_sha256.txt').read_text().strip().split()[0]
    assert hashlib.sha256((root/f'cad/assembly/Eli_Belinde_{name}.step').read_bytes()).hexdigest()==digest
bom=index('bom/service_occurrences.csv','ID')
review=index('manufacturing/review_all.csv')
assert len(bom)==234 and bom.keys()==review.keys()
lines=index('bom/routes.csv')
boots=index('engineering/penetrations.csv')
cad=index('validation/routed_readback.csv')
assert set(bom)|set(lines)|set(boots)==set(cad) and len(cad)==256
print('readback maximum',*[max(float(p[col]) for p in cad.values()) for col in ['bound_error_mm','relative_vol_error']])
for k,p in cad.items():
    assert p['valid']=='True' and p['bodies']=='1' and float(p['bound_error_mm'])<.01 and float(p['relative_vol_error'])<1e-4
    v=round(float(p['volume_mm3']),3)
    if k in bom:
        item=bom[k]
        if k in {b['part'] for b in boots.values()}:
            item['proxy_g']=round(v*float(item['g_per_cc'])/1000,2)
            review[k]['review']+=' | New boot bores in routed revision. Check edge ligaments, burrs, retention, sealing and cable access.'
        else:assert abs(v-float(item['CAD_mm3']))<.05,(k,v,item)
        item['CAD_mm3']=v
    else:
        if k in lines:
            l=lines[k]
            name=l['scope']
            note=f"{l['from_zone']} to {l['to_zone']}, trial OD {l['trial_OD']}, minimum R {l['min_trial_R']}. "
            if k.startswith(('L01','L02')):
                process='source qualified assembly after measurement'
                note+='Check tail ends, rated temperature, pressure, media, bend, clip spacing and movement.'
            else:
                process='disconnected bundle mock-up'
                note+='Obtain OEM pin map and insulation data. Check separation, hot surfaces, clip spacing, pull relief and flex.'
            mark='no termination or cut length'
            contact='open ends'
        else:
            b=boots[k]
            name='Boot at '+b['part']
            process='select to suit actual panel thickness'
            note=f"Trial bore {b['bore']}, line OD {b['trial_line_OD']}. Check groove, pull-out, sealing and chafing."
            contact=b['part']
            mark='trial seat only'
        bom[k]=dict(zip(next(iter(bom.values())),[k,'M'+str(10+int(k[1:3])),name,1,'unselected',process,'study colour',v,'','','','',mark]))
        review[k]=dict(zip(next(iter(review.values())),[k,name,'unselected',process,note,'n/a',contact,'HOLD']))
for fn,col in [('service_static','common_mm3'),('boot_gaps','common_mm3'),('route_gaps','clearance_bound_mm')]:
    data=rows('validation/'+fn+'.csv')
    a=min(data,key=lambda p:float(p[col]))
    print(fn,len(data),a,max(float(d[col]) for d in data))
    if 'common' in col:assert max(float(d[col]) for d in data)<1e-5
    else:assert float(a[col])>0
print(Counter(x['module'] for x in bom.values()))
print(Counter(x['obstacles_as_assembled']=='clear' for x in rows('validation/service_tools.csv')))
write('bom/routed.csv',[bom[k] for k in sorted(bom,key=lambda k:(bom[k]['module'],k))])
write('manufacturing/review_routed.csv',[review[k] for k in sorted(review)])
