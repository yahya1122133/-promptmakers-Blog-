from pathlib import Path
from html import escape as esc
import json,re,shutil,datetime,email.utils
root=Path('public')
if root.exists(): shutil.rmtree(root)
shutil.copytree('dist',root)
domain='https://blog.promptmakers.app'
# These three legacy pages are copied from dist rather than rendered by write().
for legacy in ('about', 'contact', 'privacy'):
 page_file=root/legacy/'index.html'
 content=page_file.read_text()
 for dest in ('blog','about','contact','privacy','resources','blog/category/prompt-engineering','blog/category/chatgpt','blog/category/ai-tools'):
  content=content.replace(f'href="/{dest}"',f'href="/{dest}/"')
 content=content.replace(f'href="{domain}/privacy"',f'href="{domain}/privacy/"')
 content=content.replace('href="https://promptmakers.app/guide/ai-prompt-engineering"','href="/topics/prompt-engineering/"')
 page_file.write_text(content)

old=json.loads((root/'search-data.json').read_text())
pics='ai-prompts-hero ai-tools-comparison-2025 chatgpt-business-prompts ai-agents-guide advanced-prompt-techniques ai-prompts-hero prompt-engineering-basics clear-framework prompt-templates ai-model-comparison'.split()
import prompt_tools
import directory
import home_tools
(root/'assets').mkdir(parents=True,exist_ok=True)
shutil.copyfile('directory.js',root/'assets/directory-v1.js')
featured={
 'chatgpt-business-vs-pro':('pro-business-20270101','Choose Pro for more individual research capacity or Business for a managed workspace. Seats give people access, not a larger personal allowance.'),
 'ai-product-photo-pricing-subscription-vs-pay-per-image':('teapot31','Coral teapot, three photo proofs with one marked as approved, and a mint calculator on a plum surface'),
 'shopify-variant-images-wrong-colour-csv':('hats30','Forest green and lemon yellow knitted hats beside their matching product photos on a blue surface'),
 'etsy-listing-video-ideas-shot-list':('pouch29','Phone on a tripod filming an orange corduroy pencil case with three pencils against a lilac backdrop'),
 'remove-white-halo-product-photo-background':('edge28','Two pink bottles on teal. Arrows point to a white fringe on the left cutout and a clean edge on the right, with the white label preserved.'),
 'track-chatgpt-traffic-ga4-landing-pages':('traffic27','Example of eight ChatGPT sessions split by landing page. Six started on a guide and two on pricing.'),
 'chatgpt-business-copy-one-chat':('brief26','A folder of chats stays in Personal while a rewritten project brief starts a new conversation in Business.'),
 'chatgpt-claude-pdf-chart-legend':('chart25','Return rates from October to November. Shop rises from 4% to 8% on a solid green line while Online falls from 8% to 5% on a dashed orange line.'),
 'measure-ai-share-of-voice-multiple-clients':('voice24','Three answers list A and B, then A, B and C, then no tracked brand. A earns two of five mentions, or 40 percent.'),
 'bulk-ai-backgrounds-product-photos':('batch23','Three numbered orange, green and pink bottles share a blue backdrop and line up on the same peach tabletop.'),
 'compare-youtube-shorts-competitors-claude':('shorts22','Example Shorts views. Your channel averages 1,000 versus 2,000 for a rival, but leads on median views by 1,000 to 600.'),
 'keep-ai-generated-screens-on-brand':('brand21','Two coffee shop screens show white button text on orange at 2.05 to 1 contrast and dark green at 10.67 to 1.'),
 'chatgpt-business-one-seat-vs-plus':('seat20','Monthly cost for one user in US dollars. Plus costs 20, Business Standard costs 25 and keeping both costs 45.'),
 'etsy-thumbnail-cuts-off-product':('crop19','A mug handle crosses the portrait crop line on the left. With more background, the entire mug fits on the right.'),
 'compare-supplier-quotes-pdf-chatgpt-claude':('quotes18','Quote A totals £442 after delivery. Quote B totals £420 with delivery included.'),
 'benchmark-gpt-claude-gemini-own-data':('tests18','Two models score 80 percent but fail different cases in a five-case test.'),
 'ai-product-photo-background-keep-logo':('coffee18','The same 250 g coffee label against sage and peach backgrounds.'),
 'site-visit-customer-update':('visit18','A site checklist becomes a customer message confirming a call by Thursday at 4 pm.')
}
import sellers
import subprocess
from zoneinfo import ZoneInfo

def changed_on(path, fallback):
 # Shallow checkouts cannot date an unchanged file at the clone boundary.
 try:
  line=subprocess.check_output(['git','log','-1','--format=%H %ct','--',str(path)],stderr=subprocess.DEVNULL,text=True).strip()
  commit, timestamp=line.split()
  shallow=Path(subprocess.check_output(['git','rev-parse','--git-path','shallow'],text=True,stderr=subprocess.DEVNULL).strip())
  if shallow.exists() and commit in shallow.read_text().splitlines():
   return fallback
  return max(fallback,datetime.datetime.fromtimestamp(int(timestamp),ZoneInfo('Europe/London')).date().isoformat())
 except (OSError,ValueError,subprocess.CalledProcessError):
  return fallback

posts=[]
for f in sorted(Path('posts').glob('*.md'), key=lambda f:(len(f.stem), f.stem), reverse=True):
 meta,title,*body=f.read_text().splitlines()
 slug,topic,date=meta.split('|')
 assert re.fullmatch('[a-z0-9-]+',slug)
 url='/blog/'+slug+'/'
 tags=next((x['tags'] for x in old if x['url'].rstrip('/')==url[:-1]),['chatgpt',topic.lower()])
 pic=pics[int(f.stem)-1] if f.stem.isdigit() and 1<=int(f.stem)<=10 else ('chatgpt-business-prompts' if slug=='site-visit-customer-update' else pics[0])
 pic,alt=featured.get(slug,(pic,''))
 posts.append(dict(updated=changed_on(f,max(date,"2026-12-28")),alt=alt,title=title[2:],url=url,topic=topic,date=date,tags=tags,description=body[0],body=body,pic='/images/'+pic+'.webp'))
