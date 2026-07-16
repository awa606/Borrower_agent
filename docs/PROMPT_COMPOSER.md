# Prompt Composer 规则

## 目标

Prompt Composer 不是 Agent，也不是脚本。M1 只定义人工可执行的组合规则，保证同一个章节可以稳定产出可追溯的 ComfyUI prompt。

## 输入

- 角色：来自 `characters/borrower/<role_id>/`。
- 场景：来自 `scenes/borrower/<scene_id>/`。
- 风格：来自风格卡或本阶段默认漫画插画风格。
- 参数：来自 `docs/COMFYUI_PIPELINE.md`。

## 组合顺序

```text
identity_block
+ appearance / wardrobe block
+ pose_action_block
+ scene_block
+ camera_block
+ style_block
```

## M1.1 人物叙事优先级

M1.1 起，章节剧情插画按以下顺序组织 prompt：

```text
人物身份与表演
+ 关键道具
+ 叙事冲突
+ 环境
+ 镜头
+ 风格
```

这意味着 prompt 不能由 `large office hall`、`blue lighting`、`people working` 这类环境词主导。环境只负责说明故事发生在哪里，画面焦点必须先落在许知遥、透明文件袋/手机、电子屏身份冒用事件上。

## M1.2 narrative_priority

M1.2 使用更严格的资产候选优先级：

```text
character > emotion > prop > environment
```

执行规则：

- `character`：许知遥必须是半身或三分之二身，45 度侧脸或三分之二正面，脸部可见。
- `emotion`：克制震惊，眼睛轻微睁大，嘴角收紧，不能是背影或空表情。
- `prop`：透明文件袋和手机必须在胸前或手边清晰可辨。
- `environment`：只保留一个巨大公共电子屏和公共审核大厅，不允许屏幕墙或监控中心。

负面提示词单独组合：

```text
negative_identity_block
+ negative_scene_block
+ negative_style_block
+ quality_negative_block
```

## M1 首图规则

- 首图优先做场景插画，不做单纯角色立绘。
- 画面必须能读出：公共服务大厅、审核窗口、电子屏、许知遥被围观。
- 不生成可读长文本，避免乱码 UI。
- 不使用 LoRA、ControlNet、IPAdapter 或批量生成。

## M1.1 角色剧情图规则

- 实际出图只生成 medium shot。
- 前景必须是许知遥，不能被大厅吞没。
- 中景必须有透明文件袋、蓝色便签或手机。
- 背景必须有巨大公共电子屏，显示模糊女性影像或身份界面，但不生成可读长文本。
- 情绪关键词使用“克制震惊”，不使用夸张尖叫或崩溃哭喊。

## M1.2 资产候选图规则

- 禁止 `back view only`、`monitor wall`、`cyber control room`、`hundreds of monitors`。
- 背景屏幕数量固定为一个：`one giant public digital display behind her`。
- 手机界面只能使用红色警示图标、模糊头像、抽象失败符号，不依赖可读文字。
- 若生成结果没有脸部、没有文件袋/手机，或背景变成监控室，直接标记 `reference-only`。

## 输出

- `prompt.md`：人类可读 Prompt Blocks。
- `workflow.json`：实际提交给 ComfyUI 的工作流 JSON。
- `review.md`：生成结果、失败原因或人工评审。
