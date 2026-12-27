[项目学习入口](README.md) · [返回指南](../README.md)

# 水下垃圾检测

水下垃圾检测要在照片里找出垃圾，标出位置和类别。难点在于细绳和瓶子容易被水草遮住，礁石又容易被认成垃圾。学过卷积神经网络（CNN），可以从这里了解图像分类和目标检测的区别。

<a id="h0"></a>

## 从水下照片到检测结果

![TrashCan 图像按类别整理标注，分开训练和验证。用 YOLO26 学习位置与类别，再将预测框和验证集标注逐一匹配。](flows/underwater.svg)

<a id="h1"></a>

## 标注、训练和误差分析

**定位与分类。** 先从 TrashCan 数据集中挑出垃圾类别，统一编号。把标注转成 YOLO 格式后，画回原图检查位置。模型学会识别后，会为每个目标给出[位置、类别和置信度](../interview/deep-learning.md#q-08-58)。

**漏检与误检。** 先检查原图有没有标对，再看预测框能否和标注匹配。调低置信度阈值，原来漏掉的绳索可能会被检出，礁石也可能被误报。比较方案时要固定图片和匹配规则，同时看[精确率与召回率](../interview/deep-learning.md#q-08-34)。

**训练和推理。** 改分类损失权重或[调整图像增强](../interview/project-underwater.md#q-12-06)需要重新训练。如果只调推理时的置信度阈值，可以用同一批预测结果比较。

<!-- technical -->

<a id="tech-labels"></a>

## 标注转换与坐标还原

标注框要随着图像一起缩放和平移。以图里的瓶子为例，原图框中心是 (200, 140)，归一化后是 (0.25, 0.35)。模型输入上下各补 160 像素，映射回原图时要扣掉这段偏移。

![示意原图为 800 × 400。COCO 的左上角和宽高转换成 YOLO 归一化中心坐标和宽高，再以等比居中补边演示模型输入与原图的对应关系。](flows/underwater-labels.svg)

**关联题**　[12-01](../interview/project-underwater.md#q-12-01) · [12-02](../interview/project-underwater.md#q-12-02)　｜　[检测格式](https://docs.ultralytics.com/datasets/detect/) · [LetterBox](https://docs.ultralytics.com/reference/data/augment/#ultralytics.data.augment.LetterBox)

<a id="tech-network"></a>

## YOLO26 三尺度特征融合

以 640 × 640 输入为例，先沿绿色箭头看深层信息怎样回到细网格，再沿紫色箭头看三种尺度如何形成。层号取自公开配置，图中没有使用项目权重或实测数据。

![公开检测配置中，P3、P4、P5 的步长分别为 8、16、32。深层特征上采样与主干特征拼接，再经步长为 2 的卷积向下融合。](flows/underwater-network.svg)

**关联题**　[12-03](../interview/project-underwater.md#q-12-03) · [08-67](../interview/deep-learning.md#q-08-67)　｜　[YOLO26 检测配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/models/26/yolo26.yaml) · [模型说明](https://docs.ultralytics.com/models/yolo26/)

<a id="tech-matching"></a>

## 置信度、IoU 与错误计数

图中只有瓶子和绳索两件垃圾，模型却给了三个框。先根据置信度决定保留哪些框，再按类别和交并比匹配标注。P 表示精确率，R 表示召回率。示意图只处理普通目标，忽略区域和群组标注另有规则。

![示例含两个标注目标和三个预测框。置信度用来筛框，交并比用来匹配。框数增加时，召回率可能提高，精确率却未必同步提高。](flows/underwater-matching.svg)

**关联题**　[12-04](../interview/project-underwater.md#q-12-04) · [08-34](../interview/deep-learning.md#q-08-34)　｜　[COCO 匹配实现](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py)

<!-- /technical -->

<a id="practice"></a>

## 比较三个置信度阈值

模拟图中有瓶子和绳索两件垃圾。瓶子和绳索的正确框得分为 0.92、0.45，礁石被误判为垃圾，得分 0.60。保留得分大于或等于阈值的框。

| 阈值 | 保留的框 | 对照标注 |
| --- | --- | --- |
| 0.70 | 瓶子 | 漏掉绳索，零误检 |
| 0.50 | 瓶子、礁石 | 漏掉绳索，误检 1 个 |
| 0.40 | 瓶子、礁石、绳索 | 找全两件垃圾，误检 1 个 |

<a id="h2"></a>

## 简历写法 · 检测结果分析

**动手练习**　给表格加上精确率和召回率两列。把礁石的得分改为 0.35 再算一次，看看什么情况下调阈值就能解决误检，什么时候还得改进模型。

**简历示例**　用模拟检测框制作阈值对照表，计算精确率和召回率，分析背景误检与细小目标漏检的取舍。

[项目介绍与常见问题](../interview/project-underwater.md#opening) · [细绳为什么容易漏检](../interview/project-underwater.md#q-12-03) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 业务步骤与相关面试题

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 整理标注 | 检查框的坐标系与类别编号 | [08-60](../interview/deep-learning.md#q-08-60) | [12-01](../interview/project-underwater.md#q-12-01) | 类别映射与画框复核表 |
| 训练检测器 | 特征同时服务分类与定位 | [08-58](../interview/deep-learning.md#q-08-58) | [12-03](../interview/project-underwater.md#q-12-03) | 按短边分组的错误样例 |
| 筛选预测 | 阈值改变保留的框 | [08-34](../interview/deep-learning.md#q-08-34) | [12-04](../interview/project-underwater.md#q-12-04) | 阈值、误报和漏报对照 |
| 比较训练设置 | 固定其他变量和选权重规则 | [08-35](../interview/deep-learning.md#q-08-35) | [12-06](../interview/project-underwater.md#q-12-06) | 增强策略对照方案 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　先介绍照片里要找什么、输出要包含什么，再说自己核查过哪一类错误。

**1 分钟展开**　拿一张照片介绍标注怎么转、预测框怎么和标注匹配。再解释为什么同一张照片换了阈值，漏掉的目标就会不同。

1. 项目给谁用，画一个框和给整图一个标签有什么差别？　[16-01](../interview/project-common.md#q-16-01)
2. 一张水下照片从读入到返回类别和位置，依次经过哪些步骤？　[16-03](../interview/project-common.md#q-16-03)
3. 筛选标注、训练和错误检查中，哪些步骤是你亲自做的？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么转换后要把框画回原图？只看取值范围会漏掉什么？　[12-01](../interview/project-underwater.md#q-12-01)
5. 细绳经常漏掉，怎样区分标注问题、尺寸问题和阈值问题？　[12-03](../interview/project-underwater.md#q-12-03)
6. 若改动数据增强，怎样排除起始权重和训练预算的影响？　[12-06](../interview/project-underwater.md#q-12-06)
7. 最后用哪一版模型、哪些照片做评估？换一片水域，结果还能保持吗？　[12-07](../interview/project-underwater.md#q-12-07)
8. 再给一轮标注预算，会优先复核哪组图像？　[16-10](../interview/project-common.md#q-16-10)

<a id="branch"></a>

## 调低阈值对精确率的影响

**追问**　“阈值调低，精确率肯定下降。”按上面的模拟框试一次。阈值从 0.50 降到 0.40 时，新增的是哪一个框？把礁石得分改成 0.35 呢？

<details>
<summary>查看回答思路</summary>

两件目标都已标注，假定两个正确框分别一对一匹配。阈值 0.70 时，精确率为 1，召回率为 1/2。阈值 0.50 时两者均为 1/2。降到 0.40 后新增绳索，精确率回升到 2/3，召回率为 1。若礁石只有 0.35 分，阈值 0.40 时两项都为 1。这个例子只说明单一阈值的计数会怎样变，不代表模型实测性能。

</details>

[回到示例](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)
