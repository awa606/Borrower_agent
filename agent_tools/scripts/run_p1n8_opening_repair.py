#!/usr/bin/env python3
"""P1-N-8 repair pass: fix the single highest-priority reviewer item."""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
ASSISTANT_DIR = ROOT / "AI_Project_Assistant"
WORKBENCH_DIR = ROOT / "novel_workbench"
KNOWLEDGE_DIR = ASSISTANT_DIR / "02_openwebui_knowledge" / "novel_creation_knowledge_v3"
OLLAMA_URL = "http://localhost:11434"

FORBIDDEN_PARTS = {"train_material", "douyin_download", "bili", "models_hub"}
FORBIDDEN_PAIRS = {("comfyui", "models"), ("webui", "models")}
REQUIRED_TERMS = ["许知遥", "许栀", "公开视频", "镜声互联", "借你的名字用三小时"]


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
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def ollama(model: str, prompt: str, *, temperature: float, num_predict: int, timeout: int = 420) -> str:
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
    return str(post_json(f"{OLLAMA_URL}/api/generate", payload, timeout).get("response", "")).strip()


def section(title: str, body: str, max_chars: int) -> str:
    body = body.strip()
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[TRUNCATED]\n"
    return f"\n\n# {title}\n{body if body else '[MISSING]'}"


def compact_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def validate(text: str) -> dict[str, Any]:
    first_500 = re.sub(r"\s+", "", text)[:500]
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


