"""Optional real-browser acceptance; no mock responses. Browser zoom 125% also requires manual check.
Run from installed root: python -B tests/browser_ux1.py (Playwright optional).
"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; URL='http://127.0.0.1:8765'; R=ROOT/'runtime-evidence'; R.mkdir(exist_ok=True)
SIZES=[(1280,720),(1366,768),(1440,900),(1536,864),(1920,1080),(2560,1440)]
with (R/'UX1-BROWSER-SERVER.txt').open('w') as log:
    proc=subprocess.Popen([sys.executable,str(ROOT/'scripts'/'start.py')],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            if proc.poll() is not None: raise RuntimeError('Local server failed to start')
            try:
                with urllib.request.urlopen(URL+'/api/bootstrap',timeout=.5) as response: json.load(response); break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Startup deadline exceeded')
        for path in ('/workstation.css','/workstation.js','/app.js'):
            with urllib.request.urlopen(URL+path,timeout=5) as response:
                assert response.status==200 and len(response.read())>100
                print('PASS HTTP static '+path,flush=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.getenv('ORTHOFORGE_CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').is_file() else None),args=['--disable-dev-shm-usage'])
            page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(URL,wait_until='domcontentloaded',timeout=10000)
            page.wait_for_selector('#status.ok',timeout=90000);page.wait_for_function("document.querySelector('#drawing').naturalWidth>0")
            def bounds(w,h,tag,desktop):
                page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(200)
                r=page.evaluate('''()=>{const d=document.documentElement,rect=id=>{const e=document.getElementById(id),r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth}};return {width:innerWidth,height:innerHeight,scrollWidth:d.scrollWidth,scrollHeight:d.scrollHeight,generate:rect('generate'),mesh:rect('mesh'),paper:rect('paper'),drawing:rect('drawing'),webgl:[document.querySelector('#mesh').width,document.querySelector('#mesh').height],model:document.querySelector('#model').value,scale:document.querySelector('#scale').value}}''')
                print(tag,json.dumps(r),flush=True);assert r['scrollWidth']<=w+1,(tag,'horizontal overflow',r)
                if desktop:
                    assert r['scrollHeight']<=h+1,(tag,'document overflow',r)
                    g=r['generate'];assert g['x']>=0 and g['y']>=0 and g['right']<=w+1 and g['bottom']<=h+1
                    assert r['mesh']['right']<=r['paper']['x']+1,(tag,'panel overlap')
                    m=r['mesh'];assert m['w']>0 and m['h']>0;assert abs(r['webgl'][0]/r['webgl'][1]-m['w']/m['h'])<.02
                    d=r['drawing'];assert d['w']>0 and d['h']>0 and abs(d['w']/d['h']-297/210)<.01
                page.screenshot(path=str(R/(tag+'.png')))
            for w,h in SIZES: bounds(w,h,f'UX1-{w}x{h}',True)
            for w,h in SIZES: # CSS viewport approximation only; not actual browser zoom.
                x,y=round(w/1.25),round(h/1.25);bounds(x,y,f'UX1-125pct-equivalent-{x}x{y}',x>=1000 and y>=600)
            for w,h in [(1280,620),(1366,650),(390,844)]: bounds(w,h,f'UX1-reduced-{w}x{h}',w>=1000 and h>=600)
            page.set_viewport_size({'width':1366,'height':768});page.wait_for_timeout(150)
            original=page.locator('#drawing').get_attribute('src'); settings=page.locator('#model').input_value()
            page.locator('#navToggle').click();assert page.locator('body').evaluate("e=>e.classList.contains('nav-collapsed')");page.locator('#navToggle').click()
            page.locator('#splitHandle').focus();before=page.locator('#splitHandle').get_attribute('aria-valuenow');page.keyboard.press('ArrowRight');assert page.locator('#splitHandle').get_attribute('aria-valuenow')!=before
            for control,panel in [('maximizeMesh','drawingPanel'),('maximizeDrawing','meshPanel')]:
                page.locator('#'+control).click();assert page.locator('#'+panel).is_hidden();page.locator('#restoreSplit').click();assert page.locator('#'+panel).is_visible()
            page.locator('#compactToggle').click();page.locator('#focusToggle').click();page.locator('#focusToggle').click();page.locator('#compactToggle').click()
            assert page.locator('#drawing').get_attribute('src')==original and page.locator('#model').input_value()==settings
            page.locator('[data-page=lab]').click();page.locator('#labScalePanelTab').click();assert page.locator('#simLength').is_visible();page.locator('#labScalePanelTab').focus();page.keyboard.press('Home');assert page.locator('#coordinates').is_visible()
            for section in ['overview','library','inspector','canvas','export','challenge','presentation']:
                page.locator(f'[data-page={section}]').click();assert page.locator('#'+section).is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1 && document.documentElement.scrollHeight<=innerHeight+1');page.screenshot(path=str(R/f'UX1-{section}.png'))
            assert not errors,errors;browser.close();print('PASS: actual browser layout and UI actions; actual 125% browser zoom still manual.')
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