posts.sort(key=lambda x:x['date'],reverse=True)
assert len({p['url'] for p in posts})==len(posts)
css=Path('layout.css').read_text()
js=Path('ui.js').read_text()
analytics=re.search(r'<script async src="https://www.googletagmanager.*?</script>\s*<script>.*?</script>',(root/'index.html').read_text(),re.S)[0]
nav='<nav><a class="brand" href="/"><img src="/pm-eight.png" width="36" height="36" alt="">Promptmakers</a><a href="/tools/">Tools</a> · <a href="/blog/">Guides</a><a href="/resources/">Resources</a><a class="btn" href="https://promptmakers.app/studio?via=blog">Open app ↗</a></nav>'
foot='<footer><span class="brand"><img src="/pm-eight.png" width="28" height="28" alt="">Promptmakers</span>© 2026 <a href="/about/">About</a><a href="/authors/">Authors</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a><a href="/rss.xml">RSS</a></footer>'
newsletter_notice = '''<style>#check-inbox{display:none}#check-inbox:target{display:block;background:#e4f5ed;color:#143e32;padding:18px;border-radius:14px;scroll-margin-top:100px;margin:12px 0}</style><aside id="check-inbox" aria-label="Next step"><strong>Check your inbox to finish subscribing.</strong> Click the link in “Confirm your subscription” to join Promptmakers Weekly. If it’s missing, check your spam folder. <a href="/" style="color:inherit;text-decoration:underline">Dismiss</a></aside>'''
# Free calculators are independent of article content and paid Studio.
qr_url='/tools/qr-code-generator/'
compress_url='/tools/image-compressor/'
merge_url='/tools/merge-pdf/'
jpg_url='/tools/jpg-to-pdf/'
shrink_url='/tools/compress-pdf/'
resize_url='/tools/image-resizer/'
private_tools=(shrink_url,resize_url,merge_url,jpg_url,qr_url,compress_url,'/tools/free-invoice-generator/')
invoice_url='/tools/free-invoice-generator/'
seat_url='/tools/chatgpt-business-seat-calculator/'
photo_url='/tools/product-photo-cost-calculator/'
seat_guide='/blog/chatgpt-business-one-seat-vs-plus/'
photo_guide='/blog/ai-product-photo-pricing-subscription-vs-pay-per-image/'
calc_style="""<style>
#cost-box{padding:clamp(15px,4vw,32px);background:#e3efe5;color:#132e28;border-radius:22px;margin:24px 0}
#cost-box .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:16px}
#cost-box label{font:600 16px/1.4 system-ui;display:flex;flex-direction:column;justify-content:space-between;gap:7px}
#cost-box input{width:100%;background:white;border-radius:10px;border:1px solid #678775;padding:12px}
#cost-box input:invalid{outline:2px solid #b13829}
#cost-box output{display:block;background:#153e31;color:white;padding:20px;border-radius:14px;margin:20px 0;font:500 18px/1.6 system-ui}
#cost-box button{cursor:pointer;font-size:16px}
</style>"""
calc_script="""<script>(function(){
 const panel=document.getElementById('cost-box'), seats=panel.dataset.kind==='seats'
 const fields=Array.from(panel.querySelectorAll('input')), result=panel.querySelector('output')
 function money(x){return x.toLocaleString('en-US',{style:'currency',currency:seats?'USD':'GBP'})}
 function refresh(){
  if(fields.some(f=>!f.validity.valid||!Number.isFinite(f.valueAsNumber))){
   result.textContent='Check the highlighted fields. Use whole numbers for counts and up to two decimals for costs.';return
  }
  const [a,b,c,d,e]=fields.map(f=>f.valueAsNumber)
  if(seats){
   const monthly=25*a+125*b, annual=12*(20*a+100*b)
   if(a+b<1||a+b>200){result.textContent='Choose between 1 and 200 paid seats in total.';return}
   const gap=monthly*d-annual
   result.textContent='Monthly billing: '+money(monthly)+'/month, or '+money(monthly*d)+' over '+d+' months. Annual commitment: '+money(annual)+' for one year. '+(gap===0?'Same cost.':(gap>0?'Annual':'Monthly')+' costs '+money(Math.abs(gap))+' less for this comparison.')+' Keeping separate personal plans adds '+money(c*d)+' over '+d+' months.'
  }else{
   const total=a+b*c+d*e/60
   const count=fields[5].valueAsNumber
   result.textContent='Total: '+money(total)+' including '+money(d*e/60)+' in review time. '+(count?money(total/count)+' per approved image.':'Enter at least one approved image to calculate a unit cost.')
  }
 }
 panel.addEventListener('input',refresh)
 panel.querySelector('button').onclick=()=>{fields.forEach(f=>f.value=f.defaultValue);refresh()}
 refresh()
})()</script>"""
def calculator(kind,title,intro,fields,notes):
 parts=[]
 for label,value,minimum,maximum,step in fields:
  parts.append(f'<label>{esc(label)}<input type="number" required min="{minimum}" max="{maximum}" step="{step}" value="{value}"></label>')
 return calc_style+f"""<article><a href="/tools/">← All free tools</a><h1>{esc(title)}</h1><p>{intro}</p>
 <small>Free · No sign-in · Calculated in your browser</small>
 <section id="cost-box" data-kind="{kind}" aria-label="Cost calculator"><div class="fields">{''.join(parts)}</div>
 <output aria-live="polite">Enable JavaScript to calculate your own figures.</output>
 <button type="button">Reset example</button></section>{notes}</article>"""+calc_script

