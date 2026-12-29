"""Read-only checks of the published sources, static HTML and optional download set."""
import argparse
import json
import posixpath
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, unquote
from zipfile import ZipFile

from bs4 import BeautifulSoup
from build import MATERIALS, START, TEMPLATES, guide, local_md, menu, readme
from catalog import ASSETS, DIAGRAMS, DOWNLOAD, NAME, ROOT, ROUTES, SITE, read
from content import Book, MD
from reader import render
from samples import verify_resumes


def check_reader(book):
    # Compare the full visible label with its heading, even when the latter has no number.
    topics = {i['id']: re.sub(r'^\d{2}\s+', '', i['title']) for i in book.special}
    for q in book.q.values():
        for ref, label in q['links'].items():
            if ref in topics:
                assert topics[ref] and label.endswith(topics[ref]), (q['id'], label, topics[ref])
    links = BeautifulSoup(book.pages['coding'], 'html.parser').select('a[href]')
    assert [urlsplit(a['href']).hostname for a in links] == ['leetcode.cn', 'atcoder.jp', 'pgcode.cn']
    assert not any(k.startswith('coding--') for k in topics)
    assert not any('coding--' in ref for q in book.q.values() for ref in q['links'])
    for key, body in book.pages.items():
        if key not in book.stats['counts']:
            continue
        for row in BeautifulSoup(body, 'html.parser').select('.question'):
            q = book.q[row['data-id']]
            general = q['type'] == '通用'
            assert len(row.select('.solution details')) == int(general), q['id']
            assert row.select_one('.cue strong').text == ('回答要点' if general else '回答思路'), q['id']
            assert row.select('.follow'), q['id']
    assert len(topics)==28 and sum(bool(q['day']) for q in book.q.values())==100


def check_learning(site, book):
    front = site.split('<template id="front">', 1)[1].split('</template>', 1)[0]
    chapters = ''.join(book.pages[key] for key in ['learning', *ROUTES])
    doc = BeautifulSoup(front + chapters, 'html.parser')
    paths = ['#' + key for key in ROUTES]
    assert [a['href'] for a in doc.select('#learn .routes a')] == paths
    assert [a['href'] for a in doc.select('#learning--paths + ul > li > a')] == paths
    assert len(doc.select('#learning--time + ul > li')) == 4
    for key in ROUTES:
        page = doc.find(id=key)
        stages = [h['id'] for h in page.select('h2')]
        assert [a['href'][1:] for a in page.select('h1 + p + p a')] == stages
        assert stages[-1] == key + '--interview'
    tools = doc.select('#learning--tools ~ ul > li > a:first-child')
    student = doc.select_one('#learning--student + p a')
    assert urlsplit(student['href']).hostname == 'university.aliyun.com'
    links = doc.select('#learn .lab-links a[href^="https://"]')
    assert len(links) == 7
    assert [a['href'] for a in links] == [a['href'] for a in tools + [student]]
    for a in links:
        assert a['target'] == '_blank' and 'noopener' in a['rel']


def check_navigation(book, sizes):
    check_reader(book)
    verify_resumes()
    assert set(sizes) == set(ASSETS) and all(type(n) == int and n > 0 for n in sizes.values())
    assert read('interview/selected.md') == book.selected_md
    assert read('README.md') == readme(book, sizes)
    assert read('DOWNLOADS.md') == menu(book, sizes)
    site = render(book, sizes)
    check_learning(site, book)
    data = json.loads(site.split('<script type="application/json" id="data">', 1)[1].split('</script>', 1)[0])
    assert set(data['resumes']) == {'engineering', 'research'}
    for kind, views in data['resumes'].items():
        assert set(views) == {'blank', 'sample'}
        for state, url in views.items():
            assert re.fullmatch(r'previews/' + kind + '-' + state + r'\.webp\?v=[a-f0-9]{12}', url)
    assert read('docs/index.html') == site
    ids = re.findall(r' id="([^"]+)"', site.split('<script')[0])
    assert len(ids) == len(set(ids)), Counter(ids).most_common(3)
    anchors = set(ids) | {'mock','cards','sprint','record','downloads','search','hits','open-questions--q-10-13'}
    assert not set(re.findall(r'href="#([^"]+)"', site.split('<script')[0])) - anchors
    assert not re.search(r'<(?:script|iframe|object|img|embed)\b[^>]*\bsrc=',site,re.I)
    return anchors


def markdown(anchors):
    paths = {p for p in MATERIALS if p.endswith('.md')}
    docs = {p:BeautifulSoup(MD.render(read(p)),'html.parser') for p in paths}
    local_ids = {p:{t['id'] for t in doc.select('[id]')} for p,doc in docs.items()}
    seen = 0
    for path, doc in docs.items():
        for tag in doc.select('a[href], img[src]'):
            href = tag.get('href',tag.get('src'))
            src = urlsplit(href)
            if src.scheme:
                assert src.scheme=='https', (path,href)
                if href.startswith(DOWNLOAD):
                    assert href[len(DOWNLOAD):] in ASSETS.values(),href
                if href.startswith(SITE+'#'):
                    assert src.fragment in anchors,href
                continue
            target = posixpath.join(posixpath.dirname(path), unquote(src.path)) if src.path else path
            target = posixpath.normpath(target)
            assert not target.startswith('..') and (ROOT/target).exists(), (path,href)
            if src.fragment:
                assert src.fragment in local_ids[target], (path,href)
            seen+=1
    print('Verified',len(paths),'Markdown files and',seen,'relative links')


