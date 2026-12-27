"""Build the two public, single-page examples only from the public Markdown."""
from pathlib import Path
import re
from markdown_it import MarkdownIt
import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
CSS = """
@page{size:A4;margin:0} *{box-sizing:border-box}
body{margin:0;color:#172d40;font:11.4pt/1.8 "Microsoft YaHei","Noto Sans CJK SC",sans-serif}
main{width:210mm;height:296.5mm;padding:15mm 18mm 12mm;position:relative}
header{display:flex;align-items:center;justify-content:space-between;color:var(--a);font:600 10pt Arial,sans-serif;letter-spacing:2px}
header i{display:inline-block;margin-right:9px;height:11px;width:11px;background:var(--a);border-radius:2px}
h1{margin:13px 0 0;font-size:24pt;letter-spacing:1.6px;line-height:1.45}
p{margin:7px 0;orphans:2;widows:2}
h1+p{color:#516675;font-size:10pt;margin:3px 0 17px}
h2{counter-increment:c;line-height:1.5;margin:17px 0 7px;padding-bottom:4px;border-bottom:1px solid #cad8df;font-size:12.8pt;color:var(--a)}
h2:before{content:counter(c,decimal-leading-zero);font:600 10pt Arial;color:var(--a);margin-right:10px}
strong{font-weight:700;color:#10283b}
footer{position:absolute;bottom:12mm;right:18mm;left:18mm;display:flex;justify-content:space-between;font:9pt Arial,sans-serif;color:#526575}
main[data-long="1"]{font-size:10.7pt;line-height:1.62}
main[data-long="1"] h2{margin-top:12px}
"""
def samples(page,out):
    for name,title,accent in [('Engineering','工程方向简历','#155c9e'),('Research','科研方向简历','#086959')]:
        src=(ROOT/'materials'/(name.lower()+'.md')).read_text(encoding='utf8')
        md=src[src.index('# '+title):src.index('<!-- end-sample -->')]
        body=MarkdownIt('commonmark',{'html':True}).render(md)
        assert not re.search('<(?:img|a href|script|iframe|object)',body)
        page.set_content(f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{CSS}</style>
        <main style="--a:{accent}"><header><span><i></i>{name.upper()}</span> RÉSUMÉ &nbsp; / &nbsp; SAMPLE</header>
        <article>{body}</article><footer><span>CS POSTGRAD GUIDE</span><span>CC BY-NC-SA 4.0</span></footer></main></html>''')
        page.emulate_media(media='print')
        gap='document.querySelector("footer").getBoundingClientRect().top-document.querySelector("article").getBoundingClientRect().bottom'
        if page.evaluate(gap)<28:page.evaluate('document.querySelector("main").dataset.long="1"')
        assert page.evaluate(gap)>=17, name
        f=out/f'CS-Postgrad-Guide-Resume-{name}.pdf'
        with pdf.open(stream=page.pdf(print_background=True,prefer_css_page_size=True,tagged=True),filetype='pdf') as d:
            assert len(d)==1 and not d[0].get_images() and not d[0].get_links()
            d.set_metadata({'title':title+' · 匿名示例','subject':'CC BY-NC-SA 4.0','author':'CS Postgrad Guide'})
            d.set_toc([[1,title,1]])
            d.save(str(f),garbage=4,deflate=True)
