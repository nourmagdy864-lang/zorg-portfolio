import base64,json,subprocess,threading,time,urllib.request,pathlib,sys,time as tm,websocket
root=pathlib.Path('/tmp/pf')
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/diag','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/'diag/DevToolsActivePort'; until=tm.time()+15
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
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=1,mobile=True)
  c('Page.navigate',url=sys.argv[1])
  tm.sleep(6)
  js('document.querySelector(".project-video").scrollIntoView({block:"center"})'); tm.sleep(2.5)
  print('elAt',js('(()=>{const e=document.elementFromPoint(70,215);return e?e.tagName+"."+e.className:null})()'),flush=True)
  print('broken',js('[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.currentSrc||i.src)'),flush=True)
  print('cardhtml',js('document.querySelector(".project-video").outerHTML.slice(0,400)'),flush=True)
  print('before',js('getComputedStyle(document.querySelector(".project-video"),"::before").backgroundImage'),flush=True)
  print('posterImg',js('new Promise(r=>{const i=new Image();i.onload=()=>r([i.naturalWidth,i.naturalHeight]);i.onerror=()=>r("ERR");i.src=document.querySelector(".project-video-el").poster;})'),flush=True)
  print('vid err',js('(()=>{const v=document.querySelector(".project-video-el");return {err:v.error&&v.error.code,net:v.networkState,ready:v.readyState,poster:v.poster}})()'),flush=True)
 finally: p.terminate()
