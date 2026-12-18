"""Desktop Chromium using a phone-sized viewport; not physical device verification."""
import pathlib,json,threading,http.server,functools,time,os
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=ROOT))
threading.Thread(target=server.serve_forever,daemon=True).start()
report={}
expected=sum('video' in a for a in json.loads((ROOT/'phase23/docs/qc-results.json').read_text())['assets'])
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox'])
  ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
  page=ctx.new_page();req=[]
  page.on('request',lambda r:req.append(r.url))
  page.goto(f'http://127.0.0.1:{server.server_port}/phase23/review.html')
  page.wait_for_function(f"document.querySelector('#asset').options.length==={expected}")
  assert not any(x.endswith('.mp4') for x in req)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert page.locator('#video').evaluate('(v)=>v.muted && v.playsInline && v.preload==="none"')
  starts=[];errors=[]
  for i in range(expected):
   page.select_option('#asset',str(i))
   before=time.perf_counter();page.click('#play')
   try:
    page.wait_for_function("document.querySelector('#video').currentTime>.12 && !document.querySelector('#video').paused",timeout=5000)
    starts.append(round((time.perf_counter()-before)*1000,1))
    page.click('#stop');assert page.locator('#video').evaluate('(v)=>v.paused')
   except Exception as e:errors.append({'index':i,'error':str(e)[:200]})
  assert not errors,errors
  page.route('**/*.mp4',lambda route:route.abort())
  page.select_option('#asset','0');page.click('#play')
  page.wait_for_function("document.querySelector('#fallback').textContent.includes('unavailable')")
  report={'browser':b.version,'viewport':[390,844],'asset_count':expected,'play_pause_passed':len(starts),'no_initial_video_request':True,'no_horizontal_overflow':True,'fallback_error_passed':True,'median_play_and_progress_ms':sorted(starts)[len(starts)//2],'max_play_and_progress_ms':max(starts),'limitations':'Local HTTP desktop Chromium mobile viewport; no physical iPhone, Android, Safari, actual mobile bandwidth or app integration.'}
  b.close()
finally:server.shutdown()
(ROOT/'phase23'/'docs'/'browser-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
