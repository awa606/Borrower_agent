# D:\sd.webui Folder Index

Generated: 2026-05-30

This is the top-level map for the local `D:\sd.webui` AI workspace. It is documentation only.

## Local Workspace Overview

`D:\sd.webui` contains runtime environments, project repositories, local media sources, model/runtime files, generated outputs, and helper tools.

Current virtual character project mainline:

```text
D:\sd.webui\comic_project
```

Current stage:

```text
P0.5 quick_screen review completed; waiting for user confirmation before any qwen3-vl main_caption small batch.
```

## Top-Level Directory Roles

| Directory | Purpose |
| --- | --- |
| `.codex` | Codex local config/cache area. |
| `.git` | Git metadata at the `D:\sd.webui` level. Do not edit manually. |
| `Bili` | Local downloaded/reference media source. |
| `code` | Local code/research workspace; mixed ownership. |
| `ComfyUI` | ComfyUI runtime and third-party Git repository. |
| `comfyui_workflow` | Older or parallel workflow repository. |
| `comic_project` | Current main virtual character project. |
| `dist` | Distribution/build/tool output area. |
| `douyin_download` | Downloaded media source. |
| `extensions_disabled` | Disabled extension storage/runtime support. |
| `pip_tmp` | Temporary pip/download area. |
| `system` | Runtime/system support files. |
| `tools` | Local helper tools. |
| `train_material` | Local training/reference material source. |
| `venv` | Python virtual environment. |
| `webui` | A1111 Stable Diffusion WebUI runtime and third-party Git repository. |

## Runtime Environments

- `D:\sd.webui\ComfyUI`
- `D:\sd.webui\webui`
- `D:\sd.webui\venv`
- `D:\sd.webui\system`
- `D:\sd.webui\extensions_disabled`

Do not casually modify third-party source or runtime files.

## Project Code

- `D:\sd.webui\comic_project`: active project.
- `D:\sd.webui\comfyui_workflow`: older/parallel workflow repo.
- `D:\sd.webui\code`: mixed local research/code workspace.

## Data Sources

- `D:\sd.webui\train_material`
- `D:\sd.webui\douyin_download`
- `D:\sd.webui\Bili`
- `D:\sd.webui\code\local_ai_style_extractor_v2\reference_images` if present
- `D:\sd.webui\comic_project\training_data_raw`

Raw media sources must not be uploaded or committed.

## Models / Weights

Model-weight-like files may exist under:

- `D:\sd.webui\ComfyUI`
- `D:\sd.webui\webui`
- `D:\sd.webui\comic_project\kohya_ss`

Do not commit `.safetensors`, `.ckpt`, `.pt`, `.pth`, `.bin`, or `.onnx` files.

## Output Results

Generated outputs may exist under:

- `D:\sd.webui\comic_project\outputs`
- `D:\sd.webui\comic_project\metadata`
- ComfyUI/WebUI output folders

Do not commit generated images, videos, contact sheets, crops, CSV, JSONL, or NPZ files.

## Do Not Commit to GitHub

- `metadata/**` generated CSV/JSONL/NPZ/media.
- `outputs/**` generated images, crops, contact sheets, videos, or run outputs.
- `training_data_raw/**` local raw material.
- `train_material/**`, `douyin_download/**`, `Bili/**` source media.
- Model files: `.safetensors`, `.ckpt`, `.pt`, `.pth`, `.bin`, `.onnx`.
- Virtual environments and dependency caches.

## Do Not Delete Casually

- Runtime dirs: `ComfyUI`, `webui`, `venv`, `system`.
- Source dirs: `train_material`, `douyin_download`, `Bili`, `training_data_raw`.
- Review outputs: `comic_project\metadata`, `comic_project\outputs`.
- Any model/weight directory unless its origin and usage are confirmed.

## Folder Documentation System

Central sidecar notes live in:

```text
D:\sd.webui\_folder_docs
```

For the active project, detailed local structure is also documented in:

```text
D:\sd.webui\comic_project\LOCAL_STRUCTURE.md
```
