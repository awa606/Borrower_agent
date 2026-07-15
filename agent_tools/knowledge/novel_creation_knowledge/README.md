# 小说创作知识库

用途：给 Open WebUI 的小说类 agent 提供统一的长篇创作判断标准。

当前阶段：P1-N-2，先建立“高质量长篇小说”的结构能力，再进入大规模正文、插画、漫画、3D、视频或游戏流程。

## 使用方式

1. 在 Open WebUI Knowledge 中创建知识库：`novel_creation_knowledge`。
2. 上传本目录下所有 Markdown 文件。
3. 将该知识库绑定到这些 agent：
   - `novel-architect`
   - `novel-planner`
   - `novel-reviewer`
   - `novel-continuity-auditor`
4. `novel-writer` 可以绑定，但写正文时只引用“章节规划”和“写作约束”，不要让它直接改动卷级设定。

## 质量优先级

小说质量的优先级从高到低：

1. 主线冲突清楚。
2. 人物动机可信。
3. 因果链闭合。
4. 每章有功能。
5. 悬念和反转有铺垫。
6. 伏笔能回收。
7. 文风稳定。
8. 插画、分镜、衍生资产。

如果结构不成立，不要急着润色正文。
