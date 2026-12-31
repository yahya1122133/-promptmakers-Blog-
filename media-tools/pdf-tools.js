(()=>{
'use strict'
const $=id=>document.getElementById(id), photos=$('pdfkit').dataset.mode==='photos'
const lib=window.PDFLib, list=[], pick=$('pickpdf'), region=$('pqueue')
let result=null,busy=false
const bytes=n=>(n/1000000).toFixed(2)+' MB'
function msg(text,error=false){$('pmessage').textContent=text;$('pmessage').dataset.error=error?'yes':'no'}
function fileName(){return ($('pname').value.trim().replace(/\.pdf$/i,'').replace(/[^\p{L}\p{N}_ .-]/gu,'-').replace(/^\.+/,'')||'document')+'.pdf'}
function invalidate(){
 if(result)URL.revokeObjectURL(result)
 result=null;$('presult').hidden=true
 for(const id of ['psave','pview'])$(id).removeAttribute('href')
 msg(list.length?'Check the order and settings before creating your PDF.':'Choose files to begin.')
}
function lock(state){
 busy=state
 for(const c of document.querySelectorAll('#pdfkit button,#pdfkit input,#pdfkit select'))c.disabled=state
 if(!state)refresh()
}
function refresh(){
 $('pcount').textContent=list.length?list.length+' of 15 files · '+bytes(list.reduce((a,b)=>a+b.file.size,0)):'No files selected'
 $('buildpdf').disabled=busy||!list.length||!lib
 if(photos)$('porient').disabled=busy||$('psize').value==='fit'
 for(const [i,r] of [...region.children].entries()){
  r.querySelector('[data-up]').disabled=busy||i===0
  r.querySelector('[data-down]').disabled=busy||i===list.length-1
 }
}
function make(p,tag,text=''){const n=document.createElement(tag);n.textContent=text;p.append(n);return n}
function render(){
 invalidate();region.replaceChildren()
 list.forEach((item,i)=>{
 const r=make(region,'section')
 make(r,'strong',(i+1)+'. '+item.file.name)
 make(r,'p',bytes(item.file.size)+' · '+(photos?item.dim:item.pages+' pages')+' · '+item.angle+'°').className='note'
 if(photos){const img=make(r,'img');img.src=item.thumb;img.alt='Photo '+(i+1);img.style.transform='rotate('+item.angle+'deg)';img.style.width='95px';img.style.height='95px'}
 else{
 const lab=make(r,'label','Pages from file '+(i+1))
 const f=make(lab,'input');f.placeholder='All pages';f.value=item.range;f.maxLength=900
 f.oninput=()=>{item.range=f.value;invalidate()}
 }
 const row=make(r,'div');row.className='acts'
 function button(name,action){const b=make(row,'button',name);b.setAttribute('aria-label',name+' file '+(i+1));b.onclick=()=>{action();render()};return b}
 function move(to){list.splice(i,1);list.splice(to,0,item)}
 button('Move up',()=>move(i-1)).dataset.up=''
 button('Move down',()=>move(i+1)).dataset.down=''
 button('Rotate',()=>item.angle=(item.angle+90)%360)
 button('Remove',()=>list.splice(i,1))
 })
 refresh()
}
function pages(text,count){
 if(!text.trim())return Array.from({length:count},(_,i)=>i)
 const selected=new Set()
 for(const part of text.split(',')){
 const m=part.trim().match(/^(\d+)(?:\s*-\s*(\d+))?$/)
 if(!m)throw Error('Use page ranges such as 1, 3-5.')
 const a=+m[1],b=+(m[2]||m[1])
 if(a<1||b<a||b>count)throw Error('Choose pages between 1 and '+count+' in ascending ranges.')
 for(let j=a;j<=b;j++)selected.add(j-1)
 }
 return [...selected]
}
async function readPDF(file){
 let d
 try{d=await lib.PDFDocument.load(await file.arrayBuffer(),{updateMetadata:false})}
 catch{throw Error('Cannot open this PDF. Check for a password or a damaged file.')}
 if(d.catalog.has(lib.PDFName.of('AcroForm'))||d.catalog.has(lib.PDFName.of('Perms')))throw Error('Use an ordinary PDF without forms or signatures.')
 if(!d.getPageCount()||d.getPageCount()>250)throw Error('Choose a document with 1 to 250 pages.')
 return d
}
async function raster(file,angle,limit){
 const img=new Image(),url=URL.createObjectURL(file)
 try{
 img.src=url
 try{await img.decode()}catch{throw Error('Unreadable image. Please choose a JPG, PNG or WebP.')}
 const w=img.naturalWidth,h=img.naturalHeight
 if(w*h>24000000)throw Error('Image exceeds 24 megapixels. Resize it first.')
 const k=Math.min(1,limit/Math.max(w,h)),x=Math.max(1,Math.round(w*k)),y=Math.max(1,Math.round(h*k))
 const c=document.createElement('canvas'),swap=angle%180!==0
 c.width=swap?y:x;c.height=swap?x:y
 const g=c.getContext('2d');g.fillStyle='white';g.fillRect(0,0,c.width,c.height)
 g.translate(c.width/2,c.height/2);g.rotate(angle*Math.PI/180);g.drawImage(img,-x/2,-y/2,x,y)
 return {c,dim:w+' × '+h}
 }finally{URL.revokeObjectURL(url)}
}
async function add(files){
 if(!files.length||busy)return
 invalidate()
 if(!lib){msg('The PDF library did not load. Refresh and try again.',true);return}
 if(files.length+list.length>15||files.reduce((a,f)=>a+f.size,0)+list.reduce((a,b)=>a+b.file.size,0)>40000000){msg('Choose at most 15 files and 40 MB in total.',true);return}
 lock(true)
 const next=[]
 let current=''
 try{
 for(const file of files){
 current=file.name;msg('Checking '+current+'…')
 const item={file,angle:0,range:''}
 if(photos){
 if(!['image/jpeg','image/png','image/webp'].includes(file.type))throw Error('Choose JPG, PNG or WebP files.')
 const {c,dim}=await raster(file,0,180);item.thumb=c.toDataURL('image/jpeg',.8);item.dim=dim
 }else item.pages=(await readPDF(file)).getPageCount()
 next.push(item)
 }
 list.push(...next);render()
 }catch(e){msg(current+' — '+e.message+' No files added from this selection.',true)}
 finally{lock(false)}
}
function fit(w,h,size,orientation,m){
 if(size==='fit')return [w*.48+2*m,h*.48+2*m,m,m,w*.48,h*.48]
 let [pw,ph]=size==='letter'?[612,792]:[595.28,841.89]
 if(orientation==='landscape'||(orientation==='auto'&&w>h))[pw,ph]=[ph,pw]
 const k=Math.min((pw-2*m)/w,(ph-2*m)/h)
 return [pw,ph,(pw-w*k)/2,(ph-h*k)/2,w*k,h*k]
}
async function build(){
 if(!lib||!list.length||busy)return
 invalidate();lock(true)
 let current=''
 try{
 const output=await lib.PDFDocument.create()
 let count=0
 for(const [i,item] of list.entries()){
 current=item.file.name;msg('Processing file '+(i+1)+' of '+list.length+'…')
 if(photos){
 const high=$('pquality').value==='high'
 const {c}=await raster(item.file,item.angle,high?3600:1600)
 const [pw,ph,x,y,width,height]=fit(c.width,c.height,$('psize').value,$('porient').value,+$('pmargin').value)
 const jpg=await new Promise(resolve=>c.toBlob(resolve,'image/jpeg',high ? .92 : .76))
 c.width=c.height=1
 if(!jpg)throw Error('Image conversion failed.')
 const pic=await output.embedJpg(await jpg.arrayBuffer())
 output.addPage([pw,ph]).drawImage(pic,{x,y,width,height});count++
 }else{
 const selected=pages(item.range,item.pages)
 if(count+selected.length>250)throw Error('Select no more than 250 pages in total.')
 const input=await readPDF(item.file)
 for(const j of selected){
 const p=input.getPage(j)
 for(const k of ['Annots','AA','PresSteps'])p.node.delete(lib.PDFName.of(k))
 }
 for(const p of await output.copyPages(input,selected)){
 if(item.angle)p.setRotation(lib.degrees((p.getRotation().angle+item.angle)%360))
 output.addPage(p);count++
 }
 }
 }
 current='Output'
 const data=await output.save()
 const check=await lib.PDFDocument.load(data,{updateMetadata:false})
 if(check.getPageCount()!==count||count<1)throw Error('Could not verify the output page count.')
 result=URL.createObjectURL(new Blob([data],{type:'application/pdf'}))
 $('psave').href=$('pview').href=result;$('psave').download=fileName();$('presult').hidden=false
 msg('Ready · '+count+(count===1?' page':' pages')+' checked · '+data.length.toLocaleString('en-GB')+' bytes')
 }catch(e){msg(current+' — '+e.message,true)}
 finally{lock(false)}
}
$('buildpdf').onclick=build
pick.onchange=()=>{const f=Array.from(pick.files);pick.value='';add(f)}
$('resetpdf').onclick=()=>{list.length=0;render()}
$('pname').oninput=()=>{$('psave').download=fileName()}
for(const c of document.querySelectorAll('#pdfkit select'))c.onchange=()=>{invalidate();refresh()}
const zone=$('pdrop')
zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
zone.ondragleave=()=>zone.classList.remove('over')
zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');add(Array.from(e.dataTransfer.files))}
$('samplepdf').onclick=async()=>{
 if(busy||!lib)return
 lock(true);invalidate()
 const files=[]
 try{
 if(photos){
 const r=await fetch('/images/products.webp',{credentials:'omit'})
 if(!r.ok)throw Error()
 const sample=new File([await r.blob()],'sample.webp',{type:'image/webp'})
 const {c}=await raster(sample,0,1100)
 files.push(new File([await new Promise(done=>c.toBlob(done,'image/jpeg',.9))],'product.jpg',{type:'image/jpeg'}))
 }else{
 for(const title of ['Cover','Portfolio']){
 const doc=await lib.PDFDocument.create()
 for(let j=1;j<=(title==='Cover'?1:2);j++){
 const p=doc.addPage([595,842]);p.drawText(title+' / '+j,{x:60,y:685,size:32,color:lib.rgb(.07,.27,.21)})
 p.drawText('Sample document for testing page order',{x:60,y:640,size:15})
 }
 files.push(new File([await doc.save()],title+'.pdf',{type:'application/pdf'}))
 }
 }
 }catch{msg('Sample unavailable. Please choose your own files.',true);return}
 finally{lock(false)}
 await add(files)
}
refresh()
if(!lib)msg('The PDF library did not load. Refresh and try again.',true)
})()