# Open WebUI Localhost and P1-N-3 Preparation Report

Date: 2026-07-07

## Completed

- Standardized the normal Open WebUI entry as:

```text
http://localhost:3000/
```

- Documented why `127.0.0.1:3000` may show a separate login state.
- Added a Windows shortcut:

```text
D:\sd.webui\Open WebUI - localhost.url
```

- Added the P1-N-3 guide for binding `novel_creation_knowledge` and preparing the first volume before drafting chapter 1.
- Added an Open WebUI Knowledge upload checklist.

## Verified

| Check | Result |
| --- | --- |
| `http://localhost:3000/` | HTTP 200 |
| `http://127.0.0.1:3000/` | HTTP 200 |
| `open-webui` container | healthy |
| `novel-architect` model | present |
| `novel-planner` model | present |
| `novel-writer` model | present |
| `novel-reviewer` model | present |
| `novel-continuity-auditor` model | present |

## Not Automated

Knowledge upload and binding were not automated because they require the current Open WebUI browser login state or a fresh auth token. This run did not read browser cookies, local storage, password, or token.

Use:

```text
D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge\OPENWEBUI_UPLOAD_CHECKLIST.md
```

## Next Manual Step

In Open WebUI at `http://localhost:3000/`:

1. Create Knowledge: `novel_creation_knowledge`.
2. Upload all Markdown files in the knowledge directory.
3. Bind it to:
   - `novel-architect`
   - `novel-planner`
   - `novel-reviewer`
   - `novel-continuity-auditor`
4. Run the verification prompt from the upload checklist.
