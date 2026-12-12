from check import *
od=step(baseline)
rows=[]
for deg in [*range(-55,11,5),11,12]:
    s=swing(od['OD-G10'],deg)
    row=[deg,*box(s),dist(s,od['OD-C09']),dist(s,od['OD-E02'])]
    rows.append(row)
    print(row,flush=True)
(here/'motion.json').write_text(json.dumps(dict(sha256=hashlib.sha256(baseline.read_bytes()).hexdigest(),columns=['angle_y_deg','xmin','ymin','zmin','xmax','ymax','zmax','front_gap','button_board_gap'],rows=rows),indent=1)+'\n')
