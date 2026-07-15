# Upload Manifest

导出来源：`D:\sd.webui`

目标仓库：`https://github.com/awa606/Borrower_agent.git`

首次导出日期：2026-07-15

## Included

- `novel/`
  - 《借名者》作品定位、人物圣经、大纲、细纲、章节正文、伏笔与状态文档。
- `illustration_comic/`
  - `09_插画提示词流程/` 中的《借名者》视觉角色库、风格卡、scene specs 和 Prompt Blocks。
- `agent_tools/`
  - 小说相关 Python/PowerShell 脚本。
  - 小说 agent system prompts。
  - `novel_creation_knowledge*` 文本知识库。
- `reports/`
  - P1-N / OpenWebUI 阶段报告。
  - P1-N-8 本地总编输出记录。
- `docs/`
  - 项目控制文档、导出说明、安全边界，以及 v0.1 模板化流程文档。
- `templates/`
  - v0.1 新增的可复制创作流水线模板。
- `characters/`
  - v0.1 新增的《借名者》文本/视觉角色素材库 MVP。
- `scenes/`
  - v0.1 新增的小说场景转画面规格样例。
- `prompts/`
  - v0.1 新增的 Prompt Blocks MVP 样例。

## Excluded

- `train_material`
- `douyin_download`
- `Bili`
- `ComfyUI/models`
- `webui/models`
- `models_hub`
- 图片、视频、音频、压缩包、训练素材、模型权重。
- 本地服务凭据、会话数据、浏览器存储、本地数据库内容。
- 旧系列完整角色库和旧系列章节正文。

## v0.1 Notes

- 当前《借名者》视觉角色库只允许包含：许知遥、许栀、谢闻舟、程鹿、罗岚、周应白。
- v0.1 先建立许知遥的文本/视觉角色素材库，外貌锚点标记为“v0 提案”，不视为最终定稿。
- 参考漫画只作为风格卡来源，用于总结线条、上色、构图和镜头语言，不作为训练数据。
- 插画/漫画流程当前只提交文本提示词与规划，不提交生成图。

## Next

1. 用参考漫画补齐《借名者》风格卡。
2. 为其他五名《借名者》角色建立同结构角色素材库。
3. 用少量单图 smoke test 记录模型、seed、prompt、negative 和失败原因。
4. 单图稳定后，再设计多角色同框、连续场景一致性和漫画分镜表。