def write(url,title,desc,body,p=None):
 if url=='/tools/':
  title='Free PDF, QR code, image, invoice and AI tools'
  desc='Find free tools for PDFs, images, invoices, QR codes, costs and AI prompts. Search by task or choose a category. No account required.'
  body=directory.directory()
 elif url in directory.paths:
  body+=directory.related(url)
 if url==seat_guide:
  cta='<p><a class="btn" style="white-space:normal;max-width:100%;box-sizing:border-box" href="'+seat_url+'">Calculate your ChatGPT Business costs — Free →</a></p>'
  match=re.search(r'<p>[^<]*<a [^>]*>ChatGPT Business Standard</a>.*?</p>',body)
  pos=match.end() if match else body.find('</h1>')+5
  body=body[:pos]+cta+body[pos:]
 if url==photo_guide or url in ('/etsy-product-photography/','/shopify-product-photography/'):
  if url==photo_guide:
   promo='<p><a class="btn" href="'+photo_url+'">Calculate your cost per usable photo →</a></p>'
  elif url.startswith('/etsy'):
   promo='<p><a href="'+resize_url+'">Resize a photo for your Etsy listing</a> or <a href="'+compress_url+'">compress a batch of product photos</a>.</p>'
  else:
   promo='<p><a href="'+photo_url+'">Calculate Shopify photography costs</a> or <a href="'+compress_url+'">compress product images without uploading</a>.</p>'
  body=body.replace('<h2>',promo+'<h2>',1) if '<h2>' in body else body+promo
 page_css=css+home_tools.style if url=='/' else css
 full=domain+url
 image=domain+(p or posts[0])['pic']
 if url==sellers.gallery or url.endswith('-product-photography/'):image=domain+'/images/products.webp'
 schema={'@context':'https://schema.org','@type':'BlogPosting' if p else 'CollectionPage','url':full,'headline':title,'description':desc,'image':image}
 if url.startswith('/tools/') and url!='/tools/':
  schema.update({'@type':'WebApplication','name':title,'applicationCategory':'UtilitiesApplication','operatingSystem':'Any','isAccessibleForFree':True})
 if url in ['/authors/','/about/']:schema['@type']='AboutPage'
 if p:
  schema.update(author={'@type':'Organization','name':'Promptmakers','url':domain+'/authors/'},mainEntityOfPage=full,articleSection=p['topic'])
  schema['breadcrumb']={'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':name,'item':domain+path} for i,(name,path) in enumerate([('Home','/'),('Guides','/blog/'),(title,url)],1)]}
  schema.update(datePublished=p['date'],dateModified=p['updated'],publisher={'@type':'Organization','name':'Promptmakers'})
 page=f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | Promptmakers</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{full}"><meta property="og:title" content="{esc(title)}"><meta property="og:image" content="{image}"><meta property="og:url" content="{full}"><meta property="og:description" content="{esc(desc)}"><link rel="alternate" type="application/rss+xml" href="/rss.xml"><link rel="icon" type="image/png" href="/pm-tab.png"><link rel="apple-touch-icon" href="/pm-eight.png"><meta name="theme-color" content="#153e31"><script type="application/ld+json">{json.dumps(schema).replace('<',r'LESSSIGN')}</script><style>{page_css}</style>{'' if url in private_tools else analytics}</head><body>{directory.navigation(url,nav)}<main>{newsletter_notice if url=='/' else ''}{body}</main>{foot}<script>{'' if url in private_tools else js}</script></body></html>'''
 dest=root/url.strip('/')
 dest.mkdir(exist_ok=True,parents=True)
 (dest/'index.html').write_text(page)
def render(line):
 t=esc(line)
 if line.startswith('> '):return '<aside><p>'+esc(line[2:])+'</p><button data-copy>Copy prompt</button></aside>'
 for k in [2,3]:
  if line.startswith('#'*k+' '):return f'<h{k}>{t[k+1:]}</h{k}>'
 return '<p>'+re.sub(r'\[([^]]+)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',t)+'</p>'
def card(p):
 text=esc((' '.join([p['title'],*p['tags'],*p['body']])).lower())
 return f'''<section class="card" data-topic="{p['topic']}" data-text="{text}"><a href="{p['url']}"><img loading="lazy" src="{p['pic']}" alt="{esc(p['alt'])}"><small>{p['topic']}</small><h3>{esc(p['title'])} ↗</h3></a><p>{esc(p['description'])}</p></section>'''
def grid(items):return '<div class="grid">'+''.join(map(card,items))+'</div>'
for i,p in enumerate(posts):
 related=sorted([x for x in posts if x!=p],key=lambda x:x['topic']!=p['topic'])[:3]
 body=f'''<article><a href="/">Home</a> / <a href="/tools/">Tools</a> · <a href="/blog/">Guides</a> / {esc(p["topic"])}<h1>{esc(p['title'])}</h1><small>By <a href="/authors/">Promptmakers</a> · Updated {p['updated']}</small><hr>{''.join(map(render,p['body']))}<a class="btn" href="https://promptmakers.app/studio?via=blog">Try your prompt in Promptmakers ↗</a></article><h2>Read next</h2>'''+grid(related)
 tool=prompt_tools.tools[2 if 'product-photo' in p['url'] else 1 if 'mastering-prompt' in p['url'] else 0]
 if p['url']=='/blog/chatgpt-business-vs-pro/':
  lines=[s for s in p['body'] if s.startswith('| ')]
  assert len(lines)==7
  fields=[[esc(v.strip()) for v in s.strip('|').split('|')] for s in lines]
  assert all(len(row)==3 for row in fields)
  headings=''.join(f'<th scope="col">{v}</th>' for v in fields[0])
  rows=''.join(f'<tr><th scope="row">{name}</th><td>{price}</td><td>{usage}</td></tr>' for name,price,usage in fields[2:])
  table=f"""<style>.plancompare{{border-collapse:collapse;width:100%;font:inherit;font-size:clamp(.88rem,2vw,1rem);line-height:1.5}}.plancompare :is(th,td){{text-align:left;padding:.65em;border-bottom:1px solid #b4cfc2;vertical-align:top;overflow-wrap:anywhere}}.plancompare thead{{background:#153e31;color:white}}.plancompare caption{{text-align:left;padding:.5em 0;font-weight:bold}}.plancompare tbody tr:nth-child(even){{background:#edf5ef;color:#153e31}}</style><div role="region" aria-label="Plan comparison" tabindex="0" style="overflow-x:auto"><table class="plancompare"><caption>Price and usage per person · 1 January 2027</caption><thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table></div>"""
  body=body.replace(''.join(map(render,lines)),table,1)
  assert 'class="plancompare"' in body
 if p['alt']:
  figure=f'<img src="{p["pic"]}" alt="{esc(p["alt"])}" width="1200" height="540" style="display:block;width:100%;height:auto;border-radius:16px;margin:18px 0">'
  body=body.replace('<hr>',figure,1)
 body=body.replace('</article>',f'<p>Build your own brief with the free <a href="{prompt_tools.url(tool)}">{tool[1]}</a>.</p></article>')
 if any(x in p['url'] for x in ('product','etsy','photo','listing','template','business-prompts','background')):
  body=body.replace('</article>',sellers.promo+'</article>')
 else:
  body=body.replace('</article>','<p><a href="https://promptmakers.app/studio?via=blog">Open Studio</a> and choose Prompt to adapt the brief to your own task.</p></article>').replace('<a class="btn" href="https://promptmakers.app/studio?via=blog">Try your prompt in Promptmakers ↗</a>','')
 write(p['url'],p['title'],p['description'],body,p)
