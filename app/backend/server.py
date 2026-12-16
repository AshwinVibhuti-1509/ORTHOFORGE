"""Loopback-only local API; CAD operations run in a disposable child process."""
import asyncio, json, os, secrets, sys, tempfile
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.requests import ClientDisconnect
from backend.catalogue import CATALOGUE, AVAILABLE
ROOT=Path(__file__).resolve().parents[1]
HOST='127.0.0.1:8765';ORIGIN='http://'+HOST
MAX_BYTES=10*1024*1024
UPLOAD_TIMEOUT=20
WORKER_TIMEOUT=60
MODELS=AVAILABLE
TOKEN=secrets.token_urlsafe(32)
LOCK=asyncio.Lock()
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)

@app.middleware('http')
async def guard(request,call_next):
    if request.headers.get('host')!=HOST or request.headers.get('origin') not in (None,ORIGIN):return JSONResponse({'detail':'Local origin required'},403)
    response=await call_next(request)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob: data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    return response

async def run_worker(command, *, cwd, env, deadline, log_path):
    # Stderr goes to a private file rather than an unbounded in-memory pipe.
    with log_path.open('wb') as log:
        proc=await asyncio.create_subprocess_exec(*command,cwd=cwd,env=env,stdout=asyncio.subprocess.DEVNULL,stderr=log)
        try:
            await asyncio.wait_for(proc.wait(),deadline)
        except (TimeoutError, asyncio.CancelledError):
            if proc.returncode is None:
                try:proc.kill()
                except ProcessLookupError:pass
            await proc.wait()
            raise
    with log_path.open('rb') as log:
        log.seek(max(0,log_path.stat().st_size-2000));tail=log.read().decode(errors='replace')
    return proc.returncode,tail

@app.get('/api/bootstrap')
def bootstrap():
    return {'token':TOKEN,'fixtures':CATALOGUE,'supported':MODELS,'status':'Local B-rep engine · Academic1 · reconstructed RVCE models · acceptance pending'}

@app.post('/api/project')
async def project(request:Request,model:str='OF-S04',front:str='-Y',convention:str='First angle',scale:str='auto',hidden:bool=True):
    if not secrets.compare_digest(request.headers.get('x-orthoforge-token',''),TOKEN):raise HTTPException(403,'Invalid local request token')
    if model not in (*MODELS,'upload') or front not in ('-Y','+Y','-X','+X') or convention not in ('First angle','Third angle') or scale not in ('auto','1','0.5','0.2','2'):
        raise HTTPException(400,'Unsupported model or configuration')
    if LOCK.locked():raise HTTPException(409,'A CAD request is already running')
    async with LOCK:
        with tempfile.TemporaryDirectory(prefix='orthoforge-') as tmp:
            root=Path(tmp)
            if model=='upload':
                if request.headers.get('content-type','').split(';')[0]!='application/octet-stream':raise HTTPException(415,'Send STEP/STP bytes')
                if request.headers.get('x-file-extension','').lower() not in ('.step','.stp'):raise HTTPException(400,'Only STEP/STP input is admitted')
                length=request.headers.get('content-length')
                if length is not None:
                    try:n=int(length)
                    except ValueError:raise HTTPException(400,'Invalid upload length')
                    if n>MAX_BYTES:raise HTTPException(413,'STEP exceeds 10 MiB')
                    if n<=0:raise HTTPException(400,'Empty input')
                size=0
                try:
                    async with asyncio.timeout(UPLOAD_TIMEOUT):
                        with (root/'input.step').open('wb') as f:
                            async for chunk in request.stream():
                                size+=len(chunk)
                                if size>MAX_BYTES:raise HTTPException(413,'STEP exceeds 10 MiB')
                                f.write(chunk)
                except TimeoutError:raise HTTPException(408,'Upload deadline exceeded')
                except ClientDisconnect:raise HTTPException(400,'Upload disconnected')
                if size==0:raise HTTPException(400,'Empty input')
            (root/'request.json').write_text(json.dumps({'model':model,'front':front,'convention':convention,'scale':None if scale=='auto' else float(scale),'hidden':hidden}))
            env=os.environ.copy();env['PYTHONPATH']=str(ROOT/'shared')
            try:
                code,err=await run_worker([sys.executable,'-m','backend.worker',str(root)],cwd=ROOT,env=env,deadline=WORKER_TIMEOUT,log_path=root/'worker.log')
            except TimeoutError:raise HTTPException(504,'CAD worker exceeded deadline')
            except OSError as exc:
                print('CAD worker startup failed:',type(exc).__name__,file=sys.stderr)
                raise HTTPException(503,'Unable to start CAD worker')
            if code!=0:
                print('CAD worker failed:',code,err,file=sys.stderr)
                raise HTTPException(422,'CAD generation rejected or failed. See local server console for details.')
            result=root/'result.json'
            if not result.is_file() or result.stat().st_size>32*1024*1024:raise HTTPException(422,'Output unavailable or exceeds resource limit')
            try:return JSONResponse(json.loads(result.read_text(encoding='utf-8')))
            except (ValueError,OSError):raise HTTPException(422,'Invalid CAD worker output')

app.mount('/',StaticFiles(directory=ROOT/'frontend',html=True),name='frontend')
