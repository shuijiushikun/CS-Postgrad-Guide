[项目学习入口](README.md) · [返回指南](../README.md)

# 机场鸟类小目标检测

**适合了解目标检测、想进一步研究小目标的同学。** 监控画面覆盖范围广，远处的鸟可能只占十几个像素。这份离线方案比较缩放和特征提取各会损失多少细节。图表用于推演，未提供机场现场实测结果。

<a id="h0"></a>

## 从视频抽帧到离线评估

![按视频来源分组抽帧，以轻量 YOLO26 为起点，分别对比输入分辨率和 P2 检测头，评估小目标漏检、误检和推理耗时。](flows/birds.svg)

<a id="h1"></a>

## 关键原理

**数据划分。** 网络图片能补充外观，视频帧能体现实际背景。先按视频或拍摄序列分组，再抽帧标注，避免训练和测试两边出现近乎相同的画面。

**两个改动解决不同问题。** 以轻量版 YOLO26 为基线，提高输入分辨率可以保留更多原图细节。增加 P2 检测头让[空间分辨率更高的浅层特征](../interview/deep-learning.md#q-08-67)参与检测。比较时每次只改一项。单帧检出效果还不能说明视频告警是否及时。

<!-- technical -->

<a id="tech-pixels"></a>

## 缩放比例与特征步长

把输入宽度翻倍，目标能保留更多像素。改用更密的网格可以缩短特征点间距，却不能找回缩放时丢掉的纹理。

![原图宽 2560 像素，鸟框宽 16 像素。输入宽度为 640 时目标只剩 4 像素，按步长折算，在 P3 上约为半格，在 P2 上约为一格。](flows/birds-pixels.svg)

**关联题**　[13-01](../interview/project-birds.md#q-13-01) · [13-02](../interview/project-birds.md#q-13-02)　｜　[三尺度配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/models/26/yolo26.yaml)

<a id="tech-network"></a>

## P2 分支与四尺度检测头

对照水下检测的三尺度图，沿第 16 层往后看。新路径先接回步长为 4 的特征，再重新融合 P3 到 P5。这里描述可选配置，实际召回率和显存占用仍需测量。

![参照 YOLO26 的 P2 候选配置，先将 P3 融合特征上采样并接入主干浅层，再逐级向下融合，检测头读取四个尺度。](flows/birds-network.svg)

**关联题**　[13-02](../interview/project-birds.md#q-13-02) · [08-67](../interview/deep-learning.md#q-08-67)　｜　[P2 候选配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/models/26/yolo26-p2.yaml) · [对照三尺度图](underwater.md#tech-network)

<a id="tech-ablation"></a>

## 分组留出与四组对照

横向比较时只改变结构，纵向比较时只改变分辨率。如果只比左上角和右下角，就无法单独解释其中一项改动的作用。先在验证集确定规则，再使用留出集评估。

![先按视频来源划分，再抽取训练、验证和留出测试帧。以输入尺寸和模型结构为两个因素设计四组对照，分别比较精度与计算成本。](flows/birds-ablation.svg)

**关联题**　[13-03](../interview/project-birds.md#q-13-03) · [13-04](../interview/project-birds.md#q-13-04)　｜　[三尺度配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/models/26/yolo26.yaml) · [四尺度配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/models/26/yolo26-p2.yaml)

<a id="tech-events"></a>

## 逐帧检测与事件触发

图中的五帧窗口是便于手算的假设。真实视频还要约定帧率、同一目标如何关联、连续告警如何合并，以及怎样标注一次飞行的起止时间。图中没有现场运行结果。

![原创推演中，两个八帧片段都检出了三帧。最近五帧命中三次才触发时，集中命中的片段会触发，分散命中的另一段没有触发。](flows/birds-events.svg)

**关联题**　[13-05](../interview/project-birds.md#q-13-05) · [13-06](../interview/project-birds.md#q-13-06)

<!-- /technical -->

<a id="practice"></a>

## 画面缩小后，鸟还剩多大？

假设原图宽 2560 像素，鸟框宽 16 像素。按宽度等比缩放，不裁剪。以下只估算目标尺寸。

| 输入宽度 | 目标宽度 | 可解释的现象 |
| --- | --- | --- |
| 640 像素 | 约 4 像素 | 少量像素变化就可能掩盖轮廓 |
| 1280 像素 | 约 8 像素 | 宽度翻倍，后续仍会下采样 |
| 1920 像素 | 约 12 像素 | 保留更多细节，速度需要实测 |

<a id="h2"></a>

## 做完练习，怎么写进简历？

**动手练习**　用 640、1280 两种输入宽度和有无 P2 组成四组对照。列出每组要记录的漏检、误检与延迟，标注哪些组之间只改变一个因素。

**完成后的简历示例**　估算不同输入尺寸下的鸟类目标像素宽度，设计分辨率与 P2 检测头的四组对照方案，明确精度和延迟的评估条件。

[项目开场问题](../interview/project-birds.md#opening) · [检测与告警的区别](../interview/project-birds.md#q-13-05) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 知识地图

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 按序列划分 | 相邻帧含大量重复信息 | [08-35](../interview/deep-learning.md#q-08-35) | [13-03](../interview/project-birds.md#q-13-03) | 训练与留出序列示意 |
| 输入缩放 | 按比例缩放减少目标像素 | [08-11](../interview/deep-learning.md#q-08-11) | [13-01](../interview/project-birds.md#q-13-01) | 输入宽度与目标宽度表 |
| 浅层预测 | 保留空间细节并增加计算 | [08-67](../interview/deep-learning.md#q-08-67) | [13-02](../interview/project-birds.md#q-13-02) | 四组对照与待测项 |
| 解释检出 | 帧与事件的统计单位不同 | [08-70](../interview/deep-learning.md#q-08-70) | [13-05](../interview/project-birds.md#q-13-05) | 模拟时间线与计数规则 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　讲清广角画面里小目标为什么容易消失，以及现有方案能验证到哪一步。

**1 分钟展开**　先估计目标在输入中还剩多宽，再拆开输入尺寸与特征步长，最后说明从逐帧预测到事件评价还缺什么。

以下为原创追问。先说明做到哪一步。只做过推演时，用自己的图和预期结果说明判断，保留待验证项。

1. 请介绍这个小目标检测方案。最终希望观察的是一张图，还是一段连续事件？　[16-01](../interview/project-common.md#q-16-01)
2. 从一段视频到一张评价表，会按什么单位划分、抽帧和汇总？　[16-03](../interview/project-common.md#q-16-03)
3. 自己完成的是资料分析、对照设计还是离线实验？有哪些可公开说明的依据？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么考虑提高输入分辨率或增加浅层检测头？两者各保留了什么？　[13-02](../interview/project-birds.md#q-13-02)
5. 画面里的目标缩小后只剩很少像素，哪一步的信息损失很难补回来？　[13-01](../interview/project-birds.md#q-13-01)
6. 如果训练和测试出现同一序列的相邻帧，结果可能偏向哪边？　[13-03](../interview/project-birds.md#q-13-03)
7. 逐帧得分高能否说明每个事件都及时发现？还缺哪些评价规则？　[13-05](../interview/project-birds.md#q-13-05)
8. 下一步优先核对哪项延迟或错误？哪些仍是待测假设？　[13-06](../interview/project-birds.md#q-13-06)

<a id="branch"></a>

## 易错分支

**原创追问**　“加一个高分辨率检测头就能找回缩放中丢掉的全部细节。”输入已经只剩几个像素，检测头还能看到什么？如何拆开两种改动？

<details>
<summary>展开核对思路</summary>

浅层检测头能使用较密的特征位置，但无法保证还原输入已丢失的纹理。把 640、1280 两种输入宽度与有无浅层头交叉组合。固定序列、训练预算和评价规则，分别做同尺寸和同结构比较。记录目标尺寸、漏检、误报和端到端延迟，所有未运行的格子写“待测”。这里只做离线方案推演，不据此声称具备现场运行能力。

</details>

[回到场景练习](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)