filters='<div class="row">'+''.join(f'<button data-filter="{t}">{t}</button>' for t in ['All',*sorted(set(p['topic'] for p in posts))])+'<input id="query" type="search" aria-label="Search guides" placeholder="Search guides…"></div><p id="empty" hidden>No matches. Try All or a shorter search.</p>'
hero='''<div class="hero"><div><small>Free tools and field guides</small><h1>AI prompts for<br><em>real tasks.</em></h1><p>Build a ChatGPT prompt, plan a video shot or set up a product photo. Start with an editable example and copy the result for free.</p><div class="hero-ctas"><a class="btn" href="#tools">Choose a prompt generator ↓</a><a class="btn hero-alt" data-placement="hero" href="https://promptmakers.app/studio?via=blog">Create product images ↗</a></div></div><div class="feature"><small>Featured prompt · Business</small><p>Turn [job notes] into a friendly customer text under 65 words. Start with the result. Separate completed work from next steps. Leave out tentative dates and list them privately for me to check.</p><button data-copy>Copy prompt</button> &nbsp; <a href="/blog/site-visit-customer-update/">See example →</a></div></div>'''
hero+=home_tools.render()+'<p>Prefer a ready-made example? Browse the <a href="/resources/templates/">prompt library</a> or <a href="/topics/prompt-engineering/">learn prompt engineering</a>.</p>'
hero+=sellers.promo+'<p><a href="/zh-cn/" lang="zh-CN">中文商品摄影提示词</a></p>'
sellers.generate(write)
prompt_tools.generate(write)
# Keep utility inputs in the browser. Serve scripts and examples from this site.
kit=Path('media-tools')
assets=root/'assets'
assets.mkdir(parents=True,exist_ok=True)
for file in ['pm-qr-license.txt','pm-qr-v1.js','pm-compress-v1.js']:
 shutil.copyfile(kit/file,assets/file.replace('-v1.js','-v2.js'))
def media_tool(name):
 return '<style>'+ (kit/'tools.css').read_text()+'</style>'+(kit/(name+'.html')).read_text()+'<noscript>Please enable JavaScript to run this tool locally.</noscript><script src="/assets/pm-'+name+'-v2.js"></script>'
# Bundle pdf-lib locally. Personal documents never go to a conversion service.
shutil.copyfile('node_modules/pdf-lib/dist/pdf-lib.min.js',assets/'pdf-lib-1.17.1.min.js')
shutil.copyfile(kit/'pdf-lib-license.txt',assets/'pdf-lib-license.txt')
shutil.copyfile(kit/'pdf-tools.js',assets/'pdf-tools-1.js')
def pdf_tool(name):
 return '<style>'+(kit/'tools.css').read_text()+'</style>'+(kit/(name+'.html')).read_text()+'<noscript>Enable JavaScript to work with files locally.</noscript><script src="/assets/pdf-lib-1.17.1.min.js"></script><script src="/assets/pdf-tools-1.js"></script>'
shutil.copyfile(kit/'size-tools.js',assets/'size-tools-2.js')
def size_tool(name):
 lib='<script src="/assets/pdf-lib-1.17.1.min.js"></script>' if name=='shrink' else ''
 return '<style>'+(kit/'tools.css').read_text()+'</style>'+(kit/(name+'.html')).read_text()+'<noscript>Enable JavaScript to process your file locally.</noscript>'+lib+'<script src="/assets/size-tools-2.js"></script>'
write(shrink_url,'Compress PDF to 1 MB Without Uploading',
 'Try a 1 MB target or set a custom limit. Reduce embedded JPEG photos locally and compare file sizes. Text-only PDFs may shrink very little.',size_tool('shrink'))
write(resize_url,'Free Image Resizer for Etsy Listings and Custom Sizes',
 'Resize an Etsy listing photo for free. Preview a 4:3 crop, add borders or set exact pixels. Download a JPG, PNG or WebP without signing up.',size_tool('resize'))
write(merge_url,'Merge PDF Files Free – Reorder, Rotate and Choose Pages',
 'Combine PDF files in your browser. Reorder documents, select page ranges and rotate pages. No uploads, sign-in or watermark.',pdf_tool('merge'))
write(jpg_url,'Convert Multiple Photos to One PDF Free – No Sign-Up',
 'Combine up to 15 JPG, PNG or WebP photos in one PDF without uploading. Rotate receipts and choose A4, US Letter or a page fitted to each photo.',pdf_tool('photos'))
write(qr_url,'Free QR Code Generator With Logo – No Expiry',
 'Make a static QR code with an optional logo. Download PNG or SVG without signing up. The code has no expiry date. Keep your linked page online.',media_tool('qr'))
write(compress_url,'Compress Images to 200 KB Without Uploading',
 'Target 100 KB, 200 KB, 500 KB or a custom size for up to 10 images. Compare the original and compressed photo in your browser before downloading.',media_tool('compress'))
