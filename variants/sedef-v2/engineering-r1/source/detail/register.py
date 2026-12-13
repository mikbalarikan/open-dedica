"""Build the hardware, purchase and inspection schedules against the verified STEP."""
from pathlib import Path
import csv,json,collections,re,sys,math,hashlib
root=Path(__file__).resolve().parent
dest=root/'register'
dest.mkdir(exist_ok=True)
def get(p):return json.loads((root/p).read_text('utf-8-sig'))
parts=get('parts.json')
solids=get('verify/solid_names.json')
base=list(csv.DictReader(open(sys.argv[1],encoding='utf8')))
donor={d['part_no']:d for d in base}
def table(file,head,rows):
    assert all(len(r)==len(head.split('|')) for r in rows),file
    with (dest/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head.split('|'));w.writerows(rows)
def one(k):return parts[k].get('representative',k)
def stations(k):
    if k.startswith('OD-'):return 'OEM'
    if k[0]=='F':return 'Frame fasteners'
    if k[0]=='M':return 'Inserts and location'
    if k[0]=='E':return 'Control and power'
    if k[0]=='T':return 'Thermal and pump'
    if k[0]=='V':return 'Valve and meter'
    return 'Reservoir and tray' if int(k[1:3]) in [7,8,9,10,20,21] else 'Case and bridge'
# Receiver dimensions describe clearance for thread engagement, not cutting tool diameters.
# Group, nominal d, length, global heading, grip, receiver depth, receiver, seating stack, hold.
specs=[
 ('F01',3,12,'+Y',7,6,'M01','S04 land 2.5 + S05 4.5','Insert pull-out'),
 ('F02',3,8,'-Y',2.6,6,'M01','S03 land 1.4 + S02 1.2','Separator compression and rear insert'),
 ('F03',3,40,'-Y',32.6,9,'S12','S03 land 1.4 + S02 1.2 + M02 30','Crown stand-off lengths and flex'),
 ('F04',3,6,'+Y',2.5,4.5,'S05','S04 toe land 2.5','Deck thread stripping'),
 ('F05',4,12,'+Y',4.5,12,'S11','S05 4.5 via S04 access','Check deck bearing'),
 ('F06',4,16,'-Y',10,10,'S11','S12 10','Maintain end web to cross bores'),
 ('F07',3,16,'IN',10,10,'S13','S12 10','Cross-axis position and wrench room'),
 ('F08',3,16,'IN',10,7.2,'E01','S11 10','Polymer thread coupon'),
 ('F09',3,10,'-Y',6,5,'M03','S13 6','Group insert load and real bore depth'),
 ('F10',3,6,'-Y',3,4.5,'S05','T01 3','Bend toe clearance and deck strip'),
 ('F11',3,8,'-Y',4,4.5,'S05','T06 4','0.5 nominal tip margin'),
 ('T04',2.5,19,'+Z',13.1,None,'OD-H11','T01 3 + T02 10.1','GAUGE ONLY. No thread selected. OD-F16 unresolved'),
 ('T05',3,45,'+Z',40.7,None,'OD-H11','T01 3 + T03 37.7','GAUGE ONLY. No thread selected. OD-F16 unresolved'),
 ('T10 T11',3,16,'-Y',8.35,9,'T06','T09 counterbore floor','Isolator preload and tower thread'),
 ('V02 V03',3,8,'-Y',2.26,6,'V01','OD-H22 ears 2.26','Through thread. 0.26 nominal tip margin'),
 ('V04 V05',3,10,'-X',3.5,8.5,'S11 R','V01 3.5','Post tap and valve clearance'),
 ('V07 V08',3,6,'+Z',3,3,'V06','T01 3','Through thread. Tip nominally flush. No length margin'),
 ('V13 V14',3,24,'-Y',22,3,'V06','V11/12 2.1 + V09/10 19.9','Engagement only 2. Confirm clamp force and length availability'),
 ('E02_Screw_H1 E02_Screw_H2',3,6,'+Z',1.562,4.75,'E01','OD-E01 board 1.562','Boss thread and bottom clearance 0.312'),
 ('E02_Screw_H5 E02_Screw_H6',2,6,'+Z',1.562,4.75,'E01','OD-E01 board 1.562','Omit pending H5/H6 mechanical permission'),
 ('E04',2.5,8,'+Z',1.6,7.2,'E01','E03 1.6','Boss thread and splash test'),
 ('E07',3,12,'-Z',6.6,7,'S13','E05 1.6 + E06 5','Card and front key travel')]
