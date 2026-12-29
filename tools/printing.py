"""Print public chapters and booklets. No local paths in document links or metadata."""
from collections import Counter
from html import escape
from pathlib import Path
import re

import pymupdf as pdf
from catalog import (ASSETS, COURSES, DAYS, DEFENSE, DOWNLOAD, FILES, ITEMS, LABELS, PATHS,
                     PROJECTS, ROOT, ROUTES, SITE, TITLE, VERSION, question_url, read)
from content import Book, plain, soup

LAYOUT = [
    ('复习路线', ['selected', 'atlas']),
    ('专业课', COURSES),
    ('英语与综合', ['english', 'open-questions', 'spoken', 'situations']),
    ('项目学习', ['learning', *ROUTES, 'projects', *PROJECTS]),
    ('项目答辩', DEFENSE),
    ('机试与面试准备', ['coding', 'research-practice', 'ai']),
    ('简历与汇报', ['materials', 'resume-engineering', 'resume-research', 'presentation', 'checklist']),
    ('索引与资料', ['source-index', 'oral-index', 'references', 'contribute'])
]
FULL = [key for _, keys in LAYOUT for key in keys]
assert set(FULL) == set(PATHS) and len(FULL) == len(PATHS)
SETS = {
    'full':FULL, 'projects':['projects'] + PROJECTS, 'selected':['selected'],
    **{key:[key] for key in COURSES},
    'interview':LAYOUT[2][1], 'defense':['projects'] + PROJECTS + DEFENSE + ['research-practice','ai'],
    'coding':['coding'], 'sprint':[], 'checklist':['checklist']
}
NAMES = {k:title for _,k,_,title,_ in ITEMS}
CHECK = '<span class="check"></span>'
FOOT = 'CS POSTGRAD GUIDE'


def clean_chapter(book, key, mini=False):
    raw = book.pages[key]
    if mini:
        stop = 'links' if key == 'projects' else 'map'
        assert '<!-- ' + stop + ' -->' in raw
        raw = raw.split('<!-- ' + stop + ' -->')[0] + '</article>'
        raw = re.sub(r'<!-- technical -->.*?<!-- /technical -->', '', raw, flags=re.S)
    svgs = re.findall(r'<svg\b.*?</svg>', raw, re.S)
    for i, svg in enumerate(svgs):
        raw = raw.replace(svg, f'INLINEART{i}')
    doc = soup(raw)
    a = doc.article
    for node in a.select('details'):
        node.summary.decompose()
        node.unwrap()
    for node in a.select('.q-meta'):
        qid = node.parent['data-id']
        question = book.q[qid]
        h = node.parent.h3
        mark = question['level']
        if question['day']:
            mark += ' · 精选'
        if question['type'] == '个人':
            mark += ' · 结合本人经历'
        h.insert(0, soup(f'<a class="number" href="{SITE}#{question_url(qid)}">{qid}</a>').a)
        h.append(soup(f'<span class="badge">{mark}</span>').span)
        node.decompose()
    # Keep the index concise. Topic entries live in both the book and the online reader.
    if key == 'atlas':
        for h in a.select('h2'):
            parts = list(h.find_next_siblings(limit=3))
            assert parts[0].name == 'figure'
            wrapper = h.wrap(doc.new_tag('section', attrs={'class':'diagram'}))
            for part in parts:
                wrapper.append(part.extract())
    if key == 'projects' and mini:
        a.h1.string = '项目速览 · 按基础选方向'
        a.find('p').replace_with(soup(f'<p class="brief"><a href="{SITE}">{TITLE}</a>　·　点项目名翻到对应页，点题号在线练习。</p>').p)
        a.h1.find_next_sibling('p').insert_after(soup('<p class="quicklinks">' +
            ''.join(f'<a href="#{p}">0{i+2}　{n}</a>' for i,(p,n) in enumerate(zip(PROJECTS,['水下检测','鸟类检测','电池 SOH','Aster','TicketFlow']))) + '</p>').p)
    if key in PROJECTS:
        for p in a.select('p'):
            if plain(p).startswith('简历示例'):
                p['class']='resume'
        if mini:
            a.append(soup(f'<p class="brief"><a href="#projects">返回选项目</a>　·　<a href="#{key}--map">相关面试题</a>　·　<a href="#{key}--chain">连续追问与计时练习</a></p>').p)
    if key in ('resume-engineering', 'resume-research'):
        # Reserve a dedicated page. Its original single-page Word export is
        # placed as a vector PDF after Chromium has resolved the book's links.
        name = key.removeprefix('resume-')
        downloads = '　 ·　 '.join(f'<a href="{DOWNLOAD}{ASSETS[name+suffix]}">{label}</a>'
                                  for suffix, label in [('-doc','空白 Word'), ('-sample','样例 Word'), ('','样例 PDF')])
        return (f'<article id="{key}" class="cv-sheet"><h1>{plain(a.h1)}</h1>'
                f'<p>{downloads}　 ·　 <a href="{SITE}#{key}--review">填写建议和追问 ↗</a></p></article>')
    if key == 'checklist':
        for li in a.select('li'):
            li.insert(0,soup(CHECK).span)
    body = str(a)
    for i, svg in enumerate(svgs):
        body = body.replace(f'INLINEART{i}',svg)
    return body


