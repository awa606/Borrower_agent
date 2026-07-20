# 许知遥 Prompt Blocks

## identity_block

```text
Xu Zhiyao, adult modern Chinese woman in a realistic suspense story, restrained and analytical, former voice material quality inspector, a person whose name and image are being misused, controlled expression under public pressure, clear identity anchor, grounded contemporary character design
```

## wardrobe_block

```text
plain office-casual shirt or light jacket, dark simple trousers, practical everyday outfit, holding a transparent document folder or phone, restrained colors, no glamorous styling
```

## pose_action_block

```text
tense shoulders, one hand pressing a document folder, the other hand holding a phone or receipt, controlled breathing, focused eyes, trying to stay rational while being watched
```

## scene_block

```text
public service hall, guardianship review counter, wall-mounted electronic screen, cold white indoor lighting, screen glow reflected on faces and documents, people around turning toward the screen
```

## camera_block

```text
medium close-up or wide establishing shot, eye-level camera, readable focal point, foreground document detail, clear environment storytelling
```

## style_block

```text
clean manga linework, readable silhouettes, controlled facial detail, soft clear color blocks, restrained saturation, cinematic contrast, single illustration, not photo-realistic
```

## negative_block

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, watermark, screenshot UI, garbled text, oversexualized, school uniform, fantasy armor, idol costume, copied manga panel
```

## m1_1_identity_exposure_block

```text
Xu Zhiyao in the foreground, medium shot, restrained shock, pupils slightly widened, lips pressed tight, tense shoulders, holding a transparent document folder with a blue sticky note and a phone, noticing a large public digital screen behind her showing a blurred female video identity interface, public identity exposure, character-first narrative illustration
```

## m1_1_negative_block

```text
tiny distant character, faceless silhouette protagonist, empty office hall as main subject, people working normally, readable UI text, screaming, crying loudly, idol pose, glamour portrait, fantasy setting, copied panel layout
```

## comfyui_params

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
