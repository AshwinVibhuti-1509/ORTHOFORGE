"""In-process ASGI admission/deadline checks (not network or browser execution)."""
import asyncio,unittest,tempfile,sys,os
from pathlib import Path
from unittest.mock import patch
from backend import server

async def request(receive,headers=None):
    scope={'type':'http','asgi':{'version':'3.0','spec_version':'2.4'},'http_version':'1.1','method':'POST','scheme':'http','path':'/api/project','raw_path':b'/api/project','query_string':b'model=upload','root_path':'','headers':headers or [(b'host',server.HOST.encode()),(b'x-orthoforge-token',server.TOKEN.encode()),(b'content-type',b'application/octet-stream'),(b'x-file-extension',b'.step')],'client':('127.0.0.1',50000),'server':('127.0.0.1',8765)}
    messages=[]
    async def send(msg):messages.append(msg)
    await asyncio.wait_for(server.app(scope,receive,send),3)
    return next(m['status'] for m in messages if m['type']=='http.response.start')

class Security(unittest.TestCase):
    def test_upload_deadline(self):
        async def run():
            sent=False
            async def receive():
                nonlocal sent
                if not sent:sent=True;return {'type':'http.request','body':b'ISO','more_body':True}
                await asyncio.sleep(1);return {'type':'http.request','body':b'', 'more_body':False}
            with patch.object(server,'UPLOAD_TIMEOUT',.05):self.assertEqual(await request(receive),408)
            self.assertFalse(server.LOCK.locked())
        asyncio.run(run())
    def test_stream_size_without_length(self):
        async def run():
            async def receive():return {'type':'http.request','body':b'x'*11,'more_body':False}
            with patch.object(server,'MAX_BYTES',10):self.assertEqual(await request(receive),413)
            self.assertFalse(server.LOCK.locked())
        asyncio.run(run())
    def test_cancelled_worker_is_reaped(self):
        async def run():
            with tempfile.TemporaryDirectory() as d:
                p=Path(d);marker=p/'late';task=asyncio.create_task(server.run_worker([sys.executable,'-c',f'import time;time.sleep(.6);open({str(marker)!r},"w").write("bad")'],cwd=p,env=os.environ.copy(),deadline=3,log_path=p/'log'))
                await asyncio.sleep(.1);task.cancel()
                with self.assertRaises(asyncio.CancelledError):await task
                await asyncio.sleep(.7);self.assertFalse(marker.exists())
        asyncio.run(run())
