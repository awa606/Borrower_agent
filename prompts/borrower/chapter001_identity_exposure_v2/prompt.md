# Chapter001 Identity Exposure v2 Prompt M1.2

## Metadata

- `series`：《借名者》
- `prompt_id`：`chapter001_identity_exposure_v2_m1_2`
- `source_chapter`：`novel/05_章节正文/V01_卷一/V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md`
- `source_scene`：`scenes/borrower/chapter001_identity_exposure_v2/scene_card.md`
- `role_ids`：`xuzhiyao`
- `version`：`m1.2`
- `reference_usage`：uploaded reference image translated into text-only composition and color rules, not used as image input

## identity_block

```text
Xu Zhiyao, 27-year-old modern Chinese woman, realistic suspense protagonist, clear same character identity, her name and image are being misused in a public video
```

## emotion_block

```text
three-quarter front view, 45-degree side face, visible face, quiet shocked expression, slightly widened eyes, lips pressed tight, restrained panic, not crying, not screaming
```

## key_props_block

```text
holding a transparent plastic document folder against her chest, blurred identity documents and photo page inside the folder, small blue sticky note, smartphone in one hand showing abstract identity verification failure, red warning icon, blurred avatar, no readable text
```

## screen_conflict_block

```text
one giant public digital display behind her, blurred female face in a public video frame, identity mismatch warning symbols, cyan electronic glow, small red warning accent, no readable text
```

## scene_block

```text
public service hall, guardianship review counter in the background, cold white ceiling lights, clean institutional floor, a few background people blurred and secondary, public procedure interrupted
```

## camera_block

```text
medium close narrative shot, half body to three-quarter body, character dominates the right foreground, screen behind her on the left, face then hands then document folder then screen visual order, 35mm cinematic framing
```

## style_block

```text
deep navy black and cool gray-blue palette, cold white public-office lighting, cyan electronic glow, small red identity warning accent, restrained modern suspense illustration, clean manga linework, controlled facial detail, high quality single illustration, not photo-realistic
```

## negative_block

```text
low quality, blurry, bad anatomy, extra fingers, broken hands, deformed face, different character, wrong identity, back view only, faceless silhouette, tiny distant character, monitor wall, hundreds of monitors, cyber control room, server room, ordinary office workers as main subject, environment-dominant composition, readable UI text, garbled text, watermark, QR code, teenage girl, 22 years old, idol costume, school uniform, fantasy armor, glamorous dress, oversexualized pose, screaming, crying loudly, villain smile, copied manga panel, multi-panel comic layout, old-series character traits
```

## positive_prompt

```text
Xu Zhiyao, 27-year-old modern Chinese woman, realistic suspense protagonist, clear same character identity, her name and image are being misused in a public video, three-quarter front view, 45-degree side face, visible face, quiet shocked expression, slightly widened eyes, lips pressed tight, restrained panic, not crying, not screaming, holding a transparent plastic document folder against her chest, blurred identity documents and photo page inside the folder, small blue sticky note, smartphone in one hand showing abstract identity verification failure, red warning icon, blurred avatar, no readable text, one giant public digital display behind her, blurred female face in a public video frame, identity mismatch warning symbols, cyan electronic glow, small red warning accent, public service hall, guardianship review counter in the background, cold white ceiling lights, clean institutional floor, a few background people blurred and secondary, public procedure interrupted, medium close narrative shot, half body to three-quarter body, character dominates the right foreground, screen behind her on the left, face then hands then document folder then screen visual order, 35mm cinematic framing, deep navy black and cool gray-blue palette, cold white public-office lighting, restrained modern suspense illustration, clean manga linework, controlled facial detail, high quality single illustration, not photo-realistic
```

## comfyui_params

```json
{
  "workflow_target": "text2img_single_illustration_m1_2",
  "seeds": [2026071521, 2026071522, 2026071523],
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "width": 1024,
  "height": 1024,
  "batch_size": 1,
  "checkpoint": "animagine-xl-4.0-opt.safetensors"
}
```
