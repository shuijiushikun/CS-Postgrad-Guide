[返回指南](../README.md) · [在线自测](https://shuijiushikun.github.io/CS-Postgrad-Guide/#cards) · [七天冲刺](https://shuijiushikun.github.io/CS-Postgrad-Guide/#sprint)

# 精选 100 题

从主问题中各选一次。先看题干尝试口述，再点题号核对详细回答或组织思路。涉及个人经历的题目，请自己补充事实。

## 怎样理解优先级

- **必会**　解释后续概念时反复用到的基础，或能串起多段项目介绍的问题。
- **进阶**　比较多个方案、解释适用条件或独立举出反例。
- **拓展**　依赖特定实现、较深入推导或个人方向的细节。

分级按知识依赖、迁移范围和解释难度编排，只表示复习建议。精选也包含适合深入追问的进阶题。

<a id="day-1"></a>

## 第 1 天　数据结构、组成与 C++

18 题。用一个例子说明复杂度，再画出内存或对象关系。

- [05-01](data-structures.md#q-05-01)　介绍时间复杂度和空间复杂度。
- [05-03](data-structures.md#q-05-03)　对比顺序表和链表的区别。
- [05-04](data-structures.md#q-05-04)　栈和队列的进出顺序有何区别？各适合哪些场景？
- [05-13](data-structures.md#q-05-13)　如何通过遍历序列构造二叉树？
- [05-22](data-structures.md#q-05-22)　详细说明 B 树和 B+ 树的核心区别。
- [05-25](data-structures.md#q-05-25)　介绍 DFS 和 BFS，并对比二者的区别及使用场景。
- [05-26](data-structures.md#q-05-26)　介绍常见最短路径算法：BFS、Dijkstra 和 Floyd。
- [05-28](data-structures.md#q-05-28)　介绍哈希表、常见哈希函数构造方法，以及解决哈希冲突的方法。
- [05-36](data-structures.md#q-05-36)　对比快速排序和归并排序的优缺点。
- [05-40](data-structures.md#q-05-40)　什么是优先队列？如何用二叉堆实现？
- [06-01](architecture-cpp.md#q-06-01)　什么是冯·诺依曼计算机体系结构？
- [06-02](architecture-cpp.md#q-06-02)　如何衡量计算机性能？常见性能指标有哪些？
- [06-03](architecture-cpp.md#q-06-03)　什么是原码、反码和补码？
- [06-06](architecture-cpp.md#q-06-06)　什么是分段、分页与段页式虚拟内存？如何换算段页式地址？
- [06-12](architecture-cpp.md#q-06-12)　C++ 中指针和引用有什么区别？
- [06-13](architecture-cpp.md#q-06-13)　C 的 malloc/free 与 C++ 的 new/delete 有什么区别？
- [06-18](architecture-cpp.md#q-06-18)　什么是多态？多态有什么好处？C++ 有哪些常见多态形式？
- [06-30](architecture-cpp.md#q-06-30)　什么是 RAII？unique_ptr、shared_ptr 和 weak_ptr 应如何选择？

<a id="day-2"></a>

## 第 2 天　操作系统、网络

20 题。对着图复述一个状态转换或一条数据路径，合上资料重画。

- [04-02](os.md#q-04-02)　什么是并发和并行？二者有什么区别？
- [04-03](os.md#q-04-03)　用户态和内核态有什么区别？
- [04-05](os.md#q-04-05)　进程和线程的概念及区别是什么？
- [04-07](os.md#q-04-07)　常见的进程调度策略有哪些？
- [04-09](os.md#q-04-09)　进程之间有哪些通信方式？
- [04-10](os.md#q-04-10)　请说明进程的七状态模型及其转换。
- [04-12](os.md#q-04-12)　什么是死锁？产生死锁的原因和必要条件是什么？
- [04-20](os.md#q-04-20)　非连续内存分配中，分页有什么好处？分页和分段有什么区别？
- [04-21](os.md#q-04-21)　什么是虚拟内存？发生缺页异常后怎样处理？
- [04-29](os.md#q-04-29)　信号量的 P、V 操作如何实现生产者和消费者的同步与互斥？
- [03-02](networks.md#q-03-02)　请介绍 TCP/IP 网络模型。
- [03-05](networks.md#q-03-05)　MAC 地址、IP 地址和域名分别位于哪一层，有什么作用，使用哪些协议建立映射？
- [03-12](networks.md#q-03-12)　简述流量控制、拥塞控制和可靠传输机制的原理。
- [03-14](networks.md#q-03-14)　简述 TCP 和 UDP 的区别。
- [03-15](networks.md#q-03-15)　TCP 怎样实现可靠传输？为什么还会出现“粘包”和“拆包”？
- [03-18](networks.md#q-03-18)　建立 TCP 连接为什么需要三次握手，而不是两次？
- [03-21](networks.md#q-03-21)　TCP 四次挥手的过程是怎样的？
- [03-27](networks.md#q-03-27)　HTTP/1.0 到 HTTP/3 如何复用连接？QUIC 缓解了什么问题？
- [03-32](networks.md#q-03-32)　DNS 域名解析的过程是怎样的？
- [03-49](networks.md#q-03-49)　从输入 HTTPS 地址到页面显示，经历哪些步骤？访问慢怎样定位？

<a id="day-3"></a>

## 第 3 天　数学、离散数学

13 题。每个定义补一个成立条件，再写出一个反例。

- [02-05](math.md#q-02-05)　说明罗尔、拉格朗日和柯西三个中值定理的区别、联系与应用。
- [02-09](math.md#q-02-09)　说明一元函数和多元函数中可导、可微、连续与可积的关系。
- [02-12](math.md#q-02-12)　什么是矩阵的秩？秩有什么应用？
- [02-17](math.md#q-02-17)　什么是矩阵的特征值与特征向量？特征值有什么应用？
- [02-24](math.md#q-02-24)　什么是全概率公式和贝叶斯公式？
- [02-28](math.md#q-02-28)　什么是协方差和相关系数？
- [02-31](math.md#q-02-31)　什么是大数定律和中心极限定理？
- [02-32](math.md#q-02-32)　什么是最大似然估计（极大似然估计）？
- [09-03](discrete.md#q-09-03)　哈密顿图与欧拉图有什么区别？分别怎样判定或求解？
- [09-07](discrete.md#q-09-07)　解释等价关系和等价类。
- [09-08](discrete.md#q-09-08)　什么是命题、逻辑等价与蕴含？
- [09-09](discrete.md#q-09-09)　单射、满射和双射分别是什么？
- [09-11](discrete.md#q-09-11)　树有哪些常见等价性质？

<a id="day-4"></a>

## 第 4 天　数据库、机器学习

19 题。从项目中挑一次并发操作或一组实验，解释结论的适用范围。

- [07-10](databases.md#q-07-10)　如何区分 1NF、2NF、3NF、BCNF 和 4NF？
- [07-11](databases.md#q-07-11)　什么是事务，事务的 ACID 特性是什么，如何保证？
- [07-14](databases.md#q-07-14)　并发操作会带来哪些典型数据不一致问题，如何解决？
- [07-18](databases.md#q-07-18)　什么是索引，索引有哪些主要类型？
- [07-22](databases.md#q-07-22)　什么是 MVCC？
- [07-23](databases.md#q-07-23)　数据库有哪些隔离级别？
- [07-24](databases.md#q-07-24)　聚簇索引与非聚簇索引有什么区别？
- [08-01](deep-learning.md#q-08-01)　描述神经网络的整体结构，并推导反向传播的基本公式。
- [08-03](deep-learning.md#q-08-03)　梯度消失和梯度爆炸为什么产生？有哪些缓解方法？
- [08-09](deep-learning.md#q-08-09)　说明 CNN 的完整工作流程和常见核心层的作用。
- [08-20](deep-learning.md#q-08-20)　LSTM 的三门控机制如何缓解长期依赖和梯度消失？
- [08-31](deep-learning.md#q-08-31)　监督、无监督、半监督和强化学习的反馈信号有何不同？
- [08-32](deep-learning.md#q-08-32)　什么是过拟合和欠拟合？怎样判断并处理？
- [08-34](deep-learning.md#q-08-34)　准确率、精确率、召回率和 F1 分数分别表示什么？
- [08-35](deep-learning.md#q-08-35)　为什么要划分训练集、验证集和测试集？什么是数据泄漏？
- [08-36](deep-learning.md#q-08-36)　交叉熵损失为什么适合分类？
- [08-40](deep-learning.md#q-08-40)　Transformer 的整体结构是什么？
- [08-50](deep-learning.md#q-08-50)　什么是 RAG？它与微调有什么区别？
- [08-58](deep-learning.md#q-08-58)　单阶段目标检测器如何同时预测位置和类别？

<a id="day-5"></a>

## 第 5 天　英语、综合面试

12 题。先说两三句，再应对一个澄清问题。把没有做过的部分删掉。

- [01-01](english.md#q-01-01)　Why did you choose this program?
- [01-11](english.md#q-01-11)　Why do you want to pursue a master’s degree?
- [01-12](english.md#q-01-12)　What was the hardest part of your research project?
- [01-14](english.md#q-01-14)　Could you walk us through one of your projects?
- [01-15](english.md#q-01-15)　Could you introduce yourself in thirty seconds?
- [01-23](english.md#q-01-23)　How would you choose a baseline for a new project?
- [10-02](open-questions.md#q-10-02)　你为什么选择读研？
- [10-05](open-questions.md#q-10-05)　你的研究生阶段规划是什么？
- [10-09](open-questions.md#q-10-09)　你最突出的优势是什么？目前最需要提高的能力又是什么？
- [10-16](open-questions.md#q-10-16)　拿到一个新课题，怎样把它变成可以验证的研究问题？
- [10-20](open-questions.md#q-10-20)　实验结果连续几次与预期相反，怎样排查？
- [10-28](open-questions.md#q-10-28)　你的项目与已有工作相比，具体多做了什么？

<a id="day-6"></a>

## 第 6 天　项目通用与专项

13 题。选最熟悉的项目，先概述，再沿连续追问讲清做法和个人贡献。

- [16-01](project-common.md#q-16-01)　请简单介绍一下这个项目。
- [16-02](project-common.md#q-16-02)　为什么会做这个项目？
- [16-03](project-common.md#q-16-03)　这个项目具体是怎么做的？
- [16-04](project-common.md#q-16-04)　你在项目里主要做了哪些工作？
- [16-06](project-common.md#q-16-06)　做项目时遇到的最大困难是什么？当时怎么解决的？
- [16-11](project-common.md#q-16-11)　这个领域常用哪些方法？你为什么选了现在这一种？
- [16-18](project-common.md#q-16-18)　最后的效果怎么样？你用什么来衡量？
- [16-19](project-common.md#q-16-19)　你怎么判断这些结果可靠、可以复现？
- [12-01](project-underwater.md#q-12-01)　怎样把 COCO 检测框转换成 YOLO 检测框？
- [13-01](project-birds.md#q-13-01)　为什么远处的鸟在原图中能看到，模型却可能漏掉？
- [11-01](project-soh.md#q-11-01)　怎样用容量定义电池健康状态？
- [14-01](project-aster.md#q-14-01)　“这件衣服能退吗”和“帮我退掉”应触发相同的操作吗？
- [15-01](project-ticketflow.md#q-15-01)　两个人同时抢最后一张票，怎样避免超卖？

<a id="day-7"></a>

## 第 7 天　项目答辩与复盘

5 题。完成一次综合模拟，重练标记题，核对简历和面试材料。

- [12-06](project-underwater.md#q-12-06)　如何判断关闭 Mosaic 有没有帮助？
- [13-03](project-birds.md#q-13-03)　为什么检测视频不能随意把相邻帧随机分到训练集和测试集？
- [11-03](project-soh.md#q-11-03)　用滑动窗口构造序列时，怎样避免数据泄漏？
- [14-06](project-aster.md#q-14-06)　人工审批期间进程重启，怎样让工作流继续？
- [15-05](project-ticketflow.md#q-15-05)　支付和超时回收同时发生，怎么避免一张票既售出又被释放？