fast=[]; matched={}; roll=collections.defaultdict(list)
for g,d,L,vec,grip,depth,rec,stack,hold in specs:
    found=sorted(k for k in parts if any((k.startswith(t+'_') if len(t)==3 else k==t) for t in g.split()))
    assert found,g
    for k in found:
        b=solids[k]['bbox']
        axis=(('-X' if b[0]>0 else '+X') if vec=='IN' else vec)
        idx='XYZ'.index(axis[1]);sg=1 if axis[0]=='+' else -1
        c=[(b[i]+b[i+3])/2 for i in range(3)]
        c[idx]=(b[idx] if sg>0 else b[idx+3])+sg*d
        assert abs(b[idx+3]-b[idx]-L-d)<.001,k
        gauge=depth is None
        pitch={2:.4,2.5:.45,3:.5,4:.7}[d]
        desc=f'D{d} x {L} gauge' if gauge else f'M{d} x {L} socket cap'
        seat=[round(v,6) for v in c]
        start=seat.copy();start[idx]=round(start[idx]+sg*grip,6)
        eng=round(L-grip,4)
        margin=round(depth-eng,4) if depth else ''
        assert gauge or margin>=0
        process='OEM unknown' if gauge else ('Purchased insert' if rec in ('M01','M03') else 'Full thread through' if rec in ('V01','V06','S05') else 'Blind, prove runout')
        fast.append([k,desc,axis,*seat,stack,grip,rec,*start,'TBD' if gauge else f'M{d} x {pitch}',process,depth or '',eng,margin,'TBD',hold])
        assert k not in matched
        matched[k]=desc
        if not gauge:roll[desc].append(k)
table('04_Joints','occurrence|envelope|direction|bearing_X|bearing_Y|bearing_Z|grip_stack|grip_mm|receiver|entry_X|entry_Y|entry_Z|thread_intent|receiver_finish|CAD_depth_mm|nominal_penetration_mm|tip_margin_mm|torque_Nm|hold',fast)
table('05_Fasteners','nominal_item|qty_1|qty_10|occurrences|release',[[k,len(v),10*len(v),' / '.join(v),'HOLD - confirm grade, head, engagement and length'] for k,v in sorted(roll.items())])
# Preserve each distinct installed function, and roll up identical fasteners separately.
grp=collections.defaultdict(list)
for k in sorted(solids):
    if k.startswith('OD-'):
        row=donor[k]
        parts[k]=dict(title=row['name'],material=row['material_spec'] or 'Per donor',process='Source or verify actual part',finish='Per donor',features=[row['oem_code']],hold='Verify exact revision and inspection record',buy=True)
    a=one(k)
    if k[0]=='F' or k[:3] in ['M01','M03','M04','E04','E07','E08','E11']:a=k[:3]
    if k.startswith('E02_'):a='E02-M'+('3' if k[-1] in '12' else '2')
    for family in ('T10 T11','V02 V03','V04 V05','V07 V08','V13 V14'):
        if k[:3] in family.split():a=family.split()[0]
    grp[a].append(k)
