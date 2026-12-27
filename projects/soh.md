[项目学习入口](README.md) · [返回指南](../README.md)

# 锂电池健康状态估计

**适合学过 RNN、正在熟悉 LSTM 的同学。** 日常使用中很难每次都把电池放到截止电压。如果只能观察几段放电过程，能否估计下一次循环的健康状态？

<a id="h0"></a>

## 预测时能看见哪些数据？

![历史放电片段提取特征后按时间顺序输入 LSTM。预测下一有效循环的 SOH，待完整放电测得容量后计算实际 SOH，再对照两者。](flows/soh.svg)

<a id="h1"></a>

## 关键原理

**从容量到健康状态。** 容量型 SOH 等于实测可用容量除以参考容量。假设参考容量为 2.0 Ah，同等条件下测得 1.6 Ah，对应的 SOH 为 80%。

**从片段到预测。** 从 NASA 电池放电记录截取片段，提取时长、电流积分得到的片段容量和最高温度。[LSTM](../interview/deep-learning.md#q-08-20)按时间更新记忆，用历史变化估计下一个有效循环的 SOH。完整放电得到的目标容量只用于生成标签与评价。

**实验怎么展开？** 先比较短片段与完整曲线，再把[长期衰减趋势](../interview/project-soh.md#q-11-05)纳入训练目标。换一块电池时，比较直接预测和用无标签片段做分布对齐的效果。

<!-- technical -->

<a id="tech-window"></a>

## 采样片段与标签时间线

每一列代表一次有效放电，窗口右移一步，目标也向后移一步。精简代码默认用五步，后面的手算练习把窗口缩成三步，判断能否使用某条记录的标准相同。

![每次有效放电提取时长、片段容量和最高温度。精简实现用连续五个有效片段预测下一次健康状态，完整放电容量只参与计算标签及参考尺度。](flows/soh-window.svg)

**关联题**　[11-01](../interview/project-soh.md#q-11-01) · [11-03](../interview/project-soh.md#q-11-03) · [11-09](../interview/project-soh.md#q-11-09)　｜　[片段与窗口](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/preprocessing.py) · [样本入口](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/soh_experiment.py)

<a id="tech-model"></a>

## LSTM 结构与注意力对照

从一个样本读起，五行是五个时刻，三列是三种特征。基线把最后一步的 64 维表示送入回归头。注意力分支允许最后一步重新利用前面各步的输出。

![批量输入形状为 B × 5 × 3，两层 LSTM 输出 B × 5 × 64。基线取末步，对照模型先做四头自注意力，两者都用相同结构的回归头。](flows/soh-model.svg)

**关联题**　[11-04](../interview/project-soh.md#q-11-04) · [08-20](../interview/deep-learning.md#q-08-20)　｜　[两种模型](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/models.py) · [PyTorch LSTM](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html)

<a id="tech-transfer"></a>

## 趋势约束与跨电池迁移

沿顺序看三个对照。先只拟合标签，再把相邻上升惩罚和双指数曲线偏差加入损失，最后加入分布对齐。两项趋势约束逐块电池计算，避免把不同电池的首尾接在一起。

![三块源电池分别训练和验证。MMD 模式用目标电池早期无标签特征对齐隐藏表示，选择模型只看源域验证误差，最后在目标电池后段评估。](flows/soh-transfer.svg)

**关联题**　[11-05](../interview/project-soh.md#q-11-05) · [11-06](../interview/project-soh.md#q-11-06)　｜　[训练与选模](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/soh_experiment.py) · [损失定义](https://github.com/shuijiushikun/CS-Postgrad-Guide/blob/62403bac019085e6fe131422385076dacd2cabdd/research/battery-soh/losses.py)

<!-- /technical -->

<a id="practice"></a>

## 同一条时间线，什么能当输入？

用连续三个历史片段预测第 4 次循环。假设模型在第 3 次结束时给出预测。

| 可用信息 | 能否使用 | 判断依据 |
| --- | --- | --- |
| 第 1 至 3 次片段 | 可以作为输入 | 预测时已经采集到 |
| 第 4 次片段 | 不能作为输入 | 预测时尚未发生 |
| 第 4 次完整容量 | 事后计算标签 | 提前输入会泄漏答案 |

<a id="h2"></a>

## 做完练习，怎么写进简历？

**动手练习**　画出六次循环，用三次观测预测下一次，列出三组输入与标签。再以第 5 次为最后一个训练目标，标出测试目标及其可用历史。

**完成后的简历示例**　设计电池 SOH 时序样本，绘制滑动窗口与目标循环对照图，按预测时刻排查未来信息泄漏。

[项目开场问题](../interview/project-soh.md#opening) · [如何避免数据泄漏](../interview/project-soh.md#q-11-03) · [跨电池迁移](../interview/project-soh.md#q-11-06) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 知识地图

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 定义要估计的量 | 容量比值取决于参考条件 | [08-62](../interview/deep-learning.md#q-08-62) | [11-01](../interview/project-soh.md#q-11-01) | 参考容量与工况说明 |
| 构造时间窗口 | 输入必须早于目标 | [08-35](../interview/deep-learning.md#q-08-35) | [11-03](../interview/project-soh.md#q-11-03) | 输入与标签时间线 |
| 选择时序模型 | 门控和状态沿时间传递 | [08-20](../interview/deep-learning.md#q-08-20) | [11-04](../interview/project-soh.md#q-11-04) | 等信息量的基线对照 |
| 换电池验证 | 区分跨对象泛化与迁移 | [08-56](../interview/deep-learning.md#q-08-56) | [11-06](../interview/project-soh.md#q-11-06) | 分电池误差与可见信息表 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　讲清为什么只有短片段、希望提前预测哪一次容量，以及本人检查过的关键条件。

**1 分钟展开**　画出输入窗口、预测时刻与标签出现的时刻。说出一个公平基线，再说明换一块电池要怎样重新划分。

以下为原创追问。先说明做到哪一步。只做过推演时，用自己的图和预期结果说明判断，保留待验证项。

1. 请介绍这项任务。为什么只看一小段放电记录，最终要估计什么？　[16-01](../interview/project-common.md#q-16-01)
2. 从采样记录到 SOH 预测，输入特征、时间窗口和标签怎样对齐？　[16-03](../interview/project-common.md#q-16-03)
3. 清洗、构造窗口、选基线和验证里，哪一环由你独立完成？　[16-04](../interview/project-common.md#q-16-04)
4. 如果改用展平的窗口做回归，LSTM 额外利用了什么结构？　[11-04](../interview/project-soh.md#q-11-04)
5. 片段边界、标准化和划分中，哪一步最可能把未来信息带进来？　[11-03](../interview/project-soh.md#q-11-03)
6. 一次误差下降能说明改动有效吗？怎样固定样本、重复训练并分电池检查？　[11-07](../interview/project-soh.md#q-11-07)
7. 用过另一块电池的无标签片段，还能报告完全未见电池的表现吗？　[11-06](../interview/project-soh.md#q-11-06)
8. 若只能再做一组实验，怎样选基线才能区分时序结构与额外信息的作用？　[16-10](../interview/project-common.md#q-16-10)

<a id="branch"></a>

## 易错分支

**原创追问**　“只要窗口有重叠就发生了泄漏。”训练目标到第 5 次，测试目标为第 6 次，测试窗口能否含第 5 次已观测片段？若换成从未见过的电池呢？

<details>
<summary>展开核对思路</summary>

模拟三步窗口为 [1,2,3] → 4、[2,3,4] → 5、[3,4,5] → 6。若任务是同一电池的滚动预测，且模型做第 6 次预测前确实已观察到第 5 次片段，共用这段历史是允许的。若想检验全新电池，应先按电池分组再构造窗口。两种方案都不能拿未来标签拟合预处理参数。

</details>

[回到场景练习](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)
