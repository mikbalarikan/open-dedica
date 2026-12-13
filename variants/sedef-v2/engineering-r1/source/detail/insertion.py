"""Dry assembly insertion samples. No attachments outside the named sets are assumed."""
from pathlib import Path
import sys,json
from neutral import load
from motion_r1 import common,gap,gp_Trsf,gp_Vec,TopLoc_Location,EPS
run=Path(sys.argv[1])
allparts=load(run)
def stack(k):
    idx=k[:3]
    if idx in ('S01','S06','S14','S15','S16','S17','S18','M01','E10'):return 'mantle'
    if (idx in ('S04','S05','M04','F04','F10','F11') or k[0]=='T' or
            (k[0]=='V' and int(k[1:3])>5) or k in ('OD-H01','OD-H11','OD-H24')):return 'deck'
    if (idx in ('S11','S12','S13','F06','F07','F08','F09','M03') or
            k[0] in 'EV' or k in ('OD-H22','OD-G01','OD-G04','OD-E01')):return 'bridge'
    return 'later'
groups={name:sorted(k for k in allparts if stack(k)==name) for name in ('deck','mantle','bridge','later')}
def sweep(moving,fixed,samples):
    hits=[];tested=0;errors=[]
    for k in moving:
        a=allparts[k]
        for dy in samples:
            b=[x+dy if i%3==1 else x for i,x in enumerate(a['bbox'])]
            t=gp_Trsf();t.SetTranslation(gp_Vec(0,dy,0))
            moved=a['shape'].Moved(TopLoc_Location(t))
            for n in fixed:
                o=allparts[n]
                if gap(b,o['bbox'])>=-1.e-6:continue
                tested+=1
                try:
                    v=common(moved,o['shape'])
                    if v>EPS:hits.append(dict(moving=k,fixed=n,dy_mm=dy,mm3=v))
                except Exception as exc:errors.append([k,n,dy,str(exc)])
    print(len(moving),len(fixed),tested,len(hits),hits[:3],len(errors),flush=True)
    return dict(y_offsets_mm=samples,common_evaluations=tested,hits=hits,errors=errors)
r=dict(groups=groups,units='mm',volume_gate=EPS)
r['deck_up']=sweep(groups['deck'],groups['mantle'],[-245,-200,-150,-110,-75,-45,-25,-10,-5,-1])
r['bridge_down']=sweep(groups['bridge'],groups['mantle']+groups['deck'],[245,200,150,110,75,45,25,10,5,1])
r['scope']='Sampled nominal rigid poses only. Final zero is checked separately. No operator, wire or tube envelopes. Zero-area contact possible.'
r['result']='REVIEW' if any(r[k]['hits'] or r[k]['errors'] for k in ('deck_up','bridge_down')) else 'CLEAR_AT_SAMPLED_POSES'
Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n')
