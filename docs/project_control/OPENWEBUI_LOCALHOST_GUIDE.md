# Open WebUI Localhost Guide

## Current Rule

Use this as the only normal entry:

```text
http://localhost:3000/
```

Do not mix it with:

```text
http://127.0.0.1:3000/
```

unless you are deliberately testing login behavior.

## Why 127.0.0.1 Looks Different

`localhost` and `127.0.0.1` point to the same local service, but browsers treat them as different sites for cookies and local storage.

Result:

- `http://localhost:3000/` can be logged in.
- `http://127.0.0.1:3000/` can show the login page.
- This is normal and does not mean Open WebUI is broken.

## Account Rule

Keep the current admin email unchanged for now:

```text
admin@local.openwebui
```

Only change the email after the novel knowledge base and agent workflow are stable.

## Verified Status

Last checked: 2026-07-07

| Check | Result |
| --- | --- |
| `http://localhost:3000/` | HTTP 200 |
| `http://127.0.0.1:3000/` | HTTP 200 |
| `open-webui` container | healthy |
| `novel-*` Ollama models | present |

## Recovery Note

If `127.0.0.1` asks for login, either ignore it and use `localhost`, or log in separately with the same Open WebUI account.
