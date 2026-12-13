"""Scenario inputs, not offers. Run after ledger.py service."""
from pathlib import Path
import csv
r=Path(__file__).resolve().parents[2]
# name, estimated base usage, rate, yield, batch setup, assumed order floor
rates=[
 ('Aluminium blanks kg',6.5,10,.75,0,90),('Stainless stock kg',5,8,.80,0,55),
 ('Other approved-grade samples allowance',1,55,1,0,65),
 ('Bought hardware allowance',1,45,1,0,55),('CNC hours',5,45,1,110,0),
 ('Turning hours',2.5,40,1,65,0),('Laser and roll hours',1.5,50,1,90,0),
 ('Joining and finishing hours',2.5,35,1,70,0),('Dry assembly and inspection hours',4,30,1,20,0)]
with (r/'bom/cost.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow('lot item usage rate_EUR yield setup_EUR floor_EUR per_set_EUR'.split())
 for lot in [1,10]:
  cost=0
  for name,qty,rate,y,setup,floor in rates:
   part=(max(floor,qty*lot*rate/y)+setup)/lot
   w.writerow([lot,name,qty,rate,y,setup,floor,round(part,2)])
   cost+=part
  w.writerow([lot,'Mechanical subtotal','','','','','',round(cost,2)])
  w.writerow([lot,'Replacement hatch only - independent',.6,45,1,30,0,round(27+30/lot,2)])
with (r/'analysis/service_tip.csv').open() as f:
 tests=list(csv.DictReader(f))
with (r/'analysis/support.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow('load_N extra_effective_span_per_side_mm worst_Nmm direction donor_factor handle water_g'.split())
 for load in ('40','60'):
  for add in (0,3,6,9,12):
   cases=[(float(t['margin_Nmm'])+float(t['kg'])*9.81*add,t) for t in tests if t['horizontal_N']==load and t['edge'] in ('left','right')]
   worst,t=min(cases,key=lambda p:p[0])
   w.writerow([load,add,round(worst,1),t['edge'],t['donor_scale'],t['handle'],t['water_g']])
