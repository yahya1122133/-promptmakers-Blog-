import os
from pathlib import Path
from playwright.sync_api import sync_playwright
import xml.etree.ElementTree as ET,json,threading,http.server
from functools import partial
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory='public'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(srv.server_port)
posts=json.loads(Path('public/search-data.json').read_text())
assert len(ET.parse('public/rss.xml').findall('.//item'))==len(posts)
for n in ET.parse('public/sitemap.xml').iterfind('.//{*}loc'):
 assert Path('public'+n.text.split('.app')[1]+'index.html').exists()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
 p=b.new_page(permissions=['clipboard-read','clipboard-write'])
 p.route('https://**/*',lambda r:r.abort())
 for width in [375,1366]:
  p.set_viewport_size({'width':width,'height':860})
  for path in ['/','/blog/']+[x['url'] for x in posts]+['/blog/category/'+x+'/' for x in ['chatgpt','ai-tools','prompt-engineering']]:
   assert p.goto(base+path).status==200
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
   for url in p.locator('a[href^="/"],img').evaluate_all('ls=>ls.map(x=>x.getAttribute("href")||x.getAttribute("src"))'):
    assert Path('public'+url).exists(),url
   if path=='/':
    p.get_by_text('Copy prompt',exact=True).click()
    assert 'job notes' in p.evaluate('navigator.clipboard.readText()')
    p.locator('#query').fill('walnut')
    assert p.locator('.card:visible').count()==1
    p.locator('#query').fill('')
    p.locator('[data-filter=Automation]').click()
    assert p.locator('.card:visible').count()==1
    p.locator('[data-filter=All]').click()
    if width>900:p.reload();p.screenshot(path='/tmp/home.png')
   if 'business-prompts' in path:assert p.locator('aside').count()==50
 print(len(posts),'posts passed')
 for width in [360,1366]:
  p.set_viewport_size({'width':width,'height':800})
  for path in ['/resources/','/guides/','/resources/templates/','/cheat-sheets/']:
   assert p.goto(base+path).status==200
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
   for u in p.locator('a[href^="/"]').evaluate_all('ls=>ls.map(x=>x.getAttribute("href"))'):
    assert Path('public'+u.split('#')[0]).exists(),u
   if path=='/guides/':
    assert p.locator('details').count()==50
    p.goto(base+path+'#video-generation')
    p.wait_for_selector('details[open]')
    p.locator('details[open] button').click()
    assert '9:16' in p.evaluate('navigator.clipboard.readText()')
   if path=='/resources/templates/':
    print('prompts',p.locator('aside').count())
    p.fill('#find','walnut')
    p.fill('#find','9:16')
    assert p.locator('aside:visible').count()
   if path=='/resources/':
    p.fill('#find','zapier')
    assert p.locator('.unit:visible').count()==1
   if path=='/cheat-sheets/':
    assert p.locator('a[download]').count()==6
 print('resources passed')
