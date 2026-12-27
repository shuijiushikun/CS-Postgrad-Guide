[项目学习入口](README.md) · [返回指南](../README.md)

# Aster 电商售后 Agent

Aster 是一个电商售后助手，可以查商品手册和订单，也能协助办理退款、换货。查资料只要读数据，办理售后会改变订单状态，需要用户确认和服务端核验。学过 [Hello-Agents](https://hello-agents.datawhale.cc/#/) 的工具调用和知识检索后，可以从这个项目了解两者怎样配合。

<a id="h0"></a>

## 从售后咨询到办理退款

![识别顾客意图后区分查询与办理。咨询只读取政策和订单，办理需要生成待确认单，用户确认后由业务服务复核，满足条件才记入模拟账本。](flows/aster.svg)

<a id="h1"></a>

## 聊天、查资料和办理售后

**查询。** 模型先判断顾客想做什么。退货政策和商品说明从知识库查，用[检索增强生成（RAG）](../interview/deep-learning.md#q-08-50)组织回答。订单状态和金额随时会变，要通过 MCP 调用工具，向业务服务查询。

**办理。** 顾客确认后，业务服务还会检查订单归属、申请内容和最新状态。遇到人工审批，LangGraph 会记住进度，等审批结束再继续。这里的退款只写入模拟账本，换货只生成受理记录。

<!-- technical -->

<a id="tech-architecture"></a>

## 系统架构与工具边界

图中有两个入口。聊天时，模型可以选择获准的工具。顾客点击确认按钮后，业务服务直接核对确认单和订单，无需模型再判断一次。

![从 FastAPI 进入聊天图，LangGraph 根据意图约束能调用的工具。MCP 传递签名上下文，业务服务还要独立检查身份和订单归属。](flows/aster-architecture.svg)

**关联题**　[14-02](../interview/project-aster.md#q-14-02) · [14-08](../interview/project-aster.md#q-14-08)　｜　[Aster 架构](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/README.md#架构) · [聊天图](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/agent/chat_graph.py) · [工具实现](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/commerce_mcp/operations.py)

<a id="tech-retrieval"></a>

## 混合检索与引用校验

顾客问“这件能机洗吗”，商品手册里可能写的是“洗涤方式”。语义检索能找到相近说法，关键词检索则便于核对型号。合并两组结果后，还要核对引用的原文有没有说明这款商品能否机洗。

![同一次查询读取同一代索引。语义召回与关键词召回分别判断相关性，用 RRF 融合名次，可选重排，生成后核验引用和数字。](flows/aster-retrieval.svg)

**关联题**　[14-03](../interview/project-aster.md#q-14-03) · [14-04](../interview/project-aster.md#q-14-04)　｜　[召回与排序](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/rag/retriever.py) · [回答核验](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/agent/answer_grounding.py) · [索引发布](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/rag/index_knowledge.py)

<a id="tech-approval"></a>

## 退款确认与换货审批

顾客在确认前补发“先别退”，原确认单就不能直接执行。换货审批时即使服务重启，也可以按检查点找回执行位置，再从工单读取审批结果。两条路径都只处理模拟业务。

![退款前核对确认单、最新消息与订单快照。换货缺材料时等待客户，材料齐备后由管理员审批。恢复工作流时从数据库重读工单。](flows/aster-approval.svg)

**关联题**　[14-01](../interview/project-aster.md#q-14-01) · [14-06](../interview/project-aster.md#q-14-06)　｜　[退款确认](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/after_sales/refund_confirmation.py) · [换货工作流](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/workflow/graph.py)

<a id="tech-turns"></a>

## 会话锁与过期写入

模型还在回答上一条消息时，顾客可能已经改了主意。Redis 锁过期后，新请求可以继续处理。旧请求拿到回复后，还得检查数据库里的消息版本，避免把过时的回答写进新对话。

![旧请求等待模型期间租约到期，新请求写入新的用户消息。旧请求回来时要在行锁内核对消息版本，释放 Redis 锁时也要核对持有者。](flows/aster-turns.svg)

**关联题**　[14-05](../interview/project-aster.md#q-14-05) · [14-07](../interview/project-aster.md#q-14-07)　｜　[会话版本](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/db/turns.py) · [并发说明](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/README.md#会话并发与锁过期)

<!-- /technical -->

<a id="practice"></a>

## 退款申请的确认与撤销

前两句按顺序发生。到了待确认这一步，顾客可以取消，也可以点击确认。表格最后两行分别列出两种选择的预期结果。

| 用户操作 | 系统处理 | 模拟账本 |
| --- | --- | --- |
| “能退吗？” | 查政策与订单，说明资格 | 不变 |
| “帮我退掉” | 核对商品和金额，生成待确认单 | 不变 |
| “算了” | 撤销待确认申请 | 不变 |
| 点击确认 | 复核资格，符合条件才执行 | 成功后记一笔 |

<a id="h2"></a>

## 简历写法 · 对话测试

**动手练习**　画出确认和取消两条路径，再加一个“确认前订单状态变化”的用例。逐步写下允许调用的工具、申请状态和预期账本变化。

**简历示例**　为售后助手设计多轮对话测试用例，覆盖确认退款、撤销申请、订单状态变化三种情况，列出每步可调用的工具和预期账本记录。

[项目介绍与常见问题](../interview/project-aster.md#opening) · [确认与权限](../interview/project-aster.md#q-14-02) · [审批恢复](../interview/project-aster.md#q-14-06) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 业务步骤与相关面试题

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 判断咨询或办理 | 先分清用户意图和当前状态 | [08-51](../interview/deep-learning.md#q-08-51) | [14-01](../interview/project-aster.md#q-14-01) | 对话与可用操作表 |
| 检索政策 | 召回相关文档后逐条核对证据 | [08-50](../interview/deep-learning.md#q-08-50) | [14-04](../interview/project-aster.md#q-14-04) | 回答与手册原文对照表 |
| 确认后写入 | 身份、权限和条件由服务端检查 | [03-28](../interview/networks.md#q-03-28) | [14-02](../interview/project-aster.md#q-14-02) | 确认与取消状态图 |
| 恢复审批 | 恢复进度后检查是否已办理 | [07-11](../interview/databases.md#q-07-11) | [14-06](../interview/project-aster.md#q-14-06) | 中断位置与模拟账本 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　说清用户要咨询还是办理、系统有哪些动作，以及自己用什么记录核对结果。

**1 分钟展开**　沿一段对话讲检索、查询和确认。着重说用户改口、审批中断或工具超时后，谁决定下一步能否执行。

1. 请介绍售后助手。用户获得了什么帮助，哪些操作需要明确确认？　[16-01](../interview/project-common.md#q-16-01)
2. 从收到一句咨询开始，检索、工具调用和业务服务各在什么时候参与？　[16-03](../interview/project-common.md#q-16-03)
3. 你亲自梳理或实现了哪一段？如何区分框架提供的能力和自己的判断？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么型号查询和口语化描述可以采用不同的检索手段？　[14-03](../interview/project-aster.md#q-14-03)
5. “帮我退掉”之后又说“算了”，哪些状态和操作必须随之改变？　[14-01](../interview/project-aster.md#q-14-01)
6. 人工审批时流程中断，恢复后怎样证明没有重复写模拟账本？　[14-06](../interview/project-aster.md#q-14-06)
7. 手册相关但恰好缺了关键条件，回答应该停在哪里？　[14-04](../interview/project-aster.md#q-14-04)
8. 顾客点击确认后一直没收到结果，你会先查什么？　[14-07](../interview/project-aster.md#q-14-07)

<a id="branch"></a>

## 工具参数和办理权限

**追问**　“参数符合工具声明，模型就可以直接执行。”如果订单刚刚变更或用户已撤销，哪一层有权决定写入？恢复检查点又能证明什么？

<details>
<summary>查看回答思路</summary>

参数格式正确，只能说明工具读得懂这次请求。顾客撤销后申请就应停止。如果订单已经变了，业务服务需要拒绝或请顾客重新确认。恢复审批时，检查点能告诉系统从哪一步继续，是否办过还得查业务记录，避免同一笔申请被记账两次。

</details>

[回到示例](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)

选读　[Aster 项目说明与源码](https://github.com/shuijiushikun/Aster)
