[返回指南](../README.md)

# 项目学习入口

[下载 6 页项目速览 PDF](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide-Projects.pdf) · [简历准备](#h2) · [项目面试题](#questions)

<a id="h4"></a>

## 学完哪部分，可以做哪个项目？

**深度学习**　[黑马程序员 · 神经网络与深度学习](https://www.bilibili.com/video/BV1c5yrBcEEX/)。学过 CNN，先看[水下垃圾检测](underwater.md)，再看[机场鸟类检测](birds.md)。偏好时间序列，学完 RNN 再补 [LSTM](../interview/deep-learning.md#q-08-20)，从[电池健康估计](soh.md)开始。

**智能体**　[Datawhale · Hello-Agents](https://hello-agents.datawhale.cc/#/)。了解工具调用和检索后就能看 [Aster 售后助手](aster.md)。想弄清工作流、知识检索和工具连接，可按需查阅[第 6、8、10 章](https://github.com/datawhalechina/hello-agents#readme)。

**后端开发**　熟悉 [HTTP 请求](../interview/networks.md#q-03-28)、[数据库事务](../interview/databases.md#q-07-11)与[并发控制](../interview/databases.md#q-07-13)，可以直接看 [TicketFlow 票务后端](ticketflow.md)。

<a id="h0"></a>

## 深度学习项目

| 项目 | 要解决的问题 | 可以动手做的练习 |
| --- | --- | --- |
| [水下垃圾检测](underwater.md) | 一张图里有哪些垃圾，分别在哪儿？ | 调整置信度阈值，核对误检和漏检 |
| [机场鸟类检测](birds.md) | 远处的鸟缩小后还剩几个像素？ | 对照输入尺寸，设计小目标检测实验 |
| [电池健康状态估计](soh.md) | 只有放电片段，怎样估计后续容量衰减？ | 画出历史窗口与预测目标的时间线 |

学过图像分类但没做过检测，可以先看[类别与位置如何一起预测](../interview/deep-learning.md#q-08-58)。两个视觉项目选一个即可。水下项目重在数据与错误分析，鸟类项目重在尺度和视频场景。

<a id="h1"></a>

## 智能体与后端项目

| 项目 | 要解决的问题 | 可以动手做的练习 |
| --- | --- | --- |
| [Aster 电商售后 Agent](aster.md) | 顾客只是咨询，还是已确认办理？ | 设计对话用例，标出允许执行的操作 |
| [TicketFlow 票务后端](ticketflow.md) | 两人抢最后一张票，遇到重试怎么办？ | 推演请求、票据状态和库存变化 |

<a id="h2"></a>

## 从练习到简历

1. **讲清场景。** 遮住流程图，用自己的话说清谁遇到了什么问题、系统收到了什么、最后给出什么结果。
2. **留下作品。** 选一个分支改动条件，做一张对照表、画一张状态图或准备一组测试用例。能说明哪一步会变、为什么变，就是面试时可以展开讲的内容。
3. **写明贡献。** 如果只读过案例，先用它练习面试。亲自画过流程、设计过用例，可以写“案例分析”或“方案设计”。真正运行过实验再写复现条件、实测结果和局限。团队成果与自己负责的部分分开写。

简历可以用一句话串起来。针对「具体场景」，用「方法」完成「本人做的工作」，通过「对照或检查」得到「可以展示的结果」。

<a id="questions"></a>

## 项目面试题库

[项目通用 22 题](../interview/project-common.md) · [项目自测 46 问](../interview/oral-index.md#set-4) · [综合面试](../interview/open-questions.md#part-28)

五个项目共 54 道专项题。每个项目先从介绍、做法、分工、困难与结果开始，再看技术追问。

[水下垃圾检测](../interview/project-underwater.md) · [机场鸟类检测](../interview/project-birds.md) · [电池 SOH](../interview/project-soh.md) · [Aster](../interview/project-aster.md) · [TicketFlow](../interview/project-ticketflow.md)

<!-- links -->

<a id="diagrams"></a>

## 项目技术图解

[下载项目技术图册 PDF](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.1.0/CS-Postgrad-Guide-Project-Atlas.pdf) · 每张图都附有对应面试题。工程图依据公开仓库，电池图依据精简实现，检测图用公开模型配置与示意样本。

| 项目 | 从业务到技术 |
| --- | --- |
| [水下垃圾检测](underwater.md) | [业务流程](underwater.md#h0) · [坐标转换](underwater.md#tech-labels) · [三尺度结构](underwater.md#tech-network) · [错误计数](underwater.md#tech-matching) |
| [机场鸟类检测](birds.md) | [业务流程](birds.md#h0) · [目标尺度](birds.md#tech-pixels) · [P2 结构](birds.md#tech-network) · [四组对照](birds.md#tech-ablation) · [事件触发](birds.md#tech-events) |
| [电池 SOH](soh.md) | [业务流程](soh.md#h0) · [样本窗口](soh.md#tech-window) · [LSTM 结构](soh.md#tech-model) · [分布对齐](soh.md#tech-transfer) |
| [Aster 售后助手](aster.md) | [业务流程](aster.md#h0) · [系统架构](aster.md#tech-architecture) · [知识检索](aster.md#tech-retrieval) · [确认与审批](aster.md#tech-approval) · [会话并发](aster.md#tech-turns) |
| [TicketFlow 票务后端](ticketflow.md) | [业务流程](ticketflow.md#h0) · [服务架构](ticketflow.md#tech-architecture) · [投递补偿](ticketflow.md#tech-dispatch) · [票据状态](ticketflow.md#tech-reservation) · [余票版本](ticketflow.md#tech-replica) |

<a id="routes"></a>

## 从流程练到答辩

先按基础选一个方向，沿图说明一条完整业务，再去题库核对关键原理。每张知识地图都把业务步骤、基础题、项目追问和能单独完成的作品放在同一行。

| 基础与项目 | 选择这项练习的理由 | 入口 |
| --- | --- | --- |
| CNN · 水下垃圾检测 | 想用一张表讲清错误分析与阈值取舍 | [知识地图](underwater.md#map) · [连续追问](underwater.md#chain) |
| CNN · 机场鸟类检测 | 想设计小目标实验，区分帧和事件 | [知识地图](birds.md#map) · [连续追问](birds.md#chain) |
| LSTM · 电池 SOH | 想用时间线讲清何时能拿到标签 | [知识地图](soh.md#map) · [连续追问](soh.md#chain) |
| Hello-Agents · Aster | 想练工具边界、确认与审批恢复 | [知识地图](aster.md#map) · [连续追问](aster.md#chain) |
| HTTP 与事务 · TicketFlow | 想推演并发、重试与释放 | [知识地图](ticketflow.md#map) · [连续追问](ticketflow.md#chain) |

[匿名简历与空白模板](../materials/README.md) · [答辩汇报](../materials/presentation.md) · [准备清单](../materials/checklist.md)

<a id="h3"></a>

## 可选资料

[电池实验与中文注释](../research/battery-soh/) · [Aster 界面与仓库](https://github.com/shuijiushikun/Aster) · [TicketFlow 系统设计](https://github.com/shuijiushikun/TicketFlow)
