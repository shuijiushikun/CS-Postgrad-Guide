"""Shared reading order, paths, and download names. Public files only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
VERSION = 'v2.1.0'
TITLE = '计算机保研与考研复试指南'
NAME = 'CS-Postgrad-Guide'
SITE = 'https://shuijiushikun.github.io/' + NAME + '/'
REPO = 'https://github.com/shuijiushikun/CS-Postgrad-Guide'
DOWNLOAD = REPO + '/releases/download/' + VERSION + '/'
FILES = ['', 'english', 'math', 'networks', 'os', 'data-structures', 'architecture-cpp',
         'databases', 'deep-learning', 'discrete', 'open-questions', 'project-soh',
         'project-underwater', 'project-birds', 'project-aster', 'project-ticketflow', 'project-common']
COURSES = [FILES[i] for i in [5, 6, 4, 3, 2, 9, 7, 8]]
PROJECTS = ['underwater', 'birds', 'soh', 'aster', 'ticketflow']
# Only these exact files are eligible for reading, printing and packaging.
DIAGRAMS = {
    'underwater': ['labels', 'network', 'matching'],
    'birds': ['pixels', 'network', 'ablation', 'events'],
    'soh': ['window', 'model', 'transfer'],
    'aster': ['architecture', 'retrieval', 'approval', 'turns'],
    'ticketflow': ['architecture', 'dispatch', 'reservation', 'replica'],
}
assert set(DIAGRAMS) == set(PROJECTS)
FIGURES = ['states', 'pages', 'layers', 'transactions', 'traversal', 'gradient', 'scale', 'window']
PROJECT_ART = [f'{key}{suffix}.svg' for key in PROJECTS
               for suffix in [''] + ['-' + item for item in DIAGRAMS[key]]]
DEFENSE = ['project-common'] + ['project-' + p for p in PROJECTS]
LABELS = dict(zip(FILES[1:], [
    '英语口语', '数学', '计算机网络', '操作系统', '数据结构', '计算机组成与 C++', '数据库',
    '机器学习与深度学习', '离散数学', '综合面试', '电池 SOH 答辩', '水下垃圾检测答辩',
    '机场鸟类检测答辩', 'Aster 答辩', 'TicketFlow 答辩', '项目通用问题']))
LABELS.update({
    'home': '阅读首页', 'search': '搜索与筛选', 'selected': '精选 100 题', 'atlas': '基础图解',
    'sprint': '七天冲刺', 'record': '复习记录', 'mock': '模拟面试', 'cards': '自测卡片',
    'downloads': '下载中心', 'materials': '简历与材料', 'resume-engineering': '工程简历',
    'resume-research': '科研简历', 'presentation': '答辩汇报', 'checklist': '面试准备清单',
    'projects': '项目学习入口', 'underwater': '水下垃圾检测', 'birds': '机场鸟类检测',
    'soh': '电池健康状态估计', 'aster': 'Aster 售后 Agent', 'ticketflow': 'TicketFlow 票务后端',
    'coding': '机试备考', 'spoken': '英语表达', 'situations': '现场应对', 'research-practice': '科研表达',
    'ai': 'AI 专项', 'references': '技术依据', 'source-index': '基础课题目索引',
    'oral-index': '口述自测索引', 'contribute': '贡献与纠错',
})
GROUPS = [
    ('复习与自测', ['selected', 'sprint', 'cards', 'mock', 'record']),
    ('专业课', COURSES + ['atlas']),
    ('英语与综合', ['english', 'open-questions', 'spoken', 'situations']),
    ('科研与工程', ['projects'] + PROJECTS),
    ('项目面试', DEFENSE),
    ('机试与专项', ['coding', 'research-practice', 'ai']),
    ('简历与材料', ['materials', 'resume-engineering', 'resume-research', 'presentation', 'checklist']),
    ('索引与资料', ['source-index', 'oral-index', 'references', 'downloads', 'contribute'])
]
PATHS = {i: f'interview/{i}.md' for i in FILES[1:] + ['source-index', 'oral-index', 'atlas', 'selected']}
PATHS.update({i: f'projects/{i}.md' for i in PROJECTS})
PATHS.update({
    'projects': 'projects/README.md', 'coding': 'coding/README.md', 'contribute': 'CONTRIBUTING.md',
    'materials': 'materials/README.md', 'resume-engineering': 'materials/engineering.md',
    'resume-research': 'materials/research.md', 'presentation': 'materials/presentation.md',
    'checklist': 'materials/checklist.md', 'spoken': 'practice/english.md', 'ai': 'practice/ai.md',
    'research-practice': 'practice/research.md', 'situations': 'practice/situations.md',
    'references': 'practice/references.md',
})
DAYS = [
    ('数据结构、组成与 C++', '用一个例子说明复杂度，再画出内存或对象关系。'),
    ('操作系统、网络', '对着图复述一个状态转换或一条数据路径，合上资料重画。'),
    ('数学、离散数学', '每个定义补一个成立条件，再写出一个反例。'),
    ('数据库、机器学习', '从项目中挑一次并发操作或一组实验，解释结论的适用范围。'),
    ('英语、综合面试', '先说两三句，再应对一个澄清问题。把没有做过的部分删掉。'),
    ('项目通用与专项', '选最熟悉的项目，先概述，再沿连续追问讲清做法和个人贡献。'),
    ('项目答辩与复盘', '完成一次综合模拟，重练标记题，核对简历和面试材料。')
]
# Group / stable key / filename suffix / download label / precise scope.
ITEMS = [
    ('整套资料', 'full', '.pdf', '完整指南', '全部主问题、图解、项目、专项、材料与索引'),
    ('整套资料', 'selected', '-100.pdf', '精选 100 题', '七天题单、口述要点、追问与完整条目链接'),
    ('整套资料', 'projects', '-Projects.pdf', '项目速览', '6 页选方向，一页总览，每个项目一页'),
    ('整套资料', 'diagrams', '-Project-Atlas.pdf', '项目技术图册', f'五个项目，{sum(map(len, DIAGRAMS.values()))} 张技术图，每页一图，附关联题和依据'),
    ('整套资料', 'offline', '.html', '离线练习册', '单文件阅读、图解、搜索、自测与模拟'),
    ('整套资料', 'bundle', '.zip', '完整资料包', '解压后打开「从这里开始」，含全部分册、模板和精选源码'),
]
for key, suffix in zip(COURSES, ['Data-Structures', 'Architecture-CPP', 'OS', 'Networks', 'Math',
                                 'Discrete', 'Databases', 'Machine-Learning']):
    ITEMS.append(('专业课分册', key, '-' + suffix + '.pdf', LABELS[key], '本科题目、口述要点、参考回答与追问'))
ITEMS.extend([
    ('专题分册', 'interview', '-Interview.pdf', '英语与综合', '英语口语、综合面试、英语表达和现场应对'),
    ('专题分册', 'defense', '-Defense.pdf', '项目答辩', '项目地图、项目面试题、科研表达与 AI 专项'),
    ('专题分册', 'coding', '-Coding.pdf', '机试备考', '八个专题、边界用例、C++17 与 Python 3 输入输出'),
    ('简历与汇报', 'engineering', '-Resume-Engineering.pdf', '工程简历样例', '匿名单页，突出业务流程、个人职责和验证'),
    ('简历与汇报', 'engineering-doc', '-Resume-Engineering.docx', '工程简历模板', '可编辑空白 Word，按本人实际经历填写'),
    ('简历与汇报', 'research', '-Resume-Research.pdf', '科研简历样例', '匿名单页，突出研究问题、对照与局限'),
    ('简历与汇报', 'research-doc', '-Resume-Research.docx', '科研简历模板', '可编辑空白 Word，按本人实际经历填写'),
    ('简历与汇报', 'slides', '-Presentation.pptx', '答辩汇报模板', '可编辑演示文稿，含科研、工程两种项目页'),
    ('简历与汇报', 'preview', '-Presentation.pdf', '汇报模板预览', '逐页查看 10 页版式与填写提示'),
    ('冲刺与准备', 'sprint', '-Sprint.pdf', '七天冲刺表', '7 天 100 个不重复题号，留出勾选与复习栏'),
    ('冲刺与准备', 'checklist', '-Checklist.pdf', '面试准备清单', '简历、证明、演示、设备、英语与问题复盘'),
])
ASSETS = {key: NAME + suffix for _, key, suffix, _, _ in ITEMS}
assert len(set(ASSETS.values())) == len(ASSETS) == len(ITEMS)


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace('\r\n', '\n').encode('utf-8'))


def question_url(qid):
    return FILES[int(qid[:2])] + '--q-' + qid


def size_label(size):
    return f'{size / 1048576:.2f} MiB' if size >= 1048576 else f'{size / 1024:.1f} KiB'


def downloads(sizes):
    return [{'group': group, 'id': key, 'file': ASSETS[key], 'label': title, 'scope': scope,
             'size': size_label(sizes[key]) if key in sizes else '', 'url': DOWNLOAD + ASSETS[key]}
            for group, key, _, title, scope in ITEMS]
