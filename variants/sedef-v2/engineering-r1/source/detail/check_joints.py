"""Map R1 thread intent back to full circular regions measured on the neutral STEP."""
import json,csv,sys
from pathlib import Path
here=Path(__file__).resolve().parent
pack=here/sys.argv[1]
sheets=json.loads((pack/'drawings.json').read_text())['pages']
def read(name):return list(csv.DictReader((here/'register'/name).open(encoding='utf-8-sig')))
def save(name,head,rows):
    with (here/'register'/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(head.split('|'));writer.writerows(rows)
joints=read('04_Joints.csv')
data=[]
for page in sheets:
    if '_map_' in page['id']:continue
    for hole in page['holes']:data.append(dict(hole,part=page['id'],page=page['page'],links=[]))
assert len(data)>100
log=[]
for j in joints:
    if j['receiver'] in ('M01','M03','OD-H11'):continue
    q=[float(j['entry_'+c]) for c in 'XYZ']
    s=j['receiver'].split()[0]
    if s=='S12' and q[0]>0:q[0]-=136
    idx='XYZ'.index(j['direction'][1]);direct=1 if j['direction'][0]=='+' else -1
    d=float(j['thread_intent'].split()[0][1:])
    c=[v for i,v in enumerate(q) if i!=idx]
    acceptable=[]
    for h in data:
        if h['axis']!=idx or not h['part'].startswith(s+'_'):continue
        if abs(d-h['diameter'])>.11:continue
        if any(abs(v-t)>.001 for v,t in zip(c,h['pos'])):continue
        err=abs(q[idx]-h['start' if direct==1 else 'end'])
        if err>.001 or abs(h['end']-h['start']-float(j['CAD_depth_mm']))>.001:continue
        acceptable.append(h)
    assert len(acceptable)==1,(j['occurrence'],q,j['receiver'],acceptable)
    h=acceptable[0];h['links'].append(j)
    log.append([h['part'],h['page'],j['occurrence'],j['direction'],*[j['entry_'+c] for c in 'XYZ'],j['thread_intent'],h['diameter'],h['end']-h['start'],j['nominal_penetration_mm'],j['tip_margin_mm'],j['receiver_finish'],'HOLD'])
save('07_Tap_map.csv','drawing|sheet|screw|feed|X|Y|Z|thread_target|model_dia_NOT_drill|model_depth|engagement|reserve|finish|status',sorted(log))
rows=[]
for h in data:
    d=h['diameter']; part=h['part']; a=h['axis']
    flag='Plain cylinder. Verify purpose'
    if h['links']:flag=h['links'][0]['thread_intent']+' tap intent. See 07_Tap_map. Never drill at model diameter'
    elif part=='S01_Mantle' and d==4.6:flag='M01 insert pilot TBD by thermal insert test'
    elif part.startswith('S05_') and d==4:flag='M04 pin seat. Nominal zero clearance. Fit unresolved'
    elif part.startswith(('S04_','S03_','T09_')) and d in (6,6.5):flag='Counterbore'
    elif part.startswith(('S14','S15','S16','M02','V09','T02','T03','E06')):flag='Turned ID'
    elif part.startswith(('S09_','S20_')) and d==4.6:flag='Locator socket'
    elif part.startswith('V06_') and d==28.8:flag='Meter pocket'
    rows.append([part,h['page'],'XYZ'[a],''.join(b for i,b in enumerate('XYZ') if i!=a),*h['pos'],d,h['start'],h['end'],round(h['end']-h['start'],5),flag,' / '.join(j['occurrence'] for j in h['links'])])
save('08_Cylinders.csv','part|sheet|axis|transverse_axes|coordinate_1|coordinate_2|model_diameter|start|end|span_mm|function|tap_links',rows)
print(len(data),'regions',len(log),'matches')
