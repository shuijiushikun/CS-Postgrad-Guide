"""Build a shared question index and semantic HTML from the public Markdown."""
import csv
import html
import io
import posixpath
import re
from collections import Counter, defaultdict
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup, Tag
from markdown_it import MarkdownIt

from catalog import (ASSETS, COURSES, DAYS, DIAGRAMS, DOWNLOAD, FIGURES, FILES, LABELS, PATHS,
                     PROJECTS, PROJECT_ART, REPO, ROOT, SITE, put, question_url, read)

MD = MarkdownIt('commonmark', {'html': True}).enable('table')
LEVELS = ['必会', '进阶', '拓展']
TARGETS = {path: key for key, path in PATHS.items()}
TARGETS.update({'README.md': 'home', 'DOWNLOADS.md': 'downloads'})
ESC = html.escape


def soup(src):
    return BeautifulSoup(src, 'html.parser')


def plain(tag):
    return ' '.join(tag.get_text().split())


def qlinks(tag):
    return re.findall(r'--q-(\d\d-\d\d)$', tag['href'])


def in_section(heading):
    for element in heading.find_next_siblings():
        if element.name in ['h1', 'h2']:
            break
        yield element


def cross_link(href, path):
    """Convert a repository link to a durable hash, a download or a repository URL."""
    if href.startswith('https://'):
        return href
    assert not urlparse(href).scheme and not href.startswith('/'), href
    url, _, fragment = unquote(href).partition('#')
    dest = posixpath.normpath(posixpath.join(posixpath.dirname(path), url)) if url else path
    if dest in TARGETS:
        return '#' + TARGETS[dest] + ('--' + fragment if fragment else '')
    if dest.startswith('materials/templates/'):
        name = posixpath.basename(dest)
        assert name in ASSETS.values() and (ROOT / dest).is_file()
        return DOWNLOAD + name
    assert dest in ['LICENSE', 'research/battery-soh/LICENSE', 'research/battery-soh',
                    'tools/README.md', 'tools', 'interview/review.tsv'], (href, path, dest)
    return REPO + ('/blob/main/' if (ROOT / dest).is_file() else '/tree/main/') + dest


def prepare(key, src):
    path = PATHS[key]
    body = MD.render(src)
    # Markdown links back to the repository root are redundant with the site header.
    if body.startswith('<p>') and re.match(r'^<p>[^\n]+</p>\s*<h1>', body):
        body = body[body.index('<h1>'):]
    body = re.sub(r'<p><a id="([^"]+)"></a></p>\s*<(h[23])>', r'<\2 id="\1">', body)
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{key}--{m[1]}"', body)
    doc = soup(f'<article id="{key}">{body}</article>')
    article = doc.article
    assert article.h1 and not article.select('script,iframe,style,object,embed,input,form'), key
    if key == 'open-questions':
        # Browser-side hash routing resolves this Markdown alias to the canonical question.
        article.find(id='open-questions--q-10-13').parent.decompose()
    for tag in article.find_all(True):
        assert not any(a.lower().startswith('on') for a in tag.attrs)
    for i, h in enumerate(article.select('h2:not([id])')):
        h['id'] = f'{key}--h{i}'
    for a in article.select('a[href]'):
        dest = cross_link(a['href'], path)
        if dest.startswith(SITE + '#') and dest[len(SITE) + 1:] in LABELS:
            dest = dest[len(SITE):]
        a['href'] = dest
        if dest.startswith(DOWNLOAD):
            name = dest[len(DOWNLOAD):]
            assert name in ASSETS.values(), name
            a['data-file'] = name
        if not dest.startswith('#'):
            a['target'] = '_blank'
            a['rel'] = 'noopener noreferrer'
    # Keep all diagrams local, with accessible text. Disallow remote SVG resources.
    for img in article.select('img'):
        src = img['src']
        if key in PROJECTS:
            allowed = [f'flows/{key}.svg'] + [f'flows/{key}-{item}.svg' for item in DIAGRAMS[key]]
        else:
            allowed = [f'figures/{item}.svg' for item in FIGURES] if key == 'atlas' else []
        assert src in allowed and img.get('alt'), (key, src)
        data = read(posixpath.join(posixpath.dirname(path), src)).strip()
        assert not re.search(r'<(?:script|style|foreignObject|image|use|a)\b|(?:href|on\w+|id)\s*=\s*["\x27]', data, re.I)
        data = re.sub('aria-label="[^"]+"', 'aria-label="' + ESC(img['alt']) + '"', data)
        assert img.parent.name == 'p'
        figure = soup('<figure class="flow"></figure>').figure
        placeholder = f'FIGURETOKEN[{src}]'
        figure.string = placeholder
        img.parent.replace_with(figure)
        figure['data-src'] = src
        figure['data-alt'] = img['alt']
        if key in PROJECTS and src != f'flows/{key}.svg':
            figure['class'].append('technical')
        figures = article.__dict__.setdefault('_figures', {})
        figures[placeholder] = data
    for table in article.select('table'):
        table.wrap(doc.new_tag('div', attrs={'class': 'scroll', 'tabindex': '0', 'role': 'region',
                                             'aria-label': plain(table.find_previous('h2') or article.h1) + '表格'}))
    if key == 'oral-index':
        for i, li in enumerate(article.select('li')):
            li['id'] = f'{key}-oral-{i}'
    for h in article.select('h2[id$="--opening"],h2[id$="--stress"]'):
        rows = h.find_next_sibling(['ol', 'ul'])
        if rows:
            for i, li in enumerate(rows.select('li'), 1):
                li['id'] = h['id'] + '-' + str(i)
    if key in FILES or key in ['source-index', 'oral-index']:
        for nav in list(article.select('p')):
            a = nav.find('a')
            if a and a.get('href') in [f'#{key}--{k}' for k in ['part-1', 'opening', 'set-0', 'subject-5']]:
                if not nav.find_previous('h2'):
                    nav.decompose()
    return article


