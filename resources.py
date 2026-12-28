from library_data import *
from html import escape as e
import re
def generate(write,posts,root):
 def slug(s):return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
 def link(u,t):return f'<a href="{e(u)}">{e(t)} ↗</a>'
 def tile(tag,title,body,url):
  return f'<section class="card"><small>{e(tag)}</small><h3>{link(url,title)}</h3><p>{e(body)}</p></section>'
 def grid(rows):return '<div class="grid">'+''.join(rows)+'</div>'
 def top(t,d):return '<p style="margin-top:38px"><a href="/resources/">← All resources</a></p><h1>'+e(t)+'</h1><p>'+e(d)+'</p>'
 def search(hint):
  return f'<input id="find" type="search" aria-label="{hint}" placeholder="{hint}" style="width:100%;background:white"><p id="found" role="status"></p>'
 script="""<script>
 const field=document.querySelector('#find')
 function apply(){
 const term=field.value.trim().toLowerCase()
 let n=0
 document.querySelectorAll('.unit').forEach(x=>{x.hidden=!x.textContent.toLowerCase().includes(term);if(!x.hidden)n++})
 document.querySelectorAll('.group').forEach(x=>x.hidden=!x.querySelector('.unit:not([hidden])'))
 document.querySelector('#found').textContent=n?n+' results':'No matches. Try a shorter phrase.'
 }
 field.oninput=apply
 field.value=new URLSearchParams(location.search).get('q')||''
 apply()
 const openLesson=()=>{let d=document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){field.value='';apply();d.open=true;d.scrollIntoView()}}
 window.addEventListener('hashchange',openLesson);openLesson()
 </script>"""
 groups=list(dict.fromkeys(x[0] for x in lessons))
 prompts=[(g,t,p) for g,t,s,p,c in lessons]
 html=top('Learning guides','Choose a lesson, try the prompt and use the final check to evaluate your answer.')+search('Search lessons')
 for g in groups:
  html+='<div class="group"><h2>'+e(g)+'</h2>'
  for category,t,s,p,c in lessons:
   if category!=g:continue
   html+=f'<details id="{slug(t)}" class="unit"><summary>{e(t)}</summary><p>{e(s)}</p><aside><p>{e(p)}</p><button data-copy>Copy prompt</button></aside><p><b>Check your result</b> · {e(c)}</p>'
   if t.startswith('50 business'):html+=link('/blog/chatgpt-business-prompts-2025/','All 50 business prompts')
   html+=f'<a href="#{slug(t)}">Lesson link</a></details>'
  html+='</div>'
 write('/guides/','Learning guides','Explore practical lessons on prompts, content, research and automation.',html+script)
 for item in posts:
  for line in item['body']:
   if line.startswith('> '):
    p=re.sub(r'^\d+\. ','',line[2:])
    label=item['title'] if item['url']!='/blog/chatgpt-business-prompts-2025/' else ' '.join(p.split()[:7])+'…'
    prompts.append((item['topic'],label,p))
 html=top('Prompt library','Search by task or topic. Replace the bracketed text with your own details and remove any private information.')+search('Search prompts')
 html+='<div class="prompts">'+''.join(f'<section class="unit"><small>{e(g)}</small><h3>{e(t)}</h3><aside><p>{e(p)}</p><button data-copy>Copy prompt</button></aside></section>' for g,t,p in prompts)+'</div>'
 write('/resources/templates/','Prompt library','Find and copy prompts for writing, research, images, video and business tasks.',html+script)
 (root/'resources/prompts.txt').write_text('\n\n'.join(g+' / '+t+'\n'+p for g,t,p in prompts))
 title='6 free AI prompt cheat sheets (PDF)'
 html=top(title,'Download a one-page A4 sheet or open a preview to copy the prompts here. Each of the 18 exercises includes a way to check the answer. Replace the words in brackets before you start.')
 def sheet_card(sheet):
  key,name,intro,nums=sheet
  exercises=[]
  for n in nums:
   _,task,start,prompt,check=lessons[n-1]
   exercises.append(f'<h3>{e(task)}</h3><p>{e(start)}</p><aside><p>{e(prompt)}</p><button data-copy>Copy prompt</button></aside><p><strong>Check</strong> · {e(check)}</p>')
  return f'<section class="card" id="sheet-{key}"><h2 style="font-size:1.45rem">{e(name)}</h2><p>{e(intro)}</p><a download href="/cheat-sheets/{key}.pdf">Download {e(name)} PDF ↓</a><details style="margin-top:16px"><summary style="cursor:pointer">Preview 3 exercises</summary>{"".join(exercises)}</details></section>'
 html+='<p>Writing your first prompt? Start with <a href="#sheet-chatgpt">ChatGPT essentials</a>. Choosing a subscription? Try <a href="#sheet-comparison">AI tool comparison</a>. For product images, use <a href="#sheet-quick">Quick prompts</a>.</p>'
 html+=grid(map(sheet_card,sheets))
 html+='<h2>How to compare two AI answers in five minutes</h2><p>Try the same supplier note in both tools. The note says “Orders leave our workshop within two working days. Delivery time depends on the carrier.”</p><aside><p>Write a one-sentence customer reply using only this note. Orders leave our workshop within two working days. Delivery time depends on the carrier. Quote the evidence below the reply and flag any missing delivery date.</p><button data-copy>Copy prompt</button></aside><p>A useful reply is “We’ll dispatch your order within two working days, and delivery time depends on the carrier.” Reject any answer promising arrival in two days. If both pass, choose the one that needs less editing.</p><p>For a longer test, use the <a href="/blog/chatgpt-vs-gemini-vs-claude/">15-minute model comparison</a>. For a visual task, try the <a href="/product-photography-prompts/">20 illustrated product photography prompts</a>.</p>'
 write('/cheat-sheets/',title,'Download six free one-page AI prompt PDFs or copy 18 exercises for ChatGPT, image generation, tool comparisons and AI agents. Check each answer as you go.',html)
 tools=[x for x in links if x[0] not in ('Video tutorials','Community')]
 html='<div class="intro"><small>Promptmakers / Resources</small><h1>Find a prompt.<br><em>Learn a skill.</em></h1><p>Copy a template, practise with a short lesson or take a one-page guide offline.</p><div class="row"><a class="btn" href="/resources/templates/">Browse prompts →</a><a href="#ai-tools">Tools</a><a href="#video-tutorials">Videos</a><a href="#community">Community</a></div></div>'
 html+=f'''<div class="grid"><section class="card" id="prompt-templates"><small>{len(prompts)} prompts</small><h3><a href="/resources/templates/">Prompt library →</a></h3><p>Search by task, from a customer reply to a video brief.</p><a download href="/resources/prompts.txt">Download all (.txt) ↓</a></section>
 <section class="card" id="learning-guides"><small>{len(lessons)} lessons</small><h3><a href="/guides/">Learning guides →</a></h3><p>Work through {len(groups)} topics with a practical check after every exercise.</p><a href="/guides/#prompt-engineering-basics">Start lesson one →</a></section>
 <section class="card"><small>{len(sheets)} PDFs</small><h3><a href="/cheat-sheets/">Cheat sheets →</a></h3><p>Keep prompts, checklists and comparison exercises on your desk.</p><a href="/cheat-sheets/">Choose a download →</a></section></div>'''
 html+='<h2>Popular tasks</h2><div class="row">'+''.join(link('/guides/#'+slug(t),t) for t in ['Image generation','Video generation','Script and storyboard','Automate customer support'])+'</div>'
 html+='<h2>Automation toolkit</h2><div class="row">'+link('/blog/ai-agents-ultimate-guide/','Sort customer messages')+link('/guides/#plan-an-api-integration','Plan an API connection')+link('/guides/#no-code-workflows','Test for duplicates')+'</div>'
 html+=f'<h2 id="ai-tools">AI tools and platforms</h2><p>{len(tools)} external services for writing, media, automation and development. Some require an account or paid plan.</p>'+search('Search tools')
 for group in dict.fromkeys(x[0] for x in tools):
  html+='<div class="group"><div class="grid">'+''.join(tile(g,t,d,u).replace('class="card"','class="card unit"') for g,t,d,u in tools if g==group)+'</div></div>'
 for group in ['Video tutorials','Community']:
  html+=f'<h2 id="{slug(group)}">{group}</h2>'+grid(tile(g,t,d,u) for g,t,d,u in links if g==group)
 html+='<h2>Looking for something else?</h2>'+link('/contact/','Request a resource')
 write('/resources/','Free AI resources','Browse copyable prompts, short lessons, PDF cheat sheets, tools and video tutorials.',html+script)

