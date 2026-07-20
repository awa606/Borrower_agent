# M1.3 Text2img Baseline

## Metadata

- `series`：《借名者》
- `experiment_group`：`text2img_baseline`
- `scene_id`：`chapter001_identity_exposure_m1_3`
- `workflow`：`workflow.json`
- `reference_usage`：none
- `checkpoint`：`animagine-xl-4.0-opt.safetensors`
- `seeds`：`2026072031`, `2026072032`
- `resolution`：`768x1024`
- `batch_size`：`1`

## Prompt Order

```text
character > emotion > transparent identity folder > single public video screen > public service hall > camera > style
```

## Positive Prompt

```text
Xu Zhiyao, 27-year-old modern Chinese woman, realistic suspense protagonist, visible face, three-quarter front view or 45-degree side face, upper body to three-quarter body, character dominates the right foreground, quiet restrained shock, slightly widened eyes, lips pressed tight, controlled panic, not crying, not screaming, holding a transparent plastic identity document folder against her chest, blurred certificate pages and one blurred ID photo page visible inside the folder, optional secondary smartphone only if it does not distract, icon-only identity failure interface, one single giant public video screen in the left background, blurred female video frame on the screen, abstract identity mismatch icon, small red warning symbol, no readable text, public service hall, guardianship review counters in depth, cold white institutional lights, clean reflective floor, a few blurred background people, 35mm cinematic medium narrative shot, face then hands then transparent folder then background screen visual order, deep navy black and cool gray-blue palette, cyan electronic glow, small red identity abnormal accent, restrained modern suspense manga illustration, clean linework, controlled facial detail, high quality single illustration
```

## Negative Prompt

```text
low quality, blurry, bad anatomy, broken hands, extra fingers, deformed face, different character, faceless silhouette, back view only, tiny distant character, monitor wall, many screens, hundreds of monitors, cyber control room, server room, portrait studio, flat blue background, front-facing ID portrait, readable text, fake text, Chinese characters, English letters, numbers, subtitles, watermark, QR code, smartphone as main subject, warning-icon earrings, red exclamation earrings, school uniform, teenage girl, 22 years old, idol costume, fantasy armor, glamorous dress, oversexualized pose, screaming, crying loudly, old-series character traits
```

## Params

```json
{
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "denoise": 1.0,
  "width": 768,
  "height": 1024,
  "batch_size": 1
}
```

## Run Results

| Seed | Prompt ID | Local Output | Status | Reason |
| ---: | --- | --- | --- | --- |
| `2026072031` | `53b2eb1b-1fdd-4bd3-8e4b-47be1a87a7ac` | `borrower/illustration/chapter001_identity_exposure_m1_3/text2img_baseline_2026072031_text2img_baseline_2026072031_00001_.png` | rejected | 生成空白面板/证件占位形，许知遥、文件袋、公共大厅和电子屏叙事均未成立。 |
| `2026072032` | `47945e55-21ae-4366-869a-95a40d869f56` | `borrower/illustration/chapter001_identity_exposure_m1_3/text2img_baseline_2026072032_text2img_baseline_2026072032_00001_.png` | rejected | 生成证件照展示板倾向，触发 `front-facing ID portrait` 问题，缺少公共服务大厅和透明文件袋主道具。 |
