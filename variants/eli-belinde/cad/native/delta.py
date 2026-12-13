"""Re-open the current package after a logo-only edit. Requires prior STEP cache."""
from review import *
def stamp(s):
    return [len(s.faces()),len(s.edges()),s.volume,s.area,*bounds(s),*s.center(CenterOf.MASS)]
def compare():
    before=load()
    prior=(V/'step_sha256.txt').read_text()
    current=readback()
    zone=box(0,-73.95,223,62,.102,30)
    rows=[]
    for k,p in current.items():
        old=before[k]
        if k=="F09-01":
            # Exclude precisely the 0.1 mm deep inscription zone, retaining all mounting surfaces.
            old=old-zone
            p=p-zone
        a=stamp(old)
        b=stamp(p)
        err=max(abs(x-y)/max(1,abs(x)) for x,y in zip(a,b))
        clearance=gap(bounds(p),bounds(zone)) if k!="F09-01" else None
        if clearance==0:clearance=p.distance_to(zone)
        if err>1e-6 or clearance==0:print("REVIEW",k,err,clearance)
        rows.append([k,err,clearance])
    table(V/'signature_delta.csv',['part','max_normalized_difference','zone_gap_lower_bound_mm'],rows)
    (V/'pre_signature.sha256').write_text(prior)
if __name__=='__main__':compare()
