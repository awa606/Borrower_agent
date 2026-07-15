# 小说创作知识库 v2

用途：让本地小说 agent 从“结构合格”升级到“读者愿意继续读”。v2 不覆盖旧知识库；旧版用于长篇结构检查，v2 增加网文开篇留存、获奖/口碑作品技法索引、人物心理一致性和真实读者反馈权重。

## 当前问题

《静默编号》第一章通过了结构评分，但真实读者反馈是：开篇拖沓、世界观和主题展示不清、读完不知道文章要讲什么。这说明旧评分表过度奖励“结构齐全”，没有足够惩罚“读者承诺不清”和“信息密度错误”。

## v2 质量优先级

1. 前 500 字让读者知道主角困境、核心异常和继续阅读的理由。
2. 第一章读完能回答：主角是谁、出了什么事、为什么不能退出、这本书主要看什么。
3. 人物不是标签集合，而是有欲望、恐惧、错误认知、稳定行为模式和事件后变化。
4. 伏笔不是“以后会回收”的备注，而是 `铺设-触发-回收` 的因果链。
5. 参考获奖/口碑作品只学习技法，不复制原文。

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

## 使用方式

1. 上传本目录全部 Markdown 到 Open WebUI Knowledge：`novel_creation_knowledge_v2`。
2. 绑定到 `novel-architect`、`novel-planner`、`novel-reviewer`、`novel-opening-doctor`、`novel-character-architect`。
3. 新书重启时先生成候选和人物圣经，再写第一章。