def check_pdf(name, file, anchors, book):
    import pymupdf as pdf
    with pdf.open(file) as doc:
        assert doc.metadata.get('title') and doc.get_toc() and not doc.needs_pass and not doc.embfile_count()
        expected={'projects':6, 'coding':1, 'sprint':7, 'checklist':1, 'engineering':1, 'research':1, 'preview':10}
        if name == 'diagrams':
            expected[name] = 1 + sum(map(len, DIAGRAMS.values()))
            # Each chart is a separate destination, with a link back to the index.
            targets = [l.get('page') for l in doc[0].get_links()]
            assert sorted(targets) == list(range(1, expected[name]))
            for n in range(1, len(doc)):
                links = doc[n].get_links()
                assert any(l.get('page') == 0 for l in links), n
                assert any('--q-' in l.get('uri', '') for l in links), n
        if name == 'coding':
            urls={l.get('uri') for l in doc[0].get_links()}
            for tag in BeautifulSoup(book.pages['coding'], 'html.parser').select('a[href]'):
                assert tag['href'] in urls, tag
        if name in expected:
            assert len(doc)==expected[name]
        assert all(1<=n<=len(doc) for _,_,n in doc.get_toc())
        qids=set()
        for p in doc:
            assert p.get_text().strip(),(name,p.number)
            for link in p.get_links():
                if link['kind']==pdf.LINK_URI:
                    u=link['uri']
                    assert u.startswith('https://'), (name,u)
                    if u.startswith(SITE+'#'):
                        dest=unquote(u.split('#',1)[1])
                        assert dest in anchors,(name,dest)
                        if '--q-' in dest:qids.add(dest.split('--q-')[-1])
                    if u.startswith(DOWNLOAD):
                        assert u[len(DOWNLOAD):] in ASSETS.values()
                else:
                    assert link['kind'] in (pdf.LINK_NAMED,pdf.LINK_GOTO) and 0<=link.get('page',-1)<len(doc), (name,p.number,link)
        if name=='full':
            assert set(book.q)<=qids
            pages = {name:n-1 for level,name,n in doc.get_toc() if level == 1}
            for kind in ('engineering', 'research'):
                sheet = doc[pages[book.titles['resume-' + kind]]]
                with pdf.open(ROOT / 'materials/templates' / ASSETS[kind]) as master:
                    assert ''.join(master[0].get_text().split()) in ''.join(sheet.get_text().split())
                urls = {link.get('uri') for link in sheet.get_links()}
                assert {DOWNLOAD + ASSETS[kind+s] for s in ('', '-doc', '-sample')} <= urls
        if name in ['selected','sprint']:
            assert {k for k,q in book.q.items() if q['day']}==qids
        if name in ('engineering','research'):
            page = doc[0]
            assert not page.get_links() and not list(page.annots()) and not list(page.widgets())
            assert '匿名示例' in doc.metadata['title'] and '河北工业大学' in page.get_text()
            assert len(page.get_images()) == (8 if name == 'engineering' else 11)
            assert abs(page.rect.width - 595.3) < 1 and abs(page.rect.height - 841.9) < 1
        print(name,len(doc),'pages')


def check_downloads(out,book,sizes,anchors):
    for k,f in ASSETS.items():
        assert (out/f).stat().st_size == sizes[k],f
        if f.endswith('.pdf'):
            check_pdf(k,out/f,anchors,book)
        if k in TEMPLATES:
            assert (out/f).read_bytes()==(ROOT/'materials/templates'/f).read_bytes()
    assert (out/ASSETS['offline']).read_text(encoding='utf8')==render(book,sizes,offline=True)
    with ZipFile(out/ASSETS['bundle']) as z:
        assert z.testzip() is None
        prefix=NAME+'/'
        members=set(MATERIALS + [START] + [f for k,f in ASSETS.items() if k!='bundle'])
        assert len(z.namelist())==len(members) and set(z.namelist())=={prefix+n for n in members}
        for path in members:
            if path==START:target=guide(sizes).encode('utf8')
            elif path.endswith('.md'):target=local_md(path,read(path)).encode('utf8')
            elif path in MATERIALS:target=(ROOT/path).read_bytes()
            else:target=(out/path).read_bytes()
            assert z.read(prefix+path)==target,path
            if not (path.endswith('.md') or path==START):continue
            body=target.decode('utf8')
            doc=BeautifulSoup(MD.render(body) if path.endswith('.md') else body,'html.parser')
            for a in doc.select('a[href],img[src]'):
                u=urlsplit(a.get('href',a.get('src')))
                if u.scheme or not u.path:continue
                dst=posixpath.normpath(posixpath.join(posixpath.dirname(path),unquote(u.path)))
                assert dst in members or any(k.startswith(dst+'/') for k in members),(path,dst)
        print('Verified',len(members),'archive entries')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    if not __debug__:
        p.error('Run without -O to enable all checks')
    book=Book()
    sizes=json.loads(read('tools/sizes.json'))
    anchors=check_navigation(book,sizes)
    markdown(anchors)
    if args.out:check_downloads(args.out,book,sizes,anchors)
    print('Questions',book.stats['total'],'including',book.stats['general'],'general questions. Checks passed.')
