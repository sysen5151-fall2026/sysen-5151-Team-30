"""Real local-model and fresh-browser acceptance. Does not replace or modify application code."""
import argparse, datetime as dt, hashlib, json, os, platform, re, sys, threading, time, urllib.request, urllib.error, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from server import make_server, MODEL, ollama
parser=argparse.ArgumentParser(); parser.add_argument('--executable'); args=parser.parse_args()
now=dt.datetime.now().astimezone(); stamp=now.strftime('%Y%m%d_%H%M%S'); out=ROOT/'live_evidence'/stamp; out.mkdir(parents=True,exist_ok=True)
result={'run_at':now.isoformat(),'platform':platform.platform(),'python':platform.python_version(),'model_requested':MODEL,'files':{},'checks':[],'notes':['Fresh browser context on the execution machine; not proof of a separate physical machine.','Live model requests use the actual Ollama adapter, never a test double.','Results apply only to the hashed candidate.']}
for name in ['server.py','Study Flow/studyflow_demo.html','tests/live_acceptance.py']:
    result['files'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
def record(id,status,**detail):
    result['checks'].append({'id':id,'status':status,**detail}); print(id,status,detail,flush=True)
def get(url,body=None,timeout=35):
    req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=timeout) as res: return res.status,json.loads(res.read())
    except urllib.error.HTTPError as e: return e.code,json.loads(e.read())
def save():
    (out/'acceptance_results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    with zipfile.ZipFile(ROOT/f'StudyFlow_Live_Evidence_{stamp}.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.iterdir()): z.write(f,f.name)
    print('Evidence:',ROOT/f'StudyFlow_Live_Evidence_{stamp}.zip',flush=True)
