import base64,json,subprocess,threading,time,urllib.request,pathlib,sys,time as tm,websocket
root=pathlib.Path('/tmp/pf')
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/diag3','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/'diag3/DevToolsActivePort'; until=tm.time()+15
  while not f.exists() and tm.time()<until: tm.sleep(.1)
  dbg=f.read_text().splitlines()[0]; tab=None
  for _ in range(40):
   try:
    tab=json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list'))[0]; break
   except Exception: tm.sleep(.25)
  w=websocket.create_connection(tab['webSocketDebuggerUrl'],suppress_origin=True,timeout=30)
  seq=0; events=[]
  def send(m,**kw):
   global seq
   seq+=1; w.send(json.dumps(dict(id=seq,method=m,params=kw)))
  def wait_id(i):
   while True:
    msg=json.loads(w.recv())
    if msg.get('id')==i: return msg
    if msg.get('method'): events.append(msg)
  def c(m,**kw):
   send(m,**kw); return wait_id(seq).get('result',{})
  def js(s): return c('Runtime.evaluate',expression=s,returnByValue=True,awaitPromise=True).get('result',{}).get('value')
  c('Network.enable')
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=1,mobile=True)
  send('Page.navigate',url=sys.argv[1]); wait_id(seq)
  tm.sleep(7)
  js('document.querySelector(".project-video").scrollIntoView({block:"center"})'); tm.sleep(3)
  reqs={}
  for e in events:
   m=e['method']; p=e['params']
   if m=='Network.requestWillBeSent': reqs[p['requestId']]=p['request']['url']
   if m=='Network.responseReceived':
    u=p['response']['url']
    if 'senyorita' in u: print('RESP',p['response']['status'],p['response']['mimeType'],u.split('/')[-1],flush=True)
   if m=='Network.loadingFailed':
    u=reqs.get(p['requestId'],'')
    if 'senyorita' in u: print('FAIL',p.get('errorText'),p.get('canceled'),u.split('/')[-1],flush=True)
  print('final',js('(()=>{const v=document.querySelector(".project-video-el");return {ready:v.readyState,paused:v.paused,t:Math.round(v.currentTime*10)/10}})()'),flush=True)
 finally: p.terminate()
