# ComfyUI Pipeline

## 本地服务

- 默认地址：`http://127.0.0.1:8188`
- 健康检查：`GET /system_stats`
- 节点和模型信息：`GET /object_info`
- 提交任务：`POST /prompt`
- 历史查询：`GET /history/{prompt_id}`

## 工作流模板

优先级：

1. `D:\sd.webui\character_asset_builder\comfyui_workflows\text2img_sdxl_basic.json`
2. `D:\sd.webui\character_asset_builder\comfyui_workflows\text2img_basic.json`

M1 不直接读取模型目录。模型名必须通过 ComfyUI `/object_info` 返回的 `CheckpointLoaderSimple` 可选项获取。

## M1 默认参数

```json
{
  "workflow_target": "text2img_single_illustration_m1",
  "seed": 2026071501,
  "steps": 28,
  "cfg": 6.5,
  "sampler": "dpmpp_2m_sde",
  "scheduler": "karras",
  "width": 1024,
  "height": 1024,
  "batch_size": 1
}
```

## 输出归档

本地生成图片建议放在：

```text
borrower/illustration/chapter001/001.png
```

GitHub 只提交：

```text
prompts/borrower/chapter001_hall/prompt.md
prompts/borrower/chapter001_hall/workflow.json
prompts/borrower/chapter001_hall/review.md
```

`.png` 文件继续由 `.gitignore` 排除，不上传。

## 失败记录

如果 ComfyUI 不可达、模型加载失败或任务失败，必须在 `review.md` 记录：

- 失败阶段。
- 实际命令或接口。
- 返回信息。
- 是否生成图片。
- 下一步修复建议。

不得伪造 `001.png` 或生成成功记录。

## M1.3 controlled composition 运行规则

- M1.3 可以临时启动本地 ComfyUI，但运行结束后必须停止本轮启动的进程并确认 `http://127.0.0.1:8188` 不再响应。
- 参考图只放在 ignored 本地路径 `local_refs/` 和 ComfyUI 运行输入目录，不提交 GitHub。
- workflow 中的 `LoadImage` 只能使用运行期文件名，例如 `m1_3_chatgpt_composition.png`，不能写入 `C:\Users\...` 或 `D:\sd.webui\...` 绝对路径。
- `controlnet_composition` 只允许使用一个结构控制模块。若 `/object_info` 中 `ControlNetLoader.control_net_name` 为空，必须记录阻断，不得伪造 ControlNet 结果。
- `img2img_composition` 使用低到中等重绘强度，当前记录值为 `denoise=0.45`。
- 本地生成图建议归档到 ignored 路径：

```text
borrower/illustration/chapter001_identity_exposure_m1_3/
```
