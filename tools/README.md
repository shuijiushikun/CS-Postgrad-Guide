# 内容更新与构建

在 [GitHub 仓库](https://github.com/shuijiushikun/CS-Postgrad-Guide) 根目录运行命令。完整下载包以阅读和练习为主，修改网站时请使用仓库中的 `tools/` 与 `docs/`。构建只读公开资料，不需要账号或私人附件。

## 改哪一份

| 内容 | 文件 | 核对重点 |
| --- | --- | --- |
| 面试题 | `interview/*.md` | 保留面试题编号和 `q-` 锚点。通用回答放在折叠区内，个人题只给回答思路与追问。 |
| 分级和精选 | [review.tsv](../interview/review.tsv) | 一行一个面试题。`level` 取必会、进阶、拓展。`day` 为 1 到 7 表示进入对应天，0 表示不入选。`cue` 为回答要点或个人题的回答思路。`original` 为补充追问，无补充时填写短横线。 |
| 学习路线与工具 | [学习路线](../learning/README.md) 和同目录三篇路线 | 保留各节锚点。工具清单每行的第一个链接也用于首页。学生优惠以官方活动页为准，调整时同步核对领取条件与入口。 |
| 项目 | `projects/` 与 `interview/project-*.md` | 保留开场、相关面试题、案例和连续追问的编号。对照表是网站可切换练习的输入。 |
| 项目技术图 | `projects/flows/` 与 `tools/catalog.py` 中的 `DIAGRAMS` | 每节保留 `tech-名称` 锚点、读图说明、内嵌本地 SVG 和关联题。实现细节指向对应提交，推演与实测分开。图册和题目反向链接由这些小节生成。 |
| 各主题练习 | `practice/` | 保留各节锚点，说明练习方法、可能的追问与技术依据。 |
| 机试备考 | `coding/README.md` | 保留力扣 Hot 100、AtCoder 和 PGCode 三个入口及简短用途。 |
| 简历与汇报 | `materials/` | 只用已脱敏的空白模板和样例，保留获准展示的校名和校徽。更新 Word 后同步导出 PDF、网页预览和文字版，检查文档属性、外链、批注、备注和媒体。 |
| 阅读器 | `tools/web/` 与 `tools/reader.py` | 编辑 CSS、脚本或模板，避免手改生成的 HTML。脚本和字体不依赖网络。 |
| 文件名与出场顺序 | `tools/catalog.py` | 题目和资料页保持稳定的链接，分册、网站、下载中心与整包共用一份清单。 |

[精选题单](../interview/selected.md)与网页由资料生成。`tools/content.py` 检查题号、追问、分组和索引完整性。纠错时只改必要的内容。改变题量后，同步核对题目计数、分享链接和七天安排。精选 100 题中有 10 道案例题。七天冲刺默认练 90 题，选一个案例再加 2 题，选择所有案例时练全部 100 题。

## 本地阅读和检查

建议使用 Python 3.11 或以上的独立环境。在仓库根目录运行以下命令。

```sh
python -m pip install -r tools/requirements.txt
python tools/build.py site
python tools/check.py
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

用浏览器访问本机的 8000 端口。只生成网站时复用已发布资料的 `tools/sizes.json`，无需启动浏览器或打印 PDF。检查题号、别名、追问搜索、移动端、图解、资料下载、计时与复盘，尤其检查原有直达链接。测试导入和清空请用单独的浏览器环境，避免影响自己的复习记录。

## 重新生成全部可下载文件

请安装中文字体，如微软雅黑、苹方或 Noto Sans CJK SC。浏览器和字形变化可能影响分页，需复核渲染效果。使用仓库外的独立输出目录，保证目录中没有其他同名文件。

```sh
python -m playwright install chromium
python tools/build.py all --out ../guide-downloads
python tools/check.py --out ../guide-downloads
```

已安装 Chrome 时可跳过安装浏览器，在 `build.py all` 命令末尾加 `--channel chrome`。单独运行 `books` 生成各分册。`package` 使用同一批刚生成的 PDF，复制公开模板、生成离线页面与 ZIP，并更新网站、下载表和 README 的下载段。不要混用不同批次文件。

两套简历分别提供空白 Word、样例 Word 和样例 PDF，统一从 `materials/templates/` 复制。网页预览是这四份 Word 的 A4 实排图，放在 `docs/previews/`。替换资料时用 Word 检查排版和换图，清理元数据，逐一检查所有内嵌图片和联系方式，再更新 `resume-checksums.json` 里的 SHA-256。校徽、题字等学校标识仅用于展示本校简历版式。

项目速览保持每个项目一页。完整指南及项目答辩分册收录技术图，横向图册由 `tools/atlas.py` 单独排版。打印材料需核对目录页码、页边、书签、图表、中文字体与站内外链接。解压 ZIP 后，在断网环境打开「从这里开始.html」，试一次选题、追问、复盘和备份。脚本不会上传文件或发布版本。

## 内容安全

不把真实个人材料、浏览器备份、受限数据或任何凭据放入仓库。检查简历和模板的正文、可复制文本、文档属性、书签、嵌入媒体、批注与隐藏内容。发布资料只从明确列出的文件生成，新增附件时先确认使用权限和脱敏情况。提交前检查变更与生成文件，保留原有文档及代码的许可与署名。