assert sum(map(len,grp.values()))==len(solids)==145
bom=[];occ=[];process=[]
for a,ks in sorted(grp.items()):
    key=ks[0]; item=parts[key]
    assert all(abs(solids[k]['volume']/solids[key]['volume']-1)<.0001 for k in ks),ks
    buy=item.get('buy')
    method='BUY' if buy else 'MAKE'
    if key.startswith('OD-'):method='VERIFY DONOR'
    if key in ('T04_Retainer_A','T05_Retainer_B') or key.startswith('E09_'):method='REFERENCE'
    if key.startswith(('T04_','T05_')):item.update(material='Unspecified',process='Geometry gauge only',finish='TBD')
    if key=='E05_Card':method='FIT COUPON'
    if key=='OD-G01':method='HOLD DESIGN'
    if key in ('E02_Screw_H5','E02_Screw_H6'):method='VERIFY ONLY'
    label=matched.get(key,item['title'])
    pre=key[:3]
    code=donor.get(key,{}).get('oem_code','')
    sheet=one(key) if not buy else ''
    features=' / '.join(item['features'])
    hold=item['hold']
    if key in matched:hold=next(r[-1] for r in fast if r[0]==key)
    bom.append([a,'R1',stations(key),method,label,len(ks),len(ks)*10,code,item['material'],item['process'],item['finish'],sheet,' / '.join(ks),hold,'HOLD'])
    if sheet:
        process.append([sheet,label,item['material'],item['process'],item['finish'],item['datum'],features,item['tol'],hold,'TBD','TBD','OPEN'])
    for k in ks:
        s=solids[k]
        occ.append([k,a,method,sheet,round(s['volume'],4)]+[round(x,6) for x in s['bbox']]+['STEP only' if k=='OD-H24' else 'STEP + NX'])
table('01_BOM','line|rev|assembly|class|description|qty_per_set|qty_10_sets|OD_code|material_candidate|route|finish|drawing_id|occurrences|open_point|release',bom)
table('02_Occurrences','id|line|class|drawing_id|volume_mm3|Xmin|Ymin|Zmin|Xmax|Ymax|Zmax|coverage',occ)
table('03_First_article','drawing|item|stock|route|finish|datum|nominal_features|trial_target|hold|measured|inspector|status',process)
assert set(r[0] for r in process)==set(path.stem for path in (root/'verify/individual').glob('*.step'))
xref=[]
for d in base:
    k=d['part_no']
    if k in solids:state='REFERENCE IN CAD'; note='See occurrences and verification hold'
    elif d['type']=='ASM':state='REFERENCE GROUP';note='Do not count as a loose part'
    elif k.startswith(('OD-S','OD-R','OD-E5','OD-E6')) or k in ('OD-G08','OD-G09','OD-G13'):state='OUT OF R1';note='Alternative, steam, accessory or stock case'
    elif k in ('OD-H02','OD-H03','OD-W01','OD-W02','OD-E02','OD-F07','OD-F08'):state='REDESIGN';note={'OD-H02':'T07 and T08','OD-H03':'New clamp, isolation not qualified','OD-W01':'S07 S08 S20','OD-W02':'S07 and S20','OD-E02':'E05 fit coupon only','OD-F07':'T02','OD-F08':'T03'}[k]
    elif k.startswith('OD-C'):state='CHASSIS SUPERSEDED';note='R1 uses its own parts. Check the function against the gap list'
    elif k.startswith('OD-F') and k not in ('OD-F04','OD-F05','OD-F06','OD-F09','OD-F15','OD-F16'):state='HARDWARE SUPERSEDED';note='Use R1 joint register'
    elif k.startswith('OD-T'):state='TEST TOOL';note='Separate work item'
    else:state='OPEN / NOT MODELLED';note='Resolve before release. Stock quantities and compatibility unverified'
    xref.append([k,d['parent'],d['name'],d['oem_code'],d['qty'],d['status'],state,note])
table('06_OD_reconciliation','OD_id|OD_parent|OD_description|stock_code|stock_qty_only|source_status|R1_disposition|note',xref)
print(len(bom),'lines',len(occ),'occurrences',len(process),'FAIs',len(fast),'joints',sum(map(len,roll.values())),'screws',len(xref),'OD rows')
