import json,subprocess,urllib.request,pathlib,sys,time as tm,websocket,base64
root=pathlib.Path('/tmp/pf')
tag=sys.argv[2]
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/d5'+tag,'--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/('d5'+tag+'/DevToolsActivePort'); until=tm.time()+15
  while not f.exists() and tm.time()<until: tm.sleep(.1)
  dbg=f.read_text().splitlines()[0]; tab=None
  for _ in range(40):
   try:
    tab=json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list'))[0]; break
   except Exception: tm.sleep(.25)
  w=websocket.create_connection(tab['webSocketDebuggerUrl'],suppress_origin=True,timeout=40)
  seq=0
  def send(m,**kw):
   global seq
   seq+=1; w.send(json.dumps(dict(id=seq,method=m,params=kw)))
  def wait_id(i):
   while True:
    msg=json.loads(w.recv())
    if msg.get('id')==i: return msg
  def c(m,**kw):
   send(m,**kw); return wait_id(seq).get('result',{})
  def js(s): return c('Runtime.evaluate',expression=s,returnByValue=True,awaitPromise=True).get('result',{}).get('value')
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=2,mobile=True)
  send('Page.navigate',url=sys.argv[1]); wait_id(seq)
  tm.sleep(10)
  js("document.querySelector(\".project-video\").scrollIntoView({block:\"center\"});document.querySelector(\".project-video-el\").pause()"); tm.sleep(2)
  if len(sys.argv)>3 and sys.argv[3]=='noposter':
   js('document.querySelector(".project-video-el").removeAttribute("poster"),1'); tm.sleep(3)
  print('state',js('(()=>{const v=document.querySelector(".project-video-el");const r=v.getBoundingClientRect();return {paused:v.paused,t:Math.round(v.currentTime*10)/10,x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)}})()'))
  shot=c('Page.captureScreenshot',format='png')
  (root/('shot-'+tag+'.png')).write_bytes(base64.b64decode(shot['data']))
  print('saved', root/('shot-'+tag+'.png'))
 finally: p.terminate()
