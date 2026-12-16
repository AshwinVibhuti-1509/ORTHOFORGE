"""Isolated one-request CAD worker. Paths are fixed within a private temporary directory."""
import json, sys, hashlib, base64, shutil
from dataclasses import asdict
from pathlib import Path
from backend.geometry import build, read_step, bounds, drawing, mesh, AVAILABLE
from backend.render import svg,pdf
from backend.verify_output import verify_svg,verify_pdf
from orthoforge.domain.projection import scale_label


def main():
    root=Path(sys.argv[1]);q=json.loads((root/'request.json').read_text());p=root/'input.step'
    if q['model'] in AVAILABLE:
        # Use the genuinely generated, frozen fixture STEP bytes for every
        # configuration so comparisons retain the exact same source fingerprint.
        fixtures=Path(__file__).resolve().parents[1]/'fixtures'/'steps'
        expected=json.loads((fixtures/'STEP-SHA256.json').read_text())[q['model']]
        source=fixtures/(q['model']+'.step')
        shutil.copyfile(source,p)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('Fixture source fingerprint mismatch')
    before=hashlib.sha256(p.read_bytes()).hexdigest();s=read_step(p)
    l,vs,checks=drawing(s,q['front'],q['convention'],q['scale'],q['hidden'])
    if hashlib.sha256(p.read_bytes()).hexdigest()!=before:raise RuntimeError('Source bytes changed')
    name=q['model'] if q['model'] in AVAILABLE else 'Imported STEP'
    svg_text=svg(l,vs,name,before);pdf_bytes=pdf(l,vs,name,before)
    export_checks=verify_svg(svg_text,l,vs);pdf_checks=verify_pdf(pdf_bytes,vs)
    result={'name':name,'source_sha256':before,'dimensions':bounds(s).dimensions,'volume':s.Volume(),'faces':len(s.Faces()),'edges':len(s.Edges()),'solids':len(s.Solids()),'valid':s.isValid(),'scale':l.scale,'scale_label':scale_label(l.scale),'convention':l.convention,'front':l.front,'hidden':q['hidden'],'checks':checks,'svg_checks':export_checks,'sheet_layout':asdict(l),'pdf_checks':pdf_checks,'views':{k:{c:len(v[c]) for c in ('visible','hidden')} for k,v in vs.items()},'mesh':mesh(s),'svg':svg_text,'pdf':base64.b64encode(pdf_bytes).decode('ascii')}
    (root/'result.json').write_text(json.dumps(result,allow_nan=False),encoding='utf-8')

if __name__=='__main__':
    try:main()
    except Exception as e:
        # No traceback or arbitrary paths returned to the browser.
        print(type(e).__name__+': '+str(e)[:400],file=sys.stderr);sys.exit(1)
