"""Actual local HTTP test, no browser required; subprocesses execute CAD."""
import subprocess,sys,time,json,urllib.request,urllib.error,hashlib,base64,http.client
from pathlib import Path
from io import BytesIO
from pypdf import PdfReader
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];URL='http://127.0.0.1:8765'
runtime=ROOT/'runtime-evidence';runtime.mkdir(exist_ok=True)
log=(runtime/'API-SERVER.txt').open('w');proc=subprocess.Popen([sys.executable,str(ROOT/'scripts'/'start.py')],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT)
checks=[]
full='--all' in sys.argv
try:
    for _ in range(100):
        if proc.poll() is not None:raise RuntimeError('Server failed to start')
        try:
            with urllib.request.urlopen(URL+'/api/bootstrap',timeout=.5) as r:boot=json.load(r);break
        except OSError:time.sleep(.1)
    else:raise RuntimeError('Server not ready')
    token={'X-Orthoforge-Token':boot['token']}
    def req(path,headers=None,body=b'',code=200):
        q=urllib.request.Request(URL+path,data=body,headers=headers or {},method='POST')
        try:
            with urllib.request.urlopen(q,timeout=75) as r:assert r.status==code;return json.load(r)
        except urllib.error.HTTPError as e:assert e.code==code,(e.code,code);return None
    for path,head,body,code in [('/api/project',{},b'',403),('/api/project',{**token,'Origin':'https://example.invalid'},b'',403),('/api/project',{**token,'Host':'evil.example'},b'',403),('/api/project?model=unknown',token,b'',400),('/api/project?model=upload',{**token,'Content-Type':'application/octet-stream','X-File-Extension':'.FCStd'},b'bad',400),('/api/project?model=upload',{**token,'Content-Type':'application/octet-stream','X-File-Extension':'.step'},b'bad',422)]:
        req(path,head,body,code);checks.append(f'rejection {code} {path}')
    # Hold an incomplete upload in the first request; a separate request must be rejected.
    connection=http.client.HTTPConnection('127.0.0.1',8765,timeout=5)
    connection.putrequest('POST','/api/project?model=upload');connection.putheader('X-Orthoforge-Token',boot['token']);connection.putheader('Content-Type','application/octet-stream');connection.putheader('X-File-Extension','.step');connection.putheader('Content-Length','100');connection.endheaders();connection.send(b'x')
    try:
        time.sleep(.35);req('/api/project?model=OF-S01',token,b'',409);checks.append('concurrent CAD request rejected')
    finally:connection.close()
    time.sleep(.35)
    # Early size rejection is permitted to close the socket before a large body is sent.
    connection=http.client.HTTPConnection('127.0.0.1',8765,timeout=5)
    connection.putrequest('POST','/api/project?model=upload');connection.putheader('X-Orthoforge-Token',boot['token']);connection.putheader('Content-Type','application/octet-stream');connection.putheader('X-File-Extension','.step');connection.putheader('Content-Length',str(10*1024*1024+1));connection.endheaders()
    try:
        response=connection.getresponse();assert response.status==413;response.read();checks.append('oversize upload declared length rejected')
    finally:connection.close()
    results={}
    for model in (boot['supported'] if full else ['OF-S04']):
        r=req('/api/project?model='+model,token);assert r['valid'] and r['solids']==1 and r['mesh']['triangles'];assert len(r['views'])==4;ET.fromstring(r['svg']);assert len(PdfReader(BytesIO(base64.b64decode(r['pdf']))).pages)==1;checks.append(f'{model} genuine worker + mesh + SVG + PDF');results[model]=r
    source=(ROOT/'fixtures'/'steps'/'OF-S04.step').read_bytes();head={**token,'Content-Type':'application/octet-stream','X-File-Extension':'.step'}
    a=results['OF-S04'];b=req('/api/project?model=OF-S04&hidden=false',token)
    assert a['source_sha256']==b['source_sha256']==hashlib.sha256(source).hexdigest() and a['scale']==b['scale'] and a['front']==b['front'] and a['convention']==b['convention'];assert b['views']['Top']['hidden']==0 and a['views']['Top']['hidden']==2;assert all(a['views'][k]['visible']==b['views'][k]['visible'] for k in a['views']);checks.append('same frozen generated STEP source across hidden-line comparison')
    b=req('/api/project?model=upload&scale=0.5&convention=Third%20angle&hidden=false',head,source)
    assert a['source_sha256']==b['source_sha256']==hashlib.sha256(source).hexdigest();assert a['dimensions']==b['dimensions'];assert all(v['hidden']==0 for v in b['views'].values());assert all(a['views'][k]['visible']==b['views'][k]['visible'] for k in a['views']);assert b['scale']==.5 and b['convention']=='Third angle';checks.append('same uploaded source hidden/convention/scale change')
    if full:
        original=req('/api/project?model=upload&scale=1',head,source)
        assert original['source_sha256']==a['source_sha256'] and original['dimensions']==a['dimensions'] and original['views']==a['views'];checks.append('original M01 explicit scale-one upload')
    for path in ['/','/style.css','/app.js','/learning.js','/viewport.js','/lab.js','/sheet.js']:
        with urllib.request.urlopen(URL+path,timeout=5) as r:assert r.status==200 and len(r.read())>100;checks.append('static '+path)
    print('\n'.join('PASS '+x for x in checks));print('Actual API checks:',len(checks))
finally:
    print('Completed checks before cleanup:',len(checks),flush=True)
    if proc.poll() is None:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    log.close()
