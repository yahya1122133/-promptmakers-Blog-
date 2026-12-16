(() => {
  const root = document.querySelector('.workbench')
  const fields = Array.from(root.querySelectorAll('textarea,select'))
  const defaults = fields.map(f => f.value)
  const draft = root.querySelector('#draft')
  const copy = root.querySelector('#copy')
  const notice = root.querySelector('#notice')
  const formats = {
    'Customer email': 'Give a subject line and a short message ending with the next step.',
    'Checklist': 'Use one action per checkbox and identify any dependencies.',
    'One-page proposal': 'Organise the proposal by goal, scope, deliverables and next decision.',
    'Social post': 'Open with a concrete detail and end with one invitation to respond.'
  }
  const cameras = {
    'Slow push in': 'Move steadily towards the subject without changing the lens.',
    'Locked camera': 'Keep framing fixed throughout. Only the scene moves.',
    'Track alongside': 'Match the subject’s speed and maintain the same distance.',
    'Slow pull back': 'Start close and gradually reveal the surrounding scene.'
  }
  function build([a,b,c,d,e,f]) {
    switch(root.dataset.kind) {
      case 'chatgpt-prompt-generator':
        return [d+' for '+b+'.', 'Task — '+a, 'Source notes — '+c,
          formats[d]+' Tone — '+e+'. '+f+'.',
          'Use only confirmed facts. Keep estimates separate from commitments. If essential information is missing, ask one question before drafting.']
      case 'ai-video-prompt-generator': {
        const n = parseInt(e,10)
        return [e+', '+f+'. One continuous shot. '+d+'. '+cameras[d],
          '0–1s · '+a, '1–'+(n-1)+'s · '+b, (n-1)+'–'+n+'s · '+c,
          'Keep the subject’s shape, colours and light direction consistent. No cuts, added text or sudden changes of speed.']
      }
      default: {
        const empty = d==='Empty background'
        const placement = e==='Centred' ? 'centre' : e.endsWith('left') ? 'right third' : 'lower half'
        return [f+' commercial studio photograph. '+e+'.',
          empty ? 'Create an empty set with a clear landing area in the '+placement+'. No products, props, lettering, logos or pre-painted product shadows.' :
            'Place the following product in the '+placement+' — '+a+'. Show the entire silhouette with a natural contact shadow.',
          'Scene — '+b, 'Light — '+c, 'Use realistic textures and a straight horizon. Keep the focal area uncluttered.']
      }
    }
  }
  function render() {
    notice.textContent=''
    const empty = fields[3].value==='Empty background'
    fields[0].closest('label').hidden=empty
    const values=fields.map(f=>f.value.trim())
    copy.disabled=values.some((v,i)=>!v && !(i===0 && empty))
    draft.textContent=copy.disabled ? 'Fill in the empty fields to finish your prompt.' : build(values).join('\n\n')
  }
  root.addEventListener('input',render)
  root.querySelector('#restore').onclick=()=>{fields.forEach((f,i)=>f.value=defaults[i]);render()}
  copy.onclick=async()=>{
    try {
      await navigator.clipboard.writeText(draft.textContent)
      notice.textContent='Copied'
      if(typeof window.gtag==='function') window.gtag('event','prompt_copy',{tool_name:root.dataset.kind})
    } catch {
      window.getSelection().selectAllChildren(draft)
      notice.textContent='Text selected. Use Copy on your device.'
    }
  }
  render()
})()
