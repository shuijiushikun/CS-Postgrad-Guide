"""Assemble a static site or standalone HTML using the same local assets."""
import html
import json
import re
from pathlib import Path

from catalog import (ASSETS, COURSES, DAYS, DIAGRAMS, DOWNLOAD, GROUPS, LABELS, PATHS, PROJECTS,
                     REPO, ROOT, SITE, TITLE, VERSION, downloads, put, read)
from content import Book, soup
from samples import previews

ART = {
    'tree': 'M9 3H15V9H9ZM2 16H8V22H2ZM16 16H22V22H16ZM12 9V12M5 16V12H19V16',
    'chip': 'M5 5H19V19H5ZM9 9H15V15H9ZM9 2V5M15 2V5M9 19V22M15 19V22M2 9H5M2 15H5M19 9H22M19 15H22',
    'terminal': 'M3 4H21V17H3ZM8 21H16M12 17V21M7 8L10 10.5L7 13M12 13H16',
    'network': 'M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M12 3C6.5 6 6.5 18 12 21C17.5 18 17.5 6 12 3M3 12H21',
    'math': 'M18 8V5H5L12 12L5 19H19V16',
    'sets': 'M15 12A6 6 0 1 1 3 12A6 6 0 1 1 15 12M21 12A6 6 0 1 1 9 12A6 6 0 1 1 21 12',
    'data': 'M4 6C4 2 20 2 20 6S4 10 4 6M4 6V18C4 22 20 22 20 18V6M4 12C4 16 20 16 20 12',
    'neural': 'M4 9A2 2 0 1 0 4 5A2 2 0 1 0 4 9M4 19A2 2 0 1 0 4 15A2 2 0 1 0 4 19M12 6A2 2 0 1 0 12 2A2 2 0 1 0 12 6M12 22A2 2 0 1 0 12 18A2 2 0 1 0 12 22M20 14A2 2 0 1 0 20 10A2 2 0 1 0 20 14M6 6L10 5M6 17L10 19M6 9L10 18M6 15L10 6M14 6L18 10M14 18L18 14',
    'history': 'M3 4V10H9M3.5 9A9 9 0 1 1 4 16M12 7V12L15.5 14.5',
    'compass': 'M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M15.9 8.1L13.4 13.4L8.1 15.9L10.6 10.6Z',
    'mic': 'M9 5A3 3 0 0 1 15 5V11A3 3 0 0 1 9 11ZM5 10V11A7 7 0 0 0 19 11V10M12 18V22M9 22H15',
    'git': 'M8.5 20.9V18Q5.6 19 4.5 16.5Q4 15.6 3 15.2M8.5 19C8.4 16.8 9.1 16 9.7 15.6C5.1 15 3 13.4 3 9.6Q3 7 4.7 5.8Q4.2 4 4.9 2.2Q7 2.2 9 3.9Q12 3.2 15 3.9Q17 2.2 19.1 2.2Q19.8 4 19.3 5.8Q21 7 21 9.6C21 13.4 18.9 15 14.3 15.6Q15.5 16.7 15.5 18V20.9',
    'stack': 'M5 4L19 4M7 1H17M3 7H21V21H3ZM8 12H16M8 16H13',
    'book': 'M12 6Q8 3 2 4V19Q7 18 12 21Q17 18 22 19V4Q16 3 12 6V21',
    'menu': 'M3 6H21M3 12H21M3 18H21',
    'search': 'M20.5 20.5L16 16M18 10.5A7.5 7.5 0 1 1 3 10.5A7.5 7.5 0 1 1 18 10.5',
    'clock': 'M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M12 7V12L15.5 14.5',
    'code': 'M8 6L2 12L8 18M16 6L22 12L16 18M14 3L10 21',
    'sun': 'M16.5 12A4.5 4.5 0 1 1 7.5 12A4.5 4.5 0 1 1 16.5 12M12 1V3M12 21V23M1 12H3M21 12H23M4 4L5.5 5.5M18.5 18.5L20 20M4 20L5.5 18.5M18.5 5.5L20 4',
    'paper': 'M14 2H5V22H19V7ZM14 2V7H19M8 12H16M8 16H14',
    'download': 'M12 2V15M6.5 9.5L12 15L17.5 9.5M3 15V20H21V15',
    'start': 'M6 4V20L20 12Z',
    'arrow': 'M3 12H21M15 6L21 12L15 18',
    'right': 'M9 5L16 12L9 19',
    'left': 'M15 5L8 12L15 19',
    'up': 'M5 15L12 8L19 15',
    'cross': 'M5 5L19 19M19 5L5 19',
    'out': 'M6 18L18 6M7 6H18V17',
    'image': 'M3 4H21V20H3ZM3 17L11 9L17 15M14 12L17 9L21 13M7 8H7.1',
    'chart': 'M3 4V20H21M6 14L11 9L15 13L21 6M17 6H21V10',
    'box': 'M7 7H17Q20 7 20 10V18Q20 20 18 20H6Q4 20 4 18V10Q4 7 7 7ZM12 7V3M10 3H14M9 12V14M15 12V14M2 12V15M22 12V15',
    'server': 'M3 4H21V10H3ZM3 14H21V20H3ZM7 7H8M7 17H8',
    'home': 'M2 11L12 3L22 11M5 9V21H19V9M10 21V14H14V21',
    'folder': 'M2 5H10L12 8H22V20H2ZM2 11H22',
    'star': 'M6 3H18V21L12 17L6 21Z',
    'gitstar': 'M12 2L15.1 8.5L22 9.4L17 14.3L18.2 21.3L12 18L5.8 21.3L7 14.3L2 9.4L8.9 8.5Z',
    'copy': 'M9 9H21V21H9ZM5 15H3V3H15V5',
    'check': 'M4 12L9 17L20 6',
    'list': 'M5 6H6M5 12H6M5 18H6M10 6H21M10 12H21M10 18H21',
    'zoom': 'M20 20L16 16M18 10.5A7.5 7.5 0 1 1 3 10.5A7.5 7.5 0 1 1 18 10.5M10.5 7.5V13.5M7.5 10.5H13.5',
    'grid': 'M3 3H10V10H3ZM14 3H21V10H14ZM3 14H10V21H3ZM14 14H21V21H14Z',
    'day': 'M3 5H21V21H3ZM3 10H21M8 3V7M16 3V7M8 15H9M12 15H13',
    'layers': 'M2 8L12 3L22 8L12 13ZM2 12L12 17L22 12M2 16L12 21L22 16',
    'edit': 'M4 16L17 3L21 7L8 20L3 21ZM14 6L18 10',
    'pause': 'M8 5V19M16 5V19',
    'plus': 'M4 12H20M12 4V20',
}
SYMBOLS = '<svg aria-hidden="true" class="sprite" width="0" height="0">' + ''.join(
    f'<symbol viewBox="0 0 24 24" id="i-{k}"><path d="{d}"/></symbol>' for k, d in ART.items()) + '</svg>'