write(invoice_url,'Free UK Invoice Generator With Logo – No Sign-Up',
 'Make a GBP invoice with or without your logo. Add line items and print or save as PDF in your browser. No registration or watermark.',
 r"""<style>
#inv{max-width:940px;margin:38px auto;line-height:1.5}
#inv h1{font:normal clamp(36px,6vw,68px)/1.03 Georgia,serif;margin:14px 0}
#inv h2{font:600 22px/1.25 system-ui;margin:20px 0 10px}
#inv .sheet{background:white;padding:clamp(14px,3vw,38px);border:1px solid #d7ded8;border-radius:18px;margin:22px 0}
#inv .cols,#inv .line{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:14px;margin:14px 0}
#inv .line{grid-template-columns:minmax(0,2.6fr) minmax(80px,1fr) minmax(110px,1fr) auto;align-items:end;border-bottom:1px solid #dedede;padding:12px 0}
#inv label{font:600 15px/1.5 system-ui;color:#284e42;min-width:0}
#inv :is(input,textarea,select){border:1px solid #95aa9e;border-radius:9px;padding:10px;width:100%;min-width:0;margin:5px 0 0;background:#fafbf8;color:#142920;font:400 16px/1.4 system-ui}
#inv button{cursor:pointer;margin:4px 4px 4px 0;min-height:44px;font-size:16px}
#inv output{font-variant-numeric:tabular-nums;font-weight:700;display:block;overflow-wrap:anywhere}
#inv .bill{background:#153e31;color:#fff;border-radius:14px;padding:18px;margin:18px 0}
#inv .bill output{font:600 26px/1.4 system-ui}
#inv img{max-width:150px;max-height:85px;object-fit:contain}
#inv #paper{display:none}
#inv [hidden]{display:none!important}
#inv .warn{color:#913117}
@media(max-width:680px){#inv .line{grid-template-columns:1fr 1fr}#inv .line label:first-child{grid-column:1/-1}}
@media print{
 @page{margin:16mm}
 html,body,main,#inv{background:white!important;color:#111!important;margin:0!important;width:100%!important;max-width:none!important;padding:0!important}
 body> :not(main),main> :not(#inv),#inv> :not(#paper){display:none!important}
 #inv #paper{display:block;font:11pt/1.5 system-ui;overflow-wrap:anywhere}
 #paper div{white-space:pre-wrap}
 #paper img{float:right}
 #paper table{border-collapse:collapse;width:100%;font:10pt/1.4 system-ui}
 #paper th,#paper td{border-bottom:1px solid #ccc;text-align:right;padding:8px 4px;vertical-align:top}
 #paper th:first-child,#paper td:first-child{text-align:left;width:46%;white-space:pre-wrap}
 #paper tr,#paper .totals{break-inside:avoid}
 #paper .totals{text-align:right;font-size:12pt;margin:18px 0}
}
</style>
<section id="inv">
<a href="/tools/">← Free tools</a>
<h1>Free UK invoice generator with optional logo</h1>
<p>Start in GBP or choose another currency. Add your logo or leave it off. No sign-up or watermark. Choose <strong>Save as PDF</strong> in your print window and turn off browser headers and footers for a clean copy.</p>
<p>The generator keeps your details in this tab. Save your invoice before closing or refreshing. We do not store a copy.</p>
<div class="sheet" id="editor">
<h2>Invoice details</h2>
<div class="cols">
<label>Invoice number<input id="ino" required maxlength="60" placeholder="INV-001"></label>
<label>Currency<select id="currency"><option>GBP</option><option>USD</option><option>EUR</option><option>AED</option><option>SAR</option><option>CAD</option><option>AUD</option></select></label>
<label>Invoice date<input id="issued" type="date" required></label>
<label>Supply date<input id="supply" type="date" required></label>
<label>Payment due<input id="due" type="date"></label>
</div>
<div class="cols"><label>From · legal name, address and contact<textarea id="seller" rows="4" required maxlength="700" spellcheck="false"></textarea></label>
<label>Bill to · customer name and address<textarea id="buyer" rows="4" required maxlength="700" spellcheck="false"></textarea></label></div>
<label>Optional logo · PNG or JPEG, up to 2 MB<input type="file" id="brandfile" accept="image/png,image/jpeg"></label>
<img hidden id="brandpreview" alt="Your logo"><button type="button" hidden id="unbrand">Remove logo</button>
<p role="status" class="warn" id="logoerror"></p>
<h2>Items and services</h2><div id="lines"></div>
<button type="button" id="moreline">+ Add item</button>
<div class="cols"><label>Discount amount<input id="discount" type="number" min="0" max="100000000" step=".01" value="0" required></label>
<label>Tax rate (%)<input id="rate" type="number" min="0" max="100" step=".01" value="0" required></label>
<label>Tax registration number (optional)<input id="taxref" maxlength="70"></label></div>
<label>Payment instructions or notes<textarea id="invnotes" rows="3" maxlength="1200" spellcheck="false" placeholder="How to pay, payment reference or agreed terms"></textarea></label>
<div class="bill" aria-live="polite"><div id="breakdown"></div><output id="amount"></output></div>
<button class="btn" id="printbill">Print or save PDF</button><button id="blankbill">Clear invoice</button>
<p role="alert" id="issue" class="warn"></p>
</div>
<h2>Can I make an invoice without a logo?</h2><p>Yes. Leave the logo field empty. The invoice starts with your business details and includes no Promptmakers branding.</p>
<h2>How are totals calculated?</h2><p>Each quantity times its unit price is rounded to two decimals. We subtract one fixed discount, then apply one tax rate to the balance. Changing currency changes the label only. For example, three edits at £20 each with a £5 discount and no tax come to £55.</p>
<p>Use a unique invoice number and check your local requirements. This basic template does not cover every VAT or tax invoice requirement. <a href="https://www.gov.uk/invoicing-and-taking-payment-from-customers/invoices-what-they-must-include">UK invoice checklist</a></p>
<p>Need to attach receipts? <a href="/tools/jpg-to-pdf/">Convert photos to PDF</a> and <a href="/tools/merge-pdf/">combine them with your saved invoice</a>.</p><p>Quoting for creative work? <a href="/tools/product-photo-cost-calculator/">Calculate your cost per approved photo</a>.</p>
<section id="paper"></section></section><script>(()=>{
const el=id=>document.getElementById(id),val=id=>el(id).value.trim(),list=el('lines'),logo=el('brandpreview')
let src='',ready=false
const money=n=>new Intl.NumberFormat('en-GB',{style:'currency',currency:val('currency'),currencyDisplay:'code'}).format(n/100)
function totals(items,off,rate){
 const amounts=items.map(([qty,price])=>Math.floor((qty*price+50)/100))
 const sub=amounts.reduce((a,b)=>a+b,0)
 if(off>sub)return null
 const tax=Number((BigInt(sub-off)*BigInt(rate)+5000n)/10000n)
 return {amounts,sub,tax,total:sub-off+tax}
}
function add(){
 const row=document.createElement('div')
 row.className='line'
 row.innerHTML='<label>Description<input required maxlength="250" placeholder="Product photography"></label><label>Quantity<input type="number" required min=".01" step=".01" max="10000" value="1"></label><label>Unit price<input type="number" required min="0" max="1000000" step=".01" value="0"></label><button type="button">Remove</button><output></output>'
 list.append(row)
 row.querySelector('button').onclick=()=>{row.remove();render()}
 render()
}
function render(){
 const rows=[...list.children]
 rows.forEach(r=>{r.querySelector('button').disabled=rows.length===1;r.querySelector('output').textContent=''})
 el('moreline').disabled=rows.length>=100
 el('issue').textContent=''
 el('breakdown').textContent=''
 el('amount').textContent='Check the amounts entered.'
 const inputs=[...el('editor').querySelectorAll('input[type=number]')]
 if(inputs.some(i=>!i.validity.valid||!Number.isFinite(i.valueAsNumber)))return
 const units=i=>Math.round(i.valueAsNumber*100)
 const data=rows.map(r=>[...r.querySelectorAll('input')])
 const off=units(el('discount')),rate=units(el('rate'))
 const t=totals(data.map(r=>[units(r[1]),units(r[2])]),off,rate)
 if(!t){el('amount').textContent='Discount exceeds the subtotal.';return}
 rows.forEach((r,i)=>r.querySelector('output').textContent=money(t.amounts[i]))
 const details=['Subtotal '+money(t.sub),'Discount '+money(off),'Tax ('+rate/100+'%) '+money(t.tax)]
 el('breakdown').textContent=details.join(' · ')
 el('amount').textContent='Total due '+money(t.total)
 return {data,t,details}
}
function clearLogo(){
 logo.hidden=true;logo.removeAttribute('src');el('unbrand').hidden=true
 if(src)URL.revokeObjectURL(src)
 src='';ready=false;el('brandfile').value='';el('logoerror').textContent=''
}
el('brandfile').onchange=async e=>{
 const f=e.target.files[0];clearLogo()
 if(!f)return
 if(!['image/jpeg','image/png'].includes(f.type)||f.size>2000000){el('logoerror').textContent='Choose a PNG or JPEG under 2 MB.';return}
 const url=URL.createObjectURL(f);src=url;logo.src=url;el('unbrand').hidden=false
 try{await logo.decode();if(src!==url)return;ready=true;logo.hidden=false}
 catch{if(src===url){clearLogo();el('logoerror').textContent='Cannot read this logo. Choose another image.'}}
}
function paper(){
 const p=el('paper');p.replaceChildren()
 const result=render()
 function put(parent,tag,str){const n=document.createElement(tag);n.textContent=str;parent.append(n);return n}
 if(!result||el('editor').querySelector(':invalid')||[...el('editor').querySelectorAll('[required]')].some(f=>!f.value.trim())||(src&&!ready)){put(p,'p','Complete your invoice before printing.');return false}
 if(ready){const img=logo.cloneNode();img.removeAttribute('id');p.append(img)}
 put(p,'h2','INVOICE · '+val('ino'))
 put(p,'div','Issued '+val('issued')+'    Supply '+val('supply')+(val('due')?'    Due '+val('due'):''))
 put(p,'h2','From');put(p,'div',val('seller')+(val('taxref')?'\nTax registration '+val('taxref'):''))
 put(p,'h2','Bill to');put(p,'div',val('buyer'))
 const table=put(p,'table',''),head=table.createTHead().insertRow()
 for(const title of ['Description','Qty','Unit price','Amount'])put(head,'th',title)
 const body=table.createTBody()
 result.data.forEach(([name,q,u],i)=>{const row=body.insertRow();for(const v of [name.value,q.value,money(Math.round(u.valueAsNumber*100)),money(result.t.amounts[i])])put(row,'td',v)})
 put(p,'div',[...result.details,el('amount').textContent].join('\n')).className='totals'
 if(val('invnotes')){put(p,'h2','Payment and notes');put(p,'div',val('invnotes'))}
 return true
}
el('printbill').onclick=()=>{
 if(!paper()){
 const f=el('editor').querySelector(':invalid');if(f)f.reportValidity()
 el('issue').textContent='Check invoice number, dates, names, descriptions, logo and totals before printing.';return
 }
 window.print()
}
window.addEventListener('beforeprint',paper)
window.addEventListener('afterprint',()=>el('paper').replaceChildren())
el('unbrand').onclick=clearLogo
el('moreline').onclick=()=>{add();list.lastElementChild.querySelector('input').focus()}
el('editor').addEventListener('input',render)
function reset(){
 list.replaceChildren();el('paper').replaceChildren();clearLogo()
 for(const f of el('editor').querySelectorAll('input,textarea'))f.value=f.defaultValue
 el('currency').value='GBP'
 const now=new Date()
 el('issued').value=new Date(+now-now.getTimezoneOffset()*60000).toISOString().slice(0,10)
 add()
}
el('blankbill').onclick=()=>{if(confirm('Clear all invoice details and the logo?'))reset()}
reset()
})()</script>""")
write(seat_url,'ChatGPT Business Cost Calculator for One Seat or a Team',
 'Compare one ChatGPT Business seat on monthly and annual billing. Change the number of months, mix seat types and include separate personal plans.',
 calculator('seats','ChatGPT Business cost calculator',
 'Start with one Standard seat. Change Months needed to see when annual billing saves money, or add seats for a team. Compare monthly payments for the months you need with the cost of a full year. All prices are in US dollars.',
 [('Standard seats',1,0,200,1),('Premium seats',0,0,200,1),('Separate personal plans, total USD/month',0,0,100000,0.01),('Months needed',12,1,12,1)],
 """<h2>What does five Standard seats mean?</h2><p>Five Standard seats give five people access. At $25 per seat, they cost $125 per month. Annual billing costs $1,200 for all five. For an eight-month project, monthly payments total $1,000, saving $200 compared with buying a year.</p>
 <h2>Can I buy one seat?</h2><p>Regular paid signup starts at one paid seat. Standard is $25 monthly or $20 per month billed annually. Premium is $125 monthly or $100 per month billed annually. For either seat type, nine monthly payments cost less than a year. From ten months, annual billing costs less.</p>
 <p>Rates checked 31 December 2026 against <a href="https://help.openai.com/en/articles/8980713-sign-up-for-chatgpt-business">OpenAI’s signup guide</a>. Assumes fixed seat counts. Excludes tax, credits, trials, currency conversion and mid-cycle changes. Check your checkout total.</p>
 <p><a href="/blog/chatgpt-business-one-seat-vs-plus/">Should one person keep Plus or switch to Business?</a></p>"""))