def main() -> int:
    old_chapter_path = WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3.md"
    rev1_path = WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md"
    outline_path = WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_细纲.md"
    review_path = WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章重构评审.md"
    final_review_path = WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章重构评审_rev1.md"
    report_path = ASSISTANT_DIR / "07_test_reports" / "P1-N-8_opening_rewrite_rev1_2026-07-15.md"
    run_dir = WORKBENCH_DIR / "08_本地总编输出" / f"P1-N-8_opening_repair_{time.strftime('%Y%m%d_%H%M%S')}"
    run_dir.mkdir(parents=True, exist_ok=True)

    chapter = read_text(old_chapter_path, 9000)
    outline = read_text(outline_path, 4000)
    review = read_text(review_path, 8000)
    knowledge = "\n".join(
        read_text(KNOWLEDGE_DIR / name, 1800)
        for name in [
            "11_webnovel_retention_system.md",
            "12_suspense_plot_engine.md",
            "14_scene_description_training.md",
        ]
    )

    prompt = (
        "请作为 novel-writer 对《借名者》第一章做一次最小返修。"
        "只修 reviewer 指出的唯一问题：明确不可退出理由和主线核心异常。"
        "输出完整第一章正文，不要解释、不要评分、不要创作过程。"
        "保持3000-4500字；保留已有效的公开视频、旧照片、许栀压力、镜声互联线索、短信钩子。"
        "必须在前500字内让读者明白：许知遥不能撤回/退出，因为许栀的审核、住处/治疗/学业机会会被视频影响；"
        "并让读者明白主线是名字、声音、身份被借用后的追查和现实代价。"
        "不解释全部真相，不写露骨内容、违法执行步骤、身体惊悚或超自然设定。\n"
        + section("当前正文", chapter, 7000)
        + section("重构细纲", outline, 3200)
        + section("Reviewer 问题", review, 5000)
        + section("v3 知识规则", knowledge, 5000)
    )
    fixed = ollama("novel-writer:latest", prompt, temperature=0.46, num_predict=5200)
    if not fixed:
        raise RuntimeError("empty repair output")
    write_text(run_dir / "01_repaired_chapter.md", fixed)

    fixed_validation = validate(fixed)
    for addendum_index in range(1, 4):
        if fixed_validation["target_3000_4500"] and fixed_validation["required_terms_ok"]:
            break
        missing_terms = [term for term, ok in fixed_validation["required_terms"].items() if not ok]
        if fixed_validation["chars_no_space"] >= 4500 and not missing_terms:
            break
        repair_prompt = (
            "请只输出一个自然衔接的正文补写段落，不要解释。"
            f"当前长度{fixed_validation['chars_no_space']}，必需词状态：{json.dumps(fixed_validation['required_terms'], ensure_ascii=False)}。"
            "如果当前少于3000字，补写500-800个中文字符，重点补强不可退出理由、许栀的现实代价、镜声互联线索。"
            f"如果有缺失词，只自然补入这些词：{', '.join(missing_terms) if missing_terms else '无'}。"
            "保持悬疑，不解释真相。\n"
            + section("当前正文", fixed, 7500)
        )
        addendum = ollama("novel-writer:latest", repair_prompt, temperature=0.42, num_predict=1600)
        fixed = fixed.rstrip() + "\n\n" + addendum.strip()
        write_text(run_dir / f"02_requirement_addendum_{addendum_index}.md", addendum)
        fixed_validation = validate(fixed)

    write_text(rev1_path, fixed)
    write_text(run_dir / "03_final_rev1.md", fixed)

    review_prompt = (
        "请作为 novel-reviewer 复评《借名者》第一章 rev1。必须按六项评分，判断是否通过。"
        "重点检查不可退出理由和主线核心异常是否已经清楚。只给一个最高优先级后续建议。\n"
        + section("rev1 正文", fixed, 9000)
        + section("v3 知识规则", knowledge, 5000)
    )
    reviewer = ollama("novel-reviewer:latest", review_prompt, temperature=0.14, num_predict=1800)
    write_text(run_dir / "04_reviewer_rev1.md", reviewer)

    audit_prompt = (
        "请作为 novel-continuity-auditor 复审 rev1 的伏笔、人物状态、时间线和下一章风险。不要写正文。\n"
        + section("rev1 正文", fixed, 9000)
    )
    audit = ollama("novel-continuity-auditor:latest", audit_prompt, temperature=0.12, num_predict=1300)
    write_text(run_dir / "05_audit_rev1.md", audit)

    write_text(
        final_review_path,
        "# P1-N-8 《借名者》第一章重构评审 rev1\n\n"
        + section("Reviewer Rev1", reviewer, 9000)
        + section("Continuity Auditor Rev1", audit, 7000)
        + section("Mechanical Validation", json.dumps(fixed_validation, ensure_ascii=False, indent=2), 4000),
    )

    report = [
        "# P1-N-8 第一章重构返修报告 rev1",
        "",
        f"- 生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 输出目录：`{run_dir}`",
        f"- rev1 正文：`{rev1_path}`",
        f"- rev1 评审：`{final_review_path}`",
        "",
        "## 机械验收",
        "",
        f"- 去空白字符数：{fixed_validation['chars_no_space']}",
        f"- 3000-4500 字：{fixed_validation['target_3000_4500']}",
        f"- 必需词齐全：{fixed_validation['required_terms_ok']}",
        f"- 前 500 字有主角：{fixed_validation['first_500_has_protagonist']}",
        f"- 前 500 字有核心异常：{fixed_validation['first_500_has_core_abnormal']}",
        f"- 疑似分析文字：{fixed_validation['looks_like_analysis']}",
        "",
        "## 安全边界",
        "",
        "- 未读取素材目录、模型权重目录、图片、视频、音频或压缩包。",
        "- 未处理小羊资产、ComfyUI、插画或漫画。",
        "- 未写入密码、token、Bearer/JWT。",
        "- 未覆盖旧正文。",
    ]
    write_text(report_path, "\n".join(report))

    print(f"REV1_CHAPTER_PATH={rev1_path}")
    print(f"REV1_REVIEW_PATH={final_review_path}")
    print(f"REPORT_PATH={report_path}")
    print(f"CHARS_NO_SPACE={fixed_validation['chars_no_space']}")
    print(f"TARGET_3000_4500={fixed_validation['target_3000_4500']}")
    print(f"REQUIRED_TERMS_OK={fixed_validation['required_terms_ok']}")
    print(f"FIRST_500_OK={fixed_validation['first_500_has_protagonist'] and fixed_validation['first_500_has_core_abnormal']}")
    return 0 if fixed_validation["target_3000_4500"] and fixed_validation["required_terms_ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
