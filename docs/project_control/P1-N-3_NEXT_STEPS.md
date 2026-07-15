# P1-N-3 Next Steps

Stage goal: bind the novel creation knowledge base in Open WebUI, then produce the first volume structure before writing chapter 1.

## 1. Open WebUI Entry

Use only:

```text
http://localhost:3000/
```

Do not use `127.0.0.1` as the main entry.

## 2. Knowledge Setup

Create a Knowledge collection named:

```text
novel_creation_knowledge
```

Upload all Markdown files from:

```text
D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge
```

Bind the collection to:

- `novel-architect`
- `novel-planner`
- `novel-reviewer`
- `novel-continuity-auditor`

Optional:

- `novel-writer`, only as a constraint/style reference.

## 3. First Writing Workflow

Do not start with bulk prose. Use this order:

1. Ask `novel-architect` to fill the volume-level story blueprint.
2. Ask `novel-architect` or `novel-planner` to fill the first three chapter functions.
3. Ask `novel-planner` to plan chapter 1.
4. Ask `novel-writer` to draft chapter 1.
5. Ask `novel-reviewer` to score chapter 1.
6. Revise only one issue.
7. Repeat for chapters 2 and 3.
8. After chapter 3, run `novel-continuity-auditor`.

## 4. Required Workbench Files

Before writing chapter 1, fill or partially fill:

- `novel_workbench\03_大纲\卷级剧情蓝图.md`
- `novel_workbench\03_大纲\章节功能表.md`
- `novel_workbench\07_伏笔与状态\人物弧线表.md`
- `novel_workbench\07_伏笔与状态\伏笔与回收矩阵.md`

## 5. Acceptance Criteria

- Knowledge collection exists in Open WebUI.
- All required novel agents can see or use the knowledge collection.
- First volume has a main question, protagonist goal, opposition, first anomaly, and first three chapter functions.
- Chapter 1 is not written until the above structure exists.
