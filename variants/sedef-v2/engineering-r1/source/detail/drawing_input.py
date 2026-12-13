"""Match full neutral STEP drawing input to NX and the separately verified OD-H24 solid."""
from pathlib import Path
import json,hashlib,sys
run,verify=map(Path,sys.argv[1:])
d=json.loads((run/'result.json').read_text(encoding='utf-8-sig'))
a=json.loads((verify/'assembly.json').read_text())
assert d['result']=='PASS' and d['untranslated']==['OD-H24']
assert a['sha256']==hashlib.sha256((verify/a['file']).read_bytes()).hexdigest()
flow=json.loads((verify/'solid_names.json').read_text())['OD-H24']
rows=d['bodies']+[dict(name='OD-H24',**flow)]
assert len(a['parts'])==len(rows) and {v['id'] for v in a['parts']}=={v['name'] for v in rows}
(verify/'targets.json').write_text(json.dumps(dict(result='PASS',source='NX plus separate OD-H24',sha256=a['sha256'],bodies=rows),indent=2)+'\n')
