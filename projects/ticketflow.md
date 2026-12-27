[项目学习入口](README.md) · [返回指南](../README.md)

# TicketFlow 高并发票务后端

**适合熟悉 HTTP、数据库事务与并发控制的同学。** 两个人同时抢最后一张票，其中一人没收到响应又点了一次。系统既要控制余票，也要识别重复请求。

<a id="h0"></a>

## 从提交申请到预订成功

![普通预约同步处理，集中抢票先受理并排队，后台再处理。两种路径都检查库存并创建预订，模拟支付后出票，取消或到期后释放库存。](flows/ticketflow.svg)

<a id="h1"></a>

## 关键原理

**受理与预留。** 普通预约直接尝试预订，集中抢票先返回申请编号，用户再查结果。Redis 用于缓存、限流和排队。库存是否扣减成功，由 PostgreSQL 在[事务](../interview/databases.md#q-07-11)里判定，预订创建失败则一起回滚。

**并发与重试。** 不同用户抢同一张票时，数据库在一次更新中检查余量并扣减，只有成功扣减的一方能创建预订。同一用户重试时，系统用绑定用户与请求内容的幂等标识查回已有结果。

<!-- technical -->

<a id="tech-architecture"></a>

## 服务架构与读写分工

沿普通预订和秒杀申请各走一遍。前者当场尝试占用一张票，后者先拿到的是排队资格。两个入口最终都要经过同一个库存判断。

![普通预约同步调用预订服务。秒杀请求先受理再交给独立 Worker。两个 Worker 共用 PostgreSQL 和 Redis，维护进程负责补偿与回收。](flows/ticketflow-architecture.svg)

**关联题**　[15-03](../interview/project-ticketflow.md#q-15-03) · [15-08](../interview/project-ticketflow.md#q-15-08)　｜　[TicketFlow 架构](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/README.md#系统结构) · [预订服务](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/reservations.py) · [维护任务](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/worker.py)

<a id="tech-dispatch"></a>

## 异步受理与投递补偿

如果申请已经提交，进程却在发任务前退出，Outbox 仍记着待办。补投后即使同一任务到了两次，消费者也只处理仍在排队的申请。成功预订后还要在期限内支付。

![第一次事务保存排队申请、幂等响应和投递待办。Worker 另开事务锁住申请，成功时保存票据、申请结果和库存待办。](flows/ticketflow-dispatch.svg)

**关联题**　[15-04](../interview/project-ticketflow.md#q-15-04) · [15-10](../interview/project-ticketflow.md#q-15-10)　｜　[受理入口](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/seckill.py) · [秒杀消费](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/seckill_worker.py) · [待办补偿](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/outbox.py)

<a id="tech-reservation"></a>

## 并发扣票与票据状态

同一用户重试时，先按用户、操作和幂等键找原响应，再比请求摘要。同键换了内容会冲突。两个用户各发一个有效请求时，能否都成功取决于数据库里剩下几张票。

![两位用户竞争最后一张票，受条件约束的更新只有一方成功。支付、取消和超时回收锁住同一张票，复核后再改变状态。](flows/ticketflow-reservation.svg)

**关联题**　[15-01](../interview/project-ticketflow.md#q-15-01) · [15-02](../interview/project-ticketflow.md#q-15-02) · [15-05](../interview/project-ticketflow.md#q-15-05)　｜　[库存与释放](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/reservations.py) · [模拟支付](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/payment.py) · [幂等记录](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/idempotency.py)

<a id="tech-replica"></a>

## 余票副本与版本校验

设版本 42 已经售罄，迟到的版本 41 还显示一张。只给缓存设过期时间，旧值照样可能覆盖新值。写入时比较版本才能挡住这次倒退，而尚未送达的新版本仍会造成短暂延迟。压测时要把余票查询耗时和从申请到预订成功的耗时分开统计。

![库存事务递增版本并保存同步待办。快照乱序抵达时，Redis 拒绝低版本回写。缓存缺失时有界回源，删除票种时保留版本墓碑。](flows/ticketflow-replica.svg)

**关联题**　[15-06](../interview/project-ticketflow.md#q-15-06) · [15-07](../interview/project-ticketflow.md#q-15-07)　｜　[库存同步](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/inventory.py) · [余票查询](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/inventory_query.py)

<!-- /technical -->

<a id="practice"></a>

## 最后一张票会被扣几次？

假设只剩一张，甲的预订先提交成功，但响应丢失。下表按时间顺序推演，尚未发生支付。

| 事件 | 业务结果 | 可用余票 |
| --- | --- | --- |
| 甲首次提交 | 创建预订，暂时占票 | 0 张 |
| 甲原请求重试 | 返回同一预订，不再占票 | 0 张 |
| 乙尝试预订 | 当前无票，预订失败 | 0 张 |
| 甲预订超时 | 释放占用，乙需重新申请 | 1 张 |

<a id="h2"></a>

## 做完练习，怎么写进简历？

**动手练习**　画出待支付、已支付和已过期三种状态，分别推演支付先到和超时先到。标出哪一步可以回补库存，检查同一张票能否回补两次。

**完成后的简历示例**　绘制票务预订状态图，推演重复提交与支付超时两类场景，梳理防止重复扣减和重复释放的条件。

[项目开场问题](../interview/project-ticketflow.md#opening) · [幂等与并发](../interview/project-ticketflow.md#q-15-02) · [支付与超时](../interview/project-ticketflow.md#q-15-05) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 知识地图

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 集中受理 | 队列缓冲突发流量 | [05-10](../interview/data-structures.md#q-05-10) | [15-03](../interview/project-ticketflow.md#q-15-03) | 受理与终态时间线 |
| 扣减并预留 | 条件更新与事务一起保护库存 | [07-14](../interview/databases.md#q-07-14) | [15-01](../interview/project-ticketflow.md#q-15-01) | 并发请求交错表 |
| 响应丢失重试 | 请求语义与业务幂等 | [03-28](../interview/networks.md#q-03-28) | [15-02](../interview/project-ticketflow.md#q-15-02) | 标识、内容与结果表 |
| 支付或释放 | 只有一条合法状态迁移能成功 | [07-13](../interview/databases.md#q-07-13) | [15-05](../interview/project-ticketflow.md#q-15-05) | 票据状态与余票核对表 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　说明集中抢票带来的竞争，分清受理、预留和出票，再讲一次个人推演或验证。

**1 分钟展开**　从两名用户争最后一张票开始，加入一次响应丢失和一次超时回收。每走一步都说清票据状态和可用库存。

以下为原创追问。先说明做到哪一步。只做过推演时，用自己的图和预期结果说明判断，保留待验证项。

1. 请介绍订票系统。普通预订和集中抢票的用户体验有什么不同？　[16-01](../interview/project-common.md#q-16-01)
2. 一次请求从进入队列到成功出票，经过哪些步骤？在哪一步已经占票？　[16-03](../interview/project-common.md#q-16-03)
3. 哪些流程由你设计、推演或实际实现？哪份材料能证明对应工作？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么不把入队成功直接显示成售票成功？　[15-03](../interview/project-ticketflow.md#q-15-03)
5. 另一个用户抢票和同一请求重试，分别需要什么约束？　[15-02](../interview/project-ticketflow.md#q-15-02)
6. 如果扣减与创建预订之间发生失败，如何核对库存与票据仍一致？　[15-01](../interview/project-ticketflow.md#q-15-01)
7. 接口返回快但队列持续增长，哪些指标才能说明用户最终等了多久？　[15-07](../interview/project-ticketflow.md#q-15-07)
8. 支付与过期回收同时发生，下一轮如何构造两种到达顺序来验证？　[15-05](../interview/project-ticketflow.md#q-15-05)

<a id="branch"></a>

## 易错分支

**原创追问**　“给库存加锁后，所有重复请求都解决了。”若用户拿不到首次响应并再次提交，该返回第二张票、无票，还是首次结果？重复释放又怎样检查？

<details>
<summary>展开核对思路</summary>

假设一张票，甲的请求已经提交。按用户、业务标识和内容确认是同一次申请后，应返回已有结果。若预留先变为已支付，超时任务不能再释放。若预留先变为已过期，只允许这次有效变化把余票从 0 恢复到 1，重复任务不能再加。此处是状态推演，外部支付对账和补偿需另行验证。

</details>

[回到场景练习](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)
