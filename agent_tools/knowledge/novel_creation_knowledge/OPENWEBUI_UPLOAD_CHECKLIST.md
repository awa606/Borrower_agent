# Open WebUI Knowledge Upload Checklist

Use this checklist after logging into:

```text
http://localhost:3000/
```

## Create Knowledge

- [ ] Open Knowledge / Workspace / Documents section in Open WebUI.
- [ ] Create a new Knowledge collection.
- [ ] Name it exactly:

```text
novel_creation_knowledge
```

## Upload Files

Upload all Markdown files in this folder:

```text
D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge
```

Required files:

- [ ] `README.md`
- [ ] `01_longform_structure.md`
- [ ] `02_plot_engine.md`
- [ ] `03_logic_closure.md`
- [ ] `04_foreshadowing_system.md`
- [ ] `05_anti_cliche_checklist.md`
- [ ] `06_series_maintenance.md`
- [ ] `07_quality_gate.md`
- [ ] `08_openwebui_import.md`
- [ ] `OPENWEBUI_UPLOAD_CHECKLIST.md`

## Bind Agents

Bind `novel_creation_knowledge` to:

- [ ] `novel-architect`
- [ ] `novel-planner`
- [ ] `novel-reviewer`
- [ ] `novel-continuity-auditor`

Optional:

- [ ] `novel-writer`

## Verification Prompt

After binding, ask `novel-architect`:

```text
请引用 novel_creation_knowledge，说明一卷长篇小说在开始写第 1 章前必须先确定哪些结构要素。
```

Pass condition:

- It mentions main question, protagonist goal, opposition, first anomaly, chapter functions, foreshadowing, and logic closure.
