# 小说到插画提示词流程 v0

本目录用于第一阶段“小说内容 -> 画面规格 -> 角色库匹配 -> ComfyUI Prompt Blocks -> 单张插画提示词”的文本流程。

角色素材库必须按系列隔离。当前新书默认系列是《借名者》，旧系列角色卡不能默认混入新书角色库。

## 边界

- 默认只处理当前系列的人物圣经、章节 Markdown、风格卡文本和提示词输出。
- 旧系列角色卡只作为显式复用参考，必须手动加参数才会参与。
- 不读取 `train_material`、`douyin_download`、`Bili`、模型目录、图片、视频、音频、压缩包或权重文件。
- 不训练 LoRA，不批量出图，不进入漫画分镜生产。
- 参考漫画只总结为文字风格卡，不作为训练数据，不批量读取图片。
- 默认过滤成人/显性内容，不把它作为插画提示词模块。

## 运行

```powershell
cd D:\sd.webui
python AI_Project_Assistant\06_scripts\build_illustration_prompt_v0.py
```

默认输入：

- 当前系列：`借名者`
- 当前系列人物圣经：`novel_workbench\01_角色库\P1-N-5_借名者_人物圣经.md`
- 章节样例：`novel_workbench\05_章节正文\V01_卷一\V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md`
- 输出目录：`novel_workbench\09_插画提示词流程\series\借名者`

指定章节和主角：

```powershell
python AI_Project_Assistant\06_scripts\build_illustration_prompt_v0.py `
  --chapter "D:\sd.webui\novel_workbench\05_章节正文\V01_卷一\V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md" `
  --focus-role "许知遥" `
  --run-id "xuzhiyao_opening_v0"
```

显式复用旧系列角色卡：

```powershell
python AI_Project_Assistant\06_scripts\build_illustration_prompt_v0.py `
  --include-legacy-role-cards `
  --run-id "borrowed_name_with_legacy_refs_v0"
```

只有在需要借鉴旧角色的视觉拆分方式、服装模块或提示词结构时才使用这个参数。默认不要使用，避免把旧小说角色混进新书角色素材库。

## 输出

- `series\<系列名>\visual_role_profiles\*.visual_role_profile.json`：当前系列视觉角色库 v0。
- `series\<系列名>\visual_role_index.json`：当前系列角色库索引。
- `series\<系列名>\style_cards\default_manga_style_v0.json`：默认文字风格卡。
- `series\<系列名>\smoke_tests\<run-id>\scene_specs.json`：三类单图画面规格。
- `series\<系列名>\smoke_tests\<run-id>\visual_prompt_blocks.json`：结构化 Prompt Blocks。
- `series\<系列名>\smoke_tests\<run-id>\visual_prompt_blocks.md`：可人工阅读和复制的提示词报告。

## 角色素材库分层

当前建议建立三层，不混放：

1. `series\借名者\visual_role_profiles`：新书《借名者》的角色身份、外貌、服装、表情、禁止漂移项。
2. `series\借名者\style_cards`：参考漫画的文字风格卡，只记录线条、上色、构图、镜头语言。
3. `series\借名者\smoke_tests`：按章节片段生成的画面规格和提示词样例。

旧系列角色卡保留在原位置，不移动、不重命名、不改写。需要复用时，只把可迁移的结构经验写入当前系列的风格卡或提示词模板，不直接把旧角色当成新书角色。

## Prompt Block 字段

- `identity_block`：角色身份锚点。
- `wardrobe_block`：服装/道具锚点。
- `pose_action_block`：姿势、动作、情绪。
- `scene_block`：场景、时间、光线、事件。
- `camera_block`：镜头距离、构图。
- `style_block`：线条、上色、漫画感。
- `negative_block`：禁止漂移和通用负面词。
- `comfyui_params`：单张插画测试用参数记录，不触发生成。

## 当前 MVP 验证

脚本默认生成三组提示词：

1. 半身角色插画。
2. 场景插画。
3. 剧情关键帧。

通过标准：

- 同一章节重复 3 次场景规格哈希一致。
- 角色身份锚点进入 `identity_block`。
- 场景、动作、镜头、风格被拆成独立块。
- 输出不包含图片、视频、模型权重或训练产物。
