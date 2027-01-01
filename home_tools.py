"""The blog homepage uses the same icons and destinations as the full tools directory."""
from html import escape
from pathlib import Path

import directory

style = Path("home_tools.css").read_text()
TOOLS = {item[0]: (path, item[5]) for path, item in zip(directory.paths, directory.items)}

# Category, colour and rows of (slug, title, compact label, help text).
GROUPS = [
 ('Images & QR codes','blue',[
 ('qr-code-generator','QR code generator','QR codes','Add a logo to your QR code'),
 ('image-compressor','Image compressor','Compress image','Reduce file size in KB or MB'),
 ('image-resizer','Image resizer','Resize image','Set exact pixel dimensions')]),
 ('PDF tools','coral',[
 ('merge-pdf','Merge PDF files','Merge PDFs','Join files and reorder pages'),
 ('jpg-to-pdf','JPG to PDF','JPG to PDF','Turn photos into one PDF'),
 ('compress-pdf','Compress PDF','Compress PDF','Shrink a PDF for upload')]),
 ('Business tools','mint',[
 ('free-invoice-generator','Invoice generator','Create invoice','Create a printable invoice'),
 ('chatgpt-business-seat-calculator','ChatGPT seat calculator','ChatGPT seats','Compare ChatGPT Business plans'),
 ('product-photo-cost-calculator','Product photo calculator','Photo costs','Find the cost per usable photo')])]
PROMPTS = [
 ('chatgpt-prompt-generator','ChatGPT prompts','Turn your notes into a customer email, a checklist or a short proposal.'),
 ('ai-video-prompt-generator','AI video prompts','Plan the opening shot, camera movement and final frame.'),
 ('product-photo-prompt-generator','Product photo prompts','Plan a product shot with lighting, a surface and a background.')]

def svg(path, size, css_class, stroke_width):
    box = 20 if css_class == 'ht-arr' else 24
    return (
        f'<svg aria-hidden="true" class="{css_class}" width="{size}" height="{size}" '
        f'viewBox="0 0 {box} {box}" fill="none" stroke="currentColor" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{path}"/></svg>'
    )


def icon(slug):
    return '<span class="ht-icon">' + svg(TOOLS[slug][1], 24, 'ht-symbol', 1.75) + '</span>'


def render():
    more = svg('M3 10h14m-6-6 6 6-6 6', 18, 'ht-arr', 1.65)
    chevron = svg('M7 4l6 6-6 6', 18, 'ht-arr', 1.65)
    diagonal = svg('M4 16 16 4M5 4h11v11', 18, 'ht-arr', 1.65)
    out = [
        '<div class="home-tools"><section class="ht" aria-labelledby="free-tools">'
        '<div class="ht-top"><h2 id="free-tools">Free tools</h2>'
        f'<a href="/tools/">View all tools {more}</a></div><div class="ht-grid">'
    ]
    for name, tone, tools in GROUPS:
        out.append(f'<div class="ht-panel ht-{tone}"><h3>{escape(name)}</h3>')
        for slug, title, short, desc in tools:
            out.append(
                f'<a class="ht-row" href="{TOOLS[slug][0]}">{icon(slug)}'
                f'<span class="ht-copy"><strong>{escape(title)}</strong><span>{escape(desc)}</span></span>'
                f'<span class="ht-short">{escape(short)}</span>{chevron}</a>'
            )
        out.append('</div>')
    out.append(
        '</div></section><section class="ht ht-violet" aria-labelledby="tools">'
        '<h2 id="tools">Free AI prompt generators</h2><div class="ht-grid">'
    )
    for slug, title, desc in PROMPTS:
        out.append(
            f'<a href="{TOOLS[slug][0]}" class="ht-panel ht-prompt">{icon(slug)}'
            f'<strong>{escape(title)}</strong>{diagonal}<span>{escape(desc)}</span></a>'
        )
    return ''.join(out) + '</div></section></div>'
