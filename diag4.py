import json,subprocess,urllib.request,pathlib,sys,time as tm,websocket
root=pathlib.Path('/tmp/pf')
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/diag4','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/'diag4/DevToolsActivePort'; until=tm.time()+15
  while not f.exists() and tm.time()<until: tm.sleep(.1)
  dbg=f.read_text().splitlines()[0]; tab=None
  for _ in range(40):
   try:
    tab=json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list'))[0]; break
   except Exception: tm.sleep(.25)
  w=websocket.create_connection(tab['webSocketDebuggerUrl'],suppress_origin=True,timeout=30)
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
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=1,mobile=True)
  send('Page.navigate',url=sys.argv[1]); wait_id(seq)
  tm.sleep(7)
  print(js('document.querySelector(".project-video").scrollIntoView({block:"center"}),1'))
  tm.sleep(2)
  print('HTML', js('document.querySelector(".project-video").outerHTML.slice(0,900)'))
  print('IMGS', js('''JSON.stringify([...document.querySelectorAll("img")].map(i=>{const r=i.getBoundingClientRect();return {id:i.id,cls:i.className,src:(i.getAttribute("src")||"").slice(-40),nw:i.naturalWidth,x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)}}).filter(o=>o.w>0))'''))
  print('STACK', js('JSON.stringify(document.elementsFromPoint(60,190).map(e=>e.tagName+"#"+e.id+"."+e.className).slice(0,6))'))
  print('BEFORE', js('''(()=>{const c=document.querySelector(".project-video");const s=getComputedStyle(c,"::before");return {bg:s.backgroundImage.slice(0,90),w:s.width,h:s.height,pos:s.position,op:s.opacity}})()'''))
 finally: p.terminate()