def case_label(q):
    key = q['page'].removeprefix('project-')
    return '选读 · ' + LABELS[key] + '　' if key in PROJECTS else ''


def schedule(book):
    parts = []
    for n,(topic,task) in enumerate(DAYS,1):
        rows = [q for q in book.q.values() if q['day']==n]
        links = ''.join(f'<a href="#day{i}">第 {i} 天</a>' for i in range(1,8))
        body = f'''<section class="daily" id="day{n}"><div class="topic-head">
        <div class="eyebrow">CS POSTGRAD GUIDE　 /　 七天冲刺　 /　 {n} OF 7</div>
        <h1>第 {n} 天　{topic}</h1>
        <p>{task}</p></div><p class="quicklinks">{links}　<a href="{SITE}#sprint">在线练习 ↗</a></p>
        <table><thead><tr><th>完成</th><th>题号</th><th>今日题目　·　{len(rows)} 题</th><th>重练</th></tr></thead><tbody>'''
        for q in rows:
            num=q['id']
            body+=f'<tr><td>{CHECK}</td><td><a class="number" href="{SITE}#{question_url(num)}">{num}</a></td><td>{case_label(q)}{escape(q["title"])}</td><td>{CHECK}</td></tr>'
        body+='</tbody></table><h2>再练一遍</h2><p class="note">哪道题没讲清楚？记下题号和想再复习的地方。</p><div class="writing"></div></section>'
        parts.append(body)
    return ''.join(parts)


def short_list(book):
    parts = []
    for n,(topic,task) in enumerate(DAYS,1):
        rows = [q for q in book.q.values() if q['day']==n]
        s=f'<article id="set-{n}"><h1>第 {n} 天　{topic}</h1><p class="note">共 {len(rows)} 题。{task}　<a href="#home">回题单</a></p>'
        for q in rows:
            qid = q['id']
            label = '回答要点' if q['type']=='通用' else '回答思路'
            follow, question = q['follow'][0]
            s+=f'''<section class="one"><span class="topic">{case_label(q) or LABELS[q["page"]]}　/　{q["level"]}　·　{escape(q["topic"])}</span>
             <h3><a href="{SITE}#{question_url(qid)}"><span class="number">{qid}</span>{escape(q["title"])}</a></h3>
             <p><strong>{label}</strong>　{escape(q["cue"])}</p>
             <p><strong>{follow}</strong>　{escape(question)}</p></section>'''
        parts.append(s+'</article>')
    return ''.join(parts)


def index_link(anchor,title,count=''):
    return f'<a class="index-link" href="#{anchor}"><span class="pg" data-page="{anchor}">·</span>{escape(title)}' + (f'<span class="count">　{count} 题</span>' if count else '') + '</a>'


def contents(book):
    def section(group):
        label, keys = group
        return '<div class="toc-group"><h2>'+label+'</h2>'+''.join(
            index_link(k,LABELS[k],book.stats['counts'].get(k)) for k in keys)+'</div>'
    left=''.join(section(g) for g in LAYOUT[:4])
    right=''.join(section(g) for g in LAYOUT[4:])
    return f'''<section class="contents" id="toc"><h1>目录</h1>
        <p>点章名在本书内跳转。题干前蓝色题号可回到在线条目。课程与外部链接需要联网。</p>
        <div class="cols fixed"><div>{left}</div><div>{right}</div></div>
        <p>通用题有参考回答。涉及个人经历的题目只提供思路和追问，回答时可以用自己的课程、项目或毕业设计举例。</p>
        </section>'''


