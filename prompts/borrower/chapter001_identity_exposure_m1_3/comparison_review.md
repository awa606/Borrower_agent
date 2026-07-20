# M1.3 Controlled Composition Comparison Review

## Metadata

- `series`：《借名者》
- `review_id`：`m1_3_controlled_composition_validation`
- `scene_id`：`chapter001_identity_exposure_m1_3`
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seeds`：`2026072031`, `2026072032`
- `resolution`：`768x1024`
- `batch_size`：`1`
- `reference_usage`：composition only
- `cross_image_identity_consistency`：N/A

## Hard Gates

| Gate | Required | Result |
| --- | --- | --- |
| face visible | yes | only img2img passes |
| restrained shock readable | yes | img2img partially passes |
| public service hall visible | yes | img2img passes |
| transparent folder with blurred ID photo page | yes | img2img seed `2026072031` partially passes |
| exactly one large background screen | yes | img2img passes |
| female video frame and mismatch icon visible | yes | failed; screen reads as UI/button more than female video |
| no fake text or warning-icon earrings | yes | failed; img2img preserved fake readable Chinese text |

## Experiment Comparison

| Group | Generated | Result | Summary |
| --- | --- | --- | --- |
| `text2img_baseline` | 2 images | rejected | 纯 Prompt 无法稳定生成主角、文件袋、大厅和单屏叙事。 |
| `controlnet_composition` | 0 images | blocked | ControlNet 节点存在，但没有可加载 ControlNet 模型。 |
| `img2img_composition` | 2 images | reference-only | 构图明显可控，但保留参考图文字和屏幕 UI 结构，未通过 Hard Gates。 |

## Seed Review

| Group | Seed | Score | Status | Rejection Reason |
| --- | ---: | ---: | --- | --- |
| `text2img_baseline` | `2026072031` | 5/60 | rejected | 生成空白面板/证件占位形，没有人物、文件袋、公共大厅或电子屏叙事。 |
| `text2img_baseline` | `2026072032` | 15/60 | rejected | 生成证件照展示板，触发 `front-facing ID portrait` 偏移，剧情空间缺失。 |
| `controlnet_composition` | `2026072031` | N/A | blocked | `ControlNetLoader.control_net_name` 为空，未提交生成。 |
| `controlnet_composition` | `2026072032` | N/A | blocked | 同上。 |
| `img2img_composition` | `2026072031` | 40/60 | reference-only | 人物、文件袋、公共大厅和单屏构图成立，但有可读中文残留，女性视频画面不明确。 |
| `img2img_composition` | `2026072032` | 38/60 | reference-only | 构图稳定，脸部更清晰，但屏幕文字残留更重，文件袋内证件照片页不够明确。 |

## Best Candidate

- `best_group`：`img2img_composition`
- `best_seed`：`2026072031`
- `status`：`reference-only`
- `composition-approved`：no
- `reason`：构图控制显著优于纯 Prompt，但未通过“无假文字”和“女性视频画面可辨”的 Hard Gates。

## M1.4 Inputs Needed

- 许知遥脸部参考：需要用户确认 1-3 张只用于 identity lock 的脸部参考，避免 img2img 继续借用 ChatGPT 图的脸。
- 固定发型/服装锚点：需要确认黑色长发、黑色外套、内搭和文件袋持握姿势是否作为首章标准。
- 表情范围：需要确认“克制震惊”的可接受边界，尤其眼神、嘴角和身体收缩程度。
- 控制方式：若继续 ControlNet，需要先补齐 ComfyUI 可识别的 ControlNet 模型；若进入身份锁定，则优先测试 FaceID/IPAdapter。

## Safety

- 参考图提交 Git：no
- 生成图提交 Git：no
- workflow 是否写死绝对图片路径：no
- 是否含敏感信息：no
- 是否含旧系列角色污染：no
