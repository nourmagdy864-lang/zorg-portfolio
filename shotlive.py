import base64,json,subprocess,threading,time,urllib.request,pathlib,sys,time as tm
root=pathlib.Path('/tmp/pf'); W=int(sys.argv[1]); tag=sys.argv[2]; url=sys.argv[3]
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required',f'--user-data-dir=/tmp/pf/live-{tag}','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/('live-'+tag+'/DevToolsActivePort'); until=tm.time()+15
  while not f.exists() and tm.time()<until: tm.sleep(.1)
  dbg=f.read_text().splitlines()[0]; tab=None
  for _ in range(40):
   try:
    tab=json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list'))[0]; break
   except Exception: tm.sleep(.25)
  if tab is None: raise RuntimeError('no devtools')
  import websocket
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
  def shot(n):
   r=c('Page.captureScreenshot',format='png')
   pathlib.Path('/downloads',f'pf-live-{tag}-{n}.png').write_bytes(base64.b64decode(r['data']))
  c('Emulation.setDeviceMetricsOverride',width=W,height=900,deviceScaleFactor=1,mobile=(W<600))
  c('Page.navigate',url=url)
  end=tm.time()+35
  while tm.time()<end:
   if js('document.querySelectorAll(".project-card").length>5'): break
   tm.sleep(.3)
  tm.sleep(1.5)
  js('document.querySelector(".project-video").scrollIntoView({block:"center"})')
  tm.sleep(3.0)
  print('video',js('''(()=>{const v=document.querySelector(".project-video-el");if(!v)return null;const r=v.getBoundingClientRect();return {paused:v.paused,t:Math.round(v.currentTime*10)/10,ready:v.readyState,vw:v.videoWidth,vh:v.videoHeight,dur:Math.round(v.duration*10)/10,box:[Math.round(r.width),Math.round(r.height)]}})()'''),flush=True)
  print('poster',js('''(()=>{const v=document.querySelector(".project-video-el");return {posterLoaded:v.poster,hasPosterAttr:!!v.getAttribute("poster")}})()'''),flush=True)
  print('cards',js('document.querySelectorAll(".project-card").length'),flush=True)
  print('overflowX',js('document.documentElement.scrollWidth-innerWidth'),flush=True)
  shot('a'); tm.sleep(2.2)
  print('video2',js('(()=>{const v=document.querySelector(".project-video-el");return {paused:v.paused,t:Math.round(v.currentTime*10)/10}})()'),flush=True)
  shot('b')
  js('document.querySelector("#projects").scrollIntoView()'); tm.sleep(1.0); shot('c')
 finally: p.terminate()
