"""Static, shared-datum assembly runner for NX 2206 / v2.

Journal arguments are the directory containing assembly.json and build or reopen.
All input prototypes are already in their nominal assembly coordinates in mm.
Run each mode in a fresh, isolated batch session. Never modifies input designs.
"""
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import sys
import traceback
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ['NXH_DIR'])
import NXOpen
import nxh as h
import nxf as f
import nxa as a

PALETTE = (36, 112, 186, 65, 144, 93, 31, 157, 108, 49, 167, 75)
IDENTITY = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
EPS = 1e-5  # numerical coincidence screen in mm, not an allowance for fit



def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with Path(path).open('rb') as src:
        val = hashlib.sha256()
        for buf in iter(lambda: src.read(1048576), b''):
            val.update(buf)
    return val.hexdigest()


def save_report(path, record):
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(record, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
    os.replace(str(tmp), str(path))


def read_spec(folder):
    spec = json.loads((folder / 'assembly.json').read_text(encoding='utf-8-sig'))
    name = spec['name']
    valid = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]*')
    require(valid.fullmatch(name) and not name.lower().endswith('.prt'), 'Invalid assembly stem')
    parts = {}
    for item in spec['parts']:
        path = folder / item
        require(valid.fullmatch(item) and path.suffix.lower() == '.prt', 'Use sibling PRT filenames')
        require(path.is_file() and path.resolve().parent == folder, 'Missing or external PRT ' + item)
        parts[path.stem] = path
    names = {key.upper() for key in parts}
    require(parts and name.upper() not in names and len(names) == len(spec['parts']), 'Duplicate or empty input')
    contacts = set()
    for pair in spec.get('contacts', []):
        require(len(pair) == 2 and pair[0] != pair[1] and set(pair) <= parts.keys(), 'Unknown contact ' + str(pair))
        contacts.add(tuple(sorted(pair)))
    colors = {key: spec.get('colors', {}).get(key, PALETTE[i % len(PALETTE)]) for i, key in enumerate(parts)}
    require(all(isinstance(v, int) and 1 <= v <= 216 for v in colors.values()), 'NX colour outside 1..216')
    step_mode = spec.get('step_mode','native')
    require(step_mode in ('native','split'), 'step_mode must be native or split')
    return name, parts, contacts, colors, step_mode


def color_component(comp, value):
    display = h.S.DisplayManager.NewDisplayModification()
    try:
        display.ApplyToAllFaces = True
        display.ApplyToOwningParts = False
        display.NewColor = value
        display.Apply([comp])
    finally:
        display.Dispose()


