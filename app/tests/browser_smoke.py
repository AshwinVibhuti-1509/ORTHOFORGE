"""Optional host browser integration test; uses actual HTTP/child CAD processes."""
import subprocess,sys,time,json,urllib.request,urllib.error,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
URL='http://127.0.0.1:8765'
runtime=ROOT/'runtime-evidence';runtime.mkdir(exist_ok=True)
log=(runtime/'BROWSER-SERVER.txt').open('w')
proc=subprocess.Popen([sys.executable,str(ROOT/'scripts'/'start.py')],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT)
checks=[]
try:
    for _ in range(100):
        if proc.poll() is not None:raise RuntimeError('Server failed to start')
        try:
            with urllib.request.urlopen(URL+'/api/bootstrap',timeout=.5) as r:boot=json.load(r);break
        except OSError:time.sleep(.1)
    else:raise RuntimeError('Server not ready')
    def rejected(path,headers,code,body=b''):
        req=urllib.request.Request(URL+path,data=body,headers=headers,method='POST')
        try:urllib.request.urlopen(req,timeout=10)
        except urllib.error.HTTPError as e:assert e.code==code,(e.code,code);checks.append(f'HTTP rejection {code}: {path}')
        else:raise AssertionError('Request unexpectedly accepted')
    rejected('/api/project',{},403)
    rejected('/api/project',{'Origin':'https://example.invalid','X-Orthoforge-Token':boot['token']},403)
    rejected('/api/project?model=unknown',{'X-Orthoforge-Token':boot['token']},400)
    rejected('/api/project?model=upload',{'X-Orthoforge-Token':boot['token'],'Content-Type':'application/octet-stream','X-File-Extension':'.FCStd'},400,b'bad')
    rejected('/api/project?model=upload',{'X-Orthoforge-Token':boot['token'],'Content-Type':'application/octet-stream','X-File-Extension':'.step'},422,b'bad')
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('ORTHOFORGE_CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').is_file() else None),args=['--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1440,'height':960},accept_downloads=True)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(URL,wait_until='domcontentloaded',timeout=10000);page.wait_for_selector('#status.ok',timeout=60000);page.wait_for_function("document.getElementById('drawing').complete && document.getElementById('drawing').naturalWidth > 0");checks.append('Default S04 generated over HTTP, SVG loaded')
        page.screenshot(path=str(runtime/'STUDIO.png'),full_page=True)
        page.locator('#mesh').focus();before=page.locator('#mesh').evaluate('c=>c.toDataURL()');page.keyboard.press('ArrowRight');after=page.locator('#mesh').evaluate('c=>c.toDataURL()');assert before!=after;checks.append('Keyboard orbit changes mesh rendering')
        page.locator('#hidden').uncheck();assert page.locator('#drawing').is_hidden();assert page.locator('#svgExport').is_disabled();page.locator('#generate').click();page.wait_for_selector('#status.ok',timeout=60000);checks.append('Hidden toggle invalidates old result and regenerates')
        page.select_option('#convention','Third angle');page.select_option('#scale','0.5');page.locator('#generate').click();page.wait_for_selector('#status.ok',timeout=60000);checks.append('Third angle and 1:2 regenerate')
        page.locator('[data-page=export]').click()
        with page.expect_download() as d:page.locator('#svgExport').click()
        d.value.save_as(str(runtime/'browser-export.svg'));assert (runtime/'browser-export.svg').stat().st_size>1000;checks.append('Actual browser SVG download')
        with page.expect_download() as d:page.locator('#pdfExport').click()
        d.value.save_as(str(runtime/'browser-export.pdf'));assert (runtime/'browser-export.pdf').read_bytes().startswith(b'%PDF-');checks.append('Actual browser PDF download')
        page.locator('[data-page=library]').click();assert page.locator('#cards .card').count()==len(boot['supported']);page.fill('#search','S09');assert page.locator('#cards .card').count()==1;page.locator('#cards .card button').click();page.wait_for_selector('#status.ok',timeout=60000);checks.append(f'{len(boot["supported"])} searchable specs; S09 generator works')
        page.locator('#model').select_option('upload');page.locator('#file').set_input_files(str(ROOT/'evidence'/'OF-S04.step'));page.locator('#generate').click();page.wait_for_selector('#status.ok',timeout=60000);checks.append('Genuine local STEP upload works')
        page.locator('[data-page=canvas]').click();page.select_option('#focusView','Front');page.locator('#guides').check();page.locator('#dimensions').check();assert page.locator('#canvasDrawing').is_visible();checks.append('Engineering Canvas focus and overlays')
        page.locator('[data-page=lab]').click();page.locator('#labProgress').fill('100');assert page.locator('#labSvg polygon').count()==4;page.select_option('#labConvention','Third angle');page.locator('#labReset').click();assert page.locator('#labProgress').input_value()=='0';checks.append('Lab convention and animation reset')
        page.locator('[data-page=challenge]').click();page.locator('#answers button').first.click();assert 'Correct' in page.locator('#feedback').inner_text();page.locator('#nextQuestion').click();assert 'QUESTION 2' in page.locator('#questionProgress').inner_text();checks.append('Challenge feedback and progression')
        page.locator('[data-page=presentation]').click();page.locator('#guideNext').click();assert 'STAGE 2' in page.locator('#stageProgress').inner_text();page.locator('#guideReset').click();assert 'STAGE 1' in page.locator('#stageProgress').inner_text();checks.append('Guide navigation and reset')
        page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(runtime/'STUDIO-NARROW.png'),full_page=True);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');checks.append('390px narrow layout no horizontal page overflow')
        assert not errors,errors;browser.close()
    print('\n'.join('PASS '+x for x in checks));print('Browser/API checks:',len(checks))
finally:
    if proc.poll() is None:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    log.close()
