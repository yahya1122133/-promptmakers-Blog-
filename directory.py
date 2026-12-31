"""Shared catalogue for /tools/, the switcher and related tools."""
from html import escape
from pathlib import Path

groups = ['PDF', 'Images', 'Business', 'Calculators', 'AI prompts']
# slug, title, group, task, extra search terms, icon path, related indices
items = [
 ('merge-pdf','Merge PDFs',0,'Combine files, reorder pages or select a page range.','join combine documents merger split extract rotate','M14 3H4v13h3 M10 7h6l4 4v10H10z M16 7v5h4 M12.5 16h5 M15 13.5v5',(1,2,5)),
 ('compress-pdf','Compress PDF',0,'Shrink a document to meet an upload limit.','reduce size smaller compressor mb kb 200kb 500kb 1mb','M5 3h10l4 4v14H5z M15 3v5h4 M8 9l3 3H8 M11 12V9 M16 18l-3-3h3 M13 15v3',(0,2,4)),
 ('jpg-to-pdf','JPG to PDF',0,'Turn photos or receipts into a single PDF.','jpeg png webp picture converter images to pdf scan','M4 4h16v16H4z M4 16l5-5 4 4 3-3 4 4 M14 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0',(0,1,3)),
 ('image-resizer','Resize image',1,'Set exact pixels, crop a picture or add borders.','dimensions px instagram youtube story resizer jpg jpeg png webp social thumbnail','M3 9V3h6 M15 3h6v6 M3 15v6h6 M15 21h6v-6 M8 8h8v8H8z',(4,10,2)),
 ('image-compressor','Compress image',1,'Reduce JPG, PNG or WebP files to a target size.','shrink jpeg bulk batch kb mb compressor 100kb 200kb 500kb 1mb photo','M3 3l7 7 M4 10h6V4 M21 3l-7 7 M14 4v6h6 M3 21l7-7 M4 14h6v6 M21 21l-7-7 M14 20v-6h6',(3,2,6)),
 ('free-invoice-generator','Invoice generator',2,'Create a printable invoice with or without a logo.','free bill billing maker pdf template tax receipt discount','M5 3h14v18l-3-2-4 2-4-2-3 2z M9 8h6 M9 12h6 M9 16h3',(2,0,6)),
 ('qr-code-generator','QR code generator',2,'Make a static QR code for a link or text. Add a logo.','qrcode barcode maker svg png website menu business card static','M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h3v3h4v4 M14 20h2 M21 14h.1',(3,5,4)),
 ('product-photo-cost-calculator','Product photo costs',3,'Work out the cost per usable product photo.','calculator pricing budget etsy shopify selling images review','M4 7h4l2-3h4l2 3h4a2 2 0 0 1 2 2v9H2V9a2 2 0 0 1 2-2z M8 12.5a4 4 0 1 0 8 0 4 4 0 1 0-8 0',(10,5,4)),
 ('chatgpt-business-seat-calculator','ChatGPT seat costs',3,'Compare monthly and annual Business plans.','calculator seats standard premium team pricing budget plus','M5 2h14v20H5z M8 6h8v3H8z M8 13h.1 M12 13h.1 M16 13h.1 M8 17h.1 M12 17h.1 M16 17h.1',(9,7,5)),
 ('chatgpt-prompt-generator','ChatGPT prompts',4,'Build a prompt for emails, checklists or proposals.','writing ai generator chat gpt brief customer business','M4 4h16a1 1 0 0 1 1 1v11H9l-5 4v-4H3V5a1 1 0 0 1 1-1z M7 8h10 M7 12h6',(8,11,10)),
 ('product-photo-prompt-generator','Product photo prompts',4,'Plan a product scene, lighting or a new backdrop.','image ai generator background etsy shopify photography','M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10 M7.5 4.5l9 5',(7,3,4)),
 ('ai-video-prompt-generator','Video prompts',4,'Describe a shot, camera movement and action.','ai generator motion film reels youtube tiktok storyboard','M3 6h12v12H3z M15 10l6-4v12l-6-4z M7 9l4 3-4 3z',(9,10,3))
]
paths=['/tools/'+item[0]+'/' for item in items]
assert len(set(paths))==len(items)
style='<style>'+Path('directory.css').read_text()+'</style>'
script='<script src="/assets/directory-v1.js" defer></script>'

def card(i):
 slug,title,g,desc,keys,d,_=items[i]
 return f'''<a class="td-card td-g{g}" href="{paths[i]}" data-index="{i}" data-group="{g}" data-keys="{escape(slug+' '+keys)}"><span class="td-icon"><svg aria-hidden="true" width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="{d}"/></svg></span><span class="td-copy"><strong>{escape(title)}</strong><span>{escape(desc)}</span></span><span class="td-arrow" aria-hidden="true">→</span></a>'''

def directory():
 buttons=''.join(f'<button type="button" data-cat="{i}" aria-pressed="false">{g}</button>' for i,g in enumerate(groups))
 cards=''.join(card(i) for i in range(len(items)))
 return style+f'''<section class="td" id="td-home">
 <div class="td-head"><div><h1>Free tools for work and creativity</h1><p>Choose a task and get started. No sign-up required.</p></div>
 <label id="td-find" hidden><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/></svg><input type="search" id="td-input" autocomplete="off" aria-label="Search free tools" placeholder="Search tools, e.g. resize or PDF"></label></div>
 <div class="td-row" id="td-controls" hidden><div role="group" aria-label="Filter tools" class="td-filters"><button data-cat="all" aria-pressed="true">All tools</button>{buttons}<button data-cat="recent" aria-pressed="false" hidden>Recent</button></div><span id="td-count" role="status">{len(items)} tools</span></div>
 <div class="td-grid" id="td-grid">{cards}</div>
 <div id="td-empty" hidden><strong>No matching tools</strong><p>Try a shorter search or check another category.</p><button id="td-reset">Show all tools</button></div>
 <label id="td-opt" hidden><input type="checkbox" id="td-memory"> Remember my last four tools on this device</label>
 <p class="td-foot">More ways to start · <a href="/resources/templates/">Prompt library</a> · <a href="/topics/prompt-engineering/">Prompt engineering lessons</a></p>
 </section>'''+script

def related(url):
 i=paths.index(url)
 cards=''.join(card(j) for j in items[i][6])
 return style+f'''<section class="td td-more" data-current="{i}"><div class="td-row"><h2>Related tools</h2><a href="/tools/">All free tools →</a></div><div class="td-grid">{cards}</div></section>'''+script

def navigation(url,nav):
 if url not in paths:return nav
 links=''.join(f'<a href="{path}">{escape(items[i][1])}</a>' for i,path in enumerate(paths) if path!=url)
 return nav.replace('<a href="/tools/">Tools</a>','<details id="td-jump"><summary>Tools</summary><div><a href="/tools/">All free tools →</a>'+links+'</div></details>')
