[![计算机保研与考研复试指南](docs/cover.svg)](https://shuijiushikun.github.io/CS-Postgrad-Guide/)

[**在线阅读**](https://shuijiushikun.github.io/CS-Postgrad-Guide/)　·　[精选 100 题](https://shuijiushikun.github.io/CS-Postgrad-Guide/#selected)　·　[模拟面试](https://shuijiushikun.github.io/CS-Postgrad-Guide/#mock)　·　[简历与材料](https://shuijiushikun.github.io/CS-Postgrad-Guide/#materials)　·　[下载中心](https://shuijiushikun.github.io/CS-Postgrad-Guide/#downloads)

<!-- downloads -->

共 **504 道主问题**，404 道有参考回答，其余结合个人情况作答。精选 100 题沿用主库题号。另有 36 项原创专项练习和 114 条原创追问。

[完整 PDF · 6.64 MiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide.pdf) · [精选 100 PDF · 881.2 KiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide-100.pdf) · [6 页项目速览 · 599.3 KiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide-Projects.pdf) · [项目技术图册 · 1.72 MiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide-Project-Atlas.pdf) · [离线 HTML · 1.80 MiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide.html) · [完整资料 ZIP · 15.22 MiB](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide.zip)

<!-- /downloads -->

## 按学过的内容选项目

| 学习入口 | 适合的项目 | 可以自己完成的练习 |
| --- | --- | --- |
| [黑马程序员 · 深度学习](https://www.bilibili.com/video/BV1c5yrBcEEX/) 的 CNN 部分 | [水下垃圾检测](projects/underwater.md)、[机场鸟类检测](projects/birds.md) | 比较阈值变化下的误检与漏检，画小目标对照方案 |
| [RNN 与 LSTM](interview/deep-learning.md#q-08-20) | [电池健康状态估计](projects/soh.md) | 标出历史窗口、标签与预测时点 |
| [Datawhale · Hello-Agents](https://hello-agents.datawhale.cc/#/) | [Aster 售后 Agent](projects/aster.md) | 推演咨询、确认、取消和审批恢复 |
| [HTTP](interview/networks.md#q-03-28)、[事务与并发](interview/databases.md#q-07-13) | [TicketFlow 票务后端](projects/ticketflow.md) | 画出并发预订与超时释放的状态变化 |

先看[项目总览](projects/README.md)，再从[项目介绍与分工](interview/project-common.md)开始。五个项目配有 5 张业务流程图和 [18 张技术图](projects/README.md#diagrams)，可切换场景、查看知识地图并练习连续追问。写简历时请区分案例研读、独立设计、实际复现和部署。

## 按需要查资料

| 方向 | 入口 |
| --- | --- |
| 专业课 | [数据结构](interview/data-structures.md) · [计算机组成与 C++](interview/architecture-cpp.md) · [操作系统](interview/os.md) · [计算机网络](interview/networks.md) |
| 数学与 AI | [数学](interview/math.md) · [离散数学](interview/discrete.md) · [数据库](interview/databases.md) · [机器学习与深度学习](interview/deep-learning.md) |
| 口述与答辩 | [英语口语](interview/english.md) · [综合面试](interview/open-questions.md) · [科研表达](practice/research.md) · [英语表达](practice/english.md) · [现场应对](practice/situations.md) |
| 机试与专项 | [八类机试练习](coding/README.md) · [AI 专项](practice/ai.md) · [基础图解](interview/atlas.md) · [技术依据](practice/references.md) |
| 材料 | [工程简历](materials/engineering.md) · [科研简历](materials/research.md) · [汇报模板](materials/presentation.md) · [准备清单](materials/checklist.md) |
| 复习 | [精选题单](interview/selected.md) · [七天冲刺](https://shuijiushikun.github.io/CS-Postgrad-Guide/#sprint) · [自测卡片](https://shuijiushikun.github.io/CS-Postgrad-Guide/#cards) · [复习记录](https://shuijiushikun.github.io/CS-Postgrad-Guide/#record) |
| 索引 | [基础课 525 种问法](interview/source-index.md) · [口述自测 239 条](interview/oral-index.md) |

[网站](https://shuijiushikun.github.io/CS-Postgrad-Guide/)与离线练习册都可按 `/` 搜题号、问法、回答和追问。免登录，不录音，不调用模型。记录保存在当前浏览器，换设备或清除数据前请导出 JSON。题目分级只作复习建议，具体考核以院校通知为准。

[全部分册与模板](DOWNLOADS.md) · [提交纠错](https://github.com/shuijiushikun/CS-Postgrad-Guide/issues/new?template=correction.md) · [贡献说明](CONTRIBUTING.md) · [构建方法](tools/README.md)

## 使用许可

- 原创文档、题库、图解和模板采用 [CC BY-NC-SA 4.0](LICENSE)。仅限非商业使用，请署名、附许可链接、注明修改并按相同方式共享改编作品。
- [电池示例代码](research/battery-soh/)采用 [MIT](research/battery-soh/LICENSE)，分发时保留版权和许可声明。外链课程、论文、数据与其他仓库按各自许可使用。
- 署名可写作 [《计算机保研与考研复试指南》](https://github.com/shuijiushikun/CS-Postgrad-Guide) · shuijiushikun 及贡献者 · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。
