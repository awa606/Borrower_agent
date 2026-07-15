#!/usr/bin/env python3
"""P1-N-8: rewrite the opening chapter of 《借名者》 with local novel agents.

The script reads only lightweight Markdown files from the novel workbench and
the local v3 knowledge pack. It calls local Ollama models and writes timestamped
outputs without overwriting the old chapter.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
ASSISTANT_DIR = ROOT / "AI_Project_Assistant"
WORKBENCH_DIR = ROOT / "novel_workbench"
KNOWLEDGE_DIR = ASSISTANT_DIR / "02_openwebui_knowledge" / "novel_creation_knowledge_v3"

FORBIDDEN_PARTS = {"train_material", "douyin_download", "bili", "models_hub"}
FORBIDDEN_PAIRS = {("comfyui", "models"), ("webui", "models")}

REQUIRED_TERMS = ["许知遥", "许栀", "公开视频", "镜声互联", "借你的名字用三小时"]


@dataclass
class Step:
    name: str
    model: str
    path: Path
    ok: bool
    elapsed: float
    note: str = ""


def is_forbidden_path(path: Path) -> bool:
    parts = [part.lower() for part in path.resolve().parts]
    if any(part in FORBIDDEN_PARTS for part in parts):
        return True
    for left, right in FORBIDDEN_PAIRS:
        for idx in range(len(parts) - 1):
            if parts[idx] == left and parts[idx + 1] == right:
                return True
    return False


def read_text(path: Path, max_chars: int | None = None) -> str:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing forbidden read path: {path}")
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if max_chars and len(text) > max_chars:
        return text[:max_chars] + "\n\n[TRUNCATED]\n"
    return text


def write_text(path: Path, text: str) -> None:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing forbidden write path: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def post_json(url: str, payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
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
    temperature: float,
    num_predict: int,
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
            "num_ctx": 8192,
            "num_predict": num_predict,
        },
    }
    response = post_json(f"{ollama_url.rstrip('/')}/api/generate", payload, timeout)
    return str(response.get("response", "")).strip()


def section(title: str, body: str, max_chars: int) -> str:
    body = (body or "").strip()
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[TRUNCATED]\n"
    return f"\n\n# {title}\n{body if body else '[MISSING]'}"


def load_knowledge() -> str:
    names = [
        "05_opening_diagnosis_reader_retention.md",
        "11_webnovel_retention_system.md",
        "12_suspense_plot_engine.md",
        "13_character_psychology_arc.md",
        "14_scene_description_training.md",
        "15_local_model_prompt_playbook.md",
    ]
    chunks: list[str] = []
    for name in names:
        chunks.append(section(f"Knowledge {name}", read_text(KNOWLEDGE_DIR / name, 1800), 1800))
    return "\n".join(chunks)


def load_materials() -> dict[str, str]:
    paths = {
        "candidate_score": WORKBENCH_DIR / "03_大纲" / "P1-N-5_新书候选评分.md",
        "trial_package": WORKBENCH_DIR / "03_大纲" / "P1-N-5_借名者_前三章试读包.md",
        "character_bible": WORKBENCH_DIR / "01_角色库" / "P1-N-5_借名者_人物圣经.md",
        "foreshadow": WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-5_借名者_伏笔触发回收表.md",
        "outline": WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_细纲.md",
        "old_chapter": WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉.md",
    }
    return {
        "candidate_score": read_text(paths["candidate_score"], 3500),
        "trial_package": read_text(paths["trial_package"], 3200),
        "character_bible": read_text(paths["character_bible"], 4200),
        "foreshadow": read_text(paths["foreshadow"], 2600),
        "outline": read_text(paths["outline"], 4200),
        "old_chapter": read_text(paths["old_chapter"], 9000),
    }


def compact_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def first_n_nonspace(text: str, n: int) -> str:
    compact = re.sub(r"\s+", "", text)
    return compact[:n]


def validate_chapter(text: str) -> dict[str, Any]:
    first_500 = first_n_nonspace(text, 500)
    terms = {term: term in text for term in REQUIRED_TERMS}
    return {
        "chars_no_space": compact_len(text),
        "target_3000_4500": 3000 <= compact_len(text) <= 4500,
        "required_terms": terms,
        "required_terms_ok": all(terms.values()),
        "first_500_has_protagonist": "许知遥" in first_500,
        "first_500_has_core_abnormal": ("公开视频" in first_500) or ("视频" in first_500 and "许知遥" in first_500),
        "looks_like_analysis": any(marker in text[:700] for marker in ["评分", "分析", "根据", "提纲", "本轮"]),
    }


def save_generation(
    run_dir: Path,
    filename: str,
    model: str,
    prompt: str,
    ollama_url: str,
    timeout: int,
    *,
    temperature: float,
    num_predict: int,
) -> tuple[Step, str]:
    start = time.time()
    path = run_dir / filename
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
            raise RuntimeError("empty model output")
        write_text(path, text)
        return Step(filename, model, path, True, time.time() - start), text
    except Exception as exc:  # noqa: BLE001
        error_path = run_dir / f"{filename}.error.txt"
        write_text(error_path, f"{type(exc).__name__}: {exc}")
        return Step(filename, model, error_path, False, time.time() - start, str(exc)), ""


def build_context(knowledge: str, materials: dict[str, str]) -> str:
    return (
        section("v3 知识库", knowledge, 9000)
        + section("新书候选评分", materials["candidate_score"], 3000)
        + section("人物圣经旧版", materials["character_bible"], 3800)
        + section("前三章试读包", materials["trial_package"], 3000)
        + section("伏笔触发回收表", materials["foreshadow"], 2400)
        + section("旧第一章细纲", materials["outline"], 3800)
        + section("旧第一章正文", materials["old_chapter"], 8000)
    )


def write_summary_report(
    report_path: Path,
    run_dir: Path,
    steps: list[Step],
    validation: dict[str, Any],
    final_chapter_path: Path,
    outline_path: Path,
    review_path: Path,
    execution_mode: str,
) -> None:
    lines = [
        "# P1-N-8 《借名者》第一章重构闭环报告",
        "",
        f"- 生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 执行模式：{execution_mode}",
        f"- 输出目录：`{run_dir}`",
        f"- 新细纲：`{outline_path}`",
        f"- 新正文：`{final_chapter_path}`",
        f"- 评审与审计：`{review_path}`",
        "",
        "## 步骤",
        "",
        "| 步骤 | 模型 | 结果 | 文件 | 耗时 |",
        "| --- | --- | --- | --- | ---: |",
    ]
    for step in steps:
        lines.append(
            f"| {step.name} | `{step.model}` | {'PASS' if step.ok else 'FAIL'} | `{step.path}` | {step.elapsed:.1f}s |"
        )

    lines.extend(
        [
            "",
            "## 正文验收",
            "",
            f"- 去空白字符数：{validation['chars_no_space']}",
            f"- 3000-4500 字：{validation['target_3000_4500']}",
            f"- 前 500 字有主角许知遥：{validation['first_500_has_protagonist']}",
            f"- 前 500 字有核心异常：{validation['first_500_has_core_abnormal']}",
            f"- 疑似混入分析文字：{validation['looks_like_analysis']}",
            "- 必需词：",
        ]
    )
    for term, ok in validation["required_terms"].items():
        lines.append(f"  - `{term}`：{ok}")

    lines.extend(
        [
            "",
            "## 安全边界",
            "",
            "- 未读取素材目录、模型权重目录、图片、视频、音频或压缩包。",
            "- 未处理小羊资产、ComfyUI、插画或漫画。",
            "- 未写入密码、token、Bearer/JWT。",
            "- 未覆盖旧正文。",
        ]
    )
    write_text(report_path, "\n".join(lines))


def run(args: argparse.Namespace) -> int:
    get_json(f"{args.ollama_url.rstrip('/')}/api/tags", 20)
    timestamp = args.timestamp or time.strftime("%Y%m%d_%H%M%S")
    run_dir = WORKBENCH_DIR / "08_本地总编输出" / f"P1-N-8_opening_rewrite_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    knowledge = load_knowledge()
    materials = load_materials()
    context = build_context(knowledge, materials)
    steps: list[Step] = []

    master_prompt = (
        "请作为 novel-master-editor，基于 v3 知识库判断《借名者》第一章是否可进入重构闭环。"
        "不要写正文。输出当前判断、最大风险、下一步 agent 调用顺序、通过标准。\n"
        + context
    )
    step, master = save_generation(
        run_dir,
        "01_master_editor_dispatch.md",
        "novel-master-editor:latest",
        master_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.18,
        num_predict=1200,
    )
    steps.append(step)

    opening_prompt = (
        "请作为 novel-opening-doctor 诊断旧版《借名者》第一章。重点检查前500字是否建立主角困境、"
        "核心异常、不可退出理由、主线承诺；指出最大留存风险；只给一个最高优先级返修项。不要重写正文。\n"
        + context
    )
    step, opening = save_generation(
        run_dir,
        "02_opening_doctor_diagnosis.md",
        "novel-opening-doctor:latest",
        opening_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.16,
        num_predict=1500,
    )
    steps.append(step)

    character_prompt = (
        "请作为 novel-character-architect 校准《借名者》第一章核心人物。必须覆盖许知遥、许栀、"
        "公开视频发布者/借名者、镜声互联相关误导角色。每人给欲望、恐惧、错误认知、压力反应、关系张力、变化节点。"
        "不要写正文。\n"
        + context
    )
    step, character = save_generation(
        run_dir,
        "03_character_architect_calibration.md",
        "novel-character-architect:latest",
        character_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.22,
        num_predict=1800,
    )
    steps.append(step)

    planner_prompt = (
        "请作为 novel-planner 重写《借名者》第一章细纲。目标：3000-4500字，分4个场景；"
        "前500字必须出现许知遥的现实困境和核心异常；必须自然包含许栀、公开视频、镜声互联、借你的名字用三小时；"
        "世界观名词让位于人物选择和现实代价；不解释全部真相。不要写正文。\n"
        + section("总编调度", master, 2400)
        + section("开篇诊断", opening, 3000)
        + section("人物校准", character, 3600)
        + context
    )
    step, outline = save_generation(
        run_dir,
        "04_rewritten_outline.md",
        "novel-planner:latest",
        planner_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.2,
        num_predict=1900,
    )
    steps.append(step)

    scene_tasks = [
        (
            "05a_scene1_public_video.md",
            "场景1：前500字。许知遥在给妹妹许栀办理/准备关键事务时，公共屏幕或手机同时出现以她名义发布的公开视频。必须立刻让读者知道她是谁、出了什么事、现实后果是什么。",
        ),
        (
            "05b_scene2_sister_pressure.md",
            "场景2：许栀受到牵连，审核/家庭/现实关系压力逼迫许知遥不能退出。重点写对白、动作和许知遥压力下的选择。",
        ),
        (
            "05c_scene3_platform_trace.md",
            "场景3：镜声互联出现，线索显示这不是误会。许知遥做出第一步主动追查，但不能解决真相。",
        ),
        (
            "05d_scene4_name_borrow_hook.md",
            "场景4：结尾钩子。出现“借你的名字用三小时”，让读者明白身份被借用有代价和追查方向，留下下一章问题。",
        ),
    ]
    scene_texts: list[str] = []
    writer_base = (
        "请作为 novel-writer 写《借名者》第一章《她在屏幕里道歉》的一个场景。"
        "只输出小说正文片段，不要解释、不要评分、不要写创作过程。"
        "片段目标900-1200个中文字符，动作、对白、现实压力优先，少解释设定。"
        "不写露骨内容、违法执行步骤、身体惊悚或超自然设定。\n"
        + section("重构细纲", outline, 3600)
        + section("人物校准", character, 2800)
        + section("开篇诊断", opening, 2200)
        + section("前三章试读包", materials["trial_package"], 2200)
    )
    for filename, task in scene_tasks:
        prompt = writer_base + section("本场景任务", task, 1200)
        step, scene = save_generation(
            run_dir,
            filename,
            "novel-writer:latest",
            prompt,
            args.ollama_url,
            max(args.timeout, 420),
            temperature=0.56,
            num_predict=2200,
        )
        steps.append(step)
        if scene:
            scene_texts.append(scene)

    chapter = "# 她在屏幕里道歉\n\n" + "\n\n".join(text.strip() for text in scene_texts if text.strip())
    validation = validate_chapter(chapter)

    for repair_index in range(1, 2):
        if (
            validation["target_3000_4500"]
            and validation["required_terms_ok"]
            and validation["first_500_has_protagonist"]
            and validation["first_500_has_core_abnormal"]
            and not validation["looks_like_analysis"]
        ):
            break
        missing = [term for term, ok in validation["required_terms"].items() if not ok]
        repair_prompt = (
            "请作为 novel-writer 只输出一个自然衔接的正文补写段落，不要解释。"
            f"当前整章去空白长度约{validation['chars_no_space']}字。"
            "如果少于3000字，请补写800-1200字；如果缺少必需词，请自然补入。"
            f"必须补齐的精确词：{', '.join(missing) if missing else '无'}。"
            "继续保持身份被借用、公开视频、许栀压力、镜声互联线索，不解释全部真相。\n"
            + section("当前正文", chapter, 7000)
            + section("重构细纲", outline, 3000)
        )
        step, repair = save_generation(
            run_dir,
            f"05r{repair_index}_requirement_repair.md",
            "novel-writer:latest",
            repair_prompt,
            args.ollama_url,
            max(args.timeout, 360),
            temperature=0.5,
            num_predict=1800,
        )
        steps.append(step)
        if repair:
            chapter = chapter.rstrip() + "\n\n" + repair.strip()
            validation = validate_chapter(chapter)

    final_chapter_path = WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3.md"
    outline_path = WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_细纲.md"
    write_text(final_chapter_path, chapter)
    write_text(outline_path, outline)
    write_text(run_dir / "06_final_chapter.md", chapter)

    review_prompt = (
        "请作为 novel-reviewer 按 v3 知识库评审《借名者》第一章重构稿。必须评分：剧情推进、人物一致、"
        "悬疑张力、章节功能、文风质量、边界合规。真实读者反馈权重优先。只给一个最高优先级返修项。\n"
        + section("待评审正文", chapter, 9000)
        + section("重构细纲", outline, 3200)
        + section("v3 知识库", knowledge, 6000)
    )
    step, review = save_generation(
        run_dir,
        "07_reviewer_report.md",
        "novel-reviewer:latest",
        review_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.16,
        num_predict=1800,
    )
    steps.append(step)

    audit_prompt = (
        "请作为 novel-continuity-auditor 审计《借名者》第一章重构稿。检查伏笔铺设-触发-回收、"
        "人物状态、时间线、逻辑漏洞和下一章风险。不要写正文。\n"
        + section("待审计正文", chapter, 9000)
        + section("伏笔表", materials["foreshadow"], 2500)
        + section("前三章试读包", materials["trial_package"], 2600)
    )
    step, audit = save_generation(
        run_dir,
        "08_continuity_audit.md",
        "novel-continuity-auditor:latest",
        audit_prompt,
        args.ollama_url,
        args.timeout,
        temperature=0.14,
        num_predict=1500,
    )
    steps.append(step)

    review_path = WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章重构评审.md"
    write_text(
        review_path,
        "# P1-N-8 《借名者》第一章重构评审\n\n"
        + section("Reviewer", review, 10000)
        + section("Continuity Auditor", audit, 8000)
        + section("Mechanical Validation", json.dumps(validation, ensure_ascii=False, indent=2), 4000),
    )

    report_path = ASSISTANT_DIR / "07_test_reports" / "P1-N-8_opening_rewrite_2026-07-15.md"
    write_summary_report(
        report_path,
        run_dir,
        steps,
        validation,
        final_chapter_path,
        outline_path,
        review_path,
        "local_ollama_with_v3_knowledge_context",
    )

    print(f"REPORT_PATH={report_path}")
    print(f"FINAL_CHAPTER_PATH={final_chapter_path}")
    print(f"OUTLINE_PATH={outline_path}")
    print(f"REVIEW_PATH={review_path}")
    print(f"CHARS_NO_SPACE={validation['chars_no_space']}")
    print(f"TARGET_3000_4500={validation['target_3000_4500']}")
    print(f"REQUIRED_TERMS_OK={validation['required_terms_ok']}")
    print(f"FIRST_500_OK={validation['first_500_has_protagonist'] and validation['first_500_has_core_abnormal']}")
    if any(not step.ok for step in steps):
        return 1
    if not (
        validation["target_3000_4500"]
        and validation["required_terms_ok"]
        and validation["first_500_has_protagonist"]
        and validation["first_500_has_core_abnormal"]
        and not validation["looks_like_analysis"]
    ):
        return 2
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P1-N-8 opening rewrite.")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_URL", "http://localhost:11434"))
    parser.add_argument("--timeout", type=int, default=360)
    parser.add_argument("--timestamp", default="")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    return run(parse_args(argv or sys.argv[1:]))


if __name__ == "__main__":
    raise SystemExit(main())
