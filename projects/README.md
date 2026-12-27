[返回指南](../README.md)

# 项目学习入口

简历上已经有项目，可以直接练[项目通用 22 题](../interview/project-common.md)。想找个案例动手做，先按学过的内容挑一个。也可以[下载 6 页项目速览 PDF](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.2.0/CS-Postgrad-Guide-Projects.pdf)。

<a id="h4"></a>

## 按学过的内容选项目

**深度学习**　[黑马程序员 · 神经网络与深度学习](https://www.bilibili.com/video/BV1c5yrBcEEX/)。学过 CNN，先看[水下垃圾检测](underwater.md)，再看[机场鸟类检测](birds.md)。对时间序列感兴趣，学完 [RNN 和 LSTM](../interview/deep-learning.md#part-17) 后可以看[电池健康估计](soh.md)。

**智能体**　[Datawhale · Hello-Agents](https://hello-agents.datawhale.cc/#/)。了解工具调用和检索后可以看 [Aster 售后助手](aster.md)。想再了解工作流、知识检索和工具调用，可以翻到[第 6、8、10 章](https://github.com/datawhalechina/hello-agents#readme)。

**后端开发**　熟悉 [HTTP 请求](../interview/networks.md#q-03-28)、[数据库事务](../interview/databases.md#q-07-11)与[并发控制](../interview/databases.md#q-07-13)，可以直接看 [TicketFlow 票务后端](ticketflow.md)。

<a id="h0"></a>

## 深度学习项目

| 项目 | 要解决的问题 | 可以动手做的练习 |
| --- | --- | --- |
| [水下垃圾检测](underwater.md) | 识别照片里的垃圾，标出类别和位置 | 调整置信度阈值，核对误检和漏检 |
| [机场鸟类检测](birds.md) | 减少远处鸟类的漏检 | 对照输入尺寸，设计小目标检测实验 |
| [电池健康状态估计](soh.md) | 用短时放电数据预测电池健康状态 | 画出历史窗口与预测目标的时间线 |

学过图像分类但没做过检测，可以先看[类别与位置如何一起预测](../interview/deep-learning.md#q-08-58)。两个视觉项目选一个即可。水下项目重在数据与错误分析，鸟类项目重在尺度和视频场景。

<a id="h1"></a>

## 智能体与后端项目

| 项目 | 要解决的问题 | 可以动手做的练习 |
| --- | --- | --- |
| [Aster 电商售后 Agent](aster.md) | 查询订单、确认退款、处理换货 | 设计对话用例，标出允许执行的操作 |
| [TicketFlow 票务后端](ticketflow.md) | 防止超卖和重复扣票 | 推演请求、票据状态和库存变化 |

<a id="h2"></a>

## 写进简历前的准备

1. **准备项目介绍。** 合上流程图，用自己的话说一遍项目给谁用，解决了什么问题，从输入到结果经过了哪些步骤。
2. **留下能展示的材料。** 可以是你画的系统架构图、自己设计的测试用例，或一张标明实验条件的结果表。
3. **写清自己的工作。** 只读过案例，可以拿来练口述。设计过方案，就写具体设计。亲自跑过实验，再写测试条件、实测结果和局限。团队项目要分清哪些工作是你负责的。

<a id="questions"></a>

## 项目面试题库

[项目通用 22 题](../interview/project-common.md) · [项目自测 46 问](../interview/oral-index.md#set-4) · [综合面试](../interview/open-questions.md#part-28)

五个项目共 54 道专项题。每个项目都从介绍、做法、分工、难点和结果讲起，后面再看技术追问。

[水下垃圾检测](../interview/project-underwater.md) · [机场鸟类检测](../interview/project-birds.md) · [电池 SOH](../interview/project-soh.md) · [Aster](../interview/project-aster.md) · [TicketFlow](../interview/project-ticketflow.md)

<!-- links -->

<a id="diagrams"></a>

## 项目技术图解

[下载项目技术图册 PDF](https://github.com/shuijiushikun/CS-Postgrad-Guide/releases/download/v2.2.0/CS-Postgrad-Guide-Project-Atlas.pdf) · 每张图都附有对应面试题。工程图依据公开仓库，电池图依据精简实现，检测图用公开模型配置与示意样本。

| 项目 | 从业务到技术 |
| --- | --- |
| [水下垃圾检测](underwater.md) | [业务流程](underwater.md#h0) · [坐标转换](underwater.md#tech-labels) · [三尺度结构](underwater.md#tech-network) · [错误计数](underwater.md#tech-matching) |
| [机场鸟类检测](birds.md) | [业务流程](birds.md#h0) · [目标尺度](birds.md#tech-pixels) · [P2 结构](birds.md#tech-network) · [四组对照](birds.md#tech-ablation) · [事件触发](birds.md#tech-events) |
| [电池 SOH](soh.md) | [业务流程](soh.md#h0) · [样本窗口](soh.md#tech-window) · [LSTM 结构](soh.md#tech-model) · [分布对齐](soh.md#tech-transfer) |
| [Aster 售后助手](aster.md) | [业务流程](aster.md#h0) · [系统架构](aster.md#tech-architecture) · [知识检索](aster.md#tech-retrieval) · [确认与审批](aster.md#tech-approval) · [会话并发](aster.md#tech-turns) |
| [TicketFlow 票务后端](ticketflow.md) | [业务流程](ticketflow.md#h0) · [服务架构](ticketflow.md#tech-architecture) · [投递补偿](ticketflow.md#tech-dispatch) · [票据状态](ticketflow.md#tech-reservation) · [余票版本](ticketflow.md#tech-replica) |

<a id="routes"></a>

## 按项目练习答辩

想复习原理，点“相关面试题”，按项目步骤查专业课和项目题。想练口头表达，点“连续追问”，从介绍项目开始练 8 道题。

| 基础与项目 | 练习重点 | 入口 |
| --- | --- | --- |
| CNN · 水下垃圾检测 | 对照不同阈值下的误检和漏检 | [相关面试题](underwater.md#map) · [连续追问](underwater.md#chain) |
| CNN · 机场鸟类检测 | 区分单帧检测和视频事件 | [相关面试题](birds.md#map) · [连续追问](birds.md#chain) |
| LSTM · 电池 SOH | 画出预测时刻和获得标签的时刻 | [相关面试题](soh.md#map) · [连续追问](soh.md#chain) |
| Hello-Agents · Aster | 区分查询和办理，解释如何恢复审批 | [相关面试题](aster.md#map) · [连续追问](aster.md#chain) |
| HTTP 与事务 · TicketFlow | 分析重复提交和超时释放 | [相关面试题](ticketflow.md#map) · [连续追问](ticketflow.md#chain) |

[匿名简历与空白模板](../materials/README.md) · [答辩汇报](../materials/presentation.md) · [准备清单](../materials/checklist.md)

<a id="h3"></a>

## 可选资料

[电池实验与中文注释](../research/battery-soh/) · [Aster 界面与仓库](https://github.com/shuijiushikun/Aster) · [TicketFlow 系统设计](https://github.com/shuijiushikun/TicketFlow)
