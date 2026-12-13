"""No geometry edits. Provisional mass, load and sourcing ledgers from on-disk BOM."""
import math,csv,json,hashlib,re,sys
service="service" in sys.argv
from pathlib import Path
r=Path(__file__).resolve().parents[2]
repo=r.parents[1]
(r/"analysis").mkdir(exist_ok=True)
M=json.loads((r/("engineering/service.json" if service else "engineering/parts.json")).read_text())
base=list(csv.DictReader((repo/"docs/bom.csv").open(encoding="utf-8-sig")))
def write(file,cols,body):
    if service and file in ["bom/occurrences.csv","analysis/tip.csv"]:file=file.replace("/","/service_")
    with (r/file).open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f)
        w.writerow(cols.split())
        w.writerows(body)
def stock(k,v):
    if k in masses:return 'reference, weigh sample',0
    if k in ['F04-05']:return 'clear polymer study',1.2
    if k in ['F03-03','F03-04','F04-06'] or v['finish']=='seal':return 'elastomer coupon',1.12
    if service:
        if v['process'] in ['hardware envelope','rivet nut allowance']:return 'steel gauge',7.8
        if k in ('F06-53','F06-54','F06-55','F06-56','R09-30','R09-31'):return '6082-T6 candidate',2.7
        if k.startswith('R09') or k in ['F03-09','F03-10','F03-11','F03-12','F03-36','F03-37','F03-38','F03-39','F03-54','F03-55','F03-58','F05-02','F05-14','F05-15','F05-18']:return '304 candidate',7.9
    if k.startswith('F06') or k in ['F04-02','F05-01','F05-03','F09-11'] or v['finish']=='ivory':return 'insulator coupon',1.3
    if v['process']=='hardware envelope':return 'steel gauge',7.8
    if k.startswith('F08') or (k.startswith('F09') and k not in ['F09-06','F09-07','F09-13']) or k in ['F03-05','F03-06','F03-07','F02-01']:return '304 candidate',7.9
    return '6082-T6 candidate',2.7
# Assumed weights, not a material density applied to a scan assembly
masses={'OD-'+k:v for k,v in zip('G01 G10 G04 W03 E01 E02 H01 H11 H21 H22 H24 S01 S02'.split(),[110,335,42,40,110,55,440,550,42,37,30,55,83])}
masses['F06-20']=24
bom=[]
weights={}
for k,v in M.items():
    material,rho=stock(k,v)
    mass=masses.get(k,v['volume']/1000*rho)
    weights[k]=mass
    donor=next((row for row in base if row['part_no']==k),{})
    bom.append([k,f"M{v['module']:02d}",v['name'],1,material,v['process'],v['finish'],round(v['volume'],2),round(mass,2),rho or "assumed mass",donor.get('ref',''),donor.get('oem_code',''),donor.get('status','concept')])
write('bom/occurrences.csv','ID module name qty candidate process finish CAD_mm3 proxy_g g_per_cc donor_ref part_number source_status',sorted(bom))
write('bom/reconciliation.csv','ID name base_type base_status use',[(v['part_no'],v['name'],v['type'],v['status'],'installed study' if v['part_no'] in M else 'comparison' if v['part_no'] in ('OD-G09','OD-S03') else 'assembly heading' if v['type']=='ASM' else 'not separately installed, review disposition') for v in base])
evidence=[]
for f in [*sorted((repo/'step').glob('*.step')),repo/'chassis/OD-000_open_dedica_assembly.step']:
    if f.stem.startswith('OD-000'):flag='two inconclusive source pairs'
    else:
        doc=repo/'step/reports'/f.stem/'deliver/README.md'
        hit=re.search(r'Verdict: .([^\x60]+)',doc.read_text(encoding='utf8')) if doc.exists() else None
        flag=hit.group(1) if hit else "see individual report"
    evidence.append([f.relative_to(repo).as_posix(),hashlib.sha256(f.read_bytes()).hexdigest(),flag])
write('engineering/provenance.csv','source sha256 report',evidence)
tests=[]
for scale in (.7,1,1.3):
    for handle in (False,True):
        for fluid in (0,900):
            mass=fluid
            moment=[fluid*j for j in (-51,201,150)]
            for k,v in M.items():
                if not handle and k=='OD-G10':continue
                w=weights[k]*(scale if k in masses else 1)
                mass+=w
                for i in range(3):moment[i]+=w*v['centre'][i]
            x,y,z=[i/mass for i in moment]
            for edge,arm in zip(['front','back','left','right'],[y+55,211-y,84+x,84-x]):
                for load in [20,40,60]:
                    tests.append([scale,handle,fluid,round(mass/1000,4),*[round(i,2) for i in (x,y,z)],edge,round(arm,2),load,round(arm*mass*.00981-190*load,1)])
write('analysis/tip.csv','donor_scale handle water_g kg x y z edge arm_mm horizontal_N margin_Nmm',tests)
# Pinned beam with 2 assumed straight ligaments. N, mm, MPa
I=2*22*12**3/12
beam=[]
for force in (100,250,500):
    beam.append([force,I,force*200**3/(48*69000*I),force*200*6/(4*I)])
write('analysis/beam.csv','F_N I_mm4 sag_mm MPa',beam)
vib=[]
for k in [2,5,10,30]:
    wn=math.sqrt(k*1000/.44)
    ratio=2*math.pi*50/wn
    damp=.15
    trans=math.sqrt((1+(2*damp*ratio)**2)/((1-ratio**2)**2+(2*damp*ratio)**2))
    vib.append([k,wn/2/math.pi,trans,.44*9.81/k])
write('analysis/isolation.csv','pair_N_per_mm fn_Hz T50 sag_mm',vib)
for i in tests:
    if i[0]==1 and i[1] and i[2]==0 and i[9]==40:print(i)
print(beam,vib)
