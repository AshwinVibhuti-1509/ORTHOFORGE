"""Generate genuine fixture sources, drawings and auditable readback results."""
import sys,json,platform,importlib.metadata as md,hashlib
from pathlib import Path
from dataclasses import asdict
root=Path(__file__).resolve().parents[1];sys.path[:0]=[str(root),str(root/'shared'),str(root/'tests')]
from backend.geometry import SUPPORTED,roundtrip,drawing,bounds,passing
from backend.render import svg,pdf
from backend.verify_output import verify_svg,verify_pdf
from test_cad import adapted
from native_oracles import check_fixture
out=root/'evidence'/'rc1';out.mkdir(parents=True,exist_ok=True)
steps=root/'fixtures'/'steps';steps.mkdir(parents=True,exist_ok=True)
summary={'platform':platform.platform(),'python':sys.version,'packages':{n:md.version(n) for n in ('cadquery','cadquery-ocp','fastapi','uvicorn','reportlab','pypdf')},'freecad_imported':any(k=='FreeCAD' or k.startswith('FreeCAD.') for k in sys.modules),'fixtures':{}}
digests={}
for fid in SUPPORTED:
    p=steps/(fid+'.step');s,sha=roundtrip(fid,p);l,v,c=drawing(s);oracle=check_fixture(fid,adapted(l,v));text=svg(l,v,fid,sha);data=pdf(l,v,fid,sha)
    sc=verify_svg(text,l,v);pc=verify_pdf(data,v)
    (out/(fid+'.svg')).write_text(text,encoding='utf-8');(out/(fid+'.pdf')).write_bytes(data)
    (out/(fid+'-geometry.json')).write_text(json.dumps({'layout':asdict(l),'views':v,'model_checks':c,'serialized_svg_checks':sc,'pdf_checks':pc,'independent_oracles':oracle},indent=2))
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
    digests[fid]=sha;summary['fixtures'][fid]={'dimensions':bounds(s).dimensions,'volume':s.Volume(),'solid_count':len(s.Solids()),'valid':s.isValid(),'step_sha256':sha,'scale':l.scale,'edge_counts':{k:{t:len(a) for t,a in r.items()} for k,r in v.items()},'model_checks_pass':passing(c),'svg_checks_pass':passing(sc),'pdf_checks':pc,'oracle_records':len(oracle),'source_unchanged':True}
    print(fid,'PASS: STEP / HLR / analytical oracle / SVG readback / PDF structure',flush=True)
(steps/'STEP-SHA256.json').write_text(json.dumps(digests,indent=2)+'\n');(out/'FEASIBILITY.json').write_text(json.dumps(summary,indent=2)+'\n')
