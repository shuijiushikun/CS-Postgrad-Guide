[项目学习入口](README.md) · [返回指南](../README.md)

# 锂电池健康状态估计

电池用久了，可用容量会逐渐变小。日常使用中很少每次都把电放完，这个项目用几段放电记录估计下一次循环的电池健康状态（SOH）。学过循环神经网络（RNN）和 LSTM 就可以读。

<a id="h0"></a>

## 从历史放电片段到下一次预测

![历史放电片段提取特征后按时间顺序输入 LSTM。预测下一有效循环的 SOH，待完整放电测得容量后计算实际 SOH，再对照两者。](flows/soh.svg)

<a id="h1"></a>

## 容量、时间窗口和预测目标

**从容量到健康状态。** 容量型 SOH 等于实测可用容量除以参考容量。假设参考容量为 2.0 Ah，同等条件下测得 1.6 Ah，对应的 SOH 为 80%。

**从片段到预测。** 从 NASA 电池放电记录里截取片段，记下每段的时长和最高温度，再对电流做时间积分算出这段放出的电量。[LSTM](../interview/deep-learning.md#q-08-20) 按先后顺序读入这些特征，预测下一个有效循环的 SOH。等这次放电结束，才能用实际容量检查预测准不准。

**模型比较。** 先比较短片段与完整曲线的预测效果，再把[长期衰减趋势](../interview/project-soh.md#q-11-05)纳入训练目标。换一块电池时，再比较直接预测和用新电池的无标签片段调整模型两种做法。

<!-- technical -->

<a id="tech-window"></a>

## 采样片段与标签时间线

一列代表一次有效放电。图中用前五次预测第六次，窗口右移一步，就变成用第二至第六次预测第七次。后面的练习把五次缩成三次，方便在纸上画。

![每次有效放电提取时长、片段容量和最高温度。精简实现用连续五个有效片段预测下一次健康状态，完整放电容量只参与计算标签及参考尺度。](flows/soh-window.svg)

**关联题**　[11-01](../interview/project-soh.md#q-11-01) · [11-03](../interview/project-soh.md#q-11-03) · [11-09](../interview/project-soh.md#q-11-09)　｜　[片段与窗口](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/preprocessing.py) · [样本入口](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/soh_experiment.py)

<a id="tech-model"></a>

## LSTM 结构与注意力对照

一个样本有五行，每行记录一次放电的三个特征。基础模型用 LSTM 最后一步的 64 维输出预测 SOH。加上注意力后，模型还能根据相关程度给前几步的输出分配不同的权重。

![批量输入形状为 B × 5 × 3，两层 LSTM 输出 B × 5 × 64。基线取末步，对照模型先做四头自注意力，两者都用相同结构的回归头。](flows/soh-model.svg)

**关联题**　[11-04](../interview/project-soh.md#q-11-04) · [08-20](../interview/deep-learning.md#q-08-20)　｜　[两种模型](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/models.py) · [PyTorch LSTM](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html)

<a id="tech-transfer"></a>

## 趋势约束与跨电池迁移

先让预测值接近实测值，再对相邻循环的预测值上升、偏离双指数衰减曲线这两种情况加上惩罚。每块电池单独计算趋势。跨电池迁移时，再尝试让两组数据的特征分布更接近。

![三块源电池分别训练和验证。MMD 模式用目标电池早期无标签特征对齐隐藏表示，选择模型只看源域验证误差，最后在目标电池后段评估。](flows/soh-transfer.svg)

**关联题**　[11-05](../interview/project-soh.md#q-11-05) · [11-06](../interview/project-soh.md#q-11-06)　｜　[训练与选模](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/soh_experiment.py) · [损失定义](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/losses.py)

<!-- /technical -->

<a id="practice"></a>

## 输入和标签的时间顺序

用连续三个历史片段预测第 4 次循环。假设模型在第 3 次结束时给出预测。

| 可用信息 | 能否使用 | 判断依据 |
| --- | --- | --- |
| 第 1 至 3 次片段 | 可以作为输入 | 预测时已经采集到 |
| 第 4 次片段 | 不能作为输入 | 预测时尚未发生 |
| 第 4 次完整容量 | 事后计算标签 | 提前输入会泄漏答案 |

<a id="h2"></a>

## 简历写法 · 时序数据处理

**动手练习**　画出六次循环，用前三次预测第四次，再把窗口向后移动两次。假设最后一次训练的目标是第 5 次，圈出预测第 6 次时能用的数据。

**简历示例**　设计电池 SOH 时序样本，绘制滑动窗口与目标循环对照图，按预测时刻排查未来信息泄漏。

[项目介绍与常见问题](../interview/project-soh.md#opening) · [如何避免数据泄漏](../interview/project-soh.md#q-11-03) · [跨电池迁移](../interview/project-soh.md#q-11-06) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 业务步骤与相关面试题

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 定义要估计的量 | 容量比值取决于参考条件 | [08-62](../interview/deep-learning.md#q-08-62) | [11-01](../interview/project-soh.md#q-11-01) | 参考容量与工况说明 |
| 构造时间窗口 | 输入必须早于目标 | [08-35](../interview/deep-learning.md#q-08-35) | [11-03](../interview/project-soh.md#q-11-03) | 输入与标签时间线 |
| 选择时序模型 | 门控和状态沿时间传递 | [08-20](../interview/deep-learning.md#q-08-20) | [11-04](../interview/project-soh.md#q-11-04) | 使用相同输入的模型对照 |
| 换电池验证 | 区分跨对象泛化与迁移 | [08-56](../interview/deep-learning.md#q-08-56) | [11-06](../interview/project-soh.md#q-11-06) | 各电池的输入数据和预测误差 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　讲清为什么只有短片段、希望提前预测哪一次容量，以及本人检查过的关键条件。

**1 分钟展开**　画出输入窗口、预测时刻与标签出现的时刻。说说你拿什么模型做对照，换一块电池测试时怎样划分数据。

1. 请介绍这项任务。为什么只看一小段放电记录，最终要估计什么？　[16-01](../interview/project-common.md#q-16-01)
2. 从采样记录到 SOH 预测，输入特征、时间窗口和标签怎样对齐？　[16-03](../interview/project-common.md#q-16-03)
3. 清洗数据、划分窗口、选对照模型和验证结果，哪些是你独立完成的？　[16-04](../interview/project-common.md#q-16-04)
4. 如果改用展平的窗口做回归，LSTM 额外利用了什么结构？　[11-04](../interview/project-soh.md#q-11-04)
5. 片段边界、标准化和划分中，哪一步最可能把未来信息带进来？　[11-03](../interview/project-soh.md#q-11-03)
6. 一次误差下降能说明改动有效吗？怎样固定样本、重复训练并分电池检查？　[11-07](../interview/project-soh.md#q-11-07)
7. 用过另一块电池的无标签片段，还能报告完全未见电池的表现吗？　[11-06](../interview/project-soh.md#q-11-06)
8. 若只能再做一组实验，怎样选基线才能区分时序结构与额外信息的作用？　[16-10](../interview/project-common.md#q-16-10)

<a id="branch"></a>

## 时间窗口重叠与数据泄漏

**追问**　“只要窗口有重叠就发生了泄漏。”训练目标到第 5 次，测试目标为第 6 次，测试窗口能否含第 5 次已观测片段？若换成从未见过的电池呢？

<details>
<summary>查看回答思路</summary>

模拟三步窗口为 [1,2,3] → 4、[2,3,4] → 5、[3,4,5] → 6。若任务是同一电池的滚动预测，且模型做第 6 次预测前确实已观察到第 5 次片段，共用这段历史是允许的。若想检验全新电池，应先按电池分组再构造窗口。两种方案都不能拿未来标签拟合预处理参数。

</details>

[回到示例](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)

选读　[电池实验与中文注释](../research/battery-soh/)
