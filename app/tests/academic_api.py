"""Bounded genuine loopback selection test for the academic catalogue.
By default exercises representative models; --all executes all 21 sequentially.
"""
import base64,hashlib,json,subprocess,sys,time,urllib.request
from pathlib import Path
from io import BytesIO
import xml.etree.ElementTree as ET
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];URL='http://127.0.0.1:8765';R=ROOT/'runtime-evidence';R.mkdir(exist_ok=True)
specs=json.loads((ROOT/'fixtures'/'RVCE-ACADEMIC-SPECIFICATIONS.json').read_text(encoding='utf-8'))
with (R/'ACADEMIC-API-SERVER.txt').open('w') as log:
    proc=subprocess.Popen([sys.executable,str(ROOT/'scripts'/'start.py')],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            if proc.poll() is not None:raise RuntimeError('Server failed startup')
            try:
                with urllib.request.urlopen(URL+'/api/bootstrap',timeout=.5) as r:boot=json.load(r);break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Server not ready')
        assert len(boot['supported'])==38 and set(specs)<=set(boot['supported']);print('PASS catalogue: 38 selectable models, 21 academic',flush=True)
        ids=list(specs) if '--all' in sys.argv else ['RV-ISO-04','RV-ORTH-05','RV-EX-01']
        for fid in ids:
            q=urllib.parse.urlencode({'model':fid,'front':specs[fid]['front']});req=urllib.request.Request(URL+'/api/project?'+q,data=b'',headers={'X-Orthoforge-Token':boot['token']},method='POST')
            with urllib.request.urlopen(req,timeout=75) as resp:r=json.load(resp)
            assert r['name']==fid and r['valid'] and r['solids']==1 and r['mesh']['triangles'];assert r['source_sha256']==hashlib.sha256((ROOT/'fixtures'/'steps'/(fid+'.step')).read_bytes()).hexdigest();assert len(r['views'])==4;assert max(abs(a-b) for a,b in zip(r['dimensions'],specs[fid]['dimensions']))<=.01
            ET.fromstring(r['svg']);assert len(PdfReader(BytesIO(base64.b64decode(r['pdf']))).pages)==1
            with urllib.request.urlopen(URL+'/assets/models/'+fid+'.svg',timeout=5) as resp:ET.fromstring(resp.read())
            print('PASS '+fid+' actual HTTP worker, mesh, STEP hash, SVG/PDF, thumbnail',flush=True)
        print('Complete academic HTTP model checks:',len(ids),flush=True)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
