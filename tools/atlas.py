"""Landscape reference sheets from the same SVGs and links as the project chapters."""
from html import escape

import pymupdf as pdf
from catalog import ASSETS, DIAGRAMS, LABELS, PROJECTS, TITLE, VERSION, read
from content import plain, soup
from printing import fix_destinations

NOTES = {'underwater':'示意样本与公开结构', 'birds':'候选方案与离线推演',
         'soh':'精简实验实现', 'aster':'售后智能体 · 仓库实现', 'ticketflow':'票务服务 · 仓库实现'}


def project_atlas(page, book, out):
    chapters = {k: soup(book.pages[k]) for k in PROJECTS}
    rows, sheets = [], []
    toc = [[1, '项目技术图册', 1]]
    count = sum(map(len, DIAGRAMS.values()))
    for key in PROJECTS:
        entries = []
        toc.append([1, LABELS[key], len(sheets) + 2])
        for item in DIAGRAMS[key]:
            num = len(sheets) + 2
            dest = f'{key}--tech-{item}'
            h = chapters[key].find(id=dest)
            title = plain(h)
            fig = h.find_next_sibling('figure')
            links = fig.find_next_sibling('p')
            assert links.strong and plain(links.strong) == '关联题'
            svg = read('projects/' + fig['data-src'])
            entries.append(f'<a href="#{dest}"><span>{num:02d}</span>{escape(title)}</a>')
            sheets.append(f'''<section class="plate" id="{dest}">
                <header><b>{LABELS[key]}　 /　 {NOTES[key]}</b><a href="#toc">返回图册目录</a></header>
                {svg}
                <footer>{links}<span>{num:02d}　/　{count + 1}</span></footer></section>''')
            toc.append([2, title, num])
        rows.append(f'''<div class="topic"><div><h2>{LABELS[key]}</h2><small>{NOTES[key]}</small></div>
                         <div>{''.join(entries)}</div></div>''')
    cover = f'''<section class="index" id="toc">
        <div class="hero">{read('tools/web/campus.svg')}
        <b>CS POSTGRAD GUIDE</b><h1>项目技术图册</h1>
        <p>{len(PROJECTS)} 个项目　/　{count} 张图　　点击图名跳转，点击题号在线练习</p></div>
        <nav>{''.join(rows)}</nav>
        <footer><b>{TITLE}</b><span>shuijiushikun　·　CC BY-NC-SA 4.0</span></footer></section>'''
    css = read('tools/web/campus.css') + read('tools/atlas.css')
    page.emulate_media(media='print')
    page.set_content('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>'
                     + css + '</style><body>' + fix_destinations(cover + ''.join(sheets)) + '</body></html>')
    page.evaluate('document.fonts.ready')
    bad = page.evaluate("""[...document.querySelectorAll('section, header, footer, .topic a')].filter(
        n=>n.scrollWidth>n.clientWidth+1 || n.scrollHeight>n.clientHeight+1
        ).map(n=>n.id||n.textContent.slice(0,20))""")
    assert not bad, bad
    data = page.pdf(prefer_css_page_size=True, print_background=True, tagged=True)
    with pdf.open(stream=data, filetype='pdf') as doc:
        assert len(doc) == count + 1, len(doc)
        doc.set_toc(toc)
        doc.set_metadata(dict(title='项目技术图册 · ' + TITLE, author='shuijiushikun',
                              subject=VERSION + ' · CC BY-NC-SA 4.0'))
        if doc.xref_xml_metadata():
            doc.del_xml_metadata()
        doc.save(str(out / ASSETS['diagrams']), garbage=4, deflate=True)
        print('diagrams', len(doc), 'pages', len(toc), 'bookmarks', flush=True)
