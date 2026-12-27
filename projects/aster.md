[项目学习入口](README.md) · [返回指南](../README.md)

# Aster 电商售后 Agent

**适合学过 [Hello-Agents](https://hello-agents.datawhale.cc/#/) 的同学。** 顾客先问能不能退，接着要求办理，最后又改了主意。助手需要听懂每句话，还要保证只有用户确认过的申请才会执行。

<a id="h0"></a>

## 从售后咨询到办理退款

![识别顾客意图后区分查询与办理。咨询只读取政策和订单，办理需要生成待确认单，用户确认后由业务服务复核，满足条件才记入模拟账本。](flows/aster.svg)

<a id="h1"></a>

## 关键原理

**回答从哪里来？** 政策和商品手册通过[检索增强生成（RAG）](../interview/deep-learning.md#q-08-50)查找依据。订单状态和金额由业务服务查询。模型理解意图、选择工具，MCP 连接工具与服务。

**谁能改订单？** LangGraph 组织步骤，遇到人工审批可以暂停并恢复。业务服务核验身份、归属、申请内容和订单状态。退款写入模拟账本，换货以生成受理记录为止。

<!-- technical -->

<a id="tech-architecture"></a>

## 系统架构与工具边界

先沿聊天请求走到 MCP，再从客户的确认按钮走一次。第二条路径不需要模型再做决定，确认单和订单在业务服务里重新核验。

![从 FastAPI 进入聊天图，LangGraph 根据意图约束能调用的工具。MCP 传递签名上下文，业务服务还要独立检查身份和订单归属。](flows/aster-architecture.svg)

**关联题**　[14-02](../interview/project-aster.md#q-14-02) · [14-08](../interview/project-aster.md#q-14-08)　｜　[Aster 架构](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/README.md#架构) · [聊天图](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/agent/chat_graph.py) · [工具实现](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/commerce_mcp/operations.py)

<a id="tech-retrieval"></a>

## 混合检索与引用校验

“这件能机洗吗”需要找相近表述，具体型号又要精确匹配。混合检索保留这两种线索。重排失败时还能沿用融合顺序，证据没有覆盖的部分则要说明缺口。

![同一次查询读取同一代索引。语义召回与关键词召回分别判断相关性，用 RRF 融合名次，可选重排，生成后核验引用和数字。](flows/aster-retrieval.svg)

**关联题**　[14-03](../interview/project-aster.md#q-14-03) · [14-04](../interview/project-aster.md#q-14-04)　｜　[召回与排序](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/rag/retriever.py) · [回答核验](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/agent/answer_grounding.py) · [索引发布](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/rag/index_knowledge.py)

<a id="tech-approval"></a>

## 退款确认与换货审批

顾客在确认前补发“先别退”，原确认单就不能直接执行。换货审批时即使服务重启，也可以按检查点找回执行位置，再从工单读取审批结果。两条路径都只处理模拟业务。

![退款前核对确认单、最新消息与订单快照。换货缺材料时等待客户，材料齐备后由管理员审批。恢复工作流时从数据库重读工单。](flows/aster-approval.svg)

**关联题**　[14-01](../interview/project-aster.md#q-14-01) · [14-06](../interview/project-aster.md#q-14-06)　｜　[退款确认](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/after_sales/refund_confirmation.py) · [换货工作流](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/workflow/graph.py)

<a id="tech-turns"></a>

## 会话锁与过期写入

把“能不能进来”和“还能不能写入”分开看。Redis 租约到期后，新轮次可以接手。旧轮次即便拿到模型回复，也要通过数据库里的消息版本检查。对话摘要可以帮助理解上下文，不能代替消息版本或订单记录。

![旧请求等待模型期间租约到期，新请求写入新的用户消息。旧请求回来时要在行锁内核对消息版本，释放 Redis 锁时也要核对持有者。](flows/aster-turns.svg)

**关联题**　[14-05](../interview/project-aster.md#q-14-05) · [14-07](../interview/project-aster.md#q-14-07)　｜　[会话版本](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/backend/app/db/turns.py) · [并发说明](https://github.com/shuijiushikun/Aster/blob/18582e34957e6c8450609cdf9faca5a87fffce07/README.md#会话并发与锁过期)

<!-- /technical -->

<a id="practice"></a>

## 顾客改口后，还能退款吗？

下面是一组模拟对话的预期结果。前两句依次发生，到了待确认状态，顾客可以取消，也可以在确认页提交。

| 用户操作 | 系统处理 | 模拟账本 |
| --- | --- | --- |
| “能退吗？” | 查政策与订单，说明资格 | 不变 |
| “帮我退掉” | 核对商品和金额，生成待确认单 | 不变 |
| “算了” | 撤销待确认申请 | 不变 |
| 点击确认 | 复核资格，符合条件才执行 | 成功后记一笔 |

<a id="h2"></a>

## 做完练习，怎么写进简历？

**动手练习**　画出确认和取消两条路径，再加一个“确认前订单状态变化”的用例。逐步写下允许调用的工具、申请状态和预期账本变化。

**完成后的简历示例**　设计售后 Agent 的多轮对话用例，覆盖确认、撤销与订单状态变化，标明工具调用条件和预期账本变化。

[项目开场问题](../interview/project-aster.md#opening) · [确认与权限](../interview/project-aster.md#q-14-02) · [审批恢复](../interview/project-aster.md#q-14-06) · [换个项目](README.md)

<!-- map -->

<a id="map"></a>

## 知识地图

| 业务步骤 | 关键原理 | 基础题 | 专项题 | 可展示材料 |
| --- | --- | --- | --- | --- |
| 判断咨询或办理 | 先分清用户意图和当前状态 | [08-51](../interview/deep-learning.md#q-08-51) | [14-01](../interview/project-aster.md#q-14-01) | 对话与可用操作表 |
| 检索政策 | 召回相关文档后逐条核对证据 | [08-50](../interview/deep-learning.md#q-08-50) | [14-04](../interview/project-aster.md#q-14-04) | 问法、依据与缺口 |
| 确认后写入 | 身份、权限和条件由服务端检查 | [03-28](../interview/networks.md#q-03-28) | [14-02](../interview/project-aster.md#q-14-02) | 确认与取消状态图 |
| 恢复审批 | 检查点与业务幂等分别核对 | [07-11](../interview/databases.md#q-07-11) | [14-06](../interview/project-aster.md#q-14-06) | 中断位置与模拟账本 |

<a id="chain"></a>

## 连续追问

**30 秒概述**　说清用户要咨询还是办理、系统有哪些动作，以及自己用什么记录核对结果。

**1 分钟展开**　沿一段对话讲检索、查询和确认。着重说用户改口、审批中断或工具超时后，谁决定下一步能否执行。

以下为原创追问。先说明做到哪一步。只做过推演时，用自己的图和预期结果说明判断，保留待验证项。

1. 请介绍售后助手。用户获得了什么帮助，哪些操作需要明确确认？　[16-01](../interview/project-common.md#q-16-01)
2. 从收到一句咨询开始，检索、工具调用和业务服务各在什么时候参与？　[16-03](../interview/project-common.md#q-16-03)
3. 你亲自梳理或实现了哪一段？如何区分框架提供的能力和自己的判断？　[16-04](../interview/project-common.md#q-16-04)
4. 为什么型号查询和口语化描述可以采用不同的检索手段？　[14-03](../interview/project-aster.md#q-14-03)
5. “帮我退掉”之后又说“算了”，哪些状态和操作必须随之改变？　[14-01](../interview/project-aster.md#q-14-01)
6. 人工审批时流程中断，恢复后怎样证明没有重复写模拟账本？　[14-06](../interview/project-aster.md#q-14-06)
7. 手册相关但恰好缺了关键条件，回答应该停在哪里？　[14-04](../interview/project-aster.md#q-14-04)
8. 如果确认请求超时，下一个最有价值的操作是什么？　[14-07](../interview/project-aster.md#q-14-07)

<a id="branch"></a>

## 易错分支

**原创追问**　“参数符合工具声明，模型就可以直接执行。”如果订单刚刚变更或用户已撤销，哪一层有权决定写入？恢复检查点又能证明什么？

<details>
<summary>展开核对思路</summary>

用三条模拟分支核对。只咨询时限于读操作，账本不变。生成待确认单后撤销，该申请停止执行。确认时若资格已经变化，业务服务需拒绝或重新发起确认。审批恢复要回查决定和业务记录，并用同一业务标识防止重复写入。检查点记录执行位置，不能单独证明业务副作用只发生一次。

</details>

[回到场景练习](#practice) · [项目通用问题](../interview/project-common.md) · [简历与材料](../materials/README.md) · [换个项目](README.md)
