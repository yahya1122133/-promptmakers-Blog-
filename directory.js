(()=>{
const get=id=>document.getElementById(id),jump=get('td-jump'),key='pm-recent-tools-v1'
function historyList(){
 try{const value=JSON.parse(localStorage.getItem(key));return Array.isArray(value)?value.filter(Number.isInteger).slice(0,4):null}catch{return null}
}
if(jump){
 const current=Number(document.querySelector('.td-more').dataset.current),recent=historyList()
 if(recent)try{localStorage.setItem(key,JSON.stringify([current,...recent.filter(i=>i!==current)].slice(0,4)))}catch{}
 document.addEventListener('click',e=>{if(!jump.contains(e.target))jump.open=false})
 document.addEventListener('focusin',e=>{if(!jump.contains(e.target))jump.open=false})
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&jump.open){jump.open=false;jump.querySelector('summary').focus()}})
}
const home=get('td-home')
if(!home)return
const input=get('td-input'),grid=get('td-grid'),cards=Array.from(grid.children),buttons=Array.from(home.querySelectorAll('[data-cat]')),recentBtn=home.querySelector('[data-cat="recent"]')
let cat='all',recent=[]
const normal=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()
function filter(){
 const terms=normal(input.value).split(' ').filter(t=>!['a','the','free','tool','tools','to','my','an'].includes(t))
 let count=0
 const ordered=cat==='recent'?recent.map(i=>cards[i]).filter(Boolean):cards
 cards.forEach(c=>c.hidden=true)
 for(const c of ordered){
  const hay=normal(c.dataset.keys+' '+c.textContent+' '+buttons[+c.dataset.group+1].textContent)
  c.hidden=!((cat==='all'||cat==='recent'||cat===c.dataset.group)&&terms.every(t=>hay.includes(t)||t.endsWith('s')&&hay.includes(t.slice(0,-1))))
  if(!c.hidden)count++
 }
 if(grid.dataset.sort!==cat){
  for(const c of ordered)grid.append(c)
  grid.dataset.sort=cat
 }
 for(const b of buttons)b.setAttribute('aria-pressed',String(cat===b.dataset.cat))
 get('td-count').textContent=count+(count===1?' tool':' tools')
 get('td-empty').hidden=count!==0
}
function refresh(){
 const saved=historyList()
 get('td-memory').checked=!!saved
 recent=(saved||[]).filter(i=>cards[i]);recentBtn.hidden=!recent.length
 if(!recent.length&&cat==='recent')cat='all'
 filter()
}
get('td-memory').onchange=e=>{
 try{if(e.target.checked)localStorage.setItem(key,'[]');else localStorage.removeItem(key)}
 catch{get('td-opt').textContent='Recent tools are unavailable in this browser.';return}
 refresh()
}
for(const b of buttons)b.onclick=()=>{cat=b.dataset.cat;input.value='';filter()}
input.oninput=()=>{cat='all';filter()}
input.onkeydown=e=>{
 if(e.key==='Escape'){input.value='';cat='all';filter()}
 if(e.key==='Enter'){const match=cards.filter(c=>!c.hidden);if(match.length===1)match[0].click()}
}
get('td-reset').onclick=()=>{cat='all';input.value='';filter();input.focus()}
for(const id of ['td-controls','td-find','td-opt'])get(id).hidden=false
window.addEventListener('pageshow',refresh)
window.addEventListener('storage',refresh)
refresh()
})()