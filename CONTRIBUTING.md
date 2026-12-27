[返回指南](README.md)

# 贡献说明

<a id="h0"></a>

## 提交纠错

阅读题目时点「纠错」可带入题号和链接，也可以[打开纠错模板](https://github.com/shuijiushikun/CS-Postgrad-Guide/issues/new?template=correction.md)。请标出需要核对的句子、适用条件、建议修改以及参考资料。与实现相关时注明版本，能复算的反例很有帮助。

例如，数据库 [07-23](interview/databases.md#q-07-23) 中的可串行化描述的是执行效果。两个事务在时间上重叠，最终仍可能等价于某一串行顺序。可对照 [PostgreSQL 17 的隔离级别](https://www.postgresql.org/docs/17/transaction-iso.html)核查。

<a id="h1"></a>

## 新增练习或追问

1. 先查[题目索引](interview/source-index.md)与[口述索引](interview/oral-index.md)。已有题只变了问法时，保留题号，在对应条目下补充即可。
2. 使用[专项练习模板](https://github.com/shuijiushikun/CS-Postgrad-Guide/issues/new?template=exercise.md)，说明关联主题、练习情境、限制条件和一条可以继续追问的问题。技术结论优先引用官方文档、标准或原论文。
3. 通用题可以给出参考回答。涉及择校、分工、个人成绩与项目进展时，只写组织思路和自查要点。用模拟数据举例请标明假设。
4. 可以直接提交 Markdown 修改，保留有效锚点。分级、精选、正文与下载资料的关系见[构建与检查说明](tools/README.md)。

**请勿上传**真实简历、个人联系方式、证件、登录信息、未授权课件、受限试题、内部数据、现场照片或无法确认分享权限的材料。Issue 和 Pull Request 中的文件及历史也可能公开。

<a id="h2"></a>

## 许可与署名

请仅贡献自己有权按对应许可分享的内容。原创文档、题库、图解与模板采用 [CC BY-NC-SA 4.0](LICENSE)，电池示例代码采用 [MIT](research/battery-soh/LICENSE)。保留已有署名与版权声明。外部课程、论文、软件和数据请优先链接原始出处。
