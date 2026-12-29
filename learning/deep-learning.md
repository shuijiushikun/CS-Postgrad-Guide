[学习路线](README.md) · [开发与实验工具](README.md#tools)

# 深度学习路线

先学会训练一个小模型，再从图像、时序和语言模型里挑一个方向。已经用过 PyTorch，可以直接跳到感兴趣的部分。

[训练入门](#start) · [图像检测](#vision) · [时序预测](#series) · [语言模型](#language) · [准备面试](#interview)

<a id="start"></a>

## 跟着黑马课程跑一次训练

打开[黑马程序员《神经网络与深度学习》](https://www.bilibili.com/video/BV1c5yrBcEEX/)。Python 不熟的话，先补[函数、列表和字典](https://docs.python.org/zh-cn/3/tutorial/)。

- **Day 01～05**　看 PyTorch、神经网络、反向传播和优化器。跟着做一次线性回归，试试改变学习率。
- **Day 06～07**　跟着做图像分类，弄清楚训练集和验证集各用来做什么。想做时间序列，可以接着看 Day 07 的 RNN。

能换一批数据做预测，说清损失函数衡量什么、优化器更新什么，就可以选一个方向动手了。

[PyTorch 入门示例](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) · [训练基础面试题](../interview/deep-learning.md#part-1) · [本机安装和云端算力](README.md#tools)

<a id="vision"></a>

## 图像检测 · 从分类到画框

学过 CNN 后，选看斯坦福 [CS231n](https://cs231n.stanford.edu/schedule.html) 的卷积网络和目标检测部分。对照 [YOLO 检测示例](https://docs.ultralytics.com/zh/tasks/detect/)，看看模型如何同时给出物体的位置、类别和置信度。

- **[水下垃圾检测](../projects/underwater.md)**　适合第一次接触目标检测。先看[标注怎样还原到图片上](../projects/underwater.md#tech-labels)，再对[同一组预测调节阈值](../projects/underwater.md#practice)，观察哪件垃圾漏掉了，哪块礁石被误认成了垃圾。
- **[机场鸟类检测](../projects/birds.md)**　适合已经做过检测的同学。先看[远处的鸟缩小后还剩多少像素](../projects/birds.md#tech-pixels)，再[设计对照实验](../projects/birds.md#tech-ablation)。这是离线方案案例，没有项目源码或现场实测结果。

可以留一张标了误检和漏检的对比图，面试时用它解释自己为什么选这个阈值。

<a id="series"></a>

## 时序预测 · 用历史记录估计电池健康

接着看黑马课程的 RNN 部分，再选看 [CS231n 的循环神经网络](https://cs231n.stanford.edu/schedule.html)一讲，重点看 LSTM 怎样保留过去的信息。

在[电池健康状态估计](../projects/soh.md)里，先画出[输入窗口和预测时刻](../projects/soh.md#tech-window)，再比较[普通 LSTM 和带注意力的模型](../projects/soh.md#tech-model)。想动手时，可以从[带中文注释的精简代码](../research/battery-soh/)里的滑动窗口示例开始。

把一块电池的记录按时间排开，标出做预测时已经知道的数据。能指出哪些信息要到下一次放电后才出现，就能讲清楚怎样避免把答案提前交给模型。

<a id="language"></a>

## 语言模型 · 试着训练一个小型 GPT

先看斯坦福 [CS224n](https://web.stanford.edu/class/cs224n/) 的语言模型、注意力和 Transformer 部分。用一句短文本画出每个位置能看到哪些词，再读[斯坦福 CS336](https://cs336.stanford.edu/) 的[第一次作业](https://github.com/stanford-cs336/assignment1-basics)，选做分词、模型和训练循环。

可以拿自己写的几段短文做个小实验。留一段做验证，用其余的文字训练模型，每次只预测下一个字符。先看它能否记住几行文字，再试试没见过的句子。

想做对比的话，让 RNN 和小型 Transformer 使用同样的词表和数据划分，比较验证损失和生成样例。记下模型大小和训练条件，面试时更容易解释两者的差别。

[Transformer 面试题](../interview/deep-learning.md#part-40) · [大语言模型面试题](../interview/deep-learning.md#part-47)

<a id="interview"></a>

## 把实验讲清楚

挑一张自己做的图，讲清任务、数据、方法和结果。再挑一个没做好的样本，解释你怀疑的原因，以及准备怎样验证。只做了方案设计，就把实验思路和预期观察写清楚。

[科研简历样例](../materials/research.md) · [科研项目怎么讲](../practice/research.md) · [练项目追问](../projects/README.md#routes)
