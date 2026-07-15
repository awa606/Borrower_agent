# P1-N-7 修复报告：Knowledge 入库与模型 Smoke Test

## 1. 修复目标

修复 `openwebui_upload_novel_knowledge_v3.ps1` 的两个问题：

- 文件上传后没有调用 Knowledge add API，导致 Knowledge 文件数为 0。
- smoke test 使用 `/api/v1/chat/completions` 且没有先检查 `/api/models`，导致 workspace model 创建/绑定后仍可能报 `Model not found`。

## 2. 已完成修改

脚本路径：

`D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1`

主要修复：

- 支持 `OPENWEBUI_API_KEY` 优先认证。
- 没有 API key 时才使用 `OPENWEBUI_ADMIN_PASSWORD` 登录。
- 上传文件后记录 `file_id`。
- 轮询 `GET /api/v1/files/{file_id}/process/status`。
- 文件处理完成后调用 `POST /api/v1/knowledge/{knowledge_id}/file/add`。
- 再查询 `GET /api/v1/knowledge/{knowledge_id}/files` 统计文件数。
- smoke test 改用 `POST /api/chat/completions`。
- smoke test 前调用 `GET /api/models`，并解析实际可用模型 ID。
- 如果 `novel-master-editor` 不在 `/api/models` 中，脚本生成报告并停止 smoke test。

## 3. 当前本地验证

- PowerShell 语法解析：通过。
- v3 Markdown 文件数：16。
- Open WebUI 页面：`http://localhost:3000/` 返回 200。
- Ollama API：`http://localhost:11434/api/tags` 当前无法连接。
- 安全扫描：未发现实际密码、JWT 或 bearer 值。

## 4. 为什么本轮没有直接重跑上传

当前 Codex 进程中没有 `OPENWEBUI_API_KEY` 或 `OPENWEBUI_ADMIN_PASSWORD` 环境变量。为避免再次把敏感信息写入聊天或文件，本轮只修复脚本和做本地验证。

另外，Ollama API 当前不可达。即使 Knowledge 入库成功，Open WebUI 的 `/api/models` 也可能看不到本地模型，脚本会正确报告需要先修复 provider，而不是继续跑 smoke test。

## 5. 推荐重跑方式

优先使用 Open WebUI API Key：

```powershell
$env:OPENWEBUI_API_KEY = "你的 Open WebUI API Key"
& "D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1"
Remove-Item Env:\OPENWEBUI_API_KEY
```

如果必须用管理员密码，只在本机 PowerShell 临时环境变量中设置，不要写进聊天或报告：

```powershell
$env:OPENWEBUI_ADMIN_PASSWORD = "你的当前 Open WebUI 管理员密码"
& "D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1"
Remove-Item Env:\OPENWEBUI_ADMIN_PASSWORD
```

## 6. 预期结果

成功时脚本应输出：

- `KNOWLEDGE_FILE_COUNT=16` 或更高。
- `ALL_MODEL_BINDINGS_VERIFIED=True`。
- 如果 `/api/models` 可见 8 个小说模型，则 `RESULT_STATUS=PASS`。
- 如果 Knowledge 和绑定成功但 provider 不可用，则 `RESULT_STATUS=KNOWLEDGE_READY_MODEL_PROVIDER_CHECK_NEEDED`。

## 7. 参考

- Open WebUI API endpoints：<https://docs.openwebui.com/reference/api-endpoints/>
- Open WebUI Knowledge：<https://docs.openwebui.com/features/workspace/knowledge/>
- Open WebUI model access behavior：<https://docs.openwebui.com/features/workspace/models/>
