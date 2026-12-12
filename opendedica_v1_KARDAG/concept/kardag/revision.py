"""Screen alternative bounds after the owner's rear-vessel decision. mm unless noted."""
from pathlib import Path
import json, math, csv
here=Path(__file__).resolve().parent
parts={r['part_no']:r for r in csv.DictReader((here/'parts_delta.csv').open(encoding='utf-8-sig'))}
board=json.loads((here.parent/'controls/placement.json').read_text(encoding='utf-8-sig'))
base=json.loads((here.parents[1]/'skeleton/manifest.json').read_text(encoding='utf-8-sig'))
assert board['source_step_sha256']==base['step_sha256']
assert float(parts['TC-C29']['spare_z_mm'])==-11
assert float(parts['TC-C28']['height_mm'])==2.8
def shifted(v):
    return [round(x-4 if i in (0,3) else x,6) for i,x in enumerate(v)]
ctrl={'matrix':[row[:] for row in board['transform']],'bounds':shifted(board['board']),
      'wall':shifted(board['wall_patch']),'faces':{k:round(v['cap_x']-4,6) for k,v in board['buttons'].items()}}
ctrl['matrix'][0][3]=round(ctrl['matrix'][0][3]-4,6)
assert max(ctrl['faces'].values())==128 and ctrl['bounds'][0]>70
# Front skin at z 100. A blind 3 mm rebate accepts a 2 mm carrier on a solid 3 mm backing.
badge={'proposed_face_z':99,'backing_z':[94,97],'carrier_z':[97,99],
       'relief_tip_z':99.8,'max_z':100,'y':[218.5,246.5],
       'roof_gap':.5,'depth_with_rear':max(100,99.8)+350}
assert badge['depth_with_rear']==450 and badge['y'][1]+badge['roof_gap']==247
# Align the split with the study bottom and a provisional 10 mm lid. Envelope shares, not solid rectangles.
pieces={}
for p,lo,hi in [('TC-C06',-16,30),('TC-C29',30,230)]:
    assert parts[p]['printer_or_source']=='K1C'
    pieces[p]={'y_band':[lo,hi],'outer_limit':[168,43,hi-lo],'spare_on_210_210_245':[42,167,245-hi+lo]}
assert pieces['TC-C29']['spare_on_210_210_245'][2]==45
area=156*34-(4-math.pi)*4**2
sensitivity=[]
for displaced in (0,5,10,15):
    y=30+(1000+displaced)*1000/area
    sensitivity.append({'intrusion_ml':displaced,'required_max_y':round(y,3),
                        'freeboard_under_10_lid':round(230-y,3)})
ret={'scope':'local packaging sensitivity only','badge':badge,'controls':ctrl,'dry_frame':pieces,
     'capacity_R4_at_previous_mark_ml':round(area*188.54/1000,3),'one_litre_R4':sensitivity}
(here/'revision.json').write_text(json.dumps(ret,indent=2)+'\n',encoding='utf8')
print(json.dumps(ret))
