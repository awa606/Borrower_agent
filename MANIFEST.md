# Upload Manifest

导出来源：`D:\sd.webui`

目标仓库：`https://github.com/awa606/Borrower_agent.git`

导出时间：2026-07-15

## Included

- `novel/`
  - `00_总设定/00_作品定位.md`
  - `01_角色库/P1-N-5_借名者_人物圣经.md`
  - 《借名者》相关大纲、细纲、章节正文、伏笔与状态文档。
- `illustration_comic/`
  - `09_插画提示词流程/README.md`
  - `series/借名者/` 下的视觉角色库、风格卡、scene specs、Prompt Blocks。
- `agent_tools/`
  - 小说相关 Python/PowerShell 脚本。
  - 小说 agent system prompts。
  - `novel_creation_knowledge*` 文本知识库。
- `reports/`
  - P1-N / OpenWebUI 阶段报告。
  - P1-N-8 本地总编输出记录。
- `docs/`
  - 项目控制文档、AGENTS 说明、复制文件清单。

## Excluded

- `train_material`
- `douyin_download`
- `Bili`
- `ComfyUI/models`
- `webui/models`
- `models_hub`
- 图片、视频、音频、压缩包。
- `.safetensors`、`.ckpt`、`.pt`、`.pth`、`.bin`、`.gguf`、`.onnx`。
- Open WebUI token、API key、密码、cookie、localStorage、数据库内容。
- 旧系列完整角色库和旧系列章节正文。

## Notes

- `docs/copied_file_inventory.txt` 是本次复制清单。
- 当前《借名者》视觉角色库只包含：许知遥、许栀、谢闻舟、程鹿、罗岚、周应白。
- 插画/漫画流程当前只提交文本提示词与规划，不提交生成图。

## Next

1. 补齐《借名者》角色的视觉外貌锚点。
2. 给参考漫画建立纯文字风格卡。
3. 用单张插画 smoke test 记录模型、seed、prompt 和失败原因。
4. 单图稳定后，再设计多角色同框和漫画分镜表。