write(photo_url,'Product Photography Cost Calculator for Shopify and Etsy',
 'Calculate the cost per usable product photo for a Shopify or Etsy listing. Include rejected shots, extra attempts and the time you spend reviewing images.',
 calculator('photos','Product photography cost calculator',
 'What does a usable photo really cost? Use one project or billing period for every field. Enter only charges outside your fixed fee as paid extras. Replace the example figures with your costs.',
 [('Fixed project or plan cost (£)',12,0,1000000,0.01),('Extra paid attempts, including rejects',6,0,1000000,1),('Price per extra attempt (£)',0.5,0,1000000,0.01),('Total review time (minutes)',30,0,1000000,1),('Value of your time (£/hour)',20,0,1000000,0.01),('Approved images',10,0,1000000,1)],
 """<h2>What does a Shopify listing cost to photograph?</h2><p>A £12 plan plus six 50p extras costs £15. Half an hour of checks at £20 an hour adds £10. That makes £2.50 each for ten approved images, or £5 each if only five pass. If a listing needs four usable photos at £2.50 each, budget £10 for that listing.</p>
 <h2>What should count as approved?</h2><ul><li><a href="/etsy-product-photography/">Etsy sellers</a> can check the thumbnail crop and handmade details.</li><li><a href="/shopify-product-photography/">Shopify shops</a> can match each image to its colour variant.</li><li>Creators can count only images that fit the final social crop and leave room for text.</li></ul>
 <p>Compare the same brief twice. Include unused credits in the fixed fee and count review time for rejected work too.</p>
 <p><a href="/blog/ai-product-photo-pricing-subscription-vs-pay-per-image/">Compare subscriptions with pay-per-image pricing</a></p>
 <a class="btn" href="https://promptmakers.app/studio?via=blog#advert">Preview text on a photo free ↗</a>"""))

