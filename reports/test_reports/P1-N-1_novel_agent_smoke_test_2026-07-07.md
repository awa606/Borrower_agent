# P1-N-1 Novel Agent Smoke Test

Date: 2026-07-07

## Scope

Implemented and verified the minimal local novel writing loop:

1. `novel-planner`
2. `novel-writer`
3. `novel-reviewer`

This test did not read or process asset directories, model weight directories, media files, archives, or LoRA training data.

## Service Status

| Component | Result |
| --- | --- |
| Docker engine | Passed: server version `29.6.1` |
| Open WebUI | Passed: `http://127.0.0.1:3000` returned HTTP 200 |
| Ollama API | Passed: `http://127.0.0.1:11434/api/version` returned `0.31.1` |
| Open WebUI to Ollama | Passed: container can reach `http://host.docker.internal:11434` |

## Model Status

Created from existing local base model `roo-qwen3-14b-16k:latest`:

| Model | Result |
| --- | --- |
| `novel-planner:latest` | Created |
| `novel-writer:latest` | Created |
| `novel-reviewer:latest` | Created |

Open WebUI container can see all three models through Ollama `/api/tags`.

## Agent Smoke Tests

| Agent | Expected Behavior | Result |
| --- | --- | --- |
| `novel-planner` | Output single-chapter plan using `# 章节规划` structure | Passed |
| `novel-writer` | Output only safe suspense prose for the requested office/archive scene | Passed after using UTF-8 request body |
| `novel-reviewer` | Output `# 章节评审` with scoring table and one repair priority | Passed |

## Important Finding

PowerShell requests containing Chinese text must be sent as UTF-8 bytes. Otherwise Ollama may receive garbled input and the model can ignore the requested scene or produce unrelated content.

Recommended PowerShell pattern:

```powershell
$payload = @{ model='novel-writer'; stream=$false; messages=@(@{role='user'; content='中文提示词'}) } | ConvertTo-Json -Depth 6
$bytes = [System.Text.Encoding]::UTF8.GetBytes($payload)
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:11434/api/chat' -ContentType 'application/json; charset=utf-8' -Body $bytes
```

## Next Step

Use Open WebUI at `http://127.0.0.1:3000` and select:

1. `novel-planner:latest`
2. `novel-writer:latest`
3. `novel-reviewer:latest`

Run one real chapter through planning, drafting, review, and one targeted revision.