WEB = ROOT / 'tools' / 'web'
SCRIPTS = ['core', 'state', 'scenarios', 'learning', 'reading', 'search', 'practice', 'records', 'navigation']


def icon(key):
    assert key in ART, key
    return f'<svg class="i" aria-hidden="true"><use href="#i-{key}"></use></svg>'


def link(key, text, symbol, css=''):
    return f'<a class="{css}" href="#{key}">{icon(symbol)}<span>{text}</span></a>'


SUBJECT_ICONS = dict(zip(COURSES, ['tree', 'chip', 'terminal', 'network', 'math', 'sets', 'data', 'neural']))


def navigation(book):
    nav = link('home', '首页', 'home')
    nav += link('downloads', '下载中心', 'download')
    icons = {'selected': 'book', 'sprint': 'day', 'cards': 'layers', 'mock': 'mic', 'record': 'history',
             'atlas': 'image', 'learning': 'compass', 'projects': 'stack', 'coding':'code', 'english':'network', 'ai':'neural',
             'open-questions':'list', 'materials':'paper', 'project-common':'folder', **SUBJECT_ICONS}
    for title, keys in GROUPS:
        nav += f'<h2>{title}</h2>'
        for key in keys:
            n = book.stats['counts'].get(key)
            count = f'<small>{n}</small>' if n else ''
            art = icon(icons[key]) if key in icons else ''
            nav += f'<a href="#{key}">{art}<span>{LABELS[key]}</span>{count}</a>'
    nav += f'<a href="{REPO}" target="_blank" rel="noopener noreferrer">GitHub {icon("out")}</a>'
    return nav


