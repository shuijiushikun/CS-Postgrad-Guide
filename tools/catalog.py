"""Shared reading order, paths, and download names. Public files only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
VERSION = 'v2.2.1'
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
ROUTES = {'route-dl': 'deep-learning', 'route-agent': 'agent', 'route-backend': 'backend'}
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
    '英语面试', '数学', '计算机网络', '操作系统', '数据结构', '计算机组成与 C++', '数据库',
    '机器学习与深度学习', '离散数学', '综合面试', '电池 SOH 答辩', '水下垃圾检测答辩',
    '机场鸟类检测答辩', 'Aster 答辩', 'TicketFlow 答辩', '项目通用问题']))
LABELS.update({
    'home': '阅读首页', 'search': '搜索与筛选', 'selected': '精选 100 题', 'atlas': '基础图解',
    'sprint': '七天冲刺', 'record': '复习记录', 'mock': '模拟面试', 'cards': '自测卡片',
    'downloads': '下载中心', 'materials': '简历与材料', 'resume-engineering': '工程简历',
    'resume-research': '科研简历', 'presentation': '面试汇报', 'checklist': '面试准备清单',
    'learning': '学习路线', 'route-dl': '深度学习路线', 'route-agent': 'AI Agent 路线',
    'route-backend': '后端开发路线', 'projects': '项目案例', 'underwater': '水下垃圾检测', 'birds': '机场鸟类检测',
    'soh': '电池健康状态估计', 'aster': 'Aster 售后 Agent', 'ticketflow': 'TicketFlow 票务后端',
    'coding': '机试备考', 'spoken': '英语口语练习', 'situations': '面试时如何应对', 'research-practice': '科研项目怎么讲',
    'ai': 'AI 常见考点', 'references': '参考资料', 'source-index': '基础课题目索引',
    'oral-index': '更多面试问法', 'contribute': '贡献与纠错',
})
GROUPS = [
    ('复试准备', ['learning', 'projects', 'project-common', 'english', 'open-questions', 'coding', 'materials']),
    ('复习与自测', ['selected', 'sprint', 'cards', 'mock', 'record']),
    ('专业课', COURSES + ['atlas', 'ai']),
    ('常用资料', ['checklist', 'source-index', 'oral-index', 'references', 'contribute'])
]
PATHS = {i: f'interview/{i}.md' for i in FILES[1:] + ['source-index', 'oral-index', 'atlas', 'selected']}
PATHS.update({i: f'projects/{i}.md' for i in PROJECTS})
PATHS.update({key: f'learning/{name}.md' for key, name in ROUTES.items()})
PATHS.update({
    'learning': 'learning/README.md',
    'projects': 'projects/README.md', 'coding': 'coding/README.md', 'contribute': 'CONTRIBUTING.md',
    'materials': 'materials/README.md', 'resume-engineering': 'materials/engineering.md',
    'resume-research': 'materials/research.md', 'presentation': 'materials/presentation.md',
    'checklist': 'materials/checklist.md', 'spoken': 'practice/english.md', 'ai': 'practice/ai.md',
    'research-practice': 'practice/research.md', 'situations': 'practice/situations.md',
    'references': 'practice/references.md',
})
DAYS = [
    ('数据结构、计算机组成与 C++', '复习常见算法、内存管理和 C++。时间紧时，优先看报考专业要求的部分。'),
    ('操作系统、计算机网络', '把容易混淆的概念放在一起比较，试着用自己的话解释区别。'),
    ('数学、离散数学', '回顾定义和公式，想一想它们在什么条件下成立。'),
    ('数据库、机器学习', '结合自己的课程和项目选题，补上不熟悉的知识点。'),
    ('英语、综合面试', '把自我介绍说一遍，再练习回答老师可能接着问的问题。'),
    ('介绍自己的项目', '从简历里选一个项目，讲清它做什么、怎么做、你负责什么。下面五个案例选读即可。'),
    ('项目追问与复盘', '再讲讲遇到的困难和解决办法。案例按需选读，最后重练没答好的题。')
]
# Group / stable key / filename suffix / download label / precise scope.
ITEMS = [
    ('整套资料', 'full', '.pdf', '完整指南', '全部面试题、项目图解、机试网站、简历与备考材料'),
    ('整套资料', 'selected', '-100.pdf', '精选 100 题', '七天题单、回答要点、追问与完整条目链接'),
    ('整套资料', 'projects', '-Projects.pdf', '项目速览', '6 页选方向，一页总览，每个项目一页'),
    ('整套资料', 'diagrams', '-Project-Atlas.pdf', '项目技术图册', f'五个项目，{sum(map(len, DIAGRAMS.values()))} 张技术图，每页一图，附关联题和依据'),
    ('整套资料', 'offline', '.html', '离线练习册', '单文件阅读、图解、搜索、自测与模拟'),
    ('整套资料', 'bundle', '.zip', '完整资料包', '解压后打开「从这里开始」，含全部分册、模板和精选源码'),
]
for key, suffix in zip(COURSES, ['Data-Structures', 'Architecture-CPP', 'OS', 'Networks', 'Math',
                                 'Discrete', 'Databases', 'Machine-Learning']):
    ITEMS.append(('专业课分册', key, '-' + suffix + '.pdf', LABELS[key], '本学科面试题、回答要点、参考回答与追问'))
ITEMS.extend([
    ('专题分册', 'interview', '-Interview.pdf', '英语与综合', '英语问答、个人经历、报考规划与临场应对'),
    ('专题分册', 'defense', '-Defense.pdf', '项目答辩', '五个项目的原理、图解和面试问题，附科研与 AI 练习'),
    ('专题分册', 'coding', '-Coding.pdf', '机试备考', '力扣 Hot 100、AtCoder 和 PGCode 的使用建议与直达链接'),
    ('简历与汇报', 'engineering-doc', '-Resume-Engineering.docx', '工程简历空白模板', '居中姓名、横排联系方式，预留两段开发项目'),
    ('简历与汇报', 'engineering-sample', '-Resume-Engineering-Sample.docx', '工程简历可编辑样例', '参考项目介绍和分工的写法，直接替换成自己的经历'),
    ('简历与汇报', 'engineering', '-Resume-Engineering.pdf', '工程简历样例', '单页排版，含专业技能、两段项目经历和获奖荣誉'),
    ('简历与汇报', 'research-doc', '-Resume-Research.docx', '科研简历空白模板', '河北工业大学校徽、学院页眉、照片位和双栏竞赛获奖'),
    ('简历与汇报', 'research-sample', '-Resume-Research-Sample.docx', '科研简历可编辑样例', '两段科研经历，分开写项目简介和个人贡献'),
    ('简历与汇报', 'research', '-Resume-Research.pdf', '科研简历样例', '单页排版，含时序预测和图像检测两段实验'),
    ('简历与汇报', 'slides', '-Presentation.pptx', '面试汇报模板', '可编辑演示文稿，含科研、工程两种项目页'),
    ('简历与汇报', 'preview', '-Presentation.pdf', '汇报模板预览', '逐页查看 10 页版式与填写提示'),
    ('冲刺与准备', 'sprint', '-Sprint.pdf', '七天冲刺表', '按天勾选复习进度，项目案例可选'),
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
