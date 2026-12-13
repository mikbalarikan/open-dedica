"""Carry the previous full pair pass forward ONLY for the recorded inscription change."""
from review import *
assert (V/'pre_signature.sha256').read_text().startswith('9349bb50ea31f1ea368c0d59f1851696259450984de76a6cb85233cd99730dfa')
assert hashlib.sha256((ROOT/'cad/assembly/Eli_Belinde_master.step').read_bytes()).hexdigest()=='02900207751f69d373bc26a8c39fe3ad52340756827303d94ad0709f5dbb36df'
delta=list(csv.DictReader((V/'signature_delta.csv').open()))
assert len(delta)==139 and max(float(row['max_normalized_difference']) for row in delta)<1e-6
parts=load()
bb={k:bounds(s) for k,s in parts.items()}
prior=list(csv.reader((V/'static_pre_signature.csv').open()))
lookup={(a,b):r for a,b,*r in prior[1:]}
rows=[]
for a,b in itertools.combinations(parts,2):
    g=gap(bb[a],bb[b])
    if g>2:continue
    if 'F09-01' in (a,b):
        print(a,b,flush=True)
        u,v=parts[a],parts[b]
        d=u.distance_to(v)
        vol=common(u,v) if all(min(bb[a][i+3],bb[b][i+3])-max(bb[a][i],bb[b][i])>1e-7 for i in range(3)) else 0
        rows.append([a,b,g,d,vol])
    else:
        prev=lookup[(a,b)]
        assert abs(float(prev[0])-g)<1e-5
        rows.append([a,b,*prev])
assert len(rows)==362 and all(float(t[-1])<1e-5 for t in rows)
table(V/'static.csv',prior[0],rows)
print('Final',len(rows))
checks=[]
for p in sorted((ROOT/'cad/step').glob('M*.step')):
    r=import_step(p)
    for o in r.children:
        k=o.label[:6]
        de=max(abs(i-j) for i,j in zip(bounds(o),M[k]['OD_bounds']))
        ve=abs(o.volume/M[k]['volume']-1)
        assert o.is_valid and len(o.solids())==1 and de<.01 and ve<1e-4
        checks.append((k,p.name,de,ve))
    print(p.name,len(r.solids()),flush=True)
assert sorted(x[0] for x in checks)==sorted(M)
table(V/'module_readback.csv',['part','module','bound_error_mm','relative_volume_error'],checks)