def grid(book, keys):
    result = ''
    for key in keys:
        n = book.stats['counts'].get(key)
        tail = str(n) + ' 题' if n else {'source-index': '525 条', 'oral-index': '239 条', 'atlas': '8 幅'}.get(key, '')
        art = icon(SUBJECT_ICONS[key]) if key in SUBJECT_ICONS else ''
        result += f'<a href="#{key}">{art}{LABELS[key]}<small>{tail}</small>{icon("right")}</a>'
    return result


def lab_links(book):
    """Keep all external destinations in the learning directory."""
    overview = soup(book.pages['learning'])
    entries = overview.find(id='learning--tools').find_next_sibling('ul')
    tools = [row.find('a') for row in entries.find_all('li', recursive=False)]
    assert len(tools) == 6 and all(link and link.get('href') for link in tools)
    student = overview.select_one('#learning--student + p a')
    student['class'] = 'student-link'
    student['aria-label'] = student.get_text()
    student.string = '阿里云 300 元学生券'
    student.append(soup(icon('out')).svg)
    return '\n   '.join(str(link) for link in tools + [student])


def render(book, sizes, offline=False):
    data = dict(version=VERSION, title=TITLE, site=SITE, repo=REPO, labels=LABELS,
                titles=book.titles, courses=COURSES, projects=PROJECTS, days=DAYS, offline=offline,
                questions=list(book.q.values()), chains=book.chains, special=book.special,
                stats=book.stats, assets=downloads(sizes), resumes=previews(offline))
    pieces = dict(
        IMAGES="data:" if offline else "'self' data:",
        SCRIPT='\n\n'.join(read(WEB / (f + '.js')) for f in SCRIPTS),
        STYLE='\n'.join(read(WEB / f) for f in ['campus.css', 'style.css', 'learning.css', 'resumes.css']),
        ICONS=SYMBOLS, CAMPUS=read(WEB / 'campus.svg'), LAB=lab_links(book),
        TITLE=TITLE, VERSION=VERSION, REPO=REPO, FULL=DOWNLOAD + ASSETS['full'],
        NAV=navigation(book), COURSES=grid(book, COURSES),
        DIAGRAMS=sum(map(len, DIAGRAMS.values())),
        GUIDES=grid(book, ['project-common','research-practice','spoken','situations','ai','checklist']),
        INDEX=grid(book, ['source-index','oral-index','atlas','references']),
        TOTAL=book.stats['total'],
        DATA=json.dumps(data, separators=(',', ':'), ensure_ascii=False).replace('<', r'\u003c'),
        PAGES='\n'.join(book.pages.values()))
    assert '</script' not in pieces['SCRIPT'].lower()
    page = re.sub(r'@([A-Z]+)@', lambda m: str(pieces[m[1]]), read(WEB / 'shell.html'))
    page = re.sub(r'@i-([a-z]+)@', lambda m: icon(m[1]), page)
    assert not re.search(r'@[A-Z]+@|@i-\w+@', page)
    return page


def website(book, sizes):
    put(ROOT / 'interview/selected.md', book.selected_md)
    put(ROOT / 'docs/index.html', render(book, sizes))
    assert (ROOT / 'docs/.nojekyll').is_file()


if __name__ == '__main__':
    info = ROOT / 'tools/sizes.json'
    website(Book(), json.loads(read(info)) if info.exists() else {})
