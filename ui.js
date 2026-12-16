document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-copy]')
 if(!b)return
 const p=b.parentElement.querySelector('p')
 try{await navigator.clipboard.writeText(p.innerText);b.textContent='Copied ✓'}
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
