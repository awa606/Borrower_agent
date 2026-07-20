# Chapter001 Identity Exposure M1.3 Prompt Blocks

## `character_block`

```text
Xu Zhiyao, 27-year-old modern Chinese woman, realistic suspense protagonist, visible face, three-quarter front view or 45-degree side face, upper body to three-quarter body, character dominates the right foreground
```

## `emotion_block`

```text
quiet restrained shock, slightly widened eyes, lips pressed tight, controlled panic, not crying, not screaming
```

## `transparent_identity_folder_block`

```text
holding a transparent plastic identity document folder against her chest, blurred certificate pages and one blurred ID photo page visible inside the folder
```

## `single_public_video_screen_block`

```text
one single giant public video screen in the left background, blurred female video frame on the screen, abstract identity mismatch icon, small red warning symbol, no readable text
```

## `public_service_hall_block`

```text
public service hall, guardianship review counters in depth, cold white institutional lights, clean reflective floor, a few blurred background people
```

## `camera_block`

```text
35mm cinematic medium narrative shot, face then hands then transparent folder then background screen visual order
```

## `style_block`

```text
deep navy black and cool gray-blue palette, cyan electronic glow, small red identity abnormal accent, restrained modern suspense manga illustration, clean linework, controlled facial detail, high quality single illustration
```

## `negative_block`

```text
low quality, blurry, bad anatomy, broken hands, extra fingers, deformed face, different character, faceless silhouette, back view only, tiny distant character, monitor wall, many screens, hundreds of monitors, cyber control room, server room, portrait studio, flat blue background, front-facing ID portrait, readable text, fake text, Chinese characters, English letters, numbers, subtitles, watermark, QR code, smartphone as main subject, warning-icon earrings, red exclamation earrings, school uniform, teenage girl, 22 years old, idol costume, fantasy armor, glamorous dress, oversexualized pose, screaming, crying loudly, old-series character traits
```

## `comfyui_params`

```json
{
  "checkpoint": "animagine-xl-4.0-opt.safetensors",
  "seeds": [2026072031, 2026072032],
  "width": 768,
  "height": 1024,
  "batch_size": 1,
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras"
}
```