def serialize(article):
    value = str(article)
    for token, svg in article.__dict__.get('_figures', {}).items():
        assert value.count(token) == 1
        value = value.replace(token, svg)
    assert 'FIGURETOKEN' not in value
    return value


def topic_title(heading):
    """Remove a numbered prefix, keeping the full text of unnumbered titles."""
    return re.sub(r'^\d{2}\s+', '', plain(heading))


def enrich_question(article, h, row, key):
    qid = row['id']
    prompt = h.get_text().strip().split('　', 1)
    assert prompt[0] == qid and len(prompt) == 2 and h['id'] == question_url(qid)
    topic = h.find_previous('h2')
    body = []
    for el in h.find_next_siblings():
        if el.name in ('h2', 'h3', 'hr') or (el.name == 'p' and plain(el).startswith('回到顶部')):
            break
        body.append(el)
    has = any(e.name == 'details' for e in body)
    cue = row['cue']
    day = int(row['day'])
    assert row['level'] in LEVELS and 0 <= day <= 7 and cue and row['original']
    kind = '回答要点' if has else '回答思路'
    entry = soup(f'<section class="question" id="{question_url(qid)}" data-id="{qid}">'
                 f'<div class="q-meta"><span>{qid}</span><span>{row["level"]}</span>'
                 + (f'<a href="#selected--day-{day}">精选 · 第 {day} 天</a>' if day else '')
                 + ('<span>结合个人经历</span>' if not has else '') + '</div>'
                 + f'<div class="solution"><p class="cue"><strong>{kind}</strong>　{ESC(cue)}</p></div></section>').section
    h.insert_before(entry)
    h.extract()
    del h['id']
    h.string = prompt[1]
    entry.select_one('.q-meta').insert_after(h)
    solution = entry.select_one('.solution')
    for el in body:
        solution.append(el.extract())
    if row['original'] != '-':
        solution.append(soup('<p><strong>补充追问</strong>　' + ESC(row['original']) + '</p>').p)
    for details in solution.select('details'):
        details.summary.string = '展开参考回答'
    follow = []
    for p in solution.select('p'):
        strong = p.find('strong')
        if strong and plain(strong) in ['追问', '补充追问'] and plain(p).startswith(plain(strong)):
            label = plain(strong)
            more = plain(p)[len(label):].strip()
            p['class'] = 'follow'
            p['id'] = question_url(qid) + '-follow-' + str(len(follow) + 1)
            follow.append([label, more])
    assert follow and all(f[1] for f in follow), qid
    record = dict(id=qid, page=key, heading=topic['id'], topic=plain(topic), title=prompt[1],
                  type='通用' if has else '个人', level=row['level'], day=day, cue=cue,
                  follow=follow, aliases=[], projects=[], related=[], links={}, source='面试题')
    if qid == '10-09':
        record['aliases'].append('10-13')
    return record


