"""Production HTTP adapter timeout with controlled delayed model endpoint, not live inference."""
import argparse,datetime,hashlib,json,platform,subprocess,sys,threading,time,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import server
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
result={'executed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'platform':platform.platform(),'python':platform.python_version(),'node':subprocess.check_output(['node','--version'],text=True).strip(),'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'source_hashes':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['server.py','Study Flow/studyflow_demo.html']},'checks':[],'method':'Real production adapter over loopback HTTP to delayed model test double; production 25-second timeout unchanged; no new live model inference.'}
class Stub(BaseHTTPRequestHandler):
 count=0;lock=threading.Lock()
 def log_message(self,*args):pass
 def do_POST(self):
  self.rfile.read(int(self.headers['Content-Length']))
  with Stub.lock:Stub.count+=1;n=Stub.count
  if n==1:time.sleep(29)
  response=json.dumps({'response':json.dumps({'action':'review_capacity','session_id':None,'end':None})}).encode()
  try:self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(response)));self.end_headers();self.wfile.write(response)
  except (BrokenPipeError,ConnectionResetError):pass
stub=ThreadingHTTPServer(('127.0.0.1',0),Stub);threading.Thread(target=stub.serve_forever,daemon=True).start();server.MODEL_URL=f'http://127.0.0.1:{stub.server_port}/api/generate';app=server.make_server(0);threading.Thread(target=app.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{app.server_port}'
try:
 with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url+'/') as r:
  body=r.read();result['checks'].append({'id':'CLONE-HTTP','status':'PASS' if r.status==200 and body==(ROOT/'Study Flow/studyflow_demo.html').read_bytes() else 'FAIL','http':r.status,'html_sha256':hashlib.sha256(body).hexdigest()})
 r=subprocess.run(['node','tests/timeout_client.js',url,str(out/'timeout_vm.json')],cwd=ROOT,capture_output=True,text=True,timeout=60);(out/'timeout_vm_console.txt').write_text(r.stdout+r.stderr);result['vm_exit_code']=r.returncode
 if (out/'timeout_vm.json').exists():result['checks']+=json.loads((out/'timeout_vm.json').read_text()).get('checks',[])
 try:
  from playwright.sync_api import sync_playwright
  with sync_playwright() as p:
   b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True);c=b.new_context();page=c.new_page();resp=page.goto(url+'/',timeout=10000);assert resp and resp.ok;result['checks'].append({'id':'NATIVE-LOAD','status':'PASS','http':resp.status,'browser':b.version});c.close();b.close()
 except Exception as e:result['checks'].append({'id':'NATIVE-LOAD','status':'BLOCKED','error':str(e)})
finally:
 app.shutdown();app.server_close();stub.shutdown();stub.server_close();(out/'timeout_acceptance.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
