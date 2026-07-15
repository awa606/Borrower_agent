\# AGENTS.md



\## 项目目标



本项目用于在 D:\\sd.webui 下搭建本地 AIGC 角色资产库、ComfyUI 工作流和本地模型协作系统。



\## 当前阶段



P1-D-2：Roo Code 连接 Ollama，让本地模型读取和处理本地项目文件。



\## 当前任务



1\. Roo Code 连接 Ollama。

2\. Roo Code 只读理解 D:\\sd.webui 项目结构。

3\. 后续只允许小范围修改项目脚本和文档。

4\. 不处理大素材目录。

5\. 不处理模型权重目录。

6\. 不批量解压。

7\. 不训练 LoRA。



\## 硬性规则



1\. 不删除原始素材。

2\. 不移动原始素材。

3\. 不重命名原始素材。

4\. 不覆盖已有重要文件。

5\. 修改脚本前先说明计划。

6\. 每次只改一个明确模块。

7\. 不读取 train\_material、douyin\_download、Bili 等素材目录。

8\. 不读取 ComfyUI/models、webui/models、models\_hub 等模型目录。

9\. 不读取图片、视频、音频、压缩包、模型权重文件。

10\. 不上传任何图片、视频、模型、训练素材。

11\. 不在训练集未确认前训练 LoRA。

12\. 如需修改文件，必须先列出将修改的文件和原因。



\## 核心路径



\- 项目根目录：D:\\sd.webui

\- 本地 AI 控制中心：D:\\sd.webui\\AI\_Project\_Assistant

\- ComfyUI：D:\\sd.webui\\ComfyUI

\- 旧漫画项目：D:\\sd.webui\\comic\_project

\- 工作流资料：D:\\sd.webui\\comfyui\_workflow

\- 素材目录：D:\\sd.webui\\train\_material

\- 抖音素材：D:\\sd.webui\\douyin\_download

\- Bili素材：D:\\sd.webui\\Bili



\## 推荐工作方式



1\. Ask 模式：只读解释。

2\. Architect 模式：规划和写 Markdown。

3\. Code 模式：小范围改代码。

4\. Debug 模式：排查脚本报错。

