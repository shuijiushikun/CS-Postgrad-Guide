[返回指南](../README.md) · [在线自测](https://shuijiushikun.github.io/CS-Postgrad-Guide/#cards) · [七天冲刺](https://shuijiushikun.github.io/CS-Postgrad-Guide/#sprint)

# 精选 100 题

可以按天练，也可以直接找要复习的科目。点题号查看回答和追问。最后两天各有 4 道项目通用题、5 道可选案例题。

## 复习顺序

先看「必会」题，再看「进阶」题。「拓展」题可以挑跟自己方向相关的。只练简历上的项目，共 90 题。选一个案例是 92 题，全部选上是 100 题。

<a id="day-1"></a>

## 第 1 天　数据结构、计算机组成与 C++

18 题。复习常见算法、内存管理和 C++。时间紧时，优先看报考专业要求的部分。

- [05-01　介绍时间复杂度和空间复杂度。](data-structures.md#q-05-01)
- [05-03　对比顺序表和链表的区别。](data-structures.md#q-05-03)
- [05-04　栈和队列的进出顺序有何区别？各适合哪些场景？](data-structures.md#q-05-04)
- [05-13　如何通过遍历序列构造二叉树？](data-structures.md#q-05-13)
- [05-22　详细说明 B 树和 B+ 树的核心区别。](data-structures.md#q-05-22)
- [05-25　介绍 DFS 和 BFS，并对比二者的区别及使用场景。](data-structures.md#q-05-25)
- [05-26　介绍常见最短路径算法：BFS、Dijkstra 和 Floyd。](data-structures.md#q-05-26)
- [05-28　介绍哈希表、常见哈希函数构造方法，以及解决哈希冲突的方法。](data-structures.md#q-05-28)
- [05-36　对比快速排序和归并排序的优缺点。](data-structures.md#q-05-36)
- [05-40　什么是优先队列？如何用二叉堆实现？](data-structures.md#q-05-40)
- [06-01　什么是冯·诺依曼计算机体系结构？](architecture-cpp.md#q-06-01)
- [06-02　如何衡量计算机性能？常见性能指标有哪些？](architecture-cpp.md#q-06-02)
- [06-03　什么是原码、反码和补码？](architecture-cpp.md#q-06-03)
- [06-06　什么是分段、分页与段页式虚拟内存？如何换算段页式地址？](architecture-cpp.md#q-06-06)
- [06-12　C++ 中指针和引用有什么区别？](architecture-cpp.md#q-06-12)
- [06-13　C 的 malloc/free 与 C++ 的 new/delete 有什么区别？](architecture-cpp.md#q-06-13)
- [06-18　什么是多态？多态有什么好处？C++ 有哪些常见多态形式？](architecture-cpp.md#q-06-18)
- [06-30　什么是 RAII？unique_ptr、shared_ptr 和 weak_ptr 应如何选择？](architecture-cpp.md#q-06-30)

<a id="day-2"></a>

## 第 2 天　操作系统、计算机网络

20 题。把容易混淆的概念放在一起比较，试着用自己的话解释区别。

- [04-02　什么是并发和并行？二者有什么区别？](os.md#q-04-02)
- [04-03　用户态和内核态有什么区别？](os.md#q-04-03)
- [04-05　进程和线程的概念及区别是什么？](os.md#q-04-05)
- [04-07　常见的进程调度策略有哪些？](os.md#q-04-07)
- [04-09　进程之间有哪些通信方式？](os.md#q-04-09)
- [04-10　请说明进程的七状态模型及其转换。](os.md#q-04-10)
- [04-12　什么是死锁？产生死锁的原因和必要条件是什么？](os.md#q-04-12)
- [04-20　非连续内存分配中，分页有什么好处？分页和分段有什么区别？](os.md#q-04-20)
- [04-21　什么是虚拟内存？发生缺页异常后怎样处理？](os.md#q-04-21)
- [04-29　信号量的 P、V 操作如何实现生产者和消费者的同步与互斥？](os.md#q-04-29)
- [03-02　请介绍 TCP/IP 网络模型。](networks.md#q-03-02)
- [03-05　MAC 地址、IP 地址和域名分别位于哪一层，有什么作用，使用哪些协议建立映射？](networks.md#q-03-05)
- [03-12　简述流量控制、拥塞控制和可靠传输机制的原理。](networks.md#q-03-12)
- [03-14　简述 TCP 和 UDP 的区别。](networks.md#q-03-14)
- [03-15　TCP 怎样实现可靠传输？为什么还会出现“粘包”和“拆包”？](networks.md#q-03-15)
- [03-18　建立 TCP 连接为什么需要三次握手，而不是两次？](networks.md#q-03-18)
- [03-21　TCP 四次挥手的过程是怎样的？](networks.md#q-03-21)
- [03-27　HTTP/1.0 到 HTTP/3 如何复用连接？QUIC 缓解了什么问题？](networks.md#q-03-27)
- [03-32　DNS 域名解析的过程是怎样的？](networks.md#q-03-32)
- [03-49　从输入 HTTPS 地址到页面显示，经历哪些步骤？访问慢怎样定位？](networks.md#q-03-49)

<a id="day-3"></a>

## 第 3 天　数学、离散数学

13 题。回顾定义和公式，想一想它们在什么条件下成立。

- [02-05　说明罗尔、拉格朗日和柯西三个中值定理的区别、联系与应用。](math.md#q-02-05)
- [02-09　说明一元函数和多元函数中可导、可微、连续与可积的关系。](math.md#q-02-09)
- [02-12　什么是矩阵的秩？秩有什么应用？](math.md#q-02-12)
- [02-17　什么是矩阵的特征值与特征向量？特征值有什么应用？](math.md#q-02-17)
- [02-24　什么是全概率公式和贝叶斯公式？](math.md#q-02-24)
- [02-28　什么是协方差和相关系数？](math.md#q-02-28)
- [02-31　什么是大数定律和中心极限定理？](math.md#q-02-31)
- [02-32　什么是最大似然估计（极大似然估计）？](math.md#q-02-32)
- [09-03　哈密顿图与欧拉图有什么区别？分别怎样判定或求解？](discrete.md#q-09-03)
- [09-07　解释等价关系和等价类。](discrete.md#q-09-07)
- [09-08　什么是命题、逻辑等价与蕴含？](discrete.md#q-09-08)
- [09-09　单射、满射和双射分别是什么？](discrete.md#q-09-09)
- [09-11　树有哪些常见等价性质？](discrete.md#q-09-11)

<a id="day-4"></a>

## 第 4 天　数据库、机器学习

19 题。结合自己的课程和项目选题，补上不熟悉的知识点。

- [07-10　如何区分 1NF、2NF、3NF、BCNF 和 4NF？](databases.md#q-07-10)
- [07-11　什么是事务，事务的 ACID 特性是什么，如何保证？](databases.md#q-07-11)
- [07-14　并发操作会带来哪些典型数据不一致问题，如何解决？](databases.md#q-07-14)
- [07-18　什么是索引，索引有哪些主要类型？](databases.md#q-07-18)
- [07-22　什么是 MVCC？](databases.md#q-07-22)
- [07-23　数据库有哪些隔离级别？](databases.md#q-07-23)
- [07-24　聚簇索引与非聚簇索引有什么区别？](databases.md#q-07-24)
- [08-01　描述神经网络的整体结构，并推导反向传播的基本公式。](deep-learning.md#q-08-01)
- [08-03　梯度消失和梯度爆炸为什么产生？有哪些缓解方法？](deep-learning.md#q-08-03)
- [08-09　说明 CNN 的完整工作流程和常见核心层的作用。](deep-learning.md#q-08-09)
- [08-20　LSTM 的三门控机制如何缓解长期依赖和梯度消失？](deep-learning.md#q-08-20)
- [08-31　监督、无监督、半监督和强化学习的反馈信号有何不同？](deep-learning.md#q-08-31)
- [08-32　什么是过拟合和欠拟合？怎样判断并处理？](deep-learning.md#q-08-32)
- [08-34　准确率、精确率、召回率和 F1 分数分别表示什么？](deep-learning.md#q-08-34)
- [08-35　为什么要划分训练集、验证集和测试集？什么是数据泄漏？](deep-learning.md#q-08-35)
- [08-36　交叉熵损失为什么适合分类？](deep-learning.md#q-08-36)
- [08-40　Transformer 的整体结构是什么？](deep-learning.md#q-08-40)
- [08-50　什么是 RAG？它与微调有什么区别？](deep-learning.md#q-08-50)
- [08-58　单阶段目标检测器如何同时预测位置和类别？](deep-learning.md#q-08-58)

<a id="day-5"></a>

## 第 5 天　英语、综合面试

12 题。把自我介绍说一遍，再练习回答老师可能接着问的问题。

- [01-01　Why did you choose this program?](english.md#q-01-01)
- [01-11　Why do you want to pursue a master’s degree?](english.md#q-01-11)
- [01-12　What was the hardest part of your research project?](english.md#q-01-12)
- [01-14　Could you walk us through one of your projects?](english.md#q-01-14)
- [01-15　Could you introduce yourself in thirty seconds?](english.md#q-01-15)
- [01-23　How would you choose a baseline for a new project?](english.md#q-01-23)
- [10-02　你为什么选择读研？](open-questions.md#q-10-02)
- [10-05　你的研究生阶段规划是什么？](open-questions.md#q-10-05)
- [10-09　你最突出的优势是什么？目前最需要提高的能力又是什么？](open-questions.md#q-10-09)
- [10-16　拿到一个新课题，怎样把它变成可以验证的研究问题？](open-questions.md#q-10-16)
- [10-20　实验结果连续几次与预期相反，怎样排查？](open-questions.md#q-10-20)
- [10-28　你的项目与已有工作相比，具体多做了什么？](open-questions.md#q-10-28)

<a id="day-6"></a>

## 第 6 天　介绍自己的项目

9 题。从简历里选一个项目，讲清它做什么、怎么做、你负责什么。下面五个案例选读即可。

- [16-01　请简单介绍一下这个项目。](project-common.md#q-16-01)
- [16-02　为什么会做这个项目？](project-common.md#q-16-02)
- [16-03　这个项目具体是怎么做的？](project-common.md#q-16-03)
- [16-04　你在项目里主要做了哪些工作？](project-common.md#q-16-04)

**选读案例**　可以只选和自己项目相关的题。

- [12-01　水下垃圾检测 · 怎样把 COCO 检测框转换成 YOLO 检测框？](project-underwater.md#q-12-01)
- [13-01　机场鸟类检测 · 为什么远处的鸟在原图中能看到，模型却可能漏掉？](project-birds.md#q-13-01)
- [11-01　电池健康状态估计 · 怎样用容量定义电池健康状态？](project-soh.md#q-11-01)
- [14-01　Aster 售后 Agent · “这件衣服能退吗”和“帮我退掉”应触发相同的操作吗？](project-aster.md#q-14-01)
- [15-01　TicketFlow 票务后端 · 两个人同时抢最后一张票，怎样避免超卖？](project-ticketflow.md#q-15-01)

<a id="day-7"></a>

## 第 7 天　项目追问与复盘

9 题。再讲讲遇到的困难和解决办法。案例按需选读，最后重练没答好的题。

- [16-06　做项目时遇到的最大困难是什么？当时怎么解决的？](project-common.md#q-16-06)
- [16-11　这个领域常用哪些方法？你为什么选了现在这一种？](project-common.md#q-16-11)
- [16-18　最后的效果怎么样？你用什么来衡量？](project-common.md#q-16-18)
- [16-19　你怎么判断这些结果可靠、可以复现？](project-common.md#q-16-19)

**选读案例**　可以只选和自己项目相关的题。

- [12-06　水下垃圾检测 · 如何判断关闭 Mosaic 有没有帮助？](project-underwater.md#q-12-06)
- [13-03　机场鸟类检测 · 为什么检测视频不能随意把相邻帧随机分到训练集和测试集？](project-birds.md#q-13-03)
- [11-03　电池健康状态估计 · 用滑动窗口构造序列时，怎样避免数据泄漏？](project-soh.md#q-11-03)
- [14-06　Aster 售后 Agent · 人工审批期间进程重启，怎样让工作流继续？](project-aster.md#q-14-06)
- [15-05　TicketFlow 票务后端 · 支付和超时回收同时发生，怎么避免一张票既售出又被释放？](project-ticketflow.md#q-15-05)
