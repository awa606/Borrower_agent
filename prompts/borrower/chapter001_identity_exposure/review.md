# Chapter001 Identity Exposure Visual Review

## Metadata

- `series`：《借名者》
- `review_id`：`chapter001_identity_exposure_m1_1`
- `target_prompt`：`prompts/borrower/chapter001_identity_exposure/prompt.md`
- `workflow`：`prompts/borrower/chapter001_identity_exposure/workflow.json`
- `local_image`：`borrower/illustration/chapter001_identity_exposure/001.png`
- `prompt_id`：`569428bb-6b67-4085-aa68-949c21a1fb6b`
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seed`：`2026071511`
- `reviewer`：Codex visual review

## Scores

| 项目 | 分数 | 说明 |
| --- | ---: | --- |
| 角色一致性 | 4/10 | 前景有女性角色，但只有背影，许知遥的年龄、表情和克制震惊无法确认。 |
| 剧情表达 | 4/10 | 屏幕很多，但没有清楚表达“公开视频冒用身份”，更像办公监控环境。 |
| 构图 | 5/10 | 人物比 M1 更靠前，但仍被大量屏幕和办公桌包围，人物叙事不够强。 |
| 场景准确 | 4/10 | 冷色公共空间成立，但更像科技办公室或监控大厅，不像监护审核公共服务大厅。 |
| 风格一致 | 7/10 | 漫画线条、蓝灰色调和冷光方向稳定。 |
| AI 缺陷控制 | 7/10 | 没有严重人体错误，乱码文字被控制，但大量屏幕造成叙事噪声。 |

## Total

- 总分：31/60
- 是否进入资产库：reference-only

## Findings

- 主要优点：前景人物比 M1 更明确，冷色机构压力仍然成立，画面结构稳定。
- 主要问题：人物是背影，无法验证许知遥脸部和情绪；道具不够明确；电子屏没有承担身份冒用叙事；场景偏离公共审核大厅。
- 下一版修改建议：
  - 改成 `three-quarter front view` 或 `over-shoulder with visible face reflection`。
  - 强制 `one large wall screen only`，避免密集办公屏幕。
  - 强化 `transparent document folder with blue sticky note held at chest level`。
  - 场景词改为 `public service counter`、`waiting hall`、`review window`，减少 `office desks`。
  - 在 negative 中加入 `back view only`、`monitor wall`、`cyber control room`。

## Safety

- 图片是否提交 Git：no
- 是否含敏感信息：no
- 是否含旧系列角色污染：no
