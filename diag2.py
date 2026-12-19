import base64,json,subprocess,threading,time,urllib.request,pathlib,sys,time as tm,websocket
root=pathlib.Path('/tmp/pf')
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/diag2','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/'diag2/DevToolsActivePort'; until=tm.time()+15
  while not f.exists() and tm.time()<until: tm.sleep(.1)
  dbg=f.read_text().splitlines()[0]; tab=None
  for _ in range(40):
   try:
    tab=json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list'))[0]; break
   except Exception: tm.sleep(.25)
  w=websocket.create_connection(tab['webSocketDebuggerUrl'],suppress_origin=True,timeout=30)
  seq=0
  def c(m,**kw):
   global seq
   seq+=1; w.send(json.dumps(dict(id=seq,method=m,params=kw)))
   while True:
    msg=json.loads(w.recv())
    if msg.get('id')==seq:
     if 'error' in msg: raise RuntimeError(msg)
     return msg.get('result',{})
  def js(s): return c('Runtime.evaluate',expression=s,returnByValue=True,awaitPromise=True).get('result',{}).get('value')
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=2,mobile=True)
  c('Page.navigate',url=sys.argv[1]); tm.sleep(6)
  js('document.querySelector(".project-video").scrollIntoView({block:"center"})'); tm.sleep(3)
  r=js('(()=>{const b=document.querySelector(".project-video").getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()')
  print('box',r,flush=True)
  shot=c('Page.captureScreenshot',format='png',clip={'x':r[0],'y':r[1],'width':r[2],'height':r[3],'scale':2})
  pathlib.Path('/downloads/pf-card-zoom.png').write_bytes(base64.b64decode(shot['data']))
  print('emptysrc',js('[...document.images].filter(i=>!i.getAttribute("src")).map(i=>i.outerHTML.slice(0,120))'),flush=True)
  print('v',js('(()=>{const v=document.querySelector(".project-video-el");return {paused:v.paused,t:Math.round(v.currentTime*10)/10}})()'),flush=True)
 finally: p.terminate()
