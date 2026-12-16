"""Static forms and examples remain discoverable without executing JavaScript."""
from html import escape as e
from pathlib import Path

tools = [
    ('chatgpt-prompt-generator', 'ChatGPT prompt generator', 'Writing',
     'Turn rough notes into a clear brief for a customer email, a checklist or a short proposal.',
     [('Task', 'Explain a delayed installation and agree the next step'),
      ('Audience', 'A customer waiting at home'),
      ('Facts to include', 'The engineer is delayed. We will call by 3 pm. No new arrival time is confirmed.'),
      ('Output', ['Customer email', 'Checklist', 'One-page proposal', 'Social post']),
      ('Tone', ['Warm and direct', 'Formal', 'Plain English', 'Playful']),
      ('Length', ['Under 100 words', 'Under 50 words', 'Under 250 words'])],
     'How to keep a customer update accurate',
     'Separate what happened from what you hope will happen. If the only promise is a phone call by 3 pm, a draft that says the engineer will arrive by 3 pm fails the brief. Check the verb beside every time or date.',
     'Try replacing the call time with “time unknown”. The draft should leave the time open or ask for it. For a checklist, give each action a named owner only when your notes identify one.',
     'site-visit-customer-update', 'Turn site notes into a customer update'),
    ('ai-video-prompt-generator', 'AI video prompt generator', 'Motion',
     'Plan a single shot with a start frame, an action, a camera move and a clear ending.',
     [('Opening frame', 'A blue paper boat rests at the edge of a rain puddle'),
      ('Main action', 'A raindrop lands beside the boat and ripples push it forward'),
      ('Final frame', 'The boat floats under a reflected street light'),
      ('Camera', ['Slow push in', 'Locked camera', 'Track alongside', 'Slow pull back']),
      ('Duration', ['5 seconds', '4 seconds', '8 seconds', '10 seconds']),
      ('Frame', ['9:16 portrait', '16:9 landscape', '1:1 square'])],
     'How to make a short clip feel continuous',
     'Give the subject one action and the camera one move. In the boat example the ripple explains why the boat moves. If the model changes its shape during the push in, try the locked camera option with the same opening and ending.',
     'For image-to-video, describe what already appears in your starting image. Match duration and aspect ratio in your video tool when it offers those controls. A written request alone cannot guarantee timing.',
     'mastering-prompt-templates', 'Build a reusable prompt template'),
    ('product-photo-prompt-generator', 'Product photo prompt generator', 'Product photography',
     'Describe a product scene or generate an empty background for a real packshot.',
     [('Product', 'A small amber glass bottle with a cream label'),
      ('Surface and setting', 'Pale limestone beside a frosted bathroom window'),
      ('Lighting', 'Soft light from the left with a long shadow to the right'),
      ('Method', ['Empty background', 'Full product concept']),
      ('Layout', ['Centred', 'Space for text on the left', 'Space for text above']),
      ('Frame', ['1:1 square', '4:5 portrait', '16:9 landscape', '9:16 portrait'])],
     'How to preserve a product label',
     'Choose Empty background when the exact packaging matters. The prompt deliberately omits the product description so the image model has no reason to invent a replacement bottle or label. Place your real cutout in the open space afterwards.',
     'For a believable composite, match the camera height and light direction of the real photo. Add the contact shadow under the product in your editor. Use Full product concept only for a mock-up and check every detail before publishing.',
     'ai-product-photo-background-keep-logo', 'Change a product background while keeping the logo')
]

def url(t):
    return '/tools/' + t[0] + '/'

def cards(skip=None):
    return '<div class="tool-list">' + ''.join(
        f'<a class="tool-link" href="{url(t)}"><small>0{i} / {t[2]}</small><strong>{t[1]} <span>↗</span></strong>{t[3]}</a>'
        for i,t in enumerate(tools,1) if t != skip) + '</div>'

def field(i,label,value):
    if isinstance(value,list):
        control='<select>'+''.join(f'<option>{e(opt)}</option>' for opt in value)+'</select>'
    else:
        control=f'<textarea rows="{3 if i==2 else 2}" maxlength="1600" required>{e(value)}</textarea>'
    return f'<label>{label}{control}</label>'

def generate(write):
    script=Path('prompt_tools.js').read_text()
    write('/tools/','Free AI prompt generators for text, video and photos',
          'Choose a free prompt builder for ChatGPT, video shots or product images. Edit an example and copy the result without signing up.',
          '<div class="intro"><small>Promptmakers / Tools</small><h1>Free AI prompt generators</h1><p>Pick a task, edit the example and copy the prompt into your preferred AI tool. These builders use templates in your browser. No account or API key required.</p></div>'+cards()+
          '<h2>Need a different starting point?</h2><p>Browse the <a href="/resources/templates/">prompt library</a> or follow our <a href="/topics/prompt-engineering/">prompt engineering lessons</a>.</p>')
    for t in tools:
        slug,title,group,desc,fields,heading,tip,test,guide,link=t
        controls=''.join(field(i,*f) for i,f in enumerate(fields))
        body=f"""<div class="tool-head"><a href="/tools/">All tools</a> / {group}
        <h1>{title}</h1><p>{desc} Edit the example to start.</p></div>
        <div class="workbench" data-kind="{slug}">
        <div class="inputs">{controls}<button type="button" id="restore">Restore example</button></div>
        <section class="result"><small>Live preview</small><h2>Your prompt</h2>
        <p id="draft"></p><button type="button" id="copy">Copy prompt</button> <span role="status" id="notice"></span>
        <noscript>Enable JavaScript to update the example and copy your prompt.</noscript>
        <div class="hint">Free · No sign-up. This template runs in your browser. It creates instructions for an AI tool. Leave out private information.</div></section></div>
        <article><h2>{heading}</h2><p>{tip}</p><p>{test}</p><a href="/blog/{guide}/">{link} →</a></article>
        <h2>More prompt generators</h2>{cards(t)}<script>{script}</script>"""
        write(url(t),'Free '+title,desc+' Copy a custom prompt in your browser. No login required.',body)
