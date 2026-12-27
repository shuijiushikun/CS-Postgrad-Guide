# 参考资料

想核对某个知识点时，可以从下面的题号回到面试题，或打开对应的教材、论文和官方文档。外部链接需要联网。

<a id="algorithms"></a>

## 数据结构

- [05-25 图遍历](../interview/data-structures.md#q-05-25)　BFS 的分层给出从起点出发的最少边数，带权路径要先说明边权条件。用 [MIT 6.006 讲义](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/pages/lecture-notes/)对照 BFS、DFS、堆、平衡树与最短路。

<a id="computer"></a>

## 计算机组成与 C++

- [06-06 地址转换](../interview/architecture-cpp.md#q-06-06)　先声明字节编址和页大小，区分寄存器、缓存、主存与虚拟地址空间。可查 [MIT 6.004 计算机组成](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/)。
- [06-19 虚函数](../interview/architecture-cpp.md#q-06-19)　语言规定动态分派语义，虚表是常见实现。对照 [C++ 工作草案中的虚函数](https://eel.is/c%2B%2Bdraft/class.virtual) 与 [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines) 的资源管理、析构规范。工作草案会更新，举例时说明标准版本。

<a id="systems"></a>

## 操作系统

- [04-07 调度](../interview/os.md#q-04-07)　讨论最短作业优先时先交代到达时间、能否抢占和运行时长是否已知。进程状态图是一种抽象。参见 [OSTEP 调度与虚拟化章节](https://pages.cs.wisc.edu/~remzi/OSTEP/)。
- [04-31 地址转换缓存](../interview/os.md#q-04-31)　TLB 未命中后可能查到有效映射。页故障可能涉及缺页、按需分配或权限检查，具体路径与体系结构有关。参见 [Linux 页表文档](https://docs.kernel.org/mm/page_tables.html)。
- 区分教材中的信号量记法与 [POSIX sem_wait](https://man7.org/linux/man-pages/man3/sem_wait.3.html) 的可见行为，线程共享范围可查 [pthreads](https://man7.org/linux/man-pages/man7/pthreads.7.html)。

<a id="network"></a>

## 计算机网络

- [03-02 协议分层](../interview/networks.md#q-03-02)　用 [TCP 规范 RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html) 核对序号、累计确认与连接关闭。收到 TCP 确认后，应用可能还没完成业务处理。
- [03-16 拥塞控制](../interview/networks.md#q-03-16)　[RFC 5681 第 3.2 节](https://datatracker.ietf.org/doc/html/rfc5681#section-3.2) 说明经典快恢复的退出条件。[RFC 6582 第 3 节](https://www.rfc-editor.org/rfc/rfc6582.html#section-3) 说明 NewReno 怎样处理只确认了部分数据的 ACK。
- [03-28 HTTP](../interview/networks.md#q-03-28)　先看 [HTTP 语义](https://www.rfc-editor.org/rfc/rfc9110.html)，再比较 [HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html)、[HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html) 和 [QUIC](https://www.rfc-editor.org/rfc/rfc9000.html)。[03-30 HTTPS](../interview/networks.md#q-03-30) 的握手顺序要标出 [TLS 版本](https://datatracker.ietf.org/doc/html/rfc8446)。
- [OSPFv2](https://datatracker.ietf.org/doc/html/rfc2328) 的链路状态信息有区域范围。[RFC 3021](https://datatracker.ietf.org/doc/html/rfc3021) 解释 IPv4 点对点链路的 /31 特例。IPv6 的分片行为参见 [RFC 8200](https://datatracker.ietf.org/doc/html/rfc8200)。

<a id="math"></a>

## 数学

- [02-06 泰勒公式](../interview/math.md#q-02-06) 与 [02-07 余项](../interview/math.md#q-02-07)　有限阶近似与无穷级数表示所需条件不同。对照 [OpenStax 泰勒级数](https://openstax.org/books/calculus-volume-2/pages/6-3-taylor-and-maclaurin-series) 与 [MIT 傅里叶级数章节](https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/pages/unit-iii-fourier-series-and-laplace-transform/)，注意收敛条件和间断点。
- [02-36 秩与零度](../interview/math.md#q-02-36)　对照 [MIT 18.06 线性代数](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/)，先确定映射的定义域。[02-31 极限定理](../interview/math.md#q-02-31) 可查 [MIT 18.05 概率与统计](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/)，不要省略独立性与矩条件。

<a id="discrete"></a>

## 离散数学

- [09-03 欧拉与哈密顿](../interview/discrete.md#q-09-03)　区分遍历边和遍历点，判断欧拉通路要考虑非孤立顶点的连通性。[09-12 平面图公式](../interview/discrete.md#q-09-12) 要声明连通分支与外部面。可按 [MIT 6.042J](https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/) 中的证明、关系、图和计数复习。

<a id="database"></a>

## 数据库

- [07-11 事务](../interview/databases.md#q-07-11)　InnoDB 在回滚时如何撤销修改，可以看[撤销日志](https://dev.mysql.com/doc/refman/8.4/en/innodb-undo-logs.html)。锁与多版本并发控制怎样配合，可以看[事务模型](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html)。
- [07-23 隔离级别](../interview/databases.md#q-07-23)　分别查 [PostgreSQL 17](https://www.postgresql.org/docs/17/transaction-iso.html) 与 [MySQL 8.4 InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)。对可重复读、一致性读和加锁读，先指定数据库与操作。
- [15-01 并发扣减](../interview/project-ticketflow.md#q-15-01)　核对 [条件更新](https://www.postgresql.org/docs/17/sql-update.html)、[行锁](https://www.postgresql.org/docs/17/explicit-locking.html) 与 [唯一约束](https://www.postgresql.org/docs/17/ddl-constraints.html)。避免库存变负和保证同一请求只办理一次，需要分别验证。
- [05-22 树索引](../interview/data-structures.md#q-05-22)　从 [Berkeley CS 186 的 B+ 树](https://cs186berkeley.net/notes/note4/) 过渡到 [InnoDB 聚簇与二级索引](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)。没有显式主键时，留意唯一非空索引与隐藏行标识的选择顺序。

<a id="models"></a>

## 机器学习与深度学习

- [08-30 训练步骤](../interview/deep-learning.md#q-08-30)　[自动求导](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) 会向叶张量的梯度累积。对照 PyTorch 2.9 的 [交叉熵输入](https://docs.pytorch.org/docs/2.9/generated/torch.nn.CrossEntropyLoss.html)、[BatchNorm2d](https://docs.pytorch.org/docs/2.9/generated/torch.nn.BatchNorm2d.html) 和 [Module 模式切换](https://docs.pytorch.org/docs/2.9/generated/torch.nn.Module.html)，区分训练状态、参数冻结与梯度记录。
- [08-35 数据划分](../interview/deep-learning.md#q-08-35)　scikit-learn 的 [数据泄漏](https://scikit-learn.org/stable/common_pitfalls.html)、[时序切分](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)、[概率校准](https://scikit-learn.org/stable/modules/calibration.html) 与 [评价指标](https://scikit-learn.org/stable/modules/model_evaluation.html) 分别对应预处理、时间顺序、置信度和评估口径。时间切分不能替代跨对象验证。
- [08-46 注意力开销](../interview/deep-learning.md#q-08-46)　[FlashAttention](https://arxiv.org/abs/2205.14135) 讨论精确注意力的访存优化。[LoRA](https://arxiv.org/abs/2106.09685) 讨论低秩适配。其余论文与规范见 [AI 常见考点](ai.md) 各节。

<a id="applications"></a>

## 五个项目如何查证

- [水下垃圾检测](../projects/underwater.md)　对照 [TrashCan 数据论文](https://arxiv.org/abs/2007.08097)、[检测标注格式](https://docs.ultralytics.com/datasets/detect/) 与 [COCO 评估实现](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py)。单个阈值的查准率与查全率不足以描述一条精确率–召回率曲线。
- [机场鸟类检测](../projects/birds.md)　从 [卷积形状](https://docs.pytorch.org/docs/2.9/generated/torch.nn.Conv2d.html) 与 [特征金字塔](https://arxiv.org/abs/1612.03144) 解释小目标。单帧检测与 [连续跟踪](https://arxiv.org/abs/2110.06864) 有不同的评价目标，场景练习只讨论方案。
- [电池 SOH](../projects/soh.md)　核对 [LSTM 门控与输入维度](https://docs.pytorch.org/docs/2.9/generated/torch.nn.LSTM.html) 和 [最大均值差异](https://www.jmlr.org/papers/v13/gretton12a.html) 的统计含义。分布更接近并不自动保证目标域预测误差下降。
- [Aster](../projects/aster.md)　参考 [LangGraph 持久化](https://docs.langchain.com/oss/python/langgraph/persistence)、[中断恢复](https://docs.langchain.com/oss/python/langgraph/interrupts) 与 [MCP 工具规范](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)。流程可恢复时，仍需检查外部动作是否会被重放。
- [TicketFlow](../projects/ticketflow.md)　对照 [PostgreSQL 17 并发行为](https://www.postgresql.org/docs/17/transaction-iso.html) 与 [Redis 事务](https://redis.io/docs/latest/develop/using-commands/transactions/)。推演时写清哪一份记录决定最终库存，单个存储内的保证不能直接延伸到多个系统。
