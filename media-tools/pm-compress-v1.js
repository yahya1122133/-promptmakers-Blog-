(()=>{
const el=id=>document.getElementById(id),controls=['run','demo','edge','format','limit','files'].map(el).concat([...document.querySelectorAll('[data-kb]')])
let queue=[],urls=[],version=0,working=false
const object=b=>{const u=URL.createObjectURL(b);urls.push(u);return u}
const size=b=>(b.size/1000).toLocaleString('en-GB')+' KB'
function node(parent,tag,text){const n=document.createElement(tag);n.textContent=text;parent.append(n);return n}
function clear(){
 version++;working=false
 controls.forEach(c=>c.disabled=false);el('items').replaceChildren()
 urls.forEach(u=>URL.revokeObjectURL(u));urls=[]
 el('errors').textContent=''
 el('info').textContent=queue.length?queue.length+' selected. Press Compress images to start.':'Choose an image or try a sample.'
}
function select(files){
 if(working)return
 queue=[...files];clear()
 if(queue.length>10){queue=[];el('files').value='';clear();el('errors').textContent='Please choose 10 images or fewer.'}
}
async function encode(img,type,max,edge,key){
 const canvas=document.createElement('canvas')
 const ctx=canvas.getContext('2d')
 let scale=Math.min(1,(edge||Infinity)/Math.max(img.width,img.height),Math.sqrt(16000000/(img.width*img.height)),8192/Math.max(img.width,img.height))
 try{
 for(let step=0;step<24;step++){
 if(key!==version)throw Error('Stopped')
 const w=canvas.width=Math.max(1,Math.round(img.width*scale)),h=canvas.height=Math.max(1,Math.round(img.height*scale))
 ctx.imageSmoothingQuality='high'
 if(type==='image/jpeg'){ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h)}
 ctx.drawImage(img,0,0,w,h)
 async function blob(q){
 const b=await new Promise(resolve=>canvas.toBlob(resolve,type,q))
 if(!b||b.type!==type)throw Error('This browser cannot save that format. Try JPEG.')
 if(key!==version)throw Error('Stopped')
 return b
 }
 const best=await blob(.95)
 if(best.size<max)return {b:best,w,h}
 const low=type==='image/png'?best:await blob(.56)
 if(low.size<max){
 let left=.56,right=.95,b=low
 for(let i=0;i<6;i++){
 const q=(left+right)/2,test=await blob(q)
 if(test.size<max){b=test;left=q}else right=q
 }
 return {b,w,h}
 }
 scale*=Math.max(.23,Math.min(.85,.94*Math.sqrt(max/low.size)))
 }
 throw Error('Try a larger file limit.')
 }finally{canvas.width=canvas.height=1}
}
async function compress(){
 if(working)return
 clear()
 if(!queue.length){el('errors').textContent='Choose at least one photo first.';return}
 if(!el('limit').reportValidity()||!el('limit').value){el('errors').textContent='Enter a limit between 5 and 20,000 KB.';return}
 working=true;controls.forEach(c=>c.disabled=true)
 const key=version,max=+el('limit').value*1000,type='image/'+el('format').value,edge=+el('edge').value
 let count=0
 for(const [idx,file] of queue.entries()){
 if(key!==version)return
 el('info').textContent='Processing '+(idx+1)+' of '+queue.length+'…'
 const card=node(el('items'),'section','')
 node(card,'strong',file.name)
 let img
 try{
 if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>20000000)throw Error('Select a JPEG, WebP or PNG up to 20 MB.')
 const source=object(file)
 img=new Image();img.src=source
 try{await img.decode()}catch{throw Error('This image could not be opened.')}
 if(key!==version)return
 if(img.width*img.height>32000000)throw Error('Choose a photo up to 32 megapixels.')
 const keep=file.type===type&&file.size<max&&(!edge||Math.max(img.width,img.height)<=edge)
 const {b,w,h}=keep?{b:file,w:img.width,h:img.height}:await encode(img,type,max,edge,key)
 if(key!==version)return
 if(b.size>=max)throw Error('File limit could not be met.')
 const dest=keep?source:object(b)
 const pair=node(card,'div','');pair.className='pairing'
 for(const [label,ref,bytes,width,height] of [['Original',source,file,img.width,img.height],['Result',dest,b,w,h]]){
 const block=node(pair,'div',''),pic=node(block,'img','');pic.src=ref;pic.alt=label+' preview'
 node(block,'div',label+' · '+size(bytes));node(block,'div',width+' × '+height)
 }
 const diff=Math.round((1-b.size/file.size)*100)
 node(card,'p',(keep?'Already fits. Original retained.':diff>0?diff+'% smaller.':b.size>file.size?'Conversion made this file larger.':'Similar size.')+' '+b.size.toLocaleString('en-GB')+' bytes.').className='note'
 const actions=node(card,'div','');actions.className='acts'
 const save=node(actions,'a',keep?'Save original':'Download');save.className='save';save.href=dest
 save.download=file.name.replace(/\.[^.]*$/,'')+(keep?'-original':'-compressed')+'.'+(type==='image/jpeg'?'jpg':type.slice(6))
 const view=node(actions,'a','Full size ↗');view.target='_blank';view.rel='noopener';view.href=dest
 count++
 }catch(err){node(card,'p',err.message)}finally{if(img)img.removeAttribute('src')}
 }
 if(key===version){working=false;controls.forEach(c=>c.disabled=false);el('info').textContent=count+' of '+queue.length+' ready under '+max/1000+' KB each.'}
}
el('files').onchange=e=>select(e.target.files)
el('run').onclick=compress
el('reset').onclick=()=>{queue=[];el('files').value='';clear()}
for(const id of ['limit','format','edge'])el(id).oninput=clear
for(const btn of document.querySelectorAll('[data-kb]'))btn.onclick=()=>{el('limit').value=btn.dataset.kb;clear()}
const zone=el('drop')
zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
zone.ondragleave=()=>zone.classList.remove('over')
zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');if(!working){el('files').value='';select(e.dataTransfer.files)}}
el('demo').onclick=async()=>{
 el('files').value='';queue=[];clear()
 const key=version
 try{
 const r=await fetch('/images/products.webp',{credentials:'omit'})
 if(!r.ok)throw Error()
 const file=new File([await r.blob()],'shop-sample.webp',{type:'image/webp'})
 if(key===version){select([file]);compress()}
 }catch{if(key===version)el('errors').textContent='Sample unavailable. Choose your own file.'}
}
})()