# 项目架构

## 目标

`Borrower_agent` 不是一个立即自动生成小说和漫画的完整 Agent，而是《借名者》创作流程的可复制工作台。它把小说文本、角色素材库、场景规格、提示词模块、脚本和报告分层保存，方便后续逐步自动化。

## 分层

```text
novel/                小说源文本和结构资料
characters/           文本/视觉角色素材库
scenes/               小说场景转画面规格
prompts/              Prompt Blocks 和单图参数
illustration_comic/   已有插画提示词流程 v0 输出
agent_tools/          本地脚本、system prompts、知识库
reports/              阶段报告和本地总编输出
templates/            可复制模板
docs/                 架构、流程、规则和检查清单
```

## 数据流

```text
章节正文
  -> 章节分析
  -> 场景规格
  -> 角色素材库匹配
  -> 风格卡约束
  -> Prompt Blocks
  -> ComfyUI 单图参数
  -> 人工评审记录
```

## 现有内容与 v0.1 新增层

- `novel/` 和 `illustration_comic/09_插画提示词流程/` 保留为已有项目记录，不移动、不重写。
- `characters/`、`scenes/`、`prompts/` 是 v0.1 的标准化层，用来承接后续自动化。
- `templates/` 是跨项目复用层，后续新作品可以从这里复制模板开始。

## 后续 Agent 边界

只有当模板层稳定后，才拆分小型 Agent：

- Novel Analyzer Agent：章节拆解和场景提取。
- Character Consistency Agent：检查角色身份、服装、发型、禁止漂移项。
- Illustration Prompt Agent：编译 Prompt Blocks。
- Editor Agent：做人类可读的质量评审。

v0.1 不实现这些 Agent，只为它们定义输入和输出。