def cover(book,kind):
    s=book.stats
    keys=SETS[kind]
    counts=s['counts']
    total=sum(counts.get(k,0) for k in keys)
    titles={**NAMES,'full':'计算机保研与<br>考研复试指南','defense':'项目答辩','coding':'机试备考','interview':'英语与综合面试'}
    brief={
        'full':f'{total} 道面试题　 /　 8 门专业课　 /　 5 个项目',
        'selected':'按七天分组，每题附回答提示和一道追问。',
        'interview':'29 道英语题与 31 道综合题。附简短表达练习与现场应对。',
        'defense':'项目介绍、个人分工、遇到的困难和技术细节。可直接从 22 道项目通用问题开始。',
    }.get(kind,f'{total} 道面试题，附回答要点和追问。')
    credit=f'''<div class="credit">
        <a href="{SITE}">{TITLE}</a>　·　{VERSION}　·　<a href="{SITE}#downloads">下载中心</a><br>
        shuijiushikun / CS-Postgrad-Guide　·　CC BY-NC-SA 4.0　·　电池示例代码 MIT</div>'''
    if kind=='full':
        rest=f'''<div class="cover-links"><a href="#toc">查看目录 →</a><a href="#projects">按基础选项目 →</a>
        <a href="#selected">精选 100 题 →</a><a href="{SITE}#mock">在线模拟 ↗</a></div>
        <div class="art">{read('tools/web/book.svg')}</div>'''
    else:
        if kind=='selected':
            groups=[(f'set-{i}',f'第 {i} 天　{topic}',sum(q['day']==i for q in book.q.values())) for i,(topic,_) in enumerate(DAYS,1)]
            intro='时间有限就先看「必会」题。最后两天用简历上的项目回答通用问题，五个案例按需选读。点题号可以查看详细回答。'
        elif len(keys)==1:
            doc=soup(book.pages[keys[0]])
            groups=[(h['id'],plain(h),None) for h in doc.select('h2[id]')]
            intro='点击下方的章节名跳转。想练习回答或收藏题目，可以点蓝色题号打开网页版。'
        else:
            groups=[(k,LABELS[k],counts.get(k)) for k in keys]
            intro='点击章节名跳转到对应位置，点蓝色题号打开网页版。与个人经历有关的问题可以用自己的例子来回答。'
        entries=''.join(index_link(*g) for g in groups)
        cls='cols' if len(groups)>8 else ''
        rest=f'''<div class="directory"><h2>本册目录</h2><p>{intro}</p><div class="{cls}">{entries}</div></div>
          <div class="cover-links"><a href="{SITE}#{kind if kind in LABELS else keys[0]}">在线阅读 ↗</a>
          <a href="{SITE}#mock">模拟面试 ↗</a> <a href="{SITE}#references">参考资料 ↗</a></div>'''
    return f'<section id="home" class="cover"><div class="eyebrow">{FOOT}　 /　 {VERSION}</div><h1>{titles[kind]}</h1><p>{brief}</p>{rest}{credit}</section>'


def fix_destinations(body):
    anchors=re.findall(r' id="([^"]+)"',body)
    unique=set(anchors)
    assert len(anchors)==len(unique)
    def direct(m):
        dest=m[1]
        if dest in unique:
            return m[0]
        return 'href="'+SITE+'#'+dest+'"'
    return re.sub(r'href="#([^"]+)"',direct,body)


