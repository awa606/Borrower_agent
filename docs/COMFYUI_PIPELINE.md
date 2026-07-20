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