server=make_server(0); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start(); url=f'http://127.0.0.1:{server.server_port}'
try:
    try:
        _,version=get('http://127.0.0.1:11434/api/version',timeout=5); _,tags=get('http://127.0.0.1:11434/api/tags',timeout=5)
        model=next((x for x in tags.get('models',[]) if x.get('name')==MODEL or x.get('model')==MODEL),None)
        result['ollama_version']=version; result['model_info']=model
        record('LIVE-ENV','PASS' if model else 'NOT VERIFIED',model_available=bool(model),digest=model.get('digest') if model else None,expected_digest_prefix='65ec06548149',published_pin_matches=bool(model and model.get('digest','').startswith('65ec06548149')))
    except Exception as e: record('LIVE-ENV','NOT VERIFIED',error=str(e))
    fixture={'sessions':[{'id':1,'start':'2026-12-05T19:00:00.000Z','end':'2026-12-05T20:30:00.000Z','minutes':90}], 'shortfall_minutes':0}
    try:
        t=time.monotonic(); status,body=get(url+'/api/advice',fixture)
        ok=status==200 and body.get('status')=='accepted' and body.get('advice')=={'action':'follow_session','session_id':1,'end':fixture['sessions'][0]['end']}
        record('LIVE-01','PASS' if ok else ('NOT VERIFIED' if status==503 else 'FAIL'),http=status,response=body,elapsed_seconds=round(time.monotonic()-t,3),input=fixture)
    except Exception as e: record('LIVE-01','NOT VERIFIED',error=str(e))
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            opts={'headless':True}
            if args.executable: opts['executable_path']=args.executable
            else: opts['channel']='chrome'
            browser=p.chromium.launch(**opts); result['browser_version']=browser.version
            ctx=browser.new_context(viewport={'width':1440,'height':1000}); page=ctx.new_page();page.set_default_timeout(10000)
            page.on('dialog',lambda d:d.accept())
            try:
                response=page.goto(url+'/',wait_until='load',timeout=15000); assert response and response.ok
                page.locator('#skipGuide').click(timeout=5000)
                assert page.locator('#greeting').is_visible()
                page.screenshot(path=str(out/'01_launch.png'),full_page=True, animations="disabled"); record('BROWSER-01','PASS',http=response.status,url=url,profile='fresh isolated context')
                page.locator('[data-view=tasks]').click()
                while page.locator('[data-delete]').count(): page.locator('[data-delete]').first.click()
                page.locator('[data-view=availability]').click()
                while page.locator('[data-slot-delete]').count(): page.locator('[data-slot-delete]').first.click()
                tomorrow=page.evaluate('''() => {let d=new Date();d.setDate(d.getDate()+1);return {day:d.getDay(),date:[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}}''')
                page.locator('[data-view=tasks]').click()
                for name,mins,h in [('QA Project Report',90,'17:00'),('QA Exam Review',60,'18:00')]:
                    page.locator('#addTask').click();page.locator('#taskName').fill(name);page.locator('#taskDeadline').fill(tomorrow['date']+'T'+h);page.locator('#taskMinutes').fill(str(mins));page.locator('#taskCompleted').fill('0');page.locator('#taskStatus').select_option('todo');page.locator('#taskForm button[type=submit]').click()
                assert page.locator('#taskRows tr').count()==2
                page.screenshot(path=str(out/'02_tasks.png'),full_page=True, animations="disabled")
                page.locator('[data-view=availability]').click(); card=page.locator(f'[data-slot-add="{tomorrow["day"]}"]').locator('..');card.locator('input').nth(0).fill('14:00');card.locator('input').nth(1).fill('16:30');card.locator('button').click()
                page.screenshot(path=str(out/'03_availability.png'),full_page=True, animations="disabled");record('BROWSER-02','PASS',date=tomorrow['date'],workload_minutes=150,availability='14:00–16:30')
                def read_state():return page.evaluate("JSON.parse(localStorage.getItem('studyflow_demo_v2'))")
                def plan(): return page.locator('#schedule .block').all_inner_texts(),page.locator('#planAlert').inner_text()
                page.locator('[data-view=plan]').click(); blocks,alert=plan(); page.screenshot(path=str(out/'04_initial_plan.png'),full_page=True, animations="disabled")
                ok=len(blocks)==2 and any('QA Project Report' in b and '90m' in b for b in blocks) and any('QA Exam Review' in b and '60m' in b for b in blocks) and 'Your plan is feasible' in alert
                record('BROWSER-03','PASS' if ok else 'FAIL',blocks=blocks,alert=alert)
                before=read_state(); beforeplan=plan()
                with page.expect_response(lambda r:r.url.endswith('/api/advice'),timeout=40000) as event: page.locator('#aiAdvice').click()
                resp=event.value; body=resp.json(); page.wait_for_function("document.getElementById('aiOutput').textContent !== 'Requesting local model advice…'",timeout=5000); msg=page.locator('#aiOutput').inner_text(); unchanged=before==read_state() and beforeplan==plan(); page.screenshot(path=str(out/'05_live_advice.png'),full_page=True, animations="disabled")
                ok=resp.status==200 and body.get('status')=='accepted' and msg==body.get('message') and unchanged
                record('BROWSER-LIVE','PASS' if ok else ('NOT VERIFIED' if resp.status==503 and unchanged else 'FAIL'),http=resp.status,response=body,visible_message=msg,plan_and_storage_unchanged=unchanged)
                page.locator('[data-view=tasks]').click();page.locator('#taskRows tr').filter(has_text='QA Project Report').locator('[data-edit]').click();page.locator('#taskMinutes').fill('150');page.locator('#taskForm button[type=submit]').click();page.locator('[data-view=plan]').click();blocks,alert=plan();page.screenshot(path=str(out/'06_modified_plan.png'),full_page=True, animations="disabled")
                allocated=sum(int(re.search(r'(\d+)m$',b.strip()).group(1)) for b in blocks); ok=allocated==150 and '60 unscheduled minutes' in alert
                record('BROWSER-04','PASS' if ok else 'FAIL',allocated=allocated,blocks=blocks,alert=alert)
                saved=read_state(); savedplan=plan();page.reload(wait_until='load');page.locator('[data-view=plan]').click(); after=read_state(); afterplan=plan();page.screenshot(path=str(out/'07_reload.png'),full_page=True, animations="disabled")
                record('BROWSER-05','PASS' if saved==after and savedplan==afterplan else 'FAIL',all_storage_fields_equal=saved==after,visible_plan_equal=savedplan==afterplan)
            except Exception as e:
                record('BROWSER-BLOCKER','NOT VERIFIED' if not any(x['id']=='BROWSER-01' for x in result['checks']) else 'FAIL',error=str(e))
                if any(x['id']=='BROWSER-01' and x['status']=='PASS' for x in result['checks']):
                    try: page.screenshot(path=str(out/'error_state.png'),full_page=True, animations="disabled")
                    except Exception: pass
            finally: ctx.close();browser.close()
    except Exception as e: record('BROWSER-ENV','NOT VERIFIED',error=str(e))
finally:
    server.shutdown();server.server_close();save()