def make_assembly(master, prototypes, colors):
    require(not master.exists(), 'Use an empty revision for the master assembly')
    assy = a.new_assembly(str(master))
    for idx, (name, path) in enumerate(prototypes.items()):
        comp = a.add_component(assy, str(path), name)
        a.load_fully([comp], update=False)
        require(comp.ReferenceSet.upper() == 'MODEL', 'Reference set of ' + name)
        a.fix(assy, comp, 'GROUND_%03d' % (idx + 1))
        color_component(comp, colors[name])
    require(h.update('Update assembly') == 0, 'Assembly update failed')
    assy.ModelingViews.WorkView.Fit()
    # Keep all prototype files byte-identical.
    status = assy.Save(NXOpen.BasePart.SaveComponents.FalseValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
    try:
        require(master.is_file() and master.stat().st_size > 0, 'Master PRT not saved')
    finally:
        status.Dispose()
    return assy


def preload_datum(folder, report):
    # V2-DATUM is an interpart expression source, never an assembly occurrence.
    path = folder/'V2-DATUM.prt'
    if not path.is_file():
        return None
    require(path.resolve().parent==folder, 'Datum outside package')
    src=h.open_part(str(path),full=True)
    require(not h.LOAD_STATUS and Path(src.FullPath).resolve()==path, 'Datum load failed')
    a.load_fully([src],update=False)
    require(src.IsFullyLoaded and src.PartUnits==NXOpen.BasePart.Units.Millimeters, 'Datum must be fully loaded in mm')
    report['datum']=dict(file=path.name, sha256=digest(path), fully_loaded=True,
                         assembly_component=False, units='mm')
    return src


def open_master(master):
    loading = h.S.Parts.LoadOptions
    old = loading.ComponentLoadMethod
    try:
        # Resolve the actual package, including when moved as a single folder.
        if hasattr(NXOpen.LoadOptions.LoadMethod, 'FromDirectory'):
            loading.ComponentLoadMethod = NXOpen.LoadOptions.LoadMethod.FromDirectory
        assy = h.open_part(str(master), full=True)
        require(not h.LOAD_STATUS, 'Missing components: ' + repr(h.LOAD_STATUS))
        return assy
    finally:
        loading.ComponentLoadMethod = old


def bounds(records):
    return [min(b[i] for b in records) if i < 3 else max(b[i] for b in records) for i in range(6)]


def inspect(assy, prototypes, colors, report):
    report['unit_enum'] = str(assy.PartUnits)
    require(assy.PartUnits == NXOpen.BasePart.Units.Millimeters, 'Nonmetric assembly: ' + str(report['unit_enum']))
    children = list(assy.ComponentAssembly.RootComponent.GetChildren())
    require(len(children) == len(prototypes), 'Component count')
    refs = {c.Name.upper(): c for c in children}
    require(set(refs) == {k.upper() for k in prototypes}, 'Unexpected occurrence names')
    report['component_count'] = len(children)
    report['fully_loaded_now'] = a.load_fully(children, update=False)
    report['update_errors'] = h.update('Recheck shared datum')
    require(report['update_errors'] == 0, 'Regeneration errors')
    report['components'] = {}
    occurrences = {}
    for key, path in prototypes.items():
        comp = refs[key.upper()]
        part = comp.Prototype
        require(part.IsFullyLoaded, key + ' partial load')
        require(part.PartUnits == NXOpen.BasePart.Units.Millimeters, key + ' nonmetric prototype')
        require(Path(part.FullPath).resolve() == path, key + ' resolved outside the package')
        require(not comp.GetChildren(), key + ' nested assembly unsupported')
        require(comp.ReferenceSet.upper() == 'MODEL', key + ' missing MODEL reference set')
        origin, rot = a.frame(comp)
        require(all(abs(v) < EPS for v in origin) and
                all(abs(rot[i][j]-IDENTITY[i][j]) < 1e-8 for i in range(3) for j in range(3)),
                key + ' moved away from common datum')
        errors = h.feature_errors(part)
        top, internal = h.top_features(part)
        record = dict(file=path.name, sha256=digest(path), units='mm', origin=origin,
                      rotation=rot, refset=comp.ReferenceSet, color_index=int(comp.Color),
                      requested_color=colors[key], feature_errors=errors, internal=internal,
                      features=[dict(type=t.FeatureType, name=t.Name or t.GetFeatureName()) for t in top],
                      feature_counts=dict(Counter(t.FeatureType for t in top)), bodies=[])
        report['components'][key] = record
        bodies = h.solids(part)
        require(bodies and not errors, key + ' feature errors or no solids')
        occurrences[key] = []
        for b in bodies:
            occ = a.occ(comp, b)
            bb = h.bbox(occ)
            v = h.volume(part, b)
            require(math.isfinite(v) and v > 0, key + ' nonpositive volume')
            record['bodies'].append(dict(name=b.Name, bbox_mm=bb, volume_mm3=v))
            occurrences[key].append(occ)
        record['solid_count'] = len(bodies)
        record['bbox_mm'] = bounds([q['bbox_mm'] for q in record['bodies']])
        record['volume_mm3'] = sum(q['volume_mm3'] for q in record['bodies'])
    rows = list(report['components'].values())
    report['solid_count'] = sum(t['solid_count'] for t in rows)
    report['volume_sum_mm3'] = sum(t['volume_mm3'] for t in rows)
    report['bbox_mm'] = bounds([t['bbox_mm'] for t in rows])
    report['color_mismatches'] = [k for k, r in report['components'].items()
                                  if r['color_index'] != r['requested_color']]
    return refs, occurrences


def export_all(folder, name, assy, refs, report, previous=None):
    base = folder/'exports'
    for fmt in ('STEP', 'STL'):
        (base/fmt).mkdir(parents=True, exist_ok=True)
    old = (previous or {}).get('exports', {})
    entries = report['exports'] = {}
    for key in [name] + list(report['components']):
        step = base/'STEP'/(key+'.step')
        stl = base/'STL'/(key+'.stl')
        by_nx = key == name or report['step_mode'] == 'native'
        entry = dict(step=step.relative_to(folder).as_posix(), stl=stl.relative_to(folder).as_posix(),
                     step_source='NX AP214' if by_nx else 'OCCT split of NX AP214',
                     stl_source='OCCT tessellation in exchange_check.py',unit_assumption='mm')
        if by_nx:
            if step.exists():
                require(old.get(key,{}).get('step_sha256')==digest(step),
                        'Unverified existing STEP. Preserve separately before resuming: '+step.name)
            else:
                part = assy if key==name else refs[key.upper()].Prototype
                f.step_export(part, str(step), ap242=False, save=False, timeout=90)
            schema = f.step_schema(str(step))
            require(schema == 'AP214', 'Invalid STEP ' + key)
            entry.update(schema=schema, step_sha256=digest(step))
        entries[key] = entry
        # Retain checksums of previously verified exports on a partial restart.
        if by_nx:
            save_report(folder/'build.json', dict(report, exports=dict(old, **entries)))


def pair_report(assy, occs, intended, components):
    rows = []
    for left, right in itertools.combinations(occs, 2):
        pair = tuple(sorted([left, right]))
        row = dict(pair=[left, right], intended_contact=pair in intended, tests=0, method='UF minimum distance',
                   min_mm=None, overlap_mm3=0.0, findings=[])
        rows.append(row)
        hard = touch = False
        for (i,b1),(j,b2) in itertools.product(enumerate(occs[left]), enumerate(occs[right])):
            row['tests'] += 1
            try:
                gap = h.min_dist(b1, b2)
                require(math.isfinite(gap) and gap >= 0, 'Invalid minimum distance')
                if row['min_mm'] is None or gap < row['min_mm']:
                    row['min_mm'] = gap
                    row['closest_body_indices'] = [i, j]
                if gap <= .01:
                    row['method'] = 'UF minimum distance + NX SimpleInterference for gaps <= 0.01 mm'
                    kind, volumes = a.simple_interference(assy, b1, b2)
                    row['findings'].append(dict(bodies=[i,j], result=kind, volumes_mm3=volumes))
                    row['overlap_mm3'] += sum(volumes)
                    hard |= kind == 'InterferenceExists'
                    touch |= kind == 'OnlyEdgesOrFacesInterfere'
                    require(kind in ('InterferenceExists', 'OnlyEdgesOrFacesInterfere', 'NoInterference'),
                            'Unrecognized result '+str(kind))
                    require(gap > EPS or kind != 'NoInterference', 'Zero distance, NX returned no contact')
            except Exception as exc:
                row.setdefault('errors', []).append(str(exc))
        # NX may report identical coincident solids as a contact. Same input
        # bytes plus the independently verified identity poses imply overlap.
        if components[left]['sha256'] == components[right]['sha256']:
            row['coincident_source_prts'] = True
            row['overlap_mm3'] = components[left]['volume_mm3']
            hard = True
        row['status'] = ('HARD' if hard else 'OPEN' if row.get('errors') else
                         'DESIGN_CONTACT' if touch and pair in intended else 'UNLISTED_CONTACT' if touch else
                         'MISSING_CONTACT' if pair in intended else 'SEPARATE')
    return dict(scope='Static pairs of components only. Tolerance stack and all movement remain open.',
                pair_count=len(rows), counts=dict(Counter(v['status'] for v in rows)), pairs=rows,
                unresolved=sum(v['status'] not in ('DESIGN_CONTACT','SEPARATE') for v in rows))


def run(root, mode):
    require(h.S.IsBatch, 'Use a dedicated batch session')
    require(mode in ('build','resume','reopen'), 'Expected build, resume or reopen')
    folder = Path(root).resolve()
    require(folder.is_dir(), 'Missing assembly directory')
    logfile = folder/('build.json' if mode=='resume' else mode+'.json')
    previous = None
    if mode=='resume':
        previous = json.loads(logfile.read_text(encoding='utf-8'))
        require(previous.get('components') and previous.get('master_sha256'), 'Recreate in a new revision')
    if mode=='build':
        require(not logfile.exists(), 'Existing build.json. Use resume or a fresh revision.')
    record = dict(mode=mode, result='FAIL', pid=os.getpid(), units='mm', batch=True)
    loading=h.S.Parts.LoadOptions
    load_state=(loading.ComponentLoadMethod,loading.UsePartialLoading,loading.ComponentsToLoad)
    try:
        require(h.S.Parts.Work is None, 'Use a new batch session before opening the package')
        name, prototypes, contacts, colors, step_mode = read_spec(folder)
        require('V2-DATUM' not in (k.upper() for k in prototypes),'Remove V2-DATUM from the occurrence list')
        loading.UsePartialLoading=False
        loading.ComponentsToLoad=NXOpen.LoadOptions.LoadComponents.All
        if hasattr(NXOpen.LoadOptions.LoadMethod,'FromDirectory'):
            loading.ComponentLoadMethod=NXOpen.LoadOptions.LoadMethod.FromDirectory
        datum=preload_datum(folder,record)
        master = folder/(name+'.prt')
        record.update(name=name, file=master.name, step_mode=step_mode)
        if previous:
            record['exports'] = previous.get('exports',{})
        before = {k:digest(p) for k,p in prototypes.items()}
        if mode == 'build':
            require(not master.exists(), 'Existing assembly. Start a separate revision.')
            assy = make_assembly(master, prototypes, colors)
        else:
            expected = previous or json.loads((folder/'build.json').read_text(encoding='utf-8'))
            require(expected.get('datum')==record.get('datum'), 'Missing or changed datum')
            require(expected['name']==name and set(expected['components'])==set(prototypes), 'Input set changed')
            require(expected.get('step_mode','native')==step_mode, 'Step mode changed')
            if mode=='reopen':
                require(expected['result']=='PASS' and expected['pid'] != record['pid'], 'Prior build or process')
            require(expected['master_sha256']==digest(master), 'Assembly changed after build')
            require(all(expected['components'][k]['sha256']==v for k,v in before.items()), 'Changed input file')
            assy = open_master(master)
        record['master_sha256'] = digest(master)
        refs, occs = inspect(assy, prototypes, colors, record)
        if mode in ('build','resume'):
            save_report(logfile, record)
            export_all(folder, name, assy, refs, record, previous)
        else:
            for key, comp in record['components'].items():
                old = expected['components'][key]
                require(comp['solid_count']==old['solid_count'] and
                        abs(old['volume_mm3']-comp['volume_mm3']) <= 1e-6*old['volume_mm3'] and
                        max(abs(v-u) for v,u in zip(comp['bbox_mm'],old['bbox_mm'])) <= .001, 'Shape drift '+key)
            pairs = pair_report(assy, occs, contacts, record['components'])
            save_report(folder/'pairs.json',pairs)
            record['pair_counts'] = pairs['counts']
            record['pair_review'] = 'OPEN' if pairs['unresolved'] else 'CLEAR_STATIC_SCREEN'
            if pairs['counts'].get('HARD'):
                record['pair_review'] = 'FAIL_HARD'
        if datum is not None:
            require(record['datum']['sha256']==digest(folder/'V2-DATUM.prt'),'Datum changed')
        require(before == {k:digest(p) for k,p in prototypes.items()}, 'Prototype modified by assembly')
        record['input_prts_unchanged'] = True
        record['result'] = 'PASS'
    except Exception:
        record['error'] = traceback.format_exc().replace(str(folder),'.')
        raise
    finally:
        loading.ComponentLoadMethod, loading.UsePartialLoading, loading.ComponentsToLoad = load_state
        if previous and record['result']!='PASS':
            save_report(folder/'resume-error.json',record)
        else:
            save_report(logfile,record)
    return record


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
