# 小说创作知识库 v3

用途：让本地小说 agent 从“结构合格”升级到“能按读者留存、人物真实、悬疑推进、伏笔回收和长篇维护持续生产”。v3 不覆盖 v2；v2 作为基础检查表，v3 增加公版写作理论转化、网文商业留存、悬疑剧情引擎、本地模型提示词手册和 Open WebUI 绑定规则。

## v3 原则

1. 不复制现代小说正文，不上传长篇现代教材。
2. 公版资料只做来源索引、原则摘要、短条目和本地化训练规则。
3. 现代获奖/口碑作品只做技法观察目录，不做文本模仿库。
4. 第一章优先解决读者承诺：主角是谁、出了什么事、为什么不能退出、这本书主要看什么。
5. 人物必须有欲望、恐惧、错误认知、稳定行为模式、压力反应和事件后变化。
6. 伏笔必须记录 `铺设-触发-回收`，不能只写“以后回收”。
7. 本地 14B 模型必须分工调用，不能一次性承担总编、编剧、作家、审稿全部职责。

## 文件说明

- `01_webnovel_opening_three_chapters.md`：网文开篇与前三章试读包。
- `02_award_popular_technique_index.md`：获奖/口碑作品技法索引。
- `03_character_bible_psychology.md`：人物圣经与心理一致性。
- `04_foreshadowing_trigger_payoff.md`：伏笔三段式系统。
- `05_opening_diagnosis_reader_retention.md`：第一章诊断表。
- `06_style_scene_description.md`：描写、对白、心理和场景写法。
- `07_story_candidate_scoring.md`：新书候选评分表。
- `08_reader_feedback_quality_gate.md`：真实读者反馈权重。
- `09_sources.md`：资料来源索引。
- `10_public_domain_craft_notes.md`：公版小说理论转化笔记。
- `11_webnovel_retention_system.md`：网文前三章留存系统。
- `12_suspense_plot_engine.md`：悬疑剧情引擎。
- `13_character_psychology_arc.md`：人物心理一致性与弧光。
- `14_scene_description_training.md`：场景描写训练。
- `15_local_model_prompt_playbook.md`：本地模型长篇写作提示词手册。

## Open WebUI 使用方式

1. 创建 Knowledge：`novel_creation_knowledge_v3`。
2. 上传本目录全部 Markdown。
3. 绑定到 8 个本地模型：
   - `novel-master-editor:latest`
   - `novel-architect:latest`
   - `novel-character-architect:latest`
   - `novel-opening-doctor:latest`
   - `novel-planner:latest`
   - `novel-writer:latest`
   - `novel-reviewer:latest`
   - `novel-continuity-auditor:latest`
4. 第一章正式写作前，必须先让 `novel-opening-doctor` 做开篇诊断，再让 `novel-reviewer` 给出唯一返修项。

## 质量门槛

- 第一章前 500 字必须出现主角困境和核心异常。
- 第一章读完必须能回答：主角是谁、出了什么事、为什么不能退出、这本书主要看什么。
- 每章至少推动剧情、人物关系、信息差、伏笔或代价之一。
- 平均评分不低于 4/5，边界合规必须 5/5。
- 如果真实读者反馈是拖沓、云里雾里、看完不知道讲什么，优先重构开篇承诺，不先润色文风。
