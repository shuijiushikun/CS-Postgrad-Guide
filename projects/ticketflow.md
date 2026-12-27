[项目学习入口](README.md) · [返回指南](../README.md)

# TicketFlow 高并发票务后端

TicketFlow 处理订票申请、预留库存，在模拟支付后出票。学过 HTTP、事务和并发控制，可以用它了解多人同时抢票时怎样防止超卖，用户重复提交时怎样避免多扣一张票。

<a id="h0"></a>

## 从提交申请到预订成功

![普通预约同步处理，集中抢票先受理并排队，后台再处理。两种路径都检查库存并创建预订，模拟支付后出票，取消或到期后释放库存。](flows/ticketflow.svg)

<a id="h1"></a>

## 排队、占票和重复提交

**受理与预留。** 普通预约直接预订，集中抢票先返回申请编号，这时还没占票。Redis 负责缓存、限流和排队。PostgreSQL 在[事务](../interview/databases.md#q-07-11)里扣减库存。创建预订失败，库存也会回滚。

**并发与重试。** 不同用户抢最后一张票，数据库在一次更新中检查并扣减余票，只有一人能成功。同一用户用相同标识和内容重试，系统就返回原结果，这叫幂等。

<!-- technical -->

<a id="tech-architecture"></a>

## 服务架构与读写分工

普通预订由接收请求的服务当场处理，集中抢票则把工作交给后台进程。两个入口最终都要检查同一份库存。

![普通预约同步调用预订服务。秒杀请求先受理再交给独立 Worker。两个 Worker 共用 PostgreSQL 和 Redis，维护进程负责补偿与回收。](flows/ticketflow-architecture.svg)

**关联题**　[15-03](../interview/project-ticketflow.md#q-15-03) · [15-08](../interview/project-ticketflow.md#q-15-08)　｜　[TicketFlow 架构](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/README.md#系统结构) · [预订服务](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/reservations.py) · [维护任务](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/worker.py)

<a id="tech-dispatch"></a>

## 异步受理与投递补偿

申请和待发送的任务（Outbox 记录）一起存进数据库。即使程序在发送前退出，也能找到这条记录并补发。后台收到重复任务时，只处理仍在排队的申请。预订成功后，用户还要在期限内支付。

![第一次事务保存排队申请、幂等响应和投递待办。Worker 另开事务锁住申请，成功时保存票据、申请结果和库存待办。](flows/ticketflow-dispatch.svg)

**关联题**　[15-04](../interview/project-ticketflow.md#q-15-04) · [15-10](../interview/project-ticketflow.md#q-15-10)　｜　[受理入口](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/seckill.py) · [秒杀消费](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/seckill_worker.py) · [待办补偿](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/outbox.py)

<a id="tech-reservation"></a>

## 并发扣票与票据状态

重试时，系统按用户、操作和幂等键查找上次的结果，再比对请求摘要。如果同一个键对应的购票内容变了，系统会拒绝这次请求。两个不同用户同时买票时，还要靠数据库的条件更新防止超卖。

![两位用户竞争最后一张票，受条件约束的更新只有一方成功。支付、取消和超时回收锁住同一张票，复核后再改变状态。](flows/ticketflow-reservation.svg)

**关联题**　[15-01](../interview/project-ticketflow.md#q-15-01) · [15-02](../interview/project-ticketflow.md#q-15-02) · [15-05](../interview/project-ticketflow.md#q-15-05)　｜　[库存与释放](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/reservations.py) · [模拟支付](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/payment.py) · [幂等记录](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/idempotency.py)

<a id="tech-replica"></a>

## 余票副本与版本校验

如果第 42 版余票已经是零，第 41 版的“一张”却更晚送到，就不能让它覆盖第 42 版。缓存写入时比较版本号可以防止这类覆盖。新消息还没送到时，页面仍可能短暂显示旧余票，最终以预订结果为准。

![库存事务递增版本并保存同步待办。快照乱序抵达时，Redis 拒绝低版本回写。缓存缺失时有界回源，删除票种时保留版本墓碑。](flows/ticketflow-replica.svg)

**关联题**　[15-06](../interview/project-ticketflow.md#q-15-06) · [15-07](../interview/project-ticketflow.md#q-15-07)　｜　[库存同步](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/inventory.py) · [余票查询](https://github.com/shuijiushikun/TicketFlow/blob/08308c0bccafe589f1f3451a4a97f3816c01ecaf/src/services/inventory_query.py)

<!-- /technical -->

<a id="practice"></a>

## 最后一张票的库存变化

只剩一张票，甲预订成功，没收到响应，也没有支付。

| 事件 | 业务结果 | 可用余票 |
| --- | --- | --- |
| 甲首次提交 | 创建预订，暂时占票 | 0 张 |
| 甲原请求重试 | 返回同一预订，不再占票 | 0 张 |
| 乙尝试预订 | 当前无票，预订失败 | 0 张 |
| 甲预订超时 | 释放占用，乙需重新申请 | 1 张 |

<a id="h2"></a>

## 简历写法 · 并发场景分析

**动手练习**　画出待支付、已支付和已过期三种状态，分别推演支付先到和超时先到。标出哪一步可以回补库存，检查同一张票能否回补两次。

**简历示例**　绘制票务预订状态图，推演重复提交与支付超时两类场景，梳理防止重复扣减和重复释放的条件。

[项目介绍与常见问题](../interview/project-ticketflow.md#opening) · [幂等与并发](../interview/project-ticketflow.md#q-15-02) · [支付与超时](../interview/project-ticketflow.md#q-15-05) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 业务步骤与相关面试题

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 集中抢票 | 队列缓冲突发流量 | [05-10](../interview/data-structures.md#q-05-10) | [15-03](../interview/project-ticketflow.md#q-15-03) | 从排队到出票的时间线 |
| 扣减并预留 | 条件更新与事务一起保护库存 | [07-14](../interview/databases.md#q-07-14) | [15-01](../interview/project-ticketflow.md#q-15-01) | 并发请求交错表 |
| 响应丢失重试 | 请求语义与业务幂等 | [03-28](../interview/networks.md#q-03-28) | [15-02](../interview/project-ticketflow.md#q-15-02) | 标识、内容与结果表 |
| 支付或释放 | 只有一条合法状态迁移能成功 | [07-13](../interview/databases.md#q-07-13) | [15-05](../interview/project-ticketflow.md#q-15-05) | 票据状态与余票核对表 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　说明集中抢票带来的竞争，分清受理、预留和出票，再讲一次个人推演或验证。

**1 分钟展开**　从两名用户争最后一张票开始，加入一次响应丢失和一次超时回收。每走一步都说清票据状态和可用库存。

1. 请介绍订票系统。普通预订和集中抢票的用户体验有什么不同？　[16-01](../interview/project-common.md#q-16-01)
2. 一次请求从进入队列到成功出票，经过哪些步骤？在哪一步已经占票？　[16-03](../interview/project-common.md#q-16-03)
3. 哪些流程由你设计、推演或实际实现？哪份材料能证明对应工作？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么不把入队成功直接显示成售票成功？　[15-03](../interview/project-ticketflow.md#q-15-03)
5. 另一个用户抢票和同一请求重试，分别需要什么约束？　[15-02](../interview/project-ticketflow.md#q-15-02)
6. 如果扣减与创建预订之间发生失败，如何核对库存与票据仍一致？　[15-01](../interview/project-ticketflow.md#q-15-01)
7. 接口返回快但队列持续增长，哪些指标才能说明用户最终等了多久？　[15-07](../interview/project-ticketflow.md#q-15-07)
8. 支付与过期回收同时发生，下一轮如何构造两种到达顺序来验证？　[15-05](../interview/project-ticketflow.md#q-15-05)

<a id="branch"></a>

## 防超卖与防重复提交

**追问**　“给库存加锁后，所有重复请求都解决了。”若用户拿不到首次响应并再次提交，该返回第二张票、无票，还是首次结果？重复释放又怎样检查？

<details>
<summary>查看回答思路</summary>

假设一张票，甲的请求已经提交。按用户、业务标识和内容确认是同一次申请后，应返回已有结果。如果预订已经支付，超时任务不能释放这张票。如果先过期，余票只能在预订从待支付变为已过期时加回一次。此后再运行超时任务，状态没有变化，余票也不能再加。真正接入支付渠道后还需要单独处理对账和退款。

</details>

[回到示例](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)

选读　[TicketFlow 项目说明与源码](https://github.com/shuijiushikun/TicketFlow)
