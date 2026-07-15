# P1-N-7 小说知识库补全与 Open WebUI 直连配置报告

## 1. 本轮完成

- 已新建知识库目录：`D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge_v3`
- 已从 `novel_creation_knowledge_v2` 复制 10 个基础 Markdown。
- 已新增 6 个 v3 模块：
  - `10_public_domain_craft_notes.md`
  - `11_webnovel_retention_system.md`
  - `12_suspense_plot_engine.md`
  - `13_character_psychology_arc.md`
  - `14_scene_description_training.md`
  - `15_local_model_prompt_playbook.md`
- 已重写 v3 `README.md` 和 `09_sources.md`。
- 已新增 Open WebUI v3 上传脚本：
  - `D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1`

## 2. v3 知识库内容

- Markdown 文件数：16
- 非 Markdown 文件数：0
- 内容策略：原创总结、检查表、训练规则、来源索引。
- 公版理论来源：Project Gutenberg / 公共索引页。
- 现代获奖与口碑作品：只作为技法观察目录，不复制正文。

## 3. Open WebUI 配置脚本

脚本默认配置：

- Base URL：`http://localhost:3000`
- Knowledge：`novel_creation_knowledge_v3`
- Knowledge 目录：`D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge_v3`
- 绑定模型：
  - `novel-master-editor:latest`
  - `novel-architect:latest`
  - `novel-character-architect:latest`
  - `novel-opening-doctor:latest`
  - `novel-planner:latest`
  - `novel-writer:latest`
  - `novel-reviewer:latest`
  - `novel-continuity-auditor:latest`

脚本安全策略：

- 只读取当前进程环境变量 `OPENWEBUI_ADMIN_PASSWORD`。
- 不读取浏览器 cookie、localStorage、数据库密码哈希。
- 不写入密码或 bearer token。
- 报告只记录 Knowledge ID、文件数量、模型绑定结果和 smoke test 摘要。

## 4. 当前验收结果

- v3 Markdown 数量：通过，16 个。
- PowerShell 脚本语法：通过。
- Open WebUI 页面：通过，`http://localhost:3000/` 返回 200。
- Open WebUI API 上传：未执行，当前进程缺少 `OPENWEBUI_ADMIN_PASSWORD`。
- Ollama API：当前 `http://localhost:11434/api/tags` 无法连接。
- 安全扫描：未发现实际密码、JWT 或 bearer 值；脚本中仅存在变量名和 Authorization 代码。

## 5. 后续执行命令

在同一个 PowerShell 窗口中临时设置管理员密码，然后执行：

```powershell
$env:OPENWEBUI_ADMIN_PASSWORD = "你的当前 Open WebUI 管理员密码"
& "D:\sd.webui\AI_Project_Assistant\06_scripts\openwebui_upload_novel_knowledge_v3.ps1"
Remove-Item Env:\OPENWEBUI_ADMIN_PASSWORD
```

执行成功后，脚本会在 `D:\sd.webui\AI_Project_Assistant\07_test_reports` 生成 `OpenWebUI_knowledge_v3_api_upload_*.md`。

## 6. 边界确认

- 未读取 `train_material`、`douyin_download`、`Bili`。
- 未读取 `ComfyUI\models`、`webui\models`、`models_hub`。
- 未读取图片、视频、音频、压缩包或模型权重。
- 未上传素材。
- 未训练 LoRA。
- 未处理 ComfyUI 或小羊资产。

## 7. 资料来源

- Open WebUI Knowledge：<https://docs.openwebui.com/features/workspace/knowledge/>
- Open WebUI API Endpoints：<https://docs.openwebui.com/reference/api-endpoints>
- Open WebUI RAG troubleshooting：<https://docs.openwebui.com/troubleshooting/rag/>
- Walter Besant, *The Art of Fiction*：<https://www.gutenberg.org/ebooks/76460>
- Percy Lubbock, *The Craft of Fiction*：<https://www.gutenberg.org/ebooks/18961>
- Henry James, Project Gutenberg author page：<https://www.gutenberg.org/ebooks/author/113>
- Hugo Awards：<https://www.thehugoawards.org/hugo-history/>
- Nebula Awards：<https://nebulas.sfwa.org/awards-by-year/>
- Goodreads Choice Awards：<https://www.goodreads.com/award/show/21332-goodreads-choice-award>
- 中国网络文学影响力榜：<https://www.chinawriter.com.cn/n1/2025/0618/c404023-40503316.html>
