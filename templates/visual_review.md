# Borrower Visual Review 模板

## Metadata

- `series`：
- `review_id`：
- `target_prompt`：
- `workflow`：
- `local_image`：
- `prompt_id`：
- `checkpoint`：
- `seed`：
- `experiment_group`：
- `reviewer`：

## Scores

| 项目 | 分数 | 说明 |
| --- | ---: | --- |
| `character_anchor_match` |  /10 | 是否符合当前角色锚点：年龄段、脸部可见、气质、服装方向。 |
| `cross_image_identity_consistency` |  /10 or N/A | 多图之间是否像同一角色；单图验证阶段可填 N/A。 |
| `narrative_clarity` |  /10 | 是否能读出当前剧情冲突。 |
| `composition` |  /10 | 人物、道具、环境的视觉优先级是否正确。 |
| `scene_accuracy` |  /10 | 地点、时间、公共机构空间是否符合正文。 |
| `prop_accuracy` |  /10 | 文件袋、证件照片页、电子屏身份异常元素是否成立。 |
| `ai_defect_control` |  /10 | 手、脸、文字、UI、结构和异常饰品是否可接受。 |

## Total

- 总分：
- 状态：rejected / reference-only / composition-approved

## Hard Gates

- face visible：
- restrained shock readable：
- public service hall visible：
- transparent folder with blurred ID photo page：
- exactly one large background screen：
- female video frame and mismatch icon visible：
- no fake text or warning-icon earrings：

## Findings

- 主要优点：
- 主要问题：
- 下一版修改建议：

## Safety

- 图片是否提交 Git：no
- 是否含敏感信息：no
- 是否含旧系列角色污染：no
