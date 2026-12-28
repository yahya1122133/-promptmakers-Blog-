function measureAction(event,name,fields){
 if(!event.isTrusted || typeof window.gtag!=='function')return
 try{window.gtag('event',name,{source_path:location.pathname,...fields})}catch{}
}
document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-copy]')
 if(!b)return
 const p=b.parentElement.querySelector('p')
 try{await navigator.clipboard.writeText(p.innerText);b.textContent='Copied ✓'
 const next=b.parentElement.querySelector('[data-photo-next]')
 if(next){
  document.querySelectorAll('[data-photo-next]:not([hidden])').forEach(el=>el.hidden=true)
  next.hidden=false
 }
 measureAction(e,'prompt_copy',{prompt_number:1+Array.from(document.querySelectorAll('[data-copy]')).indexOf(b)})}
 catch{getSelection().selectAllChildren(p); b.textContent='Selected — copy text'}
 setTimeout(()=>b.textContent='Copy prompt',2200)
})
const q=document.querySelector('#query')
if(q){
let topic='All'
function filter(){
 let count=0
 for(const c of document.querySelectorAll('.card')){
 c.hidden=!(topic==='All'||topic===c.dataset.topic)||!c.dataset.text.includes(q.value.trim().toLowerCase())
 if(!c.hidden)count++
 }
 document.querySelector('#empty').hidden=count>0
 for(const b of document.querySelectorAll('[data-filter]')){
 b.classList.toggle('on',b.dataset.filter===topic)
 b.setAttribute('aria-pressed',b.dataset.filter===topic)
 }
}
q.oninput=filter
for(const b of document.querySelectorAll('[data-filter]'))b.onclick=()=>{topic=b.dataset.filter;filter()}
const tag=new URLSearchParams(location.search).get('tag')
if(tag&&document.querySelector('.card[data-text*="'+CSS.escape(tag.toLowerCase())+'"]'))q.value=tag
filter()
}
document.addEventListener('click',event=>{
 const a=event.target.closest('a')
 if(!a || typeof window.gtag!=='function')return
 const action=a.hostname==='promptmakers.app'?'promptmakers_app_click':a.hasAttribute('download')?'resource_download':null
 if(action)measureAction(event,action,{target_path:a.pathname,link_placement:a.dataset.placement || (a.closest('nav')?'navigation':a.closest('footer')?'footer':'content')})
})
