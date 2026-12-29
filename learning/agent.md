[学习路线](README.md) · [开发与实验工具](README.md#tools)

# AI Agent 路线

沿着一笔售后订单学智能体。先让它查到正确的信息，再决定什么时候可以办理退款。已经会调用工具，可以从第二步开始。

[Hello-Agents](#basics) · [Learn Claude Code](#loop) · [Aster](#aster) · [准备面试](#interview)

<a id="basics"></a>

## Hello-Agents · 让模型学会查资料

会写简单的 Python 函数、能看懂接口返回的 JSON，就可以开始。打开 [Hello-Agents 在线教程](https://hello-agents.datawhale.cc/#/) 或[章节目录](https://github.com/datawhalechina/hello-agents#readme)，先挑这几章。

- **第 1、3、4 章**　了解大语言模型和 ReAct。试着用一张模拟订单表写个查询工具，让模型根据订单号查状态。
- **第 8 章**　学习检索增强生成（RAG）。把两款商品的说明书分开，看看回答里引用的是哪一款。

拿订单状态和商品说明各试一次。能说清答案从哪里来、没查到时该怎么回复，就可以继续了。

<a id="loop"></a>

## Learn Claude Code · 看懂工具怎样执行

[Learn Claude Code 中文版](https://github.com/shareAI-lab/learn-claude-code/blob/main/README-zh.md) 用编程助手讲智能体的工作方式。先读[仓库目录](https://github.com/shareAI-lab/learn-claude-code)里的前三节，把例子中的工具换成订单查询，就能和上一步连起来。

- **s01 · Agent Loop**　沿着一次对话看模型什么时候请求工具，什么时候给出最终回答。
- **s02 · Tool Use**　看程序怎样选中对应函数、传入参数，再把结果交回模型。
- **s03 · Permission**　区分可以直接查的信息和需要用户确认的操作。

画下从提问到拿到订单结果的过程，标出哪一步由模型选择，哪一步由程序检查。想了解长对话和外部工具，再选读 s08、s09 和 s14。

<a id="aster"></a>

## Aster · 从售后咨询到确认退款

打开 [Aster 售后助手](../projects/aster.md)，先看[系统架构](../projects/aster.md#tech-architecture)，再跟着[退款确认和换货审批](../projects/aster.md#tech-approval)走一遍。项目用模拟账本演示退款。

- **查商品和订单**　看[知识检索与引用校验](../projects/aster.md#tech-retrieval)，对照商品型号检查答案依据。
- **确认或撤销退款**　打开[对话练习](../projects/aster.md#practice)，分别试试只问政策、提交申请、取消和确认，看哪一步会改变账本。
- **换货和长对话**　想深入了解审批后怎样继续、对话变长后保留什么，可以回看 Hello-Agents 第 6、9、10 章的 LangGraph、上下文管理和 MCP。

[查看 Aster 界面与源码](https://github.com/shuijiushikun/Aster) · [开发与实验工具](README.md#tools)

<a id="interview"></a>

## 把做过的测试写进简历

挑一次容易出错的对话，列出用户说了什么、系统应该做什么、实际发生了什么。只设计过用例就介绍设计依据，亲自测过再写测试结果。做过改动的同学可以带上修改前后的记录。

[项目简历写法](../projects/aster.md#h2) · [工程简历样例](../materials/engineering.md) · [Aster 面试题](../interview/project-aster.md) · [练连续追问](../projects/aster.md#chain)