form='''<form name="newsletter" method="POST" data-netlify="true" action="/thank-you.html"><h2>Join the Promptmakers mailing list</h2><p class="signup-note">Sign up for new guides and updates. See how we use your email in our privacy policy.</p><input type="hidden" name="form-name" value="newsletter"><label for="newsletter-email">Email address</label><input id="newsletter-email" type="email" name="email" required autocomplete="email" placeholder="you@example.com"> <button class="btn">Subscribe</button> <a href="/privacy/">Privacy policy</a></form>'''
# Inline double opt-in using the existing public Brevo form endpoint.
import os
newsletter_url = os.environ.get('PM_BREVO_FORM_URL', 'https://2bd8e13a.sibforms.com/serve/MUIFACDLf39gyvvrfUAmUtIz7Sw5yOpnkgoSGM6hMHLtp03W1DSweChjuQGJ7jiADXWr6CaDD_zg0h5AXhtfk3SAW_o-ABlGWJn8TPVvoeln7pR-3F3Qv_aGlCZe0ljgg4zP4kfvxJME0scBeMjRzypb-9wKRvErwkFH5OUzDUFqKyJTSY6MMjnH1tGlNC6Zzjk2WQlT7-lgQEQ8yQ==').strip()
if newsletter_url:
    if not re.fullmatch(r'https://(?:[a-z0-9-]+\.)*sibforms\.com/serve/[a-zA-Z0-9_=-]+', newsletter_url):
        raise ValueError('Expected a Brevo hosted signup form URL')
    form = Path('newsletter.html').read_text().replace('{{BREVO_URL}}', esc(newsletter_url, quote=True))
for url in ['/','/blog/']:
 write(url,'Free AI Prompt Generators, Templates and Guides' if url=='/' else 'All prompting guides','Build prompts for ChatGPT, AI video and product photography. Copy free templates and follow step-by-step examples for work and creative projects.' if url=='/' else 'Copy practical prompts for business, writing and automation. Compare AI tools and learn from worked examples.',(hero+'<h2 id="library">Latest guides</h2>' if url=='/' else '<h1>All guides</h1>')+filters+grid(posts)+form)
for tag,name in [('prompt-engineering','Prompt engineering'),('chatgpt','ChatGPT'),('ai-tools','AI tools')]:
 items=[p for p in posts if tag in p['tags'] or tag=='ai-tools' and p['topic']=='AI tools' or tag=='prompt-engineering' and p['topic']=='Technique']
 write('/blog/category/'+tag+'/',name+' guides','Browse our '+name+' examples and tutorials.','<h1>'+name+'</h1>'+grid(items))
