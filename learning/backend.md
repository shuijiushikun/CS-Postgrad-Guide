[学习路线](README.md) · [开发与实验工具](README.md#tools)

# 后端开发路线

从查余票开始，逐步加上预订、付款和超时释放。TicketFlow 用 Python 和 FastAPI 开发。熟悉 Java 的同学可以沿用 Spring Boot，重点看库存和订单怎样一起变化。

[写接口](#api) · [学事务](#database) · [缓存与排队](#cache) · [TicketFlow](#tickets) · [准备面试](#interview)

<a id="api"></a>

## 做一个查余票的接口

两种做法选一种。先用一场活动的样例数据，传入活动编号，返回活动名和剩余票数。

- **Python**　看 [Python 基础](https://docs.python.org/zh-cn/3/tutorial/)和 [FastAPI 中文教程](https://fastapi.tiangolo.com/zh/tutorial/)里的路径参数、响应模型和错误处理。
- **Java**　熟悉[类和集合](https://dev.java/learn/)后，跟着 [Spring Boot 的 REST 示例](https://spring.io/guides/gs/rest-service)写一个查询接口。

分别试试还有票、已售罄和查不到活动。前两种都能查到活动，最后一种才需要返回找不到资源。可以用[HTTP 面试题](../interview/networks.md#q-03-28)复习请求和响应。

<a id="database"></a>

## 让预订记录和库存对得上

给活动加一张预订表。先看 [PostgreSQL 事务入门](https://www.postgresql.org/docs/current/tutorial-transactions.html)，把扣减库存和写入预订放在同一次事务里，试着让其中一步失败，再核对两张表。

两个人同时抢最后一张票时，还要考虑并发。对照[并发扣票图](../projects/ticketflow.md#tech-reservation)，找出系统在哪里判断余票、哪一步能阻止超卖。

[事务与回滚](../interview/databases.md#q-07-11) · [并发控制](../interview/databases.md#q-07-13) · [使用 MySQL 时可读 InnoDB 事务说明](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html)

<a id="cache"></a>

## 用 Redis 查余票，让抢票请求排队

先看 [Redis 入门](https://redis.io/docs/latest/develop/get-started/)，再把 TicketFlow 的两条流程分开看。

- **查余票**　对照[余票缓存图](../projects/ticketflow.md#tech-replica)，看看缓存还显示有票时，数据库里的票可能已经被谁占了。
- **抢票**　沿着[异步受理图](../projects/ticketflow.md#tech-dispatch)找到请求入队、后台处理和真正扣票的时刻。

能解释页面上「已排队」和「预订成功」各自意味着什么，就可以把两条流程串起来了。

<a id="tickets"></a>

## TicketFlow · 追踪一张票的去向

先看 [TicketFlow 业务流程](../projects/ticketflow.md#h0)和[系统架构](../projects/ticketflow.md#tech-architecture)，再做[最后一张票的练习](../projects/ticketflow.md#practice)。按顺序记下首次预订、重复提交、另一个人抢票和超时释放后的余票数。

有开发基础的话，可以在本地给预订接口补一个重复提交测试。让同一请求发送两次，对照返回的预订编号和库存，看看是否只扣了一张票。

[项目仓库与运行说明](https://github.com/shuijiushikun/TicketFlow) · [开发与实验工具](README.md#tools)

<a id="interview"></a>

## 用一张状态图讲项目

把预留、售出和取消画出来，在箭头旁边写清触发条件。介绍自己的工作时，可以选一个亲自验证过的异常场景，说明怎样发现问题、做了什么改动、又怎样确认改动有效。

[项目简历写法](../projects/ticketflow.md#h2) · [工程简历样例](../materials/engineering.md) · [票务面试题](../interview/project-ticketflow.md) · [练连续追问](../projects/ticketflow.md#chain)
