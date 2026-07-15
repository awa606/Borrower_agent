# 许知遥开篇大厅 Prompt Blocks v0

## Metadata

- `series`：《借名者》
- `prompt_id`：`xuzhiyao_opening_public_hall_v0`
- `source_scene`：`scenes/borrower/opening_public_hall_v0.md`
- `role_ids`：`xuzhiyao`
- `version`：`v0`

## Shared Blocks

### identity_block

```text
Xu Zhiyao, adult modern Chinese woman in a realistic suspense story, restrained and analytical, former voice material quality inspector, her name and image are being misused in a public video, controlled expression under pressure, clear same character identity
```

### wardrobe_block

```text
plain office-casual shirt or light jacket, dark simple trousers, transparent document folder, phone, restrained gray white dark blue palette, practical contemporary clothing
```

### style_block

```text
clean manga linework, readable silhouettes, controlled facial detail, soft clear color blocks, restrained saturation, cinematic contrast, grounded modern suspense mood, high quality single illustration, not photo-realistic, no copied panel layout
```

### negative_block

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, watermark, screenshot UI, garbled text, oversexualized, school uniform, fantasy armor, idol costume, copied manga panel, old-series character traits
```

## 1. Half Body Character

### pose_action_block

```text
upper body, tense shoulders, one hand pressing a document folder, the other hand holding a phone, lips slightly tightened, focused eyes, trying to stay rational while being watched
```

### scene_block

```text
public service hall background, guardianship review counter suggested in soft focus, cold white indoor lighting, faint electronic screen glow
```

### camera_block

```text
medium close-up, eye-level camera, slight foreground document detail, character takes most of the frame, background simplified but readable
```

### comfyui_params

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
  "notes": "Prompt text only. No LoRA, no batch generation."
}
```

## 2. Scene Illustration

### pose_action_block

```text
Xu Zhiyao standing near the review counter, one hand on the document folder, surrounding people turning toward the wall screen, public pressure freezing the normal process
```

### scene_block

```text
wide public service hall, guardianship review counter, queue numbers, wall-mounted electronic screen playing an unclear public video, people pausing with forms and phones, cold white ceiling lights and screen reflection
```

### camera_block

```text
wide shot, slightly elevated angle, clear environment storytelling, Xu Zhiyao, the counter, and the electronic screen form a triangular composition
```

### comfyui_params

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
  "notes": "Prompt text only. No LoRA, no batch generation."
}
```

## 3. Story Keyframe

### pose_action_block

```text
close view of phone in Xu Zhiyao's hand, her face partially visible in reflection or background, fingers tense, the moment she realizes someone is manipulating the event
```

### scene_block

```text
public service hall still visible in blurred background, cold white light, electronic screen glow, document receipt and folder near the phone
```

### camera_block

```text
close-up, shallow depth of field, phone and eyes form the focal line, dramatic but readable framing, no readable long UI text
```

### comfyui_params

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
  "notes": "Prompt text only. No LoRA, no batch generation."
}
```

## Review Gate

- 角色身份不能漂移为许栀、罗岚或公开视频替身。
- 场景必须仍是公共服务大厅。
- 风格只影响线条、色彩和镜头感。
- 不生成可读长文本，避免乱码 UI。
