# 插画提示词 v0 最小验证：她在屏幕里道歉

- 生成时间：2026-07-15T14:35:59
- 章节来源：`novel_workbench\05_章节正文\V01_卷一\V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md`
- 角色库数量：6
- 稳定性检查：`passed`

## 场景规格

### half_body_character｜半身角色插画
- 角色：许知遥
- 画面目标：许知遥在压力下保持克制，手中保留关键材料或手机
- 姿势动作：upper body, tense shoulders, one hand holding documents or phone, controlled expression
- 镜头构图：medium close-up, eye-level camera, slight foreground document detail；单人半身，人物占画面主体，背景信息简化但可辨
- 光线场景：公共服务大厅，审核窗口，墙面电子屏；室内公共照明，冷白顶光，电子屏反光

### scene_illustration｜场景插画
- 角色：许知遥
- 画面目标：公共服务大厅，审核窗口，墙面电子屏中，公开视频或系统提示打断原本流程
- 姿势动作：main character standing near the service counter, surrounding people turning toward the screen
- 镜头构图：wide shot, slightly elevated angle, clear environment storytelling；宽幅场景，角色、窗口、电子屏形成三角构图
- 光线场景：公共服务大厅，审核窗口，墙面电子屏；室内公共照明，冷白顶光，电子屏反光

### story_keyframe｜剧情关键帧
- 角色：许知遥
- 画面目标：手机或屏幕出现关键消息，角色意识到事件背后有人操盘
- 姿势动作：close view of phone in hand, character face partially visible in reflection or background
- 镜头构图：close-up, shallow depth of field, dramatic but readable framing；近景关键道具，手机屏幕和角色眼神形成视觉焦点
- 光线场景：公共服务大厅，审核窗口，墙面电子屏；室内公共照明，冷白顶光，电子屏反光

## Prompt Blocks

### half_body_character｜半身角色插画

**Positive Prompt**

```text
adult fictional character named 许知遥, same character identity, 许知遥，视觉外貌锚点待补充，先使用克制、清晰的现代角色设计, 服装未锁定，按当前场景选择朴素、清晰、不过度抢戏的造型, upper body, tense shoulders, one hand holding documents or phone, controlled expression, 克制、紧张、强行保持理性, 克制理性，先行动后情绪；紧张但控制住表情，动作利落, 公共服务大厅，审核窗口，墙面电子屏, 室内公共照明，冷白顶光，电子屏反光, 许知遥在压力下保持克制，手中保留关键材料或手机, medium close-up, eye-level camera, slight foreground document detail, 单人半身，人物占画面主体，背景信息简化但可辨, clean manga linework, readable silhouettes, controlled facial detail, soft but clear color blocks, restrained saturation, cinematic contrast, single readable focal point, foreground subject separated from background, medium close-up, over-shoulder, establishing shot, and keyframe close-up are preferred for v0, illustration, not photo-realistic, no copied panel layout, high quality single illustration
```

**Negative Prompt**

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, watermark, screenshot UI, garbled text, 不要改变角色身份, 不要把角色画成陌生人, 不要生成截图 UI、水印、乱码文字, 不要加入未在场景规格中出现的成人/显性元素, 不要加入章节未出现的成人/显性内容, 不要把角色身份画错, 不要生成乱码文字或截图界面
```

**ComfyUI Params**

```json
{
  "workflow_target": "text2img_single_illustration_v0",
  "seed": 123456,
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "width": 1024,
  "height": 1536,
  "notes": "Prompt text only. No LoRA, no batch generation, no model file access in v0."
}
```

### scene_illustration｜场景插画

**Positive Prompt**

```text
adult fictional character named 许知遥, same character identity, 许知遥，视觉外貌锚点待补充，先使用克制、清晰的现代角色设计, 服装未锁定，按当前场景选择朴素、清晰、不过度抢戏的造型, main character standing near the service counter, surrounding people turning toward the screen, 公共压力、凝固的空气、被围观感, 克制理性，先行动后情绪；紧张但控制住表情，动作利落, 公共服务大厅，审核窗口，墙面电子屏, 室内公共照明，冷白顶光，电子屏反光, 公共服务大厅，审核窗口，墙面电子屏中，公开视频或系统提示打断原本流程, wide shot, slightly elevated angle, clear environment storytelling, 宽幅场景，角色、窗口、电子屏形成三角构图, clean manga linework, readable silhouettes, controlled facial detail, soft but clear color blocks, restrained saturation, cinematic contrast, single readable focal point, foreground subject separated from background, medium close-up, over-shoulder, establishing shot, and keyframe close-up are preferred for v0, illustration, not photo-realistic, no copied panel layout, high quality single illustration
```

**Negative Prompt**

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, watermark, screenshot UI, garbled text, 不要改变角色身份, 不要把角色画成陌生人, 不要生成截图 UI、水印、乱码文字, 不要加入未在场景规格中出现的成人/显性元素, 不要加入章节未出现的成人/显性内容, 不要把角色身份画错, 不要生成乱码文字或截图界面
```

**ComfyUI Params**

```json
{
  "workflow_target": "text2img_single_illustration_v0",
  "seed": 123457,
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "width": 1024,
  "height": 1024,
  "notes": "Prompt text only. No LoRA, no batch generation, no model file access in v0."
}
```

### story_keyframe｜剧情关键帧

**Positive Prompt**

```text
adult fictional character named 许知遥, same character identity, 许知遥，视觉外貌锚点待补充，先使用克制、清晰的现代角色设计, 服装未锁定，按当前场景选择朴素、清晰、不过度抢戏的造型, close view of phone in hand, character face partially visible in reflection or background, 震动、寒意、线索突然落地, 克制理性，先行动后情绪；紧张但控制住表情，动作利落, 公共服务大厅，审核窗口，墙面电子屏, 室内公共照明，冷白顶光，电子屏反光, 手机或屏幕出现关键消息，角色意识到事件背后有人操盘, close-up, shallow depth of field, dramatic but readable framing, 近景关键道具，手机屏幕和角色眼神形成视觉焦点, clean manga linework, readable silhouettes, controlled facial detail, soft but clear color blocks, restrained saturation, cinematic contrast, single readable focal point, foreground subject separated from background, medium close-up, over-shoulder, establishing shot, and keyframe close-up are preferred for v0, illustration, not photo-realistic, no copied panel layout, high quality single illustration
```

**Negative Prompt**

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, watermark, screenshot UI, garbled text, 不要改变角色身份, 不要把角色画成陌生人, 不要生成截图 UI、水印、乱码文字, 不要加入未在场景规格中出现的成人/显性元素, 不要加入章节未出现的成人/显性内容, 不要把角色身份画错, 不要生成乱码文字或截图界面
```

**ComfyUI Params**

```json
{
  "workflow_target": "text2img_single_illustration_v0",
  "seed": 123458,
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "width": 1024,
  "height": 1024,
  "notes": "Prompt text only. No LoRA, no batch generation, no model file access in v0."
}
```
