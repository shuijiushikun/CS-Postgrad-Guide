# AI 常见考点

[机器学习基础](../interview/deep-learning.md#part-31) · [神经网络与训练](../interview/deep-learning.md#part-1) · [卷积神经网络](../interview/deep-learning.md#part-9) · [序列模型](../interview/deep-learning.md#part-17) · [大语言模型](../interview/deep-learning.md#part-47)

下方整理了大模型和智能体的常见考点。每节末尾都能找到对应的面试题和参考资料。

<a id="ex-ai-01"></a>

## Transformer 与自注意力

自注意力让一个词在生成新的表示时，也能用到上下文里的信息。每个位置都会得到查询、键和值三个向量，通常记成 Q、K、V。用查询与各个键做点积，除以键向量维数的平方根，再用 softmax 把分数转成权重。最后按权重对值向量求和。

自回归模型在训练时也要挡住未来的词，否则预测下一个词时就能提前看到答案。这就是因果掩码的作用。位置编码则告诉模型词与词的先后关系。

**追问**　同一句话里的两个相同词，经过一层注意力后，表示还会相同吗？

[08-41 注意力](../interview/deep-learning.md#q-08-41) · [08-45 模型结构](../interview/deep-learning.md#q-08-45) · [Transformer 论文](https://arxiv.org/abs/1706.03762)

<a id="ex-ai-02"></a>

## 检索增强生成（RAG）

文档先分段、建索引。用户提问时，系统找出相关段落，把它们和问题一起交给模型生成回答。更新文档和索引就能让模型参考新资料，不必为每次知识更新重新训练。

回答出错时，可以把检索出来的段落单独拿出来看。如果正确的段落根本没找到，检查分段和检索。如果找到了却答错，再检查送入模型的上下文、适用条件和引用位置。

**追问**　两份文档的说法不一致，怎样判断哪一份适用于当前问题？

[08-50 RAG](../interview/deep-learning.md#q-08-50) · [14-04 依据不足](../interview/project-aster.md#q-14-04) · [RAG 论文](https://arxiv.org/abs/2005.11401)

<a id="ex-ai-03"></a>

## 智能体（Agent）与工作流

在固定工作流里，主要步骤和分支由开发者预先安排。智能体还可以根据当前任务和工具返回的结果，决定下一步查什么、调用哪个工具，或直接作答。两种做法可以共用，例如把需要确认的操作放在固定流程里。

面试时可以画出一次完整调用。标出哪些信息由模型判断，哪些状态由程序保存，以及任务完成或多次失败后怎样停止。

**追问**　如果模型反复调用同一个工具，程序怎么发现并结束这个循环？

[14-01 意图](../interview/project-aster.md#q-14-01) · [14-05 状态](../interview/project-aster.md#q-14-05) · [ReAct 论文](https://arxiv.org/abs/2210.03629)

<a id="ex-ai-04"></a>

## 工具调用与重复提交

模型给出工具名和参数后，程序还要检查参数、用户权限和当前业务状态。查资料和提交申请的风险不同。后者可能改变数据，需要确认用户确实同意这次操作。

超时只表示没有及时收到响应。服务端可能已经写入成功。这时可以先查处理结果，重试时沿用同一个请求标识，避免同一笔申请被处理两次。

**追问**　参数都符合格式，为什么仍然可能拒绝执行？

[14-02 校验](../interview/project-aster.md#q-14-02) · [14-07 超时](../interview/project-aster.md#q-14-07) · [LangGraph 中断与重放](https://docs.langchain.com/oss/python/langgraph/interrupts)

<a id="ex-ai-05"></a>

## MCP 的作用

MCP 约定了应用和外部服务怎样交换信息。宿主应用管理客户端，客户端连接服务器，通过 `tools/list` 查看可用工具，通过 `tools/call` 发起调用。服务器再去访问实际的文件、数据库或业务系统。

介绍项目时可以说清客户端和服务器各在哪里。接入协议以后，谁可以使用某个工具、哪些操作需要确认，仍要由应用和具体服务决定。

**追问**　换掉一个工具的内部实现，哪些接口约定需要保持一致？

[14-08 组件职责](../interview/project-aster.md#q-14-08) · [MCP 架构](https://modelcontextprotocol.io/specification/2025-06-18/architecture) · [工具规范](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

<a id="ex-ai-06"></a>

## 监督微调（SFT）

监督微调用输入和示范回答继续训练模型，让它学会一类任务的答法。语言模型通常逐个预测目标词元（token），用正确词元的负对数概率计算损失。指令部分是否也参与计算，要看数据处理和训练设置。

如果格式经常出错，可以考虑加入格式一致的示范，再用程序检查输出。如果问题来自资料过期，应先考虑更新检索内容。评估时要留出没参加训练的新问题。

**追问**　把同一批训练问题换个说法再测试，能说明模型会处理全新的任务吗？

[08-49 微调](../interview/deep-learning.md#q-08-49) · [08-35 划分](../interview/deep-learning.md#q-08-35) · [TRL SFT Trainer](https://huggingface.co/docs/trl/en/sft_trainer)

<a id="ex-ai-07"></a>

## 强化学习与奖励设计

智能体根据观察选择动作，环境返回奖励和新的观察。训练希望提高的是长期的期望累计回报，因此当下得分最高的动作未必是最好的选择。

奖励设计会决定模型倾向于做什么。比如只按完成任务的数量打分，模型可能会草率结束任务。评估时还要看结果是否正确、是否符合用户要求，以及多走了多少无用步骤。

**追问**　奖励提高了，实际任务成功率却没变，你会检查哪些失败记录？

[08-31 反馈信号](../interview/deep-learning.md#q-08-31) · [14-09 场景设计](../interview/project-aster.md#q-14-09) · [强化学习基本概念](https://spinningup.openai.com/en/latest/spinningup/rl_intro.html) · [带人类反馈的训练实例](https://arxiv.org/abs/2203.02155)
