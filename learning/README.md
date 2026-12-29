[返回指南](../README.md) · [项目案例](../projects/README.md)

# 学习路线

还没做过项目，可以先挑一条感兴趣的路线。简历上已经有项目，直接看[项目介绍与常见追问](../interview/project-common.md)，看看自己的经历里还有哪些地方没讲清楚。

<a id="paths"></a>

## 选一个方向

- [深度学习](deep-learning.md) 从黑马程序员的 PyTorch 课程开始，选做图像检测、时序预测或文本生成。
- [AI Agent](agent.md) 跟着 Hello-Agents 学工具调用，再读 Learn Claude Code，最后看 Aster 怎样处理售后。
- [后端开发](backend.md) 从一个查余票的接口开始，跟着 TicketFlow 看下单、扣票和超时释放。

<a id="time"></a>

## 按复试时间安排

- **3 个月以上** 选一条路线，先做出能演示的版本。留出时间改一个地方，记录改动前后的差别。可以参照[科研项目的介绍方法](../practice/research.md)整理结果。
- **1～3 个月** 先[挑一个项目](../projects/README.md)，再按项目需要选课。把一项功能或一次实验从头做到尾，留一张流程图和一份结果。
- **2～4 周** 优先完善做过的课程设计或毕业设计。对照[简历样例](../materials/README.md)写清分工，补上关键的实验记录或测试用例。
- **不足 2 周** 先熟悉自己的简历，把项目介绍练到一分钟内能讲清。把剩下的时间留给[专业课和综合面试](../interview/selected.md)与[模拟面试](https://shuijiushikun.github.io/CS-Postgrad-Guide/#mock)。

<a id="tools"></a>

## 开发与实验工具

先在本机或在线笔记本里用少量数据跑一遍。确认程序能训练、保存和读取模型，再考虑租用 GPU。

- [AutoDL](https://www.autodl.com/) 按需租用 GPU。先看[开机和计费说明](https://www.autodl.com/docs/quick_start/)，用完保存结果并关机。
- [Colab](https://colab.research.google.com/) 在浏览器里运行 Python 笔记本。免费算力的可用性和时长会变化，记得另存结果。
- [PyTorch](https://pytorch.org/get-started/locally/) 按操作系统和硬件选择安装命令。没有独立显卡也可以选 CPU。
- [Hugging Face](https://huggingface.co/) 查模型、数据集和使用示例，下载前留意模型说明与许可。
- [ModelScope](https://www.modelscope.cn/) 在魔搭社区查找模型和数据集，对照示例确认输入格式与环境要求。
- [Kaggle](https://www.kaggle.com/datasets) 按任务找公开数据，先看样例、字段说明和使用许可。

<a id="student"></a>

## 阿里云学生优惠

[去阿里云认证并领取 300 元学生券](https://university.aliyun.com/)

符合条件的在校大学生完成实名认证和学生认证后，可在「云工开物」免费领取。每人每 12 个月限领一张，每日名额有限。仅限部分阿里云产品，领取条件和可抵扣金额以[官方规则](https://help.aliyun.com/zh/document_detail/2881975.html)和结算页为准。

这张券不能用来支付 AutoDL 的租卡费用。开通云服务前，先看清还需支付的金额和后续计费方式。
