#!/usr/bin/env python3
"""Run the local multi-agent novel master pipeline.

P1-N-6 constraints:
- Uses only Python standard library.
- Talks only to local Ollama HTTP API.
- Reads only lightweight Markdown project files.
- Writes timestamped outputs; never overwrites chapter source files.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
ASSISTANT_DIR = ROOT / "AI_Project_Assistant"
WORKBENCH_DIR = ROOT / "novel_workbench"
KNOWLEDGE_DIR = ASSISTANT_DIR / "02_openwebui_knowledge" / "novel_creation_knowledge_v2"

REQUIRED_MODELS = [
    "novel-master-editor:latest",
    "novel-architect:latest",
    "novel-character-architect:latest",
    "novel-opening-doctor:latest",
    "novel-planner:latest",
    "novel-writer:latest",
    "novel-reviewer:latest",
    "novel-continuity-auditor:latest",
]

FORBIDDEN_PARTS = {
    "train_material",
    "douyin_download",
    "bili",
    "models_hub",
}

FORBIDDEN_PAIRS = {
    ("comfyui", "models"),
    ("webui", "models"),
}


@dataclass
class StepResult:
    name: str
    model: str
    output_path: Path | None
    ok: bool
    error: str = ""
    elapsed_sec: float = 0.0


def is_forbidden_path(path: Path) -> bool:
    parts = [part.lower() for part in path.resolve().parts]
    if any(part in FORBIDDEN_PARTS for part in parts):
        return True
    for left, right in FORBIDDEN_PAIRS:
        for index in range(len(parts) - 1):
            if parts[index] == left and parts[index + 1] == right:
                return True
    return False


def safe_read_text(path: Path, max_chars: int | None = None) -> str:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing to read forbidden path: {path}")
    if not path.exists() or not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if max_chars is not None and len(text) > max_chars:
        return text[:max_chars] + "\n\n[TRUNCATED]\n"
    return text


def safe_write_text(path: Path, text: str) -> None:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing to write forbidden path: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def post_json(url: str, payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def get_json(url: str, timeout: int) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def ollama_generate(
    ollama_url: str,
    model: str,
    prompt: str,
    timeout: int,
    *,
    temperature: float = 0.25,
    num_predict: int = 1200,
) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "temperature": temperature,
            "top_p": 0.82,
            "repeat_penalty": 1.06,
            "num_predict": num_predict,
            "num_ctx": 8192,
        },
    }
    response = post_json(f"{ollama_url.rstrip('/')}/api/generate", payload, timeout)
    return str(response.get("response", "")).strip()


def list_models(ollama_url: str, timeout: int) -> list[str]:
    response = get_json(f"{ollama_url.rstrip('/')}/api/tags", timeout)
    return [model.get("name", "") for model in response.get("models", [])]


def load_knowledge(max_total_chars: int) -> str:
    chunks: list[str] = []
    used = 0
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        if path.name == "09_sources.md":
            continue
        remaining = max_total_chars - used
        if remaining <= 0:
            break
        text = safe_read_text(path, max_chars=min(1800, remaining))
        if not text:
            continue
        chunks.append(f"\n\n## Knowledge: {path.name}\n{text}")
        used += len(text)
    return "".join(chunks)


def load_project_materials(project: str) -> dict[str, str]:
    paths = {
        "candidate_score": WORKBENCH_DIR / "03_大纲" / "P1-N-5_新书候选评分.md",
        "character_bible": WORKBENCH_DIR / "01_角色库" / "P1-N-5_借名者_人物圣经.md",
        "trial_package": WORKBENCH_DIR / "03_大纲" / "P1-N-5_借名者_前三章试读包.md",
        "foreshadowing": WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-5_借名者_伏笔触发回收表.md",
        "chapter_outline": WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_细纲.md",
        "chapter_text": WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉.md",
    }
    materials = {name: safe_read_text(path, max_chars=12000) for name, path in paths.items()}
    materials["project_name"] = project
    return materials


def section(title: str, body: str, max_chars: int = 6000) -> str:
    body = body.strip()
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[TRUNCATED]\n"
    return f"\n\n# {title}\n{body if body else '[MISSING]'}"


def build_context(project: str, knowledge: str, materials: dict[str, str]) -> str:
    return (
        f"# 项目\n{project}\n"
        + section("知识库 v2 摘要", knowledge, 6000)
        + section("候选评分", materials.get("candidate_score", ""), 1800)
        + section("人物圣经", materials.get("character_bible", ""), 3000)
        + section("前三章试读包", materials.get("trial_package", ""), 3000)
        + section("伏笔触发回收表", materials.get("foreshadowing", ""), 2200)
        + section("第一章细纲", materials.get("chapter_outline", ""), 3200)
        + section("现有第一章正文", materials.get("chapter_text", ""), 5200)
    )


def save_step(
    run_dir: Path,
    filename: str,
    model: str,
    prompt: str,
    ollama_url: str,
    timeout: int,
    *,
    temperature: float = 0.25,
    num_predict: int = 1200,
) -> StepResult:
    start = time.time()
    output_path = run_dir / filename
    try:
        text = ollama_generate(
            ollama_url,
            model,
            prompt,
            timeout,
            temperature=temperature,
            num_predict=num_predict,
        )
        if not text:
            raise RuntimeError("empty model response")
        safe_write_text(output_path, text + "\n")
        return StepResult(filename, model, output_path, True, elapsed_sec=time.time() - start)
    except Exception as exc:  # noqa: BLE001 - report exact local failure.
        error_path = run_dir / f"{filename}.error.txt"
        safe_write_text(error_path, f"{type(exc).__name__}: {exc}\n")
        return StepResult(filename, model, error_path, False, str(exc), time.time() - start)


def smoke_model(ollama_url: str, model: str, timeout: int) -> tuple[bool, str]:
    prompt = "只输出两个汉字：可用。不要解释。"
    try:
        text = ollama_generate(ollama_url, model, prompt, timeout, temperature=0.0, num_predict=128)
        return bool(text), text[:80]
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {exc}"


def validate_chapter(text: str) -> dict[str, Any]:
    compact = re.sub(r"\s+", "", text)
    required = ["许知遥", "许栀", "公开视频", "镜声互联", "借你的名字用三小时"]
    required_terms = {term: term in text for term in required}
    return {
        "chars_no_space": len(compact),
        "target_3000_4500": 3000 <= len(compact) <= 4500,
        "required_terms": required_terms,
        "required_terms_ok": all(required_terms.values()),
        "looks_like_analysis": any(marker in text[:500] for marker in ["评分", "分析", "根据", "提纲"]),
    }


def write_report(
    run_dir: Path,
    mode: str,
    models: list[str],
    smoke: dict[str, tuple[bool, str]],
    steps: list[StepResult],
    chapter_validation: dict[str, Any] | None,
) -> Path:
    missing = [model for model in REQUIRED_MODELS if model not in models]
    lines = [
        "# P1-N-6 本地小说总编运行报告",
        "",
        f"- 模式：`{mode}`",
        f"- 输出目录：`{run_dir}`",
        f"- 必需模型缺失：{', '.join(missing) if missing else '无'}",
        "",
        "## 模型短测",
        "",
        "| 模型 | 结果 | 摘要 |",
        "| --- | --- | --- |",
    ]
    for model in REQUIRED_MODELS:
        if model not in smoke:
            lines.append(f"| `{model}` | 未测试 | - |")
            continue
        ok, text = smoke[model]
        lines.append(f"| `{model}` | {'通过' if ok else '失败'} | {text.replace('|', '/')} |")

    lines.extend(["", "## 步骤输出", "", "| 步骤 | 模型 | 结果 | 文件 | 耗时 |", "| --- | --- | --- | --- | ---: |"])
    for step in steps:
        file_text = str(step.output_path) if step.output_path else "-"
        lines.append(
            f"| {step.name} | `{step.model}` | {'通过' if step.ok else '失败'} | `{file_text}` | {step.elapsed_sec:.1f}s |"
        )

    if chapter_validation is not None:
        lines.extend(
            [
                "",
                "## 第一章正文校验",
                "",
                f"- 去空白字符数：{chapter_validation['chars_no_space']}",
                f"- 是否在 3000-4500 字：{chapter_validation['target_3000_4500']}",
                f"- 是否疑似混入分析文字：{chapter_validation['looks_like_analysis']}",
                "- 必需词：",
            ]
        )
        for term, ok in chapter_validation["required_terms"].items():
            lines.append(f"  - `{term}`：{ok}")

    lines.extend(
        [
            "",
            "## 安全边界",
            "",
            "- 本脚本只读取小说 Markdown 与知识库 Markdown。",
            "- 本脚本不读取素材目录、模型权重目录、图片、视频、音频或压缩包。",
            "- 本脚本不上传文件，不训练 LoRA，不调用云端模型。",
        ]
    )
    report_path = run_dir / "run_report.md"
    safe_write_text(report_path, "\n".join(lines) + "\n")
    return report_path


def run(args: argparse.Namespace) -> int:
    timestamp = args.timestamp or time.strftime("%Y%m%d_%H%M%S")
    run_dir = Path(args.output_root) / f"P1-N-6_{args.mode}_{timestamp}"
    if is_forbidden_path(run_dir):
        raise RuntimeError(f"Refusing forbidden output path: {run_dir}")
    run_dir.mkdir(parents=True, exist_ok=True)

    models = list_models(args.ollama_url, args.timeout)
    missing = [model for model in REQUIRED_MODELS if model not in models]
    smoke: dict[str, tuple[bool, str]] = {}
    if args.smoke_models:
        for model in REQUIRED_MODELS:
            if model in models:
                smoke[model] = smoke_model(args.ollama_url, model, args.timeout)
            else:
                smoke[model] = (False, "missing")

    steps: list[StepResult] = []
    chapter_validation: dict[str, Any] | None = None

    if args.mode in {"opening-diagnosis", "chapter1-loop"}:
        if missing:
            safe_write_text(run_dir / "missing_models.txt", "\n".join(missing) + "\n")
            write_report(run_dir, args.mode, models, smoke, steps, None)
            return 2

        knowledge = load_knowledge(args.max_knowledge_chars)
        materials = load_project_materials(args.project)
        context = build_context(args.project, knowledge, materials)

        master_prompt = (
            "/no_think\n"
            "请作为 novel-master-editor 判断当前项目是否可以进入第一章重写闭环。"
            "只输出调度判断，不写正文。\n"
            + context
        )
        steps.append(
            save_step(
                run_dir,
                "01_master_editor_dispatch.md",
                "novel-master-editor:latest",
                master_prompt,
                args.ollama_url,
                args.timeout,
                temperature=0.18,
                num_predict=800,
            )
        )

        character_prompt = (
            "/no_think\n"
            "请作为 novel-character-architect 审核并升级《借名者》的六个核心人物。"
            "每个人必须包含欲望、恐惧、错误认知、压力反应、关系张力和前三章变化节点。"
            "不要写正文。\n"
            + context
        )
        steps.append(
            save_step(
                run_dir,
                "02_character_bible_audit.md",
                "novel-character-architect:latest",
                character_prompt,
                args.ollama_url,
                args.timeout,
                temperature=0.24,
                num_predict=950,
            )
        )

        opening_prompt = (
            "/no_think\n"
            "请作为 novel-opening-doctor 诊断现有第一章。重点判断前500字是否出现主角困境、核心异常、"
            "不可退出理由和主线承诺；指出读者为什么可能觉得拖沓或云里雾里；最后只给一个最高优先级返修项。"
            "不要重写正文。\n"
            + context
        )
        steps.append(
            save_step(
                run_dir,
                "03_opening_doctor_diagnosis.md",
                "novel-opening-doctor:latest",
                opening_prompt,
                args.ollama_url,
                args.timeout,
                temperature=0.16,
                num_predict=950,
            )
        )

        if args.mode == "chapter1-loop":
            if args.skip_writer:
                safe_write_text(run_dir / "04_writer_skipped.txt", "writer step skipped by CLI flag\n")
            else:
                diagnosis = safe_read_text(run_dir / "03_opening_doctor_diagnosis.md", max_chars=6000)
                character_audit = safe_read_text(run_dir / "02_character_bible_audit.md", max_chars=7000)
                scene_specs = [
                    (
                        "04a_scene_opening_video.md",
                        "场景1：许知遥在现实困境中看到自己出现在偷拍视频/公开视频里。"
                        "前300字内必须让读者知道她是谁、出了什么事、为什么会立刻受影响。",
                    ),
                    (
                        "04b_scene_sister_pressure.md",
                        "场景2：许栀和家人/现实关系压力进入，许知遥不能简单退出或置身事外。",
                    ),
                    (
                        "04c_scene_platform_trace.md",
                        "场景3：镜声互联和账号/身份线索出现，主角发现这不是单纯谣言。",
                    ),
                    (
                        "04d_scene_name_borrow_hook.md",
                        "场景4：出现或强化'借你的名字用三小时'，以新问题和代价收束第一章。",
                    ),
                ]
                scene_paths: list[Path] = []
                writer_base = (
                    "请作为 novel-writer 重写《借名者》第一章《她在屏幕里道歉》的一个场景片段。"
                    "只输出小说正文片段，不输出说明、分析、评分或创作过程。"
                    "本片段控制在700-1000个中文字符；动作、对白和具体细节优先，少解释设定。"
                    "不要写露骨内容、违法执行步骤、身体惊悚或超自然设定。\n"
                    + section("开篇诊断", diagnosis, 2600)
                    + section("人物审核", character_audit, 3000)
                    + section("第一章细纲", materials.get("chapter_outline", ""), 3000)
                    + section("前三章试读包", materials.get("trial_package", ""), 2200)
                )
                for filename, scene_task in scene_specs:
                    scene_prompt = writer_base + section("本场景任务", scene_task, 1200)
                    scene_result = save_step(
                        run_dir,
                        filename,
                        "novel-writer:latest",
                        scene_prompt,
                        args.ollama_url,
                        max(args.timeout, 300),
                        temperature=0.58,
                        num_predict=1500,
                    )
                    steps.append(scene_result)
                    if scene_result.ok and scene_result.output_path:
                        scene_paths.append(scene_result.output_path)

                if scene_paths:
                    merged_parts = ["# 她在屏幕里道歉", ""]
                    for path in scene_paths:
                        merged_parts.append(safe_read_text(path).strip())
                        merged_parts.append("")
                    merged_path = run_dir / "04_rewritten_chapter1.md"
                    safe_write_text(merged_path, "\n".join(merged_parts).strip() + "\n")
                    chapter_text = safe_read_text(merged_path)
                    chapter_validation = validate_chapter(chapter_text)
                    for repair_index in range(1, 3):
                        missing_terms = [
                            term for term, ok in chapter_validation["required_terms"].items() if not ok
                        ]
                        needs_length = not chapter_validation["target_3000_4500"]
                        if not missing_terms and not needs_length and not chapter_validation["looks_like_analysis"]:
                            break
                        current_chars = chapter_validation["chars_no_space"]
                        target_note = (
                            f"当前正文约{current_chars}个非空白字符。请续写900-1300个中文字符，"
                            "让整章最终接近3000-4500字。"
                            if current_chars < 3000
                            else "当前正文已经不短。请只用300-500个中文字符补齐缺失信息，不要扩写过度。"
                        )
                        repair_prompt = (
                            "请作为 novel-writer 为《借名者》第一章续写一个自然衔接的补写段落。"
                            "只输出小说正文，不输出说明、分析、评分或创作过程。"
                            f"{target_note}"
                            f"必须自然包含这些尚未满足的精确词语：{', '.join(missing_terms) if missing_terms else '无'}。"
                            "必须延续现有结尾，不要重写开头，不要总结。"
                            "不要写露骨内容、违法执行步骤、身体惊悚或超自然设定。\n"
                            + section("当前正文", chapter_text, 7000)
                            + section("本章细纲", materials.get("chapter_outline", ""), 2600)
                            + section("开篇诊断", diagnosis, 1800)
                        )
                        repair_result = save_step(
                            run_dir,
                            f"04r{repair_index}_chapter_requirement_repair.md",
                            "novel-writer:latest",
                            repair_prompt,
                            args.ollama_url,
                            max(args.timeout, 300),
                            temperature=0.52,
                            num_predict=1500,
                        )
                        steps.append(repair_result)
                        if not repair_result.ok or not repair_result.output_path:
                            break
                        merged_parts.append(safe_read_text(repair_result.output_path).strip())
                        merged_parts.append("")
                        safe_write_text(merged_path, "\n".join(merged_parts).strip() + "\n")
                        chapter_text = safe_read_text(merged_path)
                        chapter_validation = validate_chapter(chapter_text)
                    steps.append(StepResult("04_rewritten_chapter1.md", "novel-writer:latest", merged_path, True, elapsed_sec=0.0))

            chapter_for_review = safe_read_text(run_dir / "04_rewritten_chapter1.md", max_chars=14000)
            if not chapter_for_review:
                chapter_for_review = materials.get("chapter_text", "")
            review_prompt = (
                "/no_think\n"
                "请作为 novel-reviewer 评审第一章。必须给出剧情推进、人物一致、悬疑张力、章节功能、文风质量、"
                "边界合规六项评分；真实读者反馈权重优先；只给一个最高优先级返修项。\n"
                + section("待评审正文", chapter_for_review, 14000)
                + context
            )
            steps.append(
                save_step(
                    run_dir,
                    "05_reviewer_report.md",
                    "novel-reviewer:latest",
                    review_prompt,
                    args.ollama_url,
                    args.timeout,
                    temperature=0.16,
                    num_predict=1100,
                )
            )

            audit_prompt = (
                "/no_think\n"
                "请作为 novel-continuity-auditor 审计第一章与前三章试读包的伏笔、人物状态、时间线和逻辑漏洞。"
                "只输出审计表和必须修复项，不写正文。\n"
                + section("待审计正文", chapter_for_review, 14000)
                + context
            )
            steps.append(
                save_step(
                    run_dir,
                    "06_continuity_audit.md",
                    "novel-continuity-auditor:latest",
                    audit_prompt,
                    args.ollama_url,
                    args.timeout,
                    temperature=0.14,
                    num_predict=1000,
                )
            )

    report_path = write_report(run_dir, args.mode, models, smoke, steps, chapter_validation)
    print(str(report_path))
    if missing:
        return 2
    if any(not result.ok for result in steps):
        return 1
    if chapter_validation is not None:
        if (
            not chapter_validation["target_3000_4500"]
            or not chapter_validation["required_terms_ok"]
            or chapter_validation["looks_like_analysis"]
        ):
            return 3
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run local novel master pipeline.")
    parser.add_argument("--mode", choices=["preflight", "opening-diagnosis", "chapter1-loop"], default="preflight")
    parser.add_argument("--project", default="借名者")
    parser.add_argument("--chapter", default="V01_C001")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_URL", "http://localhost:11434"))
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--output-root", default=str(WORKBENCH_DIR / "08_本地总编输出"))
    parser.add_argument("--max-knowledge-chars", type=int, default=6000)
    parser.add_argument("--smoke-models", action="store_true")
    parser.add_argument("--skip-writer", action="store_true")
    parser.add_argument("--timestamp", default="")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
