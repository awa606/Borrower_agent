# Open WebUI 导入说明

## 建议知识库名称

`novel_creation_knowledge`

## 导入文件

上传本目录全部 Markdown 文件。

## 绑定建议

| Agent | 是否绑定 | 用途 |
| --- | --- | --- |
| `novel-architect` | 是 | 卷级设计、主线、节奏、逻辑闭环 |
| `novel-planner` | 是 | 单章细纲和章节功能 |
| `novel-reviewer` | 是 | 评分、反俗套、返修建议 |
| `novel-continuity-auditor` | 是 | 伏笔、人物状态、时间线、未解问题 |
| `novel-writer` | 可选 | 只作为写作约束参考，不让它改卷级设定 |

## 使用顺序

1. 先问 `novel-architect`：本卷主线是否成立。
2. 再问 `novel-planner`：前三章各自承担什么功能。
3. 再让 `novel-writer` 写第 1 章。
4. 再让 `novel-reviewer` 评分。
5. 第 3 章后让 `novel-continuity-auditor` 审计。
