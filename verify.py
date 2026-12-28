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
expected={}
for f in Path('posts').glob('*.md'):
 lines=f.read_text().splitlines()
 expected['/blog/'+lines[0].split('|')[0]+'/']=[line[2:] for line in lines if line.startswith('> ')]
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
    assert p.locator('.card:visible').count()==p.locator('.card[data-topic=Automation]').count()>0
    p.locator('[data-filter=All]').click()
    if width>900:p.reload();p.screenshot(path='/tmp/home.png')
   if 'business-prompts' in path:assert p.locator('article aside [data-copy]').count()==50
   if path in expected:
    actual=p.locator('article aside:has([data-copy]) p').all_text_contents()
    assert actual==expected[path],path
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
    for card in p.locator('section.card').all():
     pdf=Path('public'+card.locator('a[download]').get_attribute('href'))
     assert pdf.read_bytes().startswith(b'%PDF-')
     card.locator('summary').click()
     assert card.locator('[data-copy]:visible').count()==3
     assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
     card.locator('[data-copy]').first.click()
     assert p.evaluate('navigator.clipboard.readText()')==card.locator('aside p').first.inner_text()
     card.locator('summary').click()
 print('resources passed')
 for width in [360,1366]:
  p.set_viewport_size({'width':width,'height':800})
  for path in ['/product-photography-prompts/']+['/'+s+'-product-photography/' for s in ('etsy','shopify','amazon')]:
   assert p.goto(base+path).status==200
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
   for u in p.locator('a[href^="/"]').evaluate_all('ls=>ls.map(x=>x.getAttribute("href"))'):
    assert Path('public'+u.split('#')[0]).exists(),u
   p.evaluate("""() => {
    window.events=[]
    window.gtag=(...a)=>window.events.push(a)
    document.addEventListener('click',e=>{if(e.target.closest('a'))e.preventDefault()},true)
    document.querySelector('a[data-placement]').click()
   }""")
   p.locator('article [data-copy]').first.click(timeout=3000)
   p.wait_for_function('events.length>0',timeout=3000)
   assert p.evaluate('navigator.clipboard.readText()')==p.locator('article aside p').first.inner_text()
   p.locator('a[data-placement]').first.click(timeout=3000)
   events=p.evaluate('window.events')
   assert [a[1] for a in events]==['prompt_copy','promptmakers_app_click'],events
   assert events[1][2]['source_path']==path and events[1][2]['link_placement']

   if path=='/product-photography-prompts/':
    assert p.locator('[data-photo-next]').count()==20
    assert events[1][2]['link_placement']=='copied-photo-1'
    p.locator('article [data-copy]').last.click()
    p.wait_for_selector('[data-placement="copied-photo-20"]',timeout=3000)
    assert p.locator('[data-photo-next]:visible').count()==1
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 print('seller journeys passed')
