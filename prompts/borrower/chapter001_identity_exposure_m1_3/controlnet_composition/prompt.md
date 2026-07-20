# M1.3 ControlNet Composition

## Metadata

- `series`：《借名者》
- `experiment_group`：`controlnet_composition`
- `scene_id`：`chapter001_identity_exposure_m1_3`
- `workflow`：`workflow.json`
- `reference_usage`：`composition_only`
- `reference_image`：`m1_3_chatgpt_composition.png`
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seeds`：`2026072031`, `2026072032`
- `resolution`：`768x1024`
- `batch_size`：`1`
- `status`：blocked

## Intended Control

- 使用一个结构控制模块。
- 优先 `Canny`，退回顺序为 `Lineart` 或 `Depth`。
- 保留人物右前景、电子屏左后方、公共服务大厅纵深。

## Blocker

ComfyUI `/object_info` 显示 `Canny`、`ControlNetApplyAdvanced`、`ControlNetLoader` 节点存在，但 `ControlNetLoader.input.required.control_net_name` 返回空列表，当前没有可加载的 ControlNet 模型。

因此本组两个 seed 均未提交生成，避免伪造 ControlNet 结果。

## Run Results

| Seed | Prompt ID | Status | Reason |
| ---: | --- | --- | --- |
| `2026072031` | N/A | blocked | `ControlNetLoader.control_net_name` 为空，无可用 Canny/Lineart/Depth ControlNet 模型。 |
| `2026072032` | N/A | blocked | 同上。 |
