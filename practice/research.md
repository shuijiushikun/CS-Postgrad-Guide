[综合面试](../interview/open-questions.md) · [项目准备](../projects/README.md) · [科研简历](../materials/research.md)

# 科研项目怎么讲

讲自己的研究时，可以从一个具体困难说起。原来的方法哪里不够好？你试了什么？实验结果怎样？下面按准备论文、设计实验和介绍个人工作分开整理。

<a id="ex-research-01"></a>

## 读过的论文

挑一篇自己读得最仔细的论文。除了作者想解决的问题，最好还能讲清楚方法图里的一步，或主表里两组结果为什么值得比较。读论文时觉得有疑问的地方，也可以成为面试里很自然的话题。

**追问**　如果只保留一张图或一张表，你会用哪张来解释这篇论文的主要贡献？

[文献追踪 10-18](../interview/open-questions.md#q-10-18) · [引用与证据 14-04](../interview/project-aster.md#q-14-04)

<a id="ex-research-02"></a>

## 研究方向和具体问题

“小目标检测”是研究方向。想把它讲得具体一点，可以说想弄清楚输入图片缩小以后，远处的目标还剩多少像素，漏检主要发生在哪一类目标上。这样就知道该看哪些样本、统计什么结果。

[可验证的问题 10-16](../interview/open-questions.md#q-10-16) · [尺度与检测头 13-02](../interview/project-birds.md#q-13-02)

<a id="ex-research-03"></a>

## 为什么选这个方法作对照

基线就是拿来比较的方法。它可以是大家常用的模型，也可以是项目里已经在用的简单办法。先交代选它的理由，再说比较时用了哪些相同的数据和评价指标。

例如预测电池健康状态，可以先试试直接沿用上一次的观测值。只有两种方法在预测时都能拿到相同的信息，这个比较才有意义。

[模型与窗口 11-04](../interview/project-soh.md#q-11-04) · [时间线](../projects/soh.md#practice)

<a id="ex-research-04"></a>

## 怎样控制实验条件

为了判断数据增强有没有帮助，可以固定数据划分、模型、训练轮数和评价方式，只改变这一种增强。若还调整了学习率，就需要说明这次比较的是两套配置，很难把差异单独归给数据增强。

[增强对照 12-06](../interview/project-underwater.md#q-12-06) · [训练起点 12-10](../interview/project-underwater.md#q-12-10)

<a id="ex-research-05"></a>

## 消融实验

在完整模型里去掉一个模块，观察结果怎么变，可以帮助判断模型有多依赖这一步。两个改动可能互相影响。条件允许时，可以比较原模型、只加 A、只加 B、同时加 A 和 B 四种设置。

**追问**　如果 A 单独使用没效果，和 B 一起用却有提升，怎样解释这个现象？

[模块作用 16-14](../interview/project-common.md#q-16-14) · [分辨率与浅层头](../projects/birds.md#branch)

<a id="ex-research-06"></a>

## 别人怎样复现实验

别人想重跑你的实验，最需要知道数据怎么划分、代码和参数用的是哪一版、指标怎么算。涉及随机初始化时，再说明随机种子和多次运行的波动。若结果不同，可以从同一条样本的预处理结果开始比。

[复核清单 10-23](../interview/open-questions.md#q-10-23) · [随机波动 11-07](../interview/project-soh.md#q-11-07)

<a id="ex-research-07"></a>

## 结果没有达到预期

没有提升也可以讲。说清原本为什么觉得会有用，后来观察到了什么。可以拿一两个误差较大的样本解释排查过程，说明已排除了哪些原因、还有哪些可能。

[异常排查 10-20](../interview/open-questions.md#q-10-20) · [误差指标 08-56](../interview/deep-learning.md#q-08-56)

<a id="ex-research-08"></a>

## 团队分工和个人贡献

先简短介绍团队的目标，再选一项自己做过的工作讲透。要是你负责数据处理，可以讲为什么修改划分方法、如何发现样本重复、修改后哪些结果需要重跑。只说“负责数据处理”，老师很难知道你具体做了什么。

[团队分工 10-24](../interview/open-questions.md#q-10-24) · [具体负责 16-04](../interview/project-common.md#q-16-04)

<a id="ex-research-09"></a>

## 项目还没做完

说到已经完成的部分，可以拿阶段性图表或实际跑通的流程来讲。说到还没做的实验，就交代下一步想比较什么，以及不同结果会怎样影响后面的选择。是否投稿或发表，按实际进度说明。

[证据范围 10-32](../interview/open-questions.md#q-10-32) · [最后一次实验 10-31](../interview/open-questions.md#q-10-31)

## 参考资料

可重复性记录参考 [机器学习可复现性清单 v2.0](https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf)。划分与预处理可核对 [scikit-learn 数据泄漏示例](https://scikit-learn.org/stable/common_pitfalls.html) 和 [按时间切分的假设](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)。按时间留出一段新记录，考察的是能否预测未来。留出一个从未见过的对象，考察的则是换了对象后还能不能预测准。
