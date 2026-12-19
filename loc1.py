import json,subprocess,urllib.request,pathlib,sys,time as tm,websocket,base64,http.server,threading,os
root=pathlib.Path('/tmp/pf')
os.chdir(root)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8099),http.server.SimpleHTTPRequestHandler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
with (root/'chrome.log').open('w') as log:
 p=subprocess.Popen(['google-chrome','--headless','--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--user-data-dir=/tmp/pf/loc1','--remote-debugging-port=0','about:blank'],stdout=log,stderr=log)
 try:
  f=root/'loc1/DevToolsActivePort'; until=tm.time()+15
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
  c('Emulation.setDeviceMetricsOverride',width=390,height=900,deviceScaleFactor=1,mobile=True)
  send('Page.navigate',url='http://127.0.0.1:8099/index.html'); wait_id(seq)
  tm.sleep(4)
  print('ORDER', js('JSON.stringify([...document.querySelectorAll(".project-card .overlay h3")].slice(0,9).map(h=>h.textContent))'))
  print('COUNT', js('document.querySelectorAll(".project-card").length'))
  js('document.querySelector(".project-video").scrollIntoView({block:"center"})'); tm.sleep(2.5)
  print('VIDEO', js('(()=>{const v=document.querySelector(".project-video-el");const r=v.getBoundingClientRect();const cr=v.closest(".project-card").getBoundingClientRect();return {paused:v.paused,t:Math.round(v.currentTime*10)/10,ready:v.readyState,vw:r.width,vh:r.height,cw:cr.width,ch:cr.height,top:Math.round(cr.top),first:document.querySelector(".project-card")===v.closest(".project-card")}})()'))
  print('OVERFLOW', js('document.documentElement.scrollWidth-window.innerWidth'))
 finally: p.terminate()
srv.shutdown()
