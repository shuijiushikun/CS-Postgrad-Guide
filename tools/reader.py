"""Assemble a static site or standalone HTML using the same local assets."""
import html
import json
import re
from pathlib import Path

from catalog import (ASSETS, COURSES, DAYS, DOWNLOAD, GROUPS, LABELS, PATHS, PROJECTS,
                     REPO, ROOT, SITE, TITLE, VERSION, downloads, put, read)
from content import Book

ART = {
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
SCRIPTS = ['core', 'state', 'scenarios', 'reading', 'search', 'practice', 'records', 'navigation']


def icon(key):
    assert key in ART, key
    return f'<svg class="i" aria-hidden="true"><use href="#i-{key}"></use></svg>'


def link(key, text, symbol, css=''):
    return f'<a class="{css}" href="#{key}">{icon(symbol)}<span>{text}</span></a>'


def navigation(book):
    nav = link('home', '阅读首页', 'home') + link('projects', '项目学习入口', 'folder', 'pin')
    nav += link('downloads', '下载中心', 'download')
    icons = {'selected': 'book', 'sprint': 'day', 'cards': 'layers', 'mock': 'clock', 'record': 'star'}
    for title, keys in GROUPS:
        nav += f'<h2>{title}</h2>'
        for key in keys:
            if key in ('projects', 'downloads'):
                continue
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
        result += f'<a href="#{key}">{LABELS[key]}<small>{tail}</small>{icon("right")}</a>'
    return result


def render(book, sizes, offline=False):
    data = dict(version=VERSION, title=TITLE, site=SITE, repo=REPO, labels=LABELS,
                titles=book.titles, courses=COURSES, projects=PROJECTS, days=DAYS, offline=offline,
                questions=list(book.q.values()), chains=book.chains, special=book.special,
                stats=book.stats, assets=downloads(sizes))
    pieces = dict(
        SCRIPT='\n\n'.join(read(WEB / (f + '.js')) for f in SCRIPTS),
        STYLE=read(WEB / 'style.css'), ICONS=SYMBOLS, BOOK=read(WEB / 'book.svg'),
        TITLE=TITLE, VERSION=VERSION, REPO=REPO, FULL=DOWNLOAD + ASSETS['full'],
        NAV=navigation(book), COURSES=grid(book, COURSES),
        GUIDES=grid(book, ['english','open-questions','project-common','coding','research-practice','spoken','ai','situations']),
        INDEX=grid(book, ['source-index','oral-index','atlas','references']),
        TOTAL=book.stats['total'], EX=book.stats['exercises'], EXTRA=book.stats['original'],
        GENERAL=book.stats['general'], PERSONAL=book.stats['total'] - book.stats['general'],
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
