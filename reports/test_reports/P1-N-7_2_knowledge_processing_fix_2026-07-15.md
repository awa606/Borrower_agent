# P1-N-7.2 Open WebUI Knowledge 处理失败修复报告

## 1. 根因

Open WebUI 上传 Markdown 成功，但文件处理阶段失败。容器日志显示文件处理时需要生成 embedding，并尝试连接：

`http://host.docker.internal:11434`

当时宿主机 `localhost:11434` 未监听，容器内也无法连接该地址，所以 `/api/v1/files/{id}/process/status` 返回 `failed`。

结论：失败不是 Markdown 内容问题，也不是 Knowledge ID 问题，而是 Open WebUI RAG/embedding 管线无法连接 Ollama API。

## 2. 已完成修复

- 已启动宿主机 Ollama API：
  - `http://localhost:11434/api/tags` 返回 200。
- 已验证 Open WebUI 容器访问 Ollama：
  - 容器内 `http://host.docker.internal:11434/api/tags` 返回 200。
- 已确认 Open WebUI 页面：
  - `http://localhost:3000/` 返回 200。
- 已修改上传脚本：
  - `D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1`

## 3. 脚本新增保护

- 上传前先检查宿主机 Ollama：
  - 默认 `http://localhost:11434/api/tags`
- 上传前再检查容器内 Ollama：
  - 默认 `http://host.docker.internal:11434/api/tags`
- 如果 provider 不通，脚本在上传前停止，不再制造新的 failed 文件。
- 如果文件处理仍 failed，脚本会读取 `docker logs open-webui --tail 300`，把相关错误摘要写入异常信息。
- 报告新增 Provider Precheck 区块。

## 4. 本地验证

- PowerShell 语法解析：通过。
- 安全扫描：未发现实际密码、API key、JWT 或 bearer 值。
- Open WebUI：通过，返回 200。
- 宿主机 Ollama：通过，返回 200。
- 容器内 Ollama：通过，返回 200。
- 脚本无认证变量测试：通过，provider 预检成功后在认证阶段停止，未上传文件。

## 5. 未执行事项

本轮没有重跑真实上传，因为当前 Codex 进程中没有 `OPENWEBUI_ADMIN_PASSWORD` 或有效 `OPENWEBUI_API_KEY`。为避免再次暴露凭据，不读取浏览器 cookie、localStorage、数据库哈希，也不复用聊天里出现过的旧值。

## 6. 下一步命令

在本机 PowerShell 中临时设置新的管理员密码后重跑：

```powershell
$env:OPENWEBUI_ADMIN_PASSWORD = "你的新管理员密码"
& "D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1" -AuthMode Password
Remove-Item Env:\OPENWEBUI_ADMIN_PASSWORD
```

成功时应看到：

- `Provider precheck passed.`
- `Knowledge file count` 达到 16 或更高。
- `ALL_MODEL_BINDINGS_VERIFIED=True`。

如果 `/api/models` 中模型仍不可见，脚本会返回：

`KNOWLEDGE_READY_MODEL_PROVIDER_CHECK_NEEDED`

这表示 Knowledge 已可用，但模型 smoke test 还需要修 Open WebUI 的模型 provider。

## 7. 安全边界

- 未读取 `train_material`、`douyin_download`、`Bili`。
- 未读取 `ComfyUI\models`、`webui\models`、`models_hub`。
- 未读取图片、视频、音频、压缩包或模型权重。
- 未上传素材。
- 未训练 LoRA。
- 未处理 ComfyUI 或小羊资产。