def html_book(book,kind):
    title = TITLE if kind=='full' else f'{NAMES[kind]} · {TITLE}'
    if kind=='sprint':
        body=schedule(book)
    elif kind=='selected':
        body=cover(book,kind)+short_list(book)
    else:
        body=''.join(clean_chapter(book,k,kind=='projects') for k in SETS[kind])
        if kind=='checklist':
            body=body.replace('</article>','<h2>还需确认</h2><div class="blank"></div><div class="blank"></div></article>')
        elif kind not in ('projects', 'coding'):
            body=cover(book,kind)+(contents(book) if kind=='full' else '')+body
    klass={'projects':'mini','checklist':'checks'}.get(kind,kind)
    src=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{title}</title>
        <style>{read('tools/print.css')}</style><body class="{klass}">{fix_destinations(body)}</body></html>'''
    return title,src


def pagination(page):
    return page.evaluate('''()=>{
      const all=(s,r=document)=>Array.from(r.querySelectorAll(s));
      const height=261*96/25.4;
      for(const q of all('.question')) {
        if(q.offsetHeight<height*.38)q.classList.add('compact');
      }
      for(const w of all('.writing')) {
        const lines=Math.max(1,Math.floor((height-w.parentElement.offsetHeight)/38));
        w.innerHTML='<div class="blank"></div>'.repeat(lines);
      }
      const bad=all('h1,h2,h3,article,table,pre,p,figure,.cols,.daily').filter(n=>n.scrollWidth-n.clientWidth>3)
        .map(n=>[n.tagName,n.id,n.textContent.trim().slice(0,28),n.scrollWidth-n.clientWidth]);
      const names={};
      for(const link of all('[data-page]')){
        const k=link.dataset.page, dest=document.getElementById(k);
        names[k]=(dest.matches('h2')?dest:dest.querySelector('h1')).textContent;
      }
      return {bad,names};
    }''')


def normalize(t):
    return re.sub(r'\s+','',t)


def generate(page,book,out,kind):
    title,src=html_book(book,kind)
    page.emulate_media(media='print')
    page.set_viewport_size({'width':665,'height':987})
    page.set_content(src)
    page.evaluate("document.fonts.ready")
    layout=pagination(page)
    if layout['bad']:
        print('Width review',kind,layout['bad'][:4],flush=True)
    names=layout['names']
    options = dict(prefer_css_page_size=True,print_background=True,tagged=True,outline=True,display_header_footer=True,
        header_template='<div></div>',
        footer_template='<div style="width:100%;text-align:center;font:9px Consolas,sans-serif;color:#566f95">'
        + FOOT + '　 ·　 shuijiushikun　 /　 CC BY-NC-SA 4.0　　　 <span class="pageNumber"></span>　/　<span class="totalPages"></span></div>')
    if names:
        with pdf.open(stream=page.pdf(**options),filetype='pdf') as first:
            toc=first.get_toc()
            located={normalize(label):n for lv,label,n in toc if lv in [1,2] and
                     (lv==1 or len(SETS[kind])==1 and kind!='selected')}
            nums={k:located.get(normalize(v)) for k,v in names.items()}
            assert all(nums.values()), (kind,[(k,v) for k,v in names.items() if not nums[k]])
        page.evaluate('nums=>document.querySelectorAll("[data-page]").forEach(n=>n.textContent=nums[n.dataset.page])',nums)
    with pdf.open(stream=page.pdf(**options),filetype='pdf') as doc:
        if names:
            assert [n for _,_,n in doc.get_toc()] == [n for _,_,n in toc], kind
        doc.set_metadata({'title':title,'author':'CS Postgrad Guide','subject':VERSION+' · CC BY-NC-SA 4.0'})
        if doc.xref_xml_metadata():
            doc.del_xml_metadata()
        assert doc.get_toc() and all(1<=n<=len(doc) for lv,t,n in doc.get_toc())
        if kind == 'full':
            pages = {name:n-1 for level,name,n in doc.get_toc() if level == 1}
            for resume in ('engineering','research'):
                sheet = doc[pages[book.titles['resume-' + resume]]]
                with pdf.open(ROOT / 'materials/templates' / ASSETS[resume]) as master:
                    assert len(master) == 1
                    # Keep the title, links and manual footer outside the page image.
                    rect = pdf.Rect(0, 119, sheet.rect.width, sheet.rect.height - 56)
                    assert not any(pdf.Rect(b[:4]).intersects(rect) for b in sheet.get_text('blocks'))
                    sheet.show_pdf_page(rect, master, 0, keep_proportion=True)
        check={'checklist':1,'sprint':7,'projects':6,'coding':1}.get(kind)
        print(kind,len(doc),'pages',len(doc.get_toc()),'bookmarks',flush=True)
        assert not check or len(doc)==check, (kind,len(doc),[(t,n) for lv,t,n in doc.get_toc() if lv==1])
        doc.save(str(out/ASSETS[kind]),garbage=4,deflate=True)
