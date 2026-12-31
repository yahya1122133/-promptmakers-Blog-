(()=>{
'use strict'
const $=id=>document.getElementById(id),pdf=$('sizekit').dataset.mode==='pdf',lib=window.PDFLib
const note=$('sfile').textContent,pick=$('spick'),view=$('svisual'),run=$('srun')
let file,image,href,busy=false
function status(text,error=false){$('sstatus').textContent=text;$('sstatus').dataset.error=error}
const bytes=n=>n.toLocaleString('en-GB')+' bytes'
function clearResult(){
 
 if(href)URL.revokeObjectURL(href)
 href=null;$('sdone').hidden=true
 for(const id of ['ssave','sopen'])$(id).removeAttribute('href')
 view.replaceChildren()
}
function lock(state){
 busy=state
 for(const c of document.querySelectorAll('#sizekit input,#sizekit button,#sizekit select'))c.disabled=state
 run.disabled=state||!file
}
function save(blob,ext,original=false){
 href=URL.createObjectURL(blob)
 $('ssave').href=$('sopen').href=href
 $('ssave').textContent=original?'Save original':'Download '+ext.toUpperCase()
 $('ssave').download=file.name.replace(/\.[^.]*$/,'')+(original?'-original':pdf?'-compressed':'-'+$('sw').value+'x'+$('sh').value)+'.'+ext
 $('sdone').hidden=false
}
function reset(){
 clearResult();pick.value='';file=null;image=null;$('sfile').textContent=note
 status('Choose a file or try the sample to begin.');lock(false)
}
async function decode(blob){
 const im=new Image(),url=URL.createObjectURL(blob)
 try{im.src=url;await im.decode();return im}finally{URL.revokeObjectURL(url)}
}
function canvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function encode(c,type,q){return new Promise((ok,no)=>c.toBlob(b=>b&&b.type===type?ok(b):no(Error('This browser could not encode the image. Try a smaller size or another format.')),type,q))}
function rect(iw,ih,w,h,crop,focus){
 const ratio=(crop?Math.max:Math.min)(w/iw,h/ih)
 const dx=w-iw*ratio,dy=h-ih*ratio
 return [dx*(focus==='left'?0:focus==='right'?1:.5),dy*(focus==='top'?0:focus==='bottom'?1:.5),iw*ratio,ih*ratio]
}
function render(max){
 const w=+$('sw').value,h=+$('sh').value
 if(!Number.isInteger(w)||!Number.isInteger(h)||w<1||h<1||w>6000||h>6000||w*h>16000000)throw Error('Enter whole pixel dimensions between 1 and 6,000, up to 16 million pixels total.')
 const k=Math.min(1,max/Math.max(w,h)),c=canvas(Math.max(1,Math.round(w*k)),Math.max(1,Math.round(h*k)))
 const g=c.getContext('2d'),bg=$('sback').value,crop=$('sfit').value==='crop'
 if(bg!=='transparent'){g.fillStyle=bg;g.fillRect(0,0,c.width,c.height)}
 g.imageSmoothingQuality='high'
 const [x,y,width,height]=rect(image.naturalWidth,image.naturalHeight,w,h,crop,crop?$('sanchor').value:'center')
 g.scale(c.width/w,c.height/h);g.drawImage(image,x,y,width,height)
 return c
}
function settings(id){
 clearResult()
 if(pdf){status(file?'Ready to compress.':'Choose a PDF to begin.');return}
 const w=$('sw'),h=$('sh'),preset=$('spreset'),ratio=image?image.naturalWidth/image.naturalHeight:1
 if(id==='spreset'&&preset.value){[w.value,h.value]=preset.value.split('x');$('slock').checked=false}
 if(['sw','sh','slock'].includes(id))preset.value=''
 if($('slock').checked&&image){
 if(id==='sh'&&+h.value>0)w.value=Math.max(1,Math.round(+h.value*ratio))
 else if(+w.value>0)h.value=Math.max(1,Math.round(+w.value/ratio))
 }
 $('sanchorwrap').hidden=$('sfit').value!=='crop'
 const jpeg=$('stype').value==='jpeg'
 $('sback').options[2].disabled=jpeg
 if(jpeg&&$('sback').value==='transparent')$('sback').value='white'
 if(!image)return
 try{
 view.append(render(700))
 status('Preview · '+w.value+' × '+h.value+' px'+(+w.value>image.naturalWidth||+h.value>image.naturalHeight?'\nEnlargement may look soft.':''))
 }catch(e){status(e.message,true)}
}
async function choose(f){
 reset();lock(true)
 try{
 if(!f||!f.size||f.size>(pdf?25000000:20000000))throw Error(note)
 if(pdf){
 if(!lib)throw Error('PDF library unavailable. Refresh the page.')
 if(!/\.pdf$/i.test(f.name)&&f.type!=='application/pdf')throw Error('Choose a PDF.')
 }else{
 if(!['image/jpeg','image/png','image/webp'].includes(f.type))throw Error(note)
 const im=await decode(f)
 if(im.naturalWidth*im.naturalHeight>32000000)throw Error(note)
 image=im
 if($('slock').checked)$('sw').value=Math.min(3000,image.naturalWidth,Math.max(1,Math.floor(4000*image.naturalWidth/image.naturalHeight)))
 }
 file=f;$('sfile').textContent=f.name+' · '+bytes(f.size)+(pdf?'':' · '+image.naturalWidth+' × '+image.naturalHeight+' px')
 settings('init')
 }catch(e){status(e.message,true)}finally{lock(false)}
}
async function sample(){
 reset();lock(true)
 try{
 const r=await fetch('/images/products.webp',{credentials:'omit'})
 if(!r.ok)throw Error('Sample unavailable.')
 const blob=await r.blob()
 if(!pdf)return await choose(new File([blob],'sample.webp',{type:'image/webp'}))
 const im=await decode(blob),c=canvas(im.naturalWidth,im.naturalHeight)
 c.getContext('2d').drawImage(im,0,0)
 const doc=await lib.PDFDocument.create(),page=doc.addPage([600,750])
 const jpg=await doc.embedJpg(await (await encode(c,'image/jpeg',.99)).arrayBuffer())
 page.drawText('Sample product sheet',{x:50,y:660,size:24})
 page.drawImage(jpg,{x:50,y:115,width:500,height:500})
 page.drawText('This line should still be selectable.',{x:50,y:65,size:14})
 await choose(new File([await doc.save()],'sample.pdf',{type:'application/pdf'}))
 }catch{status('Could not load the sample. Choose a local file.',true)}finally{lock(false)}
}

function showPDF(best,count,goal,changed){
 const original=best===file
 for(const [label,n] of [['Original',file.size],['Result',best.size]]){
 const text=document.createElement('div');text.textContent=label+' · '+bytes(n)
 const bar=document.createElement('div');bar.className='meter'
 const fill=document.createElement('span');fill.style.width=(n/file.size*100)+'%';bar.append(fill);view.append(text,bar)
 }
 const target=goal?(best.size<goal?'Under target. ':'Target missed. '):''
 const summary=original?(goal&&file.size<goal?'Original already fits.':'No smaller version found. Original retained.'):((1-best.size/file.size)*100).toFixed(1)+'% smaller · '+changed+(changed===1?' JPEG image reduced.':' JPEG images reduced.')
 status(target+summary+'\n'+count+(count===1?' page checked.':' pages checked.'),!!goal&&best.size>=goal)
 save(best,'pdf',original)
}
async function shrink(){
 const target=$('starget')
 if(!target.validity.valid)throw Error('Enter 10 to 25,000 KB or leave the target blank.')
 const goal=+target.value*1000,mode=$('squality').value
 const name=lib.PDFName.of
 let doc
 try{doc=await lib.PDFDocument.load(await file.arrayBuffer(),{updateMetadata:false})}
 catch{throw Error('Cannot open this PDF. Check for a password or damaged file.')}
 const count=doc.getPageCount()
 if(!count||count>150)throw Error('Choose a PDF with 1 to 150 pages.')
 if(doc.catalog.has(name('AcroForm'))||doc.catalog.has(name('Perms')))throw Error('Choose an unsigned PDF without forms.')
 if(goal&&file.size<goal)return showPDF(file,count,goal,0)
 const ctx=doc.context,photos=[]
 let pixels=0
 for(const [ref,o] of ctx.enumerateIndirectObjects()){
 if(!(o instanceof lib.PDFRawStream))continue
 const d=o.dict
 if(d.get(name('Subtype'))!==name('Image')||d.get(name('Filter'))!==name('DCTDecode'))continue
 if(['Decode','DecodeParms','Mask','SMask','ImageMask','Alternates'].some(k=>d.has(name(k))))continue
 if(!['/DeviceRGB','/DeviceGray'].includes(String(d.get(name('ColorSpace'))))||String(d.get(name('BitsPerComponent')))!=='8')continue
 const w=Number(String(d.get(name('Width')))),h=Number(String(d.get(name('Height'))))
 if(!(w>0&&h>0&&w*h<=24000000)||pixels+w*h>95000000||o.contents.length<6000)continue
 pixels+=w*h;photos.push({ref,o,w,h})
 }
 let best=file,changed=0
 async function candidate(n){
 const data=await doc.save({useObjectStreams:true,addDefaultPage:false})
 if(data.length>=best.size)return
 const check=await lib.PDFDocument.load(data,{updateMetadata:false})
 if(check.getPageCount()!==count)throw Error('Page count changed. Keep the original.')
 best=new Blob([data],{type:'application/pdf'});changed=n
 }
 await candidate(0)
 const passes=mode==='lossless'?[]:mode==='strong'?[[1200,.62],[900,.49],[640,.4]]:[[2200,.82],[1600,.72],[1100,.59],[800,.48]]
 if(!goal)passes.splice(1)
 for(const [edge,q] of passes){
 if((goal&&best.size<goal)||!photos.length)break
 let n=0
 for(const {ref,o,w,h} of photos){
 ctx.assign(ref,o)
 status('Optimising photos · '+edge+' px maximum edge…')
 const ratio=Math.min(1,edge/Math.max(w,h)),c=canvas(Math.max(1,Math.round(w*ratio)),Math.max(1,Math.round(h*ratio)))
 try{
 const im=await decode(new Blob([o.contents],{type:'image/jpeg'}))
 if(im.naturalWidth!==w||im.naturalHeight!==h)continue
 const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(im,0,0,c.width,c.height)
 const b=await encode(c,'image/jpeg',q)
 if(b.size>=o.contents.length)continue
 const dict=o.dict.clone(ctx)
 dict.set(name('ColorSpace'),name('DeviceRGB'))
 for(const [key,v] of [['Width',c.width],['Height',c.height],['Length',b.size]])dict.set(name(key),lib.PDFNumber.of(v))
 ctx.assign(ref,lib.PDFRawStream.of(dict,new Uint8Array(await b.arrayBuffer())));n++
 }catch{ctx.assign(ref,o)}finally{c.width=c.height=1}
 }
 if(n)await candidate(n)
 }
 showPDF(best,count,goal,changed)
}
run.onclick=async()=>{
 if(busy||!file)return
 clearResult();lock(true);status('Preparing file…')
 try{
 if(pdf)await shrink()
 else{
 const c=render(6000),fmt=$('stype').value
 const b=await encode(c,'image/'+fmt,.92)
 const im=await decode(b)
 if(im.naturalWidth!==c.width||im.naturalHeight!==c.height)throw Error('Could not verify output dimensions.')
 view.append(c)
 status('Ready · '+c.width+' × '+c.height+' px\n'+bytes(b.size))
 save(b,fmt==='jpeg'?'jpg':fmt)
 }
 }catch(e){status(e.message,true)}finally{lock(false)}
}
$('sdemo').onclick=sample;$('sreset').onclick=reset
pick.onchange=()=>{if(pick.files.length)choose(pick.files[0])}
const zone=$('sdrop')
zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
zone.ondragleave=()=>zone.classList.remove('over')
zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');if(!busy&&e.dataTransfer.files.length)choose(e.dataTransfer.files[0])}
for(const c of document.querySelectorAll('#settings input,#settings select'))c.oninput=()=>settings(c.id)
for(const b of document.querySelectorAll('[data-k]'))b.onclick=()=>{$('starget').value=b.dataset.k;settings('target')}
})()