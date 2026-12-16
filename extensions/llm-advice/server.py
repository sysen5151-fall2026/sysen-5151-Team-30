"""Local-only REST API for the proposed StudyFlow advisory extension (Python stdlib)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime
import json, urllib.request, os, re

MODEL='qwen2.5:1.5b-instruct'
MODEL_URL='http://127.0.0.1:11434/api/generate'
HTML=Path(__file__).parent/'Study Flow'/'studyflow_demo.html'
MAX_BODY=65536

def snapshot(data):
    if not isinstance(data,dict) or set(data)!={'sessions','shortfall_minutes'}: raise ValueError('Invalid fields')
    sessions=data['sessions']; shortfall=data['shortfall_minutes']
    if not isinstance(sessions,list) or len(sessions)>100 or type(shortfall) is not int or not 0<=shortfall<=1000000: raise ValueError('Invalid snapshot')
    ids=set(); clean=[]
    for s in sessions:
        if not isinstance(s,dict) or set(s)!={'id','start','end','minutes'} or type(s['id']) is not int or s['id']<1 or s['id'] in ids or type(s['minutes']) is not int or not 1<=s['minutes']<=90: raise ValueError('Invalid session')
        if not all(isinstance(s[k],str) and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z',s[k]) for k in ('start','end')): raise ValueError('Invalid timestamp')
        start,end=(datetime.fromisoformat(s[k].replace('Z','+00:00')) for k in ('start','end'))
        if (end-start).total_seconds()!=s['minutes']*60: raise ValueError('Duration mismatch')
        ids.add(s['id']);clean.append(dict(s))
    ordered=sorted(clean,key=lambda x:x['start'])
    if any(a['end']>b['start'] for a,b in zip(ordered,ordered[1:])): raise ValueError('Overlapping sessions')
    return {'sessions':clean,'shortfall_minutes':shortfall}

def choices(data):
    options=[]
    if data['sessions']:
        first=min(data['sessions'],key=lambda x:x['start'])
        options.append({'action':'follow_session','session_id':first['id'],'end':first['end']})
    if data['shortfall_minutes']>0: options.append({'action':'review_capacity','session_id':None,'end':None})
    if not options: options.append({'action':'review_inputs','session_id':None,'end':None})
    return options

def ollama(data, allowed):
    prompt='Choose exactly one allowed advisory object. Return JSON only, with no other fields. Do not change any times. Prefer reviewing capacity if shortfall is positive. Snapshot: '+json.dumps(data)+' Allowed: '+json.dumps(allowed)
    payload={'model':MODEL,'prompt':prompt,'stream':False,'format':'json','options':{'temperature':0,'num_predict':150}}
    req=urllib.request.Request(MODEL_URL,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST')
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=25) as response:
        body=json.loads(response.read(65536))
    return json.loads(body['response'])

def advise(data, generate):
    data=snapshot(data); allowed=choices(data)
    try: result=generate(data,allowed)
    except Exception: return 503,{'status':'unavailable','message':'Local model unavailable; plan unchanged.'}
    if not isinstance(result,dict) or not any(type(result.get('session_id')) is type(a['session_id']) and result==a for a in allowed):
        return 422,{'status':'rejected','message':'Model advice contradicted the current plan or contract; plan unchanged.'}
    messages={'follow_session':f"Start with the earliest scheduled session (session {result['session_id']}). Keep its scheduled end time.", 'review_capacity':f"Review availability or workload: {data['shortfall_minutes']} minutes remain unscheduled.", 'review_inputs':'Review your task and availability inputs before planning.'}
    return 200,{'status':'accepted','source':'local_model_selection','advice':result,'message':messages[result['action']]}

def make_server(port=8000,generate=ollama):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass # no request data logging
        def respond(self,status,data,content_type='application/json'):
            body=json.dumps(data).encode() if content_type=='application/json' else data
            self.send_response(status);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(body)
        def allowed_host(self): return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
        def do_GET(self):
            if not self.allowed_host(): return self.respond(403,{'status':'forbidden'})
            if self.path=='/': return self.respond(200,HTML.read_bytes(),'text/html; charset=utf-8')
            if self.path=='/api/health': return self.respond(200,{'status':'api_ready','model':MODEL,'model_readiness':'not checked'})
            return self.respond(404,{'status':'not_found'})
        def do_POST(self):
            if not self.allowed_host() or self.headers.get('Origin') not in (None,'http://'+self.headers.get('Host','')): return self.respond(403,{'status':'forbidden'})
            if self.path!='/api/advice': return self.respond(404,{'status':'not_found'})
            if self.headers.get_content_type()!='application/json': return self.respond(415,{'status':'unsupported_media_type'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=MAX_BODY: return self.respond(413,{'status':'invalid_size'})
                status,data=advise(json.loads(self.rfile.read(n)),generate)
            except (ValueError,TypeError,OverflowError): return self.respond(400,{'status':'invalid_input'})
            return self.respond(status,data)
    return ThreadingHTTPServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    server=make_server(int(os.environ.get('STUDYFLOW_PORT','8000')))
    print(f'StudyFlow: http://127.0.0.1:{server.server_port}',flush=True)
    server.serve_forever()
