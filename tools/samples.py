"""Keep approved Word files, print samples and previews together.

No original resume is read by this build. Only the six reviewed public files are
copied. Updating any of them requires reviewing its matching exports as well.
"""
import base64
import hashlib
import json
import re
from xml.etree import ElementTree
from zipfile import ZipFile

from catalog import ASSETS, ROOT, read

KINDS = ('engineering', 'research')
RESUMES = [k + suffix for k in KINDS for suffix in ('-doc', '-sample', '')]
TEMPLATES = ROOT / 'materials/templates'
CHECKS = 'materials/templates/resume-checksums.json'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def previews(offline):
    """Load on demand online. Keep both views available in standalone HTML."""
    refs = {}
    for kind in KINDS:
        refs[kind] = {}
        for state in ('blank', 'sample'):
            relative = 'previews/' + kind + '-' + state + '.webp'
            path = ROOT / 'docs' / relative
            if offline:
                url = 'data:image/webp;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')
            else:
                url = relative + '?v=' + digest(path)[:12]
            refs[kind][state] = url
    return refs


def word_text(path, kind):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        media = [f for f in archive.namelist() if f.startswith('word/media/')]
        assert len(media) == (8 if kind == 'engineering' else 11)
        pieces = []
        for f in archive.namelist():
            assert not re.search('comment|people|customXml|embedding|vba|thumbnail|externalLink', f, re.I)
            if not f.endswith(('.xml', '.rels')):
                continue
            node = ElementTree.fromstring(archive.read(f))
            assert not any(t.get('TargetMode') == 'External' for t in node)
            assert not any(t.tag in {W + 'del', W + 'ins', W + 'instrText'} for t in node.iter())
            if f == 'word/document.xml':
                assert len(list(node.iter(W + 'picture'))) == int(kind == 'research')
            pieces.extend(t.text or '' for t in node.iter(W + 't'))
    text = ''.join(pieces)
    assert not re.search(r'1[3-9]\d{9}|[\w.+-]+@[\w.-]+\.\w+|[A-Za-z]:[\\/]', text)
    return text


def verify_resumes():
    verified = json.loads(read(CHECKS))
    assert set(verified) == {ASSETS[k] for k in RESUMES if k not in KINDS}
    for kind in KINDS:
        labels = (['教育背景', '专业技能', '项目经历', '获奖荣誉'] if kind == 'engineering'
                  else ['个人信息', '教育背景', '科研经历', '竞赛获奖', '荣誉奖项'])
        for mode, suffix in [('blank', '-doc'), ('sample', '-sample')]:
            name = ASSETS[kind + suffix]
            evidence = verified[name]
            f = TEMPLATES / name
            assert evidence['sha256'] == digest(f), name
            preview = ROOT / 'docs/previews' / (kind + '-' + mode + '.webp')
            assert evidence['preview'] == digest(preview), preview
            content = word_text(f, kind)
            assert '河北工业大学' in content and '「手机号码」' in content
            positions = [content.index(label) for label in labels]
            assert positions == sorted(positions)
            if mode == 'sample':
                assert evidence['pdf'] == digest(TEMPLATES / ASSETS[kind])
                sample = read('materials/' + kind + '.md').split('<!-- end-sample -->')[0]
                titles = re.findall(r'^### (.+)$', sample, re.M)
                assert len(titles) == 2 and all(t in content for t in titles)
                for line in sample.splitlines():
                    if line.startswith(('**项目介绍**', '**技术栈**', '**项目简介**', '**个人贡献**', '- **')):
                        assert line.split('　', 1)[1].replace('**', '') in content, line[:15]
