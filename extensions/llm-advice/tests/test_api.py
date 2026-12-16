import sys, json, threading, urllib.request, urllib.error, platform, datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import make_server, ollama, MODEL
fixture={'sessions':[{'id':1,'start':'2026-12-05T19:00:00.000Z','end':'2026-12-05T20:30:00.000Z','minutes':90}], 'shortfall_minutes':60}
checks=[]
def run(mode,generate,body=fixture,expected=200,path='/api/advice',method='POST'):
    srv=make_server(0,generate); th=threading.Thread(target=srv.serve_forever,daemon=True);th.start()
    url=f'http://127.0.0.1:{srv.server_port}'+path
    try:
        req=urllib.request.Request(url,data=json.dumps(body).encode() if method=='POST' else None,headers={'Content-Type':'application/json'},method=method)
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=30) as r: status=r.status; raw=r.read(); response=json.loads(raw) if path!='/ ' and path!='/' else {'html_contains_advice':b'Get AI advice' in raw}
        except urllib.error.HTTPError as e: status=e.code;response=json.loads(e.read())
        ok=status==expected and (path!='/' or response['html_contains_advice'])
        checks.append({'id':mode,'expected_http':expected,'actual_http':status,'response':response,'pass':ok}); print(mode,status,'PASS' if ok else 'FAIL',response,flush=True)
    finally:srv.shutdown();srv.server_close();th.join()
run('API-01 frontend served',lambda d,a:a[0],expected=200,path='/',method='GET')
run('API-02 valid simulated model reply',lambda d,a:a[0])
run('API-03 well-formed wrong end time',lambda d,a:{**a[0],'end':'2026-12-05T22:00:00.000Z'},expected=422)
run('API-04 unknown session',lambda d,a:{**a[0],'session_id':999},expected=422)
run('API-05 extra mutation field',lambda d,a:{**a[0],'change_deadline':True},expected=422)
run('API-06 malformed model reply',lambda d,a:'invalid',expected=422)
def timeout(d,a): raise TimeoutError('simulated timeout')
run('API-07 simulated timeout',timeout,expected=503)
run('API-08 invalid input',lambda d,a:a[0],body={**fixture,'student_name':'private'},expected=400)
run('API-09 capacity advice',lambda d,a:a[1])
run('LIVE-01 local Ollama availability',ollama,expected=200)
Path('evidence/api_results.json').write_text(json.dumps({'executed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'model':MODEL,'method':'Real loopback HTTP server; API-01–09 use explicit test doubles, LIVE-01 uses actual configured Ollama endpoint; no browser state assertion.', 'checks':checks},indent=2))
