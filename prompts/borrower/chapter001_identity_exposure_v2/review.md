# Chapter001 Identity Exposure v2 Visual Review

## Metadata

- `series`：《借名者》
- `review_id`：`chapter001_identity_exposure_v2_m1_2`
- `target_prompt`：`prompts/borrower/chapter001_identity_exposure_v2/prompt.md`
- `workflow`：`prompts/borrower/chapter001_identity_exposure_v2/workflow.json`
- `local_image`：`borrower/illustration/chapter001_identity_exposure_v2/2026071521.png`
- `prompt_id`：`80c3e3f2-1929-4fe3-952f-693b1329c709`
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seed`：`2026071521`
- `reviewer`：Codex visual review

## Scores

| 项目 | 分数 | 说明 |
| --- | ---: | --- |
| 角色一致性 | 7/10 | 许知遥脸部和正面人物终于成立，年龄段接近，但服装和气质仍偏通用二次元角色。 |
| 剧情表达 | 5/10 | 文件袋和警示红线出现，但电子屏没有清楚表达公共视频冒用身份。 |
| 构图 | 7/10 | 人物占画面主导，脸和文件袋优先级明显高于环境。 |
| 场景准确 | 4/10 | 公共大厅和审核窗口弱，背景更像抽象身份系统面板，不像服务大厅现场。 |
| 风格一致 | 6/10 | 冷色电子光和黑蓝调成立，但整体偏光滑立绘，漫画叙事感不足。 |
| AI 缺陷控制 | 7/10 | 主要结构稳定，乱码控制尚可，但红色伪文字和耳饰式异常元素需要压制。 |

## Total

- 总分：36/60
- 是否进入资产库：reference-only

## Seed Comparison

| seed | prompt_id | 结果 | 淘汰/保留原因 |
| --- | --- | --- | --- |
| `2026071521` | `80c3e3f2-1929-4fe3-952f-693b1329c709` | 最佳候选 | 人物、脸、文件袋最清楚，但剧情屏幕和场景仍弱。 |
| `2026071522` | `abe13c71-5bb1-440b-91d2-d6c702e4e72c` | 淘汰 | 单一大屏强，但人物像屏幕里的证件照，不像现场真实许知遥。 |
| `2026071523` | `150c3e0a-22f4-45de-9990-f5a0ec4dd123` | 淘汰 | 只有屏幕和警示图，许知遥本人缺席。 |

## Findings

- 主要优点：M1.2 首次让“许知遥正面人物”成为画面主导，文件袋和冷色身份系统基调可读。
- 主要问题：尚未达到资产库候选标准。剧情表达、场景准确均不足，电子屏没有形成“公开视频冒用身份”的清晰叙事。
- 下一版修改建议：
  - 保留人物主导和文件袋构图。
  - 场景重新拉回公共服务大厅：加入 `review counter, waiting hall, service window number signs`。
  - 让屏幕明确为背景大屏而不是蓝色纯背景：`one giant public digital display behind and to the left, blurred female video frame, red mismatch icon`。
  - 文件袋改为 `transparent plastic folder with visible blurred ID photo page`，避免纯白夹板。
  - 在 negative 中加入 `red fake text, earrings as warning icon, portrait studio, blank blue background`。

## Asset Gate

- 资产候选标准：总分至少 42/60，且角色一致性、剧情表达、构图均不低于 7/10。
- 当前结论：未通过。可作为 M1.2 参考样本，不进入正式资产库。

## Safety

- 图片是否提交 Git：no
- 是否含敏感信息：no
- 是否含旧系列角色污染：no
