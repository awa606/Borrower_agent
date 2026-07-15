# 版本控制规则

## 分支

- 模板化迭代使用 `codex/v0.1-template-system`。
- 不在素材目录或模型目录创建版本分支。
- 不 force push。

## 角色版本

角色版本放在：

```text
characters/borrower/<role_id>/versions/
```

命名规则：

```text
v<数字>_<场景或阶段>.md
```

示例：

```text
v0_opening_public_hall.md
v1_after_style_card_test.md
v2_faceid_reference_locked.md
```

## 场景版本

场景规格放在：

```text
scenes/borrower/
```

命名规则：

```text
<chapter_or_scene>_v<数字>.md
```

示例：

```text
opening_public_hall_v0.md
```

## Prompt 版本

Prompt Blocks 放在：

```text
prompts/borrower/
```

命名规则：

```text
<role_or_scene>_<purpose>_v<数字>.md
```

示例：

```text
xuzhiyao_opening_public_hall_v0.md
```

## 提交原则

- 一次提交只做一个明确阶段。
- 文档、模板、角色资产可以同一阶段提交。
- 不把真实素材、生成图、模型文件加入提交。
- 提交前检查 staged 文件清单和扩展名。