(root/'search-data.json').write_text(json.dumps([{k:v for k,v in p.items() if k in ['title','description','url','tags','date']} for p in posts]))
import resources
resources.generate(write,posts,root)
write('/authors/','How Promptmakers writes its guides','How we create AI tutorials, label examples and handle corrections.', '''<article><h1>How we write our guides</h1><p>Promptmakers publishes practical AI tutorials for small businesses and creators. The Promptmakers byline is an organisational credit.</p><h2>How AI is used</h2><p>AI assists with topic research, drafting, formatting and publishing. Sample outputs illustrate an approach. They are not independent product tests unless the article describes how the test was run.</p><h2>Check a result yourself</h2><p>Replace the bracketed text in a prompt with non-sensitive details. Compare the result with the original facts. Features and account limits can change, so check the linked documentation before buying a tool.</p><h2>Corrections</h2><p>Use the <a href="/contact/">contact page</a> to share the article URL, the passage in question and a source or reproducible example.</p></article>''')
write('/topics/prompt-engineering/','Prompt engineering learning path','Learn prompt writing through templates, examples and practical tests.', '''<article><h1>Learn prompt engineering</h1><h2>1. Write a brief</h2><p>Start with the <a href="/guides/#prompt-engineering-basics">first exercise</a>. Identify the reader and choose one outcome.</p><h2>2. Reuse what works</h2><p>Choose a <a href="/resources/templates/">template</a> and test it on two records, including one with missing information.</p><h2>3. Compare results</h2><p>Use the <a href="/blog/chatgpt-vs-gemini-vs-claude/">model comparison exercise</a> to check the same prompt across tools. Share a question in a <a href="/resources/#community">community forum</a>.</p></article>'''+grid([x for x in posts if x['topic']=='Technique']))
(root/'_redirects').write_text(((root/'_redirects').read_text()+'\n' if (root/'_redirects').exists() else '')+"/blog/best-ai-tools-2025 /blog/best-ai-tools-2025-comparison/ 301\n/blog/chatgpt-vs-claude-vs-gemini /blog/chatgpt-vs-gemini-vs-claude/ 301\n")
# Chinese-language pilot: static guide, existing layout and analytics.
write('/zh-cn/','AI 商品摄影提示词与背景生成模板','免费复制三个中文 AI 商品摄影提示词，制作白底主图、生活方式场景和商品背景，并学习如何核对产品细节。',"<article><p><a href=\"/\">English · 英文首页</a></p><h1>AI 商品摄影提示词：电商产品图与背景生成</h1><p>为网店、独立站和商品详情页准备更清晰的 AI 绘图提示词。以下三个中文模板可免费复制到你已有权限使用的图像生成工具中，无需购买 Promptmakers 订阅。</p><h2>1. 白底商品主图</h2><p>适合需要突出产品外形的商品拍摄方案。将方括号替换成实际信息。</p><aside><p>以我提供的［商品照片］为参考，制作干净的白色背景商品图。保持产品真实形状、比例、颜色、品牌标识和包装文字不变。使用柔和的棚拍光线，保留自然接触阴影，产品完整居中，四周留白。不要添加配件、虚构文字或水印。</p><button data-copy>复制提示词</button></aside><h2>2. 生活方式场景</h2><aside><p>将［商品］放在［目标使用场景］中，使用自然窗光和简洁的道具，突出商品本身。保持参考图中的商品结构与包装细节，不改变实际功能或尺寸。画面适合电商详情页，背景不过度抢眼。</p><button data-copy>复制提示词</button></aside><h2>3. 只更换商品图背景</h2><aside><p>只修改参考图的背景，将其替换为［背景颜色或场景］。保持主体轮廓、颜色、材质、标签及所有文字不变，匹配原图光照和透视，生成自然的接触阴影。不要重新设计商品或添加不存在的功能。</p><button data-copy>复制提示词</button></aside><h2>如何检查生成结果</h2><ol><li>逐字核对品牌、容量和包装文字。</li><li>确认产品颜色、配件和形状与实物一致。</li><li>按销售平台的主图规定检查裁剪、背景和留白。</li><li>如 AI 误改商品细节，请保留原始商品图，仅编辑背景。</li></ol><p>这些提示词是可修改的示例，不保证任何模型都能准确保留文字或商品细节。上传商品照片前，请确认使用权限并移除敏感信息。</p><h2>继续探索</h2><p><a href=\"/product-photography-prompts/\">免费商品摄影提示词库（英文）</a> · <a href=\"/tools/\">免费提示词工具（英文）</a></p><p><a class=\"btn\" href=\"https://promptmakers.app/ai-product-photography\">了解 Promptmakers 商品摄影工具（英文）</a></p><p>以上文字模板可独立使用。中国大陆不在 OpenAI API 官方支持地区名单内；请勿为在中国大陆使用该服务而购买订阅。对于其他地区，在线应用的登录和图像生成功能也取决于当地的服务可用性。<a href=\"https://developers.openai.com/api/docs/supported-countries\">查看 OpenAI 官方支持地区</a>。</p></article>")
zh_page=root/'zh-cn'/'index.html'
zh_html=zh_page.read_text().replace('<html lang="en-GB">','<html lang="zh-CN">',1).replace('<meta property="og:title"','<meta property="og:locale" content="zh_CN"><meta property="og:title"',1)
zh_page.write_text(zh_html)
paths=sorted('/'+f.relative_to(root).as_posix()[:-10] for f in root.rglob('index.html') if 'noindex' not in f.read_text().lower())
modifications={p['url']:p['updated'] for p in posts}
latest_post=max(modifications.values())
seller_update=changed_on('sellers.py','2026-12-28')
tool_update=max(changed_on('prompt_tools.py','2026-12-16'),changed_on('directory.py','2026-12-31'))
for path in paths:
 if path==sellers.gallery or path.endswith('-product-photography/'): modifications[path]=seller_update
 if path=='/cheat-sheets/': modifications[path]=changed_on('resources.py','2026-12-28')
 if path=='/zh-cn/': modifications[path]='2026-12-27'
 if path in ('/','/blog/') or path.startswith('/blog/category/'):
  modifications[path]=latest_post
 elif path.startswith('/tools/'):
  modifications[path]=tool_update
for path in [shrink_url,resize_url,merge_url,jpg_url,qr_url,compress_url,invoice_url,seat_url,photo_url,seat_guide,photo_guide,'/tools/','/','/etsy-product-photography/','/shopify-product-photography/']:
 if path in paths: modifications[path]=max('2026-12-31',modifications.get(path,''))
(root/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+domain+path+'</loc>'+('<lastmod>'+modifications[path]+'</lastmod>' if path in modifications else '')+'</url>' for path in paths)+'</urlset>')
(root/'rss.xml').write_text('<rss version="2.0"><channel><title>Promptmakers</title><link>'+domain+'/</link><description>Practical AI guides</description>'+''.join('<item><title>'+esc(p['title'])+'</title><link>'+domain+p['url']+'</link><guid>'+domain+p['url']+'</guid><description>'+esc(p['description'])+'</description><pubDate>'+email.utils.formatdate(datetime.datetime.fromisoformat(p['date']+'T08:00:00+00:00').timestamp(),usegmt=True)+'</pubDate></item>' for p in posts)+'</channel></rss>')


