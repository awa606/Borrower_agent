# Chapter001 Hall First Illustration Review

## Metadata

- `series`：《借名者》
- `review_id`：`chapter001_hall_first_illustration_m1`
- `target_prompt`：`prompts/borrower/chapter001_hall/prompt.md`
- `workflow`：`prompts/borrower/chapter001_hall/workflow.json`
- `local_image`：`borrower/illustration/chapter001/001.png`
- `prompt_id`：`1f3d0717-ae9d-4071-b867-7d68ac016829`
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seed`：`2026071501`
- `result`：generated locally, image not committed

## Result

- 链路结果：通过。章节视觉分析、角色素材、场景卡、prompt、workflow、ComfyUI 生成和人工评审均已形成闭环。
- 图像结果：可作为 M1 技术验证图，不作为最终正式插画。
- 本地图片：已生成到 `D:\sd.webui\_github_exports\Borrower_agent\borrower\illustration\chapter001\001.png`，受 `.gitignore` 保护，不上传 GitHub。

## Checks

| 项目 | 结果 | 说明 |
| --- | --- | --- |
| 小说一致性 | 部分通过 | 公共服务大厅和冷色流程氛围成立，但身份冒用事件不够强。 |
| 角色一致性 | 待加强 | 画面人物较远，许知遥身份锚点不够清晰。 |
| 场景准确性 | 通过 | 大厅、窗口、冷白灯、公共机构感可读。 |
| 关键道具 | 待加强 | 文件袋、手机、电子屏事件没有形成明确焦点。 |
| 风格控制 | 通过 | 漫画线条和冷色块符合 v0 风格方向。 |
| Prompt 完整性 | 通过 | `prompt.md` 包含全部 M1 Prompt Block 字段。 |
| 仓库安全边界 | 通过 | 图片只留本地，不进入 Git。 |

## Observations

- 画面像公共办事大厅，符合场景基底。
- 蓝白冷光强化了公共流程和机构压力。
- 主角被环境吞没，观众难以第一眼判断谁是许知遥。
- 电子屏没有明确承担“公开视频冒用身份”的叙事功能。
- 文件袋和手机不够清楚，证据链视觉锚点偏弱。

## Fix List For Next Prompt

- 把镜头从广角改为中广角，让许知遥更靠近前景。
- 明确加入“transparent document folder with blue sticky note in foreground”。
- 强化电子屏：`large wall screen behind her, blurred female face on screen, no readable text`。
- 加入围观压力线：`several background figures turning their heads toward her`。
- 避免把主角画成坐着或远景小人。

## Next Version

建议创建 `chapter001_hall_v2` prompt，目标不是换流程，而是只调整构图和视觉锚点。
