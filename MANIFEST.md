# Upload Manifest

导出来源：`D:\sd.webui`

目标仓库：`https://github.com/awa606/Borrower_agent.git`

首次导出日期：2026-07-15

## Included

- `novel/`
  - 《借名者》作品定位、人物圣经、大纲、细纲、章节正文、伏笔与状态文档。
- `illustration_comic/`
  - `09_插画提示词流程/` 中的《借名者》视觉角色库、风格卡、scene specs 和 Prompt Blocks。
- `agent_tools/`
  - 小说相关 Python/PowerShell 脚本。
  - 小说 agent system prompts。
  - `novel_creation_knowledge*` 文本知识库。
- `reports/`
  - P1-N / OpenWebUI 阶段报告。
  - P1-N-8 本地总编输出记录。
- `docs/`
  - 项目控制文档、导出说明、安全边界，以及 v0.1/M1 流程文档。
- `templates/`
  - v0.1 新增的可复制创作流水线模板。
- `characters/`
  - v0.1 新增的《借名者》文本/视觉角色素材库 MVP。
- `scenes/`
  - v0.1 新增的小说场景转画面规格样例。
- `prompts/`
  - v0.1 新增的 Prompt Blocks MVP 样例。
  - M1 新增的首图 prompt、实际 ComfyUI workflow 和人工评审记录。

## Excluded

- `train_material`
- `douyin_download`
- `Bili`
- `ComfyUI/models`
- `webui/models`
- `models_hub`
- 图片、视频、音频、压缩包、训练素材、模型权重。
- 本地服务凭据、会话数据、浏览器存储、本地数据库内容。
- 旧系列完整角色库和旧系列章节正文。

## v0.1 Notes

- 当前《借名者》视觉角色库只允许包含：许知遥、许栀、谢闻舟、程鹿、罗岚、周应白。
- v0.1 先建立许知遥的文本/视觉角色素材库，外貌锚点标记为“v0 提案”，不视为最终定稿。
- 参考漫画只作为风格卡来源，用于总结线条、上色、构图和镜头语言，不作为训练数据。
- 插画/漫画流程当前只提交文本提示词与规划，不提交生成图。

## M1 Notes

- M1 目标是完成第一张正式插画的生产链路验证。
- 本次允许在本地生成 `001.png`，但图片继续不进入 GitHub。
- GitHub 只提交 Markdown 和 JSON 记录：章节视觉分析、场景卡、prompt、workflow、review。
- 若 ComfyUI 不可达或模型加载失败，`review.md` 必须记录阻断原因，不伪造图片结果。

## M1.1 Notes

- M1.1 目标是修复 M1 首图“环境成立、主角不成立”的问题。
- 新增 `chapter001_identity_exposure` 场景包，强调人物 > 道具 > 环境。
- 实际只生成一张 medium shot 本地图，三镜头规格留作 M1.2 连续镜头验证。
- 新增统一视觉评审模板，开始用分数判断图片是否进入资产库。

## M1.2 Notes

- M1.2 目标是生成第一张许知遥资产库候选剧情图。
- 上传参考图只转写为构图、色彩和道具规则，不提交、不作为 ComfyUI 图像输入。
- 本地生成 3 个 seed 小样，只提交最佳候选的 prompt、workflow 和 review。
- 资产候选标准为总分至少 42/60，且角色一致性、剧情表达、构图均不低于 7/10。

## M1.3 Notes

- M1.3 目标是验证可控构图，不宣称正式角色资产。
- 用户参考图只用于 composition/layout；`identity_reference=false`，`style_reference=false`。
- 本地参考图位于 ignored 路径 `local_refs/m1_3_chatgpt_composition.png`，不提交 GitHub。
- 三组实验为 `text2img_baseline`、`controlnet_composition`、`img2img_composition`，每组使用相同 Prompt 和 seed 列表。
- `controlnet_composition` 因当前 ComfyUI `ControlNetLoader.control_net_name` 为空被阻断，已记录失败原因，不伪造结果。
- 本次只允许状态 `rejected`、`reference-only`、`composition-approved`，不得使用 `asset-approved`。

## Next

1. M1.4 需要进入角色身份锁定测试，补充许知遥脸部参考、固定发型/服装锚点和可接受表情范围。
2. 若需要继续 ControlNet 构图测试，先把可用 ControlNet 模型放入 ComfyUI 可识别的 controlnet 路径，再重新查询 `/object_info`。
3. 在角色身份未锁定前，不进入 LoRA、RAG、多 Agent 或批量漫画生成。