def selection(rows):
    lines = ['[返回指南](../README.md) · [在线自测](' + SITE + '#cards) · [七天冲刺](' + SITE + '#sprint)',
             '# 精选 100 题', '可以按天练，也可以直接找要复习的科目。点题号查看回答和追问。'
             '最后两天各有 4 道项目通用题、5 道可选案例题。', '## 复习顺序',
             '先看「必会」题，再看「进阶」题。「拓展」题可以挑跟自己方向相关的。只练简历上的项目，共 90 题。选一个案例是 92 题，全部选上是 100 题。']
    for i, (title, task) in enumerate(DAYS, 1):
        batch = [q for q in rows if q['day'] == i]
        lines.extend([f'<a id="day-{i}"></a>', f'## 第 {i} 天　{title}', f'{len(batch)} 题。{task}'])
        bullets = []
        in_cases = False
        for q in batch:
            case = q['page'].removeprefix('project-')
            if case in PROJECTS and not in_cases:
                lines.extend(['\n'.join(bullets), '**选读案例**　可以只选和自己项目相关的题。'])
                bullets.clear()
                in_cases = True
            prefix = LABELS[case] + ' · ' if in_cases else ''
            title = prefix + q['title'].replace('[', r'\[').replace(']', r'\]')
            bullets.append(f'- [{q["id"]}　{title}]({q["page"]}.md#q-{q["id"]})')
        lines.append('\n'.join(bullets))
    return '\n\n'.join(lines) + '\n'


