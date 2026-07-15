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

## 输出

- `prompt.md`：人类可读 Prompt Blocks。
- `workflow.json`：实际提交给 ComfyUI 的工作流 JSON。
- `review.md`：生成结果、失败原因或人工评审。
