"""Create actual STEP, exact-mode HLR record, SVG and vector PDF evidence."""
from pathlib import Path
import sys,json,platform,importlib.metadata as md,hashlib
root=Path(__file__).resolve().parents[1];sys.path[:0]=[str(root),str(root/'shared'),str(root/'tests')]
from backend.geometry import *
from backend.render import svg,pdf
from test_cad import adapted
from native_oracles import check_fixture
from dataclasses import asdict
out=root/'evidence';summary={'platform':platform.platform(),'python':sys.version,'packages':{n:md.version(n) for n in ['cadquery','cadquery-ocp','fastapi','uvicorn','reportlab','pypdf']},'freecad_imported':any(k=='FreeCAD' or k.startswith('FreeCAD.') for k in sys.modules),'fixtures':{}}
for fid in M01_FIXTURES:
    p=out/(fid+'.step');s,sha=roundtrip(fid,p);l,v,c=drawing(s,scale=1);oracle=check_fixture(fid,adapted(l,v));(out/(fid+'.svg')).write_text(svg(l,v,fid));(out/(fid+'.pdf')).write_bytes(pdf(l,v,fid));(out/(fid+'-geometry.json')).write_text(json.dumps({'layout':asdict(l),'views':v,'checks':c,'independent_oracles':oracle},indent=2));summary['fixtures'][fid]={'dimensions':bounds(s).dimensions,'volume':s.Volume(),'valid':s.isValid(),'solid_count':len(s.Solids()),'step_sha256':sha,'edge_counts':{k:{t:len(a) for t,a in r.items()} for k,r in v.items()},'checks_passed':passing(c),'oracle_records':len(oracle),'source_unchanged':hashlib.sha256(p.read_bytes()).hexdigest()==sha}
(out/'FEASIBILITY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