class Book:
    def __init__(self):
        metadata = list(csv.DictReader(io.StringIO(read('interview/review.tsv')), delimiter='\t'))
        review = {r['id']: r for r in metadata}
        assert len(metadata) == len(review) == 504
        pages = {k: prepare(k, read(path)) for k, path in PATHS.items() if k != 'selected'}
        questions = {}
        for key in COURSES + [FILES[1], FILES[10], FILES[16]] + ['project-' + p for p in PROJECTS]:
            article = pages[key]
            for h in article.select('h3[id*="--q-"]'):
                qid = h['id'].split('--q-')[-1]
                assert qid not in questions and FILES[int(qid[:2])] == key
                questions[qid] = enrich_question(article, h, review[qid], key)
        assert questions.keys() == review.keys()
        self.q = questions
        selected = [q for q in questions.values() if q['day']]
        self.selected_md = selection(selected)
        pages['selected'] = prepare('selected', self.selected_md)
        for i, tr in enumerate(pages['source-index'].select('tbody tr'), 1):
            tr['id'] = f'source-index--variant-{i}'
            alias = plain(tr.select('td')[1])
            targets = [qid for a in tr.select('a') for qid in qlinks(a)]
            assert targets, i
            for qid in targets:
                questions[qid]['aliases'].append(alias)
        self.chains = {}
        self.index_sections(pages)
        self.connect(pages)
        self.stats = self.validate(pages)
        self.pages = {k: serialize(a) for k, a in pages.items()}
        self.titles = {k: plain(a.h1) for k, a in pages.items()}
        self.anchors = {a['id'] for page in pages.values() for a in [page] + page.select('[id]')}
        assert len(self.anchors) == sum(len(p.select('[id]')) + 1 for p in pages.values())
        for page in pages.values():
            for a in page.select('a[href^="#"]'):
                assert a['href'][1:] in self.anchors | set(LABELS), a

    def index_sections(self, pages):
        def link(ids, ref, label, project=None):
            for qid in ids:
                q = self.q[qid]
                q['links'][ref] = label
                if project and project not in q['projects']:
                    q['projects'].append(project)
                for other in ids:
                    if other != qid and other not in q['related']:
                        q['related'].append(other)

        self.special = []
        for key, article in pages.items():
            for h in article.select('h2[id]'):
                ref = h['id']
                elements = list(in_section(h))
                ids = [qid for el in elements for a in el.select('a[href]') for qid in qlinks(a)]
                if '--ex-' in ref:
                    self.special.append({'id': ref, 'title': plain(h), 'source': '拓展练习', 'related': ids})
                    link(ids, ref, LABELS[key] + ' · ' + topic_title(h))
                if key == 'atlas':
                    link(ids, ref, '图解 · ' + topic_title(h))
                if key in PROJECTS and ref.startswith(key + '--tech-'):
                    figure = h.find_next_sibling('figure')
                    slug = ref.split('--tech-')[1]
                    assert ids and slug in DIAGRAMS[key] and figure in elements, ref
                    assert figure['data-src'] == f'flows/{key}-{slug}.svg', ref
                    link(ids, ref, '技术图 · ' + plain(h), key)
                if key in PROJECTS and ref == key + '--map':
                    for tr in h.find_next('table').select('tbody tr'):
                        pair = [i for a in tr.select('a') for i in qlinks(a)]
                        assert len(pair) >= 2, (key, pair)
                        link(pair, ref, LABELS[key] + ' · 相关面试题', key)
                if key in PROJECTS and ref == key + '--chain':
                    chain = []
                    for li in h.find_next('ol').select('li'):
                        a = li.find('a')
                        qid, = qlinks(a)
                        prompt = plain(li).removesuffix(plain(a)).strip()
                        chain.append([qid, prompt])
                        link([qid], ref, LABELS[key] + ' · 连续追问', key)
                    assert len(chain) == 8 and len({x[0] for x in chain}) == 8, key
                    self.chains[key] = chain
            if key in PROJECTS:
                for q in self.q.values():
                    if q['page'] == 'project-' + key:
                        link([q['id']], key, LABELS[key] + ' · 流程与场景', key)

    def connect(self, pages):
        groups = defaultdict(list)
        for qid, q in self.q.items():
            groups[q['heading']].append(qid)
        for qid, q in self.q.items():
            topic = groups[q['heading']]
            idx = topic.index(qid)
            if len(topic) < 2:
                topic = [k for k, r in self.q.items() if r['page'] == q['page']]
                idx = topic.index(qid)
            adjacent = topic[idx + 1:idx + 2] + topic[max(0, idx - 1):idx]
            q['related'] = list(dict.fromkeys(q['related'] + adjacent))
            links = [f'<a href="#{k}">{ESC(v)}</a>' for k, v in q['links'].items()
                     if q['page'] != 'project-common' or not k.endswith('--chain')]
            if q['page'] == 'project-common' and any(k.endswith('--chain') for k in q['links']):
                links.append('<a href="#projects--routes">按项目练追问</a>')
            links += [f'<a href="#{question_url(i)}" title="{ESC(self.q[i]["title"])}">关联 {i}</a>'
                      for i in q['related'][:2]]
            if links:
                el = pages[q['page']].find(id=question_url(qid))
                el.select_one('.solution').append(soup('<p class="connections">' + ' · '.join(links) + '</p>').p)

    def validate(self, pages):
        q = list(self.q.values())
        assert sum(i['type'] == '通用' for i in q) == 404
        assert sum(i['page'] in COURSES for i in q) == 368
        assert len(set(i['id'] for i in q if i['day'])) == 100
        assert [sum(i['day'] == n for i in q) for n in range(1, 8)] == [18, 20, 13, 19, 12, 9, 9]
        for day in [6, 7]:
            expected_pages = ['project-common'] * 4 + ['project-' + p for p in PROJECTS]
            assert [i['page'] for i in q if i['day'] == day] == expected_pages
        assert '10-13' not in self.q
        assert len(pages['source-index'].select('tbody tr')) == 525
        assert len(pages['oral-index'].select('li')) == 239
        assert len(pages['oral-index'].find(id='oral-index--set-4').find_next('ol').select('li')) == 46
        assert len(self.chains) == len(PROJECTS)
        expected = ['flows/' + name for name in PROJECT_ART] + [f'figures/{i}.svg' for i in FIGURES]
        actual = [fig['data-src'] for p in pages.values() for fig in p.select('figure')]
        assert sorted(expected) == sorted(actual), actual
        directory = pages['projects'].find(id='projects--diagrams').find_next('table')
        index_links = [a['href'][1:] for a in directory.select('a[href*="--tech-"]')]
        assert len(index_links) == sum(map(len, DIAGRAMS.values()))
        for key in PROJECTS:
            charts = [h['id'] for h in pages[key].select('h2[id*="--tech-"]')]
            assert all(index_links.count(anchor) == 1 for anchor in charts), key
            assert charts == [f'{key}--tech-{part}' for part in DIAGRAMS[key]], key
        selected_links = pages['selected'].select('li a')
        assert len(selected_links) == 100
        for a in selected_links:
            qid, = qlinks(a)
            assert self.q[qid]['day'] and plain(a).endswith(self.q[qid]['title']), qid
        assert len(pages['checklist'].select('li')) == 14
        assert len(self.special) == len({i['id'] for i in self.special}) == 28
        assert all(i['related'] for i in q)
        return {'total': len(q), 'general': sum(i['type'] == '通用' for i in q), 'courses': 368,
                'counts': dict(Counter(i['page'] for i in q)), 'exercises': len(self.special), 'levels': dict(Counter(i['level'] for i in q))}


if __name__ == '__main__':
    book = Book()
    print(book.stats, len(book.anchors), 'anchors')
