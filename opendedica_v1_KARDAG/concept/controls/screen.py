"""TC-C13 study only. Move imported references in memory and export numbers only."""
from pathlib import Path
import sys, json, math
sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sk = here.parents[1] / 'skeleton'
sys.path.insert(0, str(sk/'verify'))
from check import (step, hashfile, box, vec, cyl, delta, dist, features,
                   gp_Trsf, TopLoc_Location)

def gap(a,b):
    """Lower bound on distance between any two shapes enclosed in the boxes."""
    return round(math.hypot(*(max(0,a[i]-b[i+3],b[i]-a[i+3]) for i in range(3))),6)

def inside(b,v):
    return vec([b[j]-v[j] for j in range(3)]+[v[j]-b[j] for j in range(3,6)])

def bounds(cylinder):
    return cylinder[5:]

def yz(cylinder):
    return cylinder[3:5]

def screen():
    manifest=json.loads((sk/'manifest.json').read_text(encoding='utf-8-sig'))
    path=sk/'skeleton.step'
    assert hashfile(path)==manifest['step_sha256']
    shapes=step(path)
    g={k:v['bbox'] for k,v in manifest['geometry'].items()}
    board=shapes['OD-E02']
    src=box(board)
    assert delta(src,g['OD-E02'])<1e-5
    study=[70,110,-99,132,195,-35]
    switch=[70,155,-185,132,205,-105] # conservative full dry depth
    tx=study[3]-src[5]
    ty=(study[1]+study[4]-src[1]-src[4])/2
    tz=(study[2]+study[5]+src[0]+src[3])/2
    mat=[[0,0,1,tx],[0,1,0,ty],[-1,0,0,tz]]
    m=gp_Trsf()
    m.SetValues(*(e for row in mat for e in row))
    def moved(shape):
        return shape.Moved(TopLoc_Location(m))
    candidate=moved(board)
    b=box(candidate)
    assert delta(b,[src[2]+tx,src[1]+ty,tz-src[3],src[5]+tx,src[4]+ty,tz-src[0]])<1e-5
    front=moved(shapes['OD-C09']) # metrology fixture only
    drills=cyl(front)
    wall=sorted([c for c in drills if c[:2]==[15,'X']],key=yz,reverse=True)
    bosses=sorted([c for c in drills if c[:2]==[11,'X']],key=yz,reverse=True)
    inserts=sorted([c for c in drills if c[:2]==[4,'X']],key=yz,reverse=True)
    reliefs=sorted([c for c in drills if 17<c[0]<18 and c[1]=='X'],key=yz,reverse=True)
    fixing=sorted([c for c in cyl(candidate) if 3.4<c[0]<3.6 and c[1]=='X'],key=yz,reverse=True)
    assert len(wall)==3 and len(bosses)==len(inserts)==len(reliefs)==len(fixing)==2
    inner,outer=bounds(wall[0])[::3]
    assert abs(outer-inner-3)<1e-6
    buttons={}
    faces=[box(f) for f in features(candidate)]
    for i,c in enumerate(wall,1):
        y,z=yz(c)
        gauge=moved(shapes[f'HP_BUTTON_{i}'])
        assert delta(bounds(c),box(gauge))<1e-5
        peak=max(r[3] for r in faces if r[1]<y<r[4] and r[2]<z+7.5 and r[5]>z-7.5)
        buttons[f'B{i}']=dict(yz=[y,z],diameter=c[0],bounds=bounds(c),cap_x=peak,
          proud=round(peak-outer,6),depth_margin=round(peak-outer-(.5 if i==2 else -2),6),
          margin_to_study=inside(bounds(c),study))
    mounts={}
    for i,(boss,bore,r,fix) in enumerate(zip(bosses,inserts,reliefs,fixing),1):
        assert delta(bounds(bore),box(moved(shapes[f'HP_BOSS_{i}'])))<1e-5
        mounts[f'M{i}']=dict(yz=yz(bore),blank_diameter=boss[0],blank_bounds=bounds(boss),
          bore_diameter=bore[0],bore_x=bounds(bore)[::3],board_fixing_diameter=fix[0],
          board_fixing_yz=yz(fix),offset=round(math.dist(yz(bore),yz(fix)),6),
          relief_axis_yz=yz(r),relief_radius=r[0]/2,relief_x=bounds(r)[::3])
    # Case, tool and old panel conflict. Board plus bosses and apertures all
    # fit in b. The local 3 mm face patch may extend across the full study.
    fixtures={k:gap(b,v) for k,v in g.items() if k.startswith(('OD-','KO_')) and k!='OD-E02'}
    patch=[inner,study[1],study[2],outer,study[4],study[5]]
    patch_gaps={k:gap(patch,g[k]) for k in fixtures}
    exact={k:dist(candidate,shapes[k]) for k in ['OD-C13','OD-C01','OD-C02','OD-E01',
      'OD-C08','OD-C10','OD-H11','KO_STEAM','KO_SWING','KO_REMOVAL','KO_DRIVER_C16_5']}
    # Old side is a full 3 mm wall here. No common volume from an unsound scan.
    # Chord bound covers any intermediate angle to the nearest 5-degree sample.
    pf=g['OD-G10']
    radius=math.hypot(max(abs(pf[0]),abs(pf[3])),max(abs(pf[2]-32),abs(pf[5]-32)))
    chord=2*radius*math.sin(math.radians(1.25))
    min_swing=fixtures['KO_SWING']-chord
    report=dict(unit='mm',source_step_sha256=manifest['step_sha256'],
        order='xmin,ymin,zmin,xmax,ymax,zmax',source=src,transform=[vec(row) for row in mat],
        study=study,board=b,margin_to_study=inside(b,study),switch_reserve=switch,
        board_to_switch_lower_bound=gap(b,switch),study_to_switch_lower_bound=gap(study,switch),
        wall_patch=patch,buttons=buttons,mounts=mounts,
        board_aabb_gap=fixtures,patch_aabb_gap=patch_gaps,occt_distances=exact,
        sampling=dict(max_radius=round(radius,6),max_chord=round(chord,6),
                      continuous_swing_lower_bound=round(min_swing,6)),
        result=dict(
            board_inside_band=min(inside(b,study))>=0,
            buttons=all(min(t['margin_to_study'])>=0 and t['depth_margin']>=0 for t in buttons.values()),
            fixing=all(t['offset']<=.1 and min(inside(t['blank_bounds'],b))>=0 for t in mounts.values()),
            external_gauges_and_retained_references=all(v>0 for k,v in fixtures.items() if k!='OD-C13'),
            patch_space=all(v>0 for v in patch_gaps.values()),
            original_side_clear=exact['OD-C13']>0,
            switch_face_separate=gap(study,switch)>0,
            portafilter_sweep=min_swing>=2,
            release=False))
    (here/'placement.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in report.items() if 'aabb' not in k},indent=1))
    assert all(v for k,v in report['result'].items() if k not in ['original_side_clear','release'])
if __name__=='__main__':
    screen()
