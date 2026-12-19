"""Capture the real local viewer with synthetic API fixtures; never uses a live API.
Starts the local viewer on port 5173. Requires npm dependencies and Playwright.
"""
from pathlib import Path
import json, math, os, subprocess, time, urllib.request, atexit, ssl
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
server=subprocess.Popen(['npm','run','dev','--','--host','127.0.0.1'],cwd=ROOT/'web/vega-tracker-viewer',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
atexit.register(lambda: os.killpg(server.pid,15) if server.poll() is None else None)
for _ in range(50):
 try:
  urllib.request.urlopen('http://127.0.0.1:5173/tracker/',timeout=1);break
 except Exception: time.sleep(.2)
START=1797685200000
rows=[]
for i in range(720):
 t=i/719
 rows.append(dict(timestampMs=START+i*1000,latitude=37.772+0.018*t+0.003*math.sin(t*8),longitude=-122.448+0.035*t+0.003*math.cos(t*10),uSvPerHour=0.085+0.035*math.sin(t*14)**2+0.12*math.exp(-((t-.6)/.07)**2),cps=7+4*math.sin(t*14)**2,speedKph=24+9*math.sin(t*12),bearingDeg=70,altitudeM=35+20*math.sin(t*7),hdop=.9,accuracyM=4.5))
session=dict(sessionId='demo-v4-001',displayName='Synthetic field route',samples=len(rows),firstTsMs=START,lastTsMs=rows[-1]['timestampMs'],sizeBytes=92160,trackerId='DEMO-V4-R2')
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1600,'height':1000},device_scale_factor=1,ignore_https_errors=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def api(route):
  path=urlparse(route.request.url).path
  data={'sessions':[session],'total':1} if path=='/api/sessions' else {'rows':rows,'total':len(rows)} if path=='/api/sessions/demo-v4-001' else {}
  route.fulfill(status=200,content_type='application/json',body=json.dumps(data))
 # An offline schematic grid is used instead of third-party map tiles.
 # This is explicitly labeled in the screenshot and its README caption.
 grid='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#12212a"/><path d="M0 0H256V256H0Z M64 0V256 M128 0V256 M192 0V256 M0 64H256 M0 128H256 M0 192H256" fill="none" stroke="#203440" stroke-width="1"/></svg>'
 page.route('https://*.basemaps.cartocdn.com/**',lambda route:route.fulfill(content_type='image/svg+xml',body=grid))
 page.route('**/api/**',api)
 page.route('**/config.js',lambda route:route.fulfill(content_type='application/javascript',body='window.__APP_CONFIG__={apiBase: "/api"};'))
 page.goto('http://127.0.0.1:5173/tracker/',wait_until='networkidle',timeout=30000)
 page.get_by_label('Synthetic field route').click()

 page.wait_for_timeout(3000)
 page.evaluate("""() => {const b=document.createElement('div'); b.textContent='OFFLINE UI DEMO · SYNTHETIC DATA + SCHEMATIC GRID';Object.assign(b.style,{position:'fixed',top:'12px',right:'16px',zIndex:100000,background:'#f0bd53',color:'#101923',padding:'9px 14px',font:'bold 11px sans-serif',borderRadius:'6px',boxShadow:'0 2px 12px #0008'});document.body.appendChild(b)}""")
 page.add_style_tag(content='.leaflet-control-attribution { bottom: 65px; }')
 page.get_by_role('button',name='Stats',exact=True).click()
 page.get_by_role('button',name='▼ Timeline',exact=True).click()
 page.wait_for_timeout(1000)
 page.screenshot(path=str(ROOT/'docs/assets/viewer-demo.png'))
 print('Screenshot saved; browser errors:',errors)
 print('Loaded schematic grid tiles:',page.locator('.leaflet-tile-loaded').count())
 browser.close()
 if errors: raise RuntimeError('Viewer console errors: '+repr(errors))
