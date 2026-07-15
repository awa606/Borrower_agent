# M1 - First Illustration Pipeline

## 目标

完成《借名者》第一张正式插画的生产链路验证：

```text
章节正文 -> 章节视觉分析 -> 角色匹配 -> 场景卡 -> Prompt Blocks -> ComfyUI 首图 -> 人工评审
```

M1 不开发 Agent，不接 OpenWebUI，不训练 LoRA，不做多格漫画。

## Issue 1：章节视觉解析模板

- 新增 `templates/chapter_visual_analysis.md`。
- 输出章节、角色、地点、时间、情绪、视觉关键词、镜头、构图、必须保持和禁止项。
- 第一章大厅样例放在 `scenes/borrower/chapter001_hall/chapter_visual_analysis.md`。

## Issue 2：完善许知遥角色库

- 在 `characters/borrower/xuzhiyao/` 新增 AI-facing 汇总文件。
- 汇总文件面向出图模型，不写长篇小说介绍。
- 核心锚点：27 岁现代都市女性，黑色自然发，克制眼神，朴素通勤服装，公共压力下保持理性。

## Issue 3：建立 Scene Card

- 第一章大厅场景包位于 `scenes/borrower/chapter001_hall/`。
- 拆成 `scene_card.md`、`environment.md`、`lighting.md`、`camera.md`、`prompt_blocks.md`。
- 场景只覆盖公共服务大厅、监护审核窗口、电子屏公开视频这一张图。

## Issue 4：Prompt Composer

- 新增 `docs/PROMPT_COMPOSER.md`。
- 组合顺序固定为：character block + scene block + camera block + style block + negative block。
- 首图输出位于 `prompts/borrower/chapter001_hall/prompt.md`。

## Issue 5：ComfyUI 对接规范

- 新增 `docs/COMFYUI_PIPELINE.md`。
- 记录模型、seed、sampler、scheduler、workflow 版本和输出位置。
- 本地图片不提交 GitHub，只提交 prompt、workflow、review。

## 验收标准

- 从章节正文可以追溯到 `prompt.md`。
- `prompt.md` 包含全部 Prompt Block 字段。
- `workflow.json` 记录实际提交给 ComfyUI 的工作流。
- 若生成成功，本地存在 `borrower/illustration/chapter001/001.png`。
- 若生成失败，`review.md` 记录失败阶段、原因和下一步。
- GitHub 提交中没有图片、视频、权重、训练素材或凭据。
