"""Offline publishing build. Only the listed public files are eligible for the archive."""
import argparse
import io
import json
import re
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from catalog import (ASSETS, DOWNLOAD, FIGURES, NAME, PATHS, PROJECT_ART, REPO, ROOT,
                     SITE, TITLE, VERSION, downloads, put, read, size_label)
from content import Book
from reader import render, website

TEMPLATES = ['engineering-doc', 'research-doc', 'slides', 'preview']
BATTERY = ['LICENSE', 'requirements.txt', 'data_loader.py', 'losses.py', 'lstm_forecast.py',
           'lstm_gates.py', 'mlp_regression.py', 'models.py', 'nasa_capacity.py', 'preprocessing.py',
           'sliding_window.py', 'soh_experiment.py']
MATERIALS = (
    ['README.md', 'DOWNLOADS.md', 'LICENSE', 'tools/README.md', 'docs/cover.svg', 'interview/review.tsv']
    + list(PATHS.values())
    + ['projects/flows/' + name for name in PROJECT_ART]
    + ['interview/figures/' + p + '.svg' for p in FIGURES]
    + ['research/battery-soh/' + name for name in BATTERY]
)
assert len(set(MATERIALS)) == len(MATERIALS)
START = '从这里开始.html'


def summary(book):
    s = book.stats
    return (f'共 **{s["total"]} 道主问题**，{s["general"]} 道有参考回答，其余结合个人情况作答。'
            f'精选 100 题沿用主库题号。另有 {s["exercises"]} 项原创专项练习和 {s["original"]} 条原创追问。')


def readme(book, sizes):
    block = ['<!-- downloads -->', summary(book)]
    picks = [('full','完整 PDF'), ('selected','精选 100 PDF'), ('projects','6 页项目速览'),
             ('diagrams','项目技术图册'), ('offline','离线 HTML'), ('bundle','完整资料 ZIP')]
    block.append(' · '.join(f'[{label} · {size_label(sizes[k])}]({DOWNLOAD}{ASSETS[k]})' for k,label in picks))
    block.append('<!-- /downloads -->')
    original = read('README.md')
    result,n = re.subn(r'<!-- downloads -->.*?<!-- /downloads -->','\n\n'.join(block),original,flags=re.S)
    assert n == 1
    return result


def menu(book, sizes, release=False):
    heading = f'[{TITLE}]({SITE})　·　[在线下载中心]({SITE}#downloads)　·　[模拟面试]({SITE}#mock)'
    text = [heading] if release else ['# 下载中心 · ' + VERSION, heading]
    text += [summary(book),
             '八门专业课、英语与综合、项目答辩和机试可以单独下载。所有文件下载后可离线使用，课程、外部仓库与在线题号链接需要联网。',
             f'下载[完整资料包]({DOWNLOAD}{ASSETS["bundle"]})后先解压，打开「{START}」。单独下载 HTML 时请用浏览器打开。'
             '练习无需登录，不录音，不调用模型。换设备前请导出复习记录。']
    if release:
        text.append(f'[按基础选项目]({SITE}#projects)　·　[工程简历]({SITE}#resume-engineering)　·　'
                    f'[科研简历]({SITE}#resume-research)　·　[七天冲刺]({SITE}#sprint)')
    group = ''
    for i in downloads(sizes):
        if i['group'] != group:
            group=i['group']
            text.extend(['## ' + group, '| 文件 | 格式 | 大小 | 内容 |\n| --- | --- | ---: | --- |'])
        fmt=i['file'].rsplit('.',1)[1].upper()
        text[-1]+=f'\n| [{i["label"]}]({i["url"]}) | {fmt} | {i["size"]} | {i["scope"]} |'
    text += ['匿名示例，按本人实际经历填写。原创文档、图解与模板采用 [CC BY-NC-SA 4.0]('
             +REPO+'/blob/main/LICENSE)，电池示例代码采用 [MIT]('+REPO+'/blob/main/research/battery-soh/LICENSE)。']
    return '\n\n'.join(text)+'\n'


def guide(sizes):
    rows=[]
    group=''
    for item in downloads(sizes):
        if item['id']=='bundle':
            continue
        if item['group']!=group:
            group=item['group']
            rows.append('<h2>'+group+'</h2>')
        path=item['file']+('?pack=1' if item['id']=='offline' else '')
        fmt=item['file'].rsplit('.',1)[1].upper()
        rows.append(f'<a class="file" href="{path}"><b>{item["label"]}</b>'
                    f'<span>{item["scope"]}</span><small>{fmt} · {item["size"]}</small></a>')
    reader=ASSETS['offline']+'?pack=1'
    return f'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>从这里开始 · {TITLE}</title>
