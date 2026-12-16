from pathlib import Path
import os,sys,webbrowser,threading
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path[:0]=[str(root),str(root/'shared')]
import uvicorn
if __name__=='__main__':
    # Opening browser is optional; manual URL remains available if startup fails.
    print('ORTHOFORGE: http://127.0.0.1:8765')
    uvicorn.run('backend.server:app',host='127.0.0.1',port=8765,workers=1,proxy_headers=False)
