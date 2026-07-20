# Borrower Agent

《借名者》小说与插画/漫画前期流程仓库，用于记录作品文本、创作知识库、本地脚本、插画提示词流程，以及后续可复制的 AI 创作流水线模板。

## 当前定位

本仓库的 v0.1 目标是先搭建可复用模板。M1 目标是跑通第一条“小说到插画”生产链路。M1.3 聚焦可控构图验证：不再只依赖纯文本 Prompt，而是比较 text2img、ControlNet 构图控制和 img2img 构图参考三种方式。

当前主流程：

```text
小说片段 -> 场景规格 -> 角色素材库 -> Prompt Blocks -> ComfyUI 单图参数
```

## 目录

- `novel/`：当前《借名者》小说文本、人物圣经、大纲、细纲、章节正文、伏笔与状态文档。
- `characters/`：v0.1 新增的文本/视觉角色素材库，当前先建立《借名者》许知遥 MVP。
- `scenes/`：小说场景转画面规格样例。
- `prompts/`：按角色、场景和画面目标整理的 Prompt Blocks、首图 prompt、实际工作流和评审记录。
- `templates/`：可复制到其他项目的角色卡、场景卡、章节分析、提示词、风格参考和评审模板。
- `illustration_comic/`：已有插画/漫画提示词流程，当前保留 v0 输出和 smoke test 记录。
- `agent_tools/`：小说 agent 脚本、system prompts 和小说知识库文本。
- `reports/`：P1-N 阶段报告与本地总编输出记录。
- `docs/`：项目架构、流程、安全边界、版本规则和质量检查文档。

## 边界

本仓库只保存文本、脚本、JSON、Markdown 和配置说明。不保存图片、视频、训练素材、模型权重、ComfyUI 输出或本地服务凭据。

旧系列角色不会进入《借名者》角色素材库；只能作为流程经验被文档化。

## 使用方式

1. 先阅读 `docs/AI_CREATION_PIPELINE.md` 理解小说到插画提示词的流程。
2. 用 `templates/chapter_visual_analysis.md` 把章节转成视觉需求。
3. 用 `characters/borrower/xuzhiyao/` 匹配角色视觉锚点。
4. 用 `scenes/borrower/chapter001_hall/` 建立场景卡、环境、光线和镜头。
5. 用 `docs/PROMPT_COMPOSER.md` 组合 Prompt Blocks。
6. 按 `docs/COMFYUI_PIPELINE.md` 运行单图 ComfyUI 测试，并在 `review.md` 记录结果。

## 当前 MVP

- 角色：`characters/borrower/xuzhiyao/`
- 场景：`scenes/borrower/chapter001_hall/`
- 提示词样例：`prompts/borrower/chapter001_hall/prompt.md`
- M1.1 角色剧情图：`scenes/borrower/chapter001_identity_exposure/`
- M1.1 提示词与评审：`prompts/borrower/chapter001_identity_exposure/`
- M1.2 资产候选图：`scenes/borrower/chapter001_identity_exposure_v2/`
- M1.2 最佳候选记录：`prompts/borrower/chapter001_identity_exposure_v2/`
- M1.3 可控构图验证：`scenes/borrower/chapter001_identity_exposure_m1_3/`
- M1.3 三组实验记录：`prompts/borrower/chapter001_identity_exposure_m1_3/`

本地生成图只用于验证和评审，图片文件继续被 `.gitignore` 排除，不上传 GitHub。