<style>
body{{font:16px/1.75 "Microsoft YaHei","PingFang SC",sans-serif;color:#1d3052;max-width:900px;margin:5vh auto;padding:0 5vw 7vh}}
a{{color:#2548bc;text-underline-offset:4px}}h1{{font-size:clamp(24px,4vw,35px)}}h2{{margin:1.8em 0 .4em;font-size:20px}}
.file{{display:grid;grid-template-columns:175px 1fr 155px;gap:1em;padding:14px 0;text-decoration:none;border-bottom:1px solid #d6e0f6}}
.file:hover b{{text-decoration:underline}}b{{font-weight:600}}span,small{{color:#485b7b}}small{{text-align:right}}
nav{{display:flex;gap:12px;flex-wrap:wrap;margin:22px 0}}nav a{{background:#ecf1ff;padding:9px 18px;border-radius:8px;text-decoration:none}}
nav a:first-child{{background:#294dcc;color:white}}@media(max-width:720px){{.file{{grid-template-columns:1fr;gap:2px}}small{{text-align:left}}}}
</style><body><b>{NAME}　/　{VERSION}</b><h1>{TITLE}</h1>
<p>解压整个文件夹再打开。下面的阅读、练习、文档和模板均在本地。课程、论文、在线题目链接和 GitHub 需要联网。</p>
<nav><a href="{reader}">打开离线练习册</a><a href="{reader}#projects">按基础选项目</a>
<a href="{reader}#mock">模拟面试</a><a href="{reader}#sprint">七天冲刺</a></nav>
<p>建议用浏览器打开离线练习册。若系统忽略链接后的参数，可直接打开同目录的 HTML 文件。浏览器可能限制离线存储，请在「复习记录」中导出 JSON 备份。</p>
{''.join(rows)}
<h2>原文、代码与使用许可</h2>
<p><a href="README.md">Markdown 目录</a>　·　<a href="interview/selected.md">精选题单</a>　·　
<a href="projects/README.md">项目材料</a>　·　<a href="research/battery-soh/">电池示例代码</a></p>
<p>匿名示例，按本人实际经历填写。作者为 shuijiushikun 及贡献者。文档、图解和模板采用
<a href="LICENSE">CC BY-NC-SA 4.0</a>，电池示例代码采用 <a href="research/battery-soh/LICENSE">MIT</a>。</p>
<p><a href="{SITE}">访问网站</a>　·　<a href="{REPO}">GitHub 仓库</a></p></body></html>
'''


def local_md(name,src):
    # The editable templates are at the archive root next to the booklets.
    prefix='../'*name.count('/')
    for key,filename in ASSETS.items():
        if key=='bundle':
            continue
        local=prefix+filename+('?pack=1' if key=='offline' else '')
        src=src.replace(DOWNLOAD+filename,local)
        if key in TEMPLATES and name.startswith('materials/'):
            src=src.replace('](templates/'+filename+')',']('+local+')')
    src=src.replace(SITE,prefix+ASSETS['offline']+'?pack=1')
    return src


def archive(book,out,sizes,md,downloads_md):
    public={'README.md':md, 'DOWNLOADS.md':downloads_md, 'interview/selected.md':book.selected_md}
    data={START:guide(sizes).encode('utf8')}
    for path in MATERIALS:
        if path.endswith('.md'):
            src=public[path] if path in public else read(path)
            data[path]=local_md(path,src).encode('utf-8')
        else:
            data[path]=(ROOT/path).read_bytes()
    for key,filename in ASSETS.items():
        if key != 'bundle':
            data[filename]=(out/filename).read_bytes()
    mem=io.BytesIO()
    with ZipFile(mem,'w',compression=ZIP_DEFLATED) as z:
        for name,content in sorted(data.items()):
            info=ZipInfo(NAME+'/'+name,date_time=(2026,12,27,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            z.writestr(info,content)
    return mem.getvalue()


def package(book,out):
    for key in TEMPLATES:
        filename=ASSETS[key]
        origin=ROOT/'materials/templates'/filename
        assert origin.exists()
        shutil.copyfile(origin,out/filename)
    sizes={key:((out/name).stat().st_size)
           for key,name in ASSETS.items() if key not in ['offline','bundle']}
    sizes.update(offline=1500000,bundle=18000000)
    # Only the readable MiB labels are embedded. Stop once the archive has its own correct label.
    for _ in range(8):
        put(out/ASSETS['offline'],render(book,sizes,offline=True))
        md=readme(book,sizes)
        listings=menu(book,sizes)
        bundle=archive(book,out,sizes,md,listings)
        measured={'offline':(out/ASSETS['offline']).stat().st_size,'bundle':len(bundle)}
        stable=all(size_label(sizes[k])==size_label(v) for k,v in measured.items())
        sizes.update(measured)
        if stable:
            break
    else:
        raise RuntimeError('Download sizes did not stabilize')
    (out/ASSETS['bundle']).write_bytes(bundle)
    assert all(sizes[k]==(out/f).stat().st_size for k,f in ASSETS.items())
    put(ROOT/'README.md',md)
    put(ROOT/'DOWNLOADS.md',listings)
    put(ROOT/'tools/sizes.json',json.dumps(sizes,indent=2,sort_keys=True)+'\n')
    website(book,sizes)
    print(len(sizes),'downloads. Bundle',size_label(len(bundle)))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['site','books','package','all'],default='site',nargs='?')
    p.add_argument('--out',type=Path)
    p.add_argument('--channel',help='Optional installed browser channel, e.g. chrome')
    args=p.parse_args()
    if not __debug__:
        p.error('Checks require the standard Python interpreter without -O')
    book=Book()
    if args.task=='site':
        sizes=json.loads(read('tools/sizes.json'))
        assert set(sizes)==set(ASSETS)
        website(book,sizes)
        print('Built docs/index.html and the selected Markdown list')
        return
    if not args.out:
        p.error('--out must be a separate directory for the downloads')
    out=args.out.resolve()
    if out==ROOT or ROOT in out.parents:
        p.error('Please use a download directory outside the repository')
    out.mkdir(parents=True,exist_ok=True)
    if args.task in ['all','books']:
        from playwright.sync_api import sync_playwright
        from printing import generate,SETS
        from samples import samples
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel=args.channel,headless=True)
            page=browser.new_page()
            page.set_default_timeout(120000)
            page.route('**/*',lambda route:route.abort())
            for kind in SETS:
                generate(page,book,out,kind)
            from atlas import project_atlas
            project_atlas(page,book,out)
            samples(page,out)
            browser.close()
    if args.task in ['all','package']:
        package(book,out)


if __name__=='__main__':
    main()
