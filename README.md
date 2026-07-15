# Borrower Agent

《借名者》小说与插画/漫画前期流程仓库，用于记录作品文本、创作知识库、本地脚本、插画提示词流程，以及后续可复制的 AI 创作流水线模板。

## 当前定位

本仓库的 v0.1 目标是先搭建可复用模板，不直接开发大型 Agent，不进入批量出图、漫画分镜或 LoRA 训练。

当前主流程：

```text
小说片段 -> 场景规格 -> 角色素材库 -> Prompt Blocks -> ComfyUI 单图参数
```

## 目录

- `novel/`：当前《借名者》小说文本、人物圣经、大纲、细纲、章节正文、伏笔与状态文档。
- `characters/`：v0.1 新增的文本/视觉角色素材库，当前先建立《借名者》许知遥 MVP。
- `scenes/`：小说场景转画面规格样例。
- `prompts/`：按角色、场景和画面目标整理的 Prompt Blocks 样例。
- `templates/`：可复制到其他项目的角色卡、场景卡、章节分析、提示词、风格参考和评审模板。
- `illustration_comic/`：已有插画/漫画提示词流程，当前保留 v0 输出和 smoke test 记录。
- `agent_tools/`：小说 agent 脚本、system prompts 和小说知识库文本。
- `reports/`：P1-N 阶段报告与本地总编输出记录。
- `docs/`：项目架构、流程、安全边界、版本规则和质量检查文档。

## 边界

本仓库只保存文本、脚本、JSON、Markdown 和配置说明。不保存图片、视频、训练素材、模型权重、ComfyUI 输出或本地服务凭据。

旧系列角色不会进入《借名者》角色素材库；只能作为流程经验被文档化。

## v0.1 使用方式

1. 先阅读 `docs/AI_CREATION_PIPELINE.md` 理解小说到插画提示词的流程。
2. 用 `templates/character_card.md` 为角色建立文本/视觉设定。
3. 用 `templates/scene_card.md` 把小说片段转成画面规格。
4. 用 `templates/prompt_block.md` 编译为 ComfyUI Prompt Blocks。
5. 用 `docs/QUALITY_CHECKLIST.md` 做角色一致性、风格污染和提示词可跑通检查。

## 当前 MVP

- 角色：`characters/borrower/xuzhiyao/`
- 场景：`scenes/borrower/opening_public_hall_v0.md`
- 提示词样例：`prompts/borrower/xuzhiyao_opening_public_hall_v0.md`

MVP 只提供文本资产和少量单图提示词，不默认运行 ComfyUI。
