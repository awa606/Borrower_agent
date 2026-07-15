"""Run P1-N-8.2 through Open WebUI chat completions.

This script intentionally calls Open WebUI's /api/chat/completions endpoint
instead of calling Ollama directly. It does not read browser cookies,
localStorage, database hashes, media assets, model weights, or ComfyUI data.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(r"D:\sd.webui")
ASSISTANT_DIR = ROOT / "AI_Project_Assistant"
WORKBENCH_DIR = ROOT / "novel_workbench"
REPORT_DIR = ASSISTANT_DIR / "07_test_reports"

FORBIDDEN_PARTS = {
    "train_material",
    "douyin_download",
    "bili",
    "models_hub",
    "models",
}
FORBIDDEN_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".bmp",
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".mp3",
    ".wav",
    ".flac",
    ".zip",
    ".rar",
    ".7z",
    ".safetensors",
    ".ckpt",
    ".pt",
    ".pth",
    ".gguf",
}

REQUIRED_MODELS = [
    "novel-master-editor:latest",
    "novel-opening-doctor:latest",
    "novel-character-architect:latest",
    "novel-planner:latest",
    "novel-writer:latest",
    "novel-reviewer:latest",
    "novel-continuity-auditor:latest",
]
REQUIRED_TERMS = ["许知遥", "许栀", "公开视频", "镜声互联", "借你的名字用三小时"]
KNOWLEDGE_NAME = "novel_creation_knowledge_v3"
KNOWLEDGE_ID = "12c0aebb-9959-469a-935d-97a57c0cf6a6"
PARAMETER_PROFILE = {
    "knowledge_smoke": {"temperature": 0.12, "num_predict": 900},
    "master_editor": {"temperature": 0.18, "num_predict": 1400},
    "opening_doctor": {"temperature": 0.16, "num_predict": 1800},
    "character_architect": {"temperature": 0.2, "num_predict": 2400},
    "planner": {"temperature": 0.2, "num_predict": 2600},
    "writer_scene": {"temperature": 0.54, "num_predict": 1700},
    "mechanical_addendum": {"temperature": 0.46, "num_predict": 1100},
    "repair": {"temperature": 0.45, "num_predict": 5200},
    "reviewer": {"temperature": 0.14, "num_predict": 2400},
    "continuity_auditor": {"temperature": 0.12, "num_predict": 1800},
    "comparison": {"temperature": 0.14, "num_predict": 2200},
}
LIGHT_PARAMETER_PROFILE = {
    "knowledge_smoke": {"temperature": 0.10, "num_predict": 500},
    "master_editor": {"temperature": 0.14, "num_predict": 700},
    "opening_doctor": {"temperature": 0.12, "num_predict": 900},
    "character_architect": {"temperature": 0.18, "num_predict": 1200},
    "planner": {"temperature": 0.16, "num_predict": 1300},
    "writer_scene": {"temperature": 0.48, "num_predict": 1150},
    "mechanical_addendum": {"temperature": 0.38, "num_predict": 800},
    "repair": {"temperature": 0.38, "num_predict": 3000},
    "reviewer": {"temperature": 0.12, "num_predict": 1200},
    "continuity_auditor": {"temperature": 0.10, "num_predict": 1000},
    "comparison": {"temperature": 0.12, "num_predict": 1000},
}


@dataclass
class StepResult:
    name: str
    model: str
    path: Path
    ok: bool
    elapsed: float
    error: str = ""


def is_forbidden_path(path: Path) -> bool:
    lowered_parts = {part.lower() for part in path.parts}
    if lowered_parts & FORBIDDEN_PARTS:
        return True
    return path.suffix.lower() in FORBIDDEN_SUFFIXES


def read_text(path: Path, limit: int | None = None) -> str:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing forbidden read path: {path}")
    text = path.read_text(encoding="utf-8")
    if limit is not None and len(text) > limit:
        return text[:limit] + "\n\n[TRUNCATED]\n"
    return text


def write_text(path: Path, text: str) -> None:
    if is_forbidden_path(path):
        raise RuntimeError(f"Refusing forbidden write path: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def section(title: str, body: str, limit: int | None = None) -> str:
    if limit is not None and len(body) > limit:
        body = body[:limit] + "\n\n[TRUNCATED]\n"
    return f"\n\n## {title}\n\n{body.strip()}\n"


def request_json(
    base_url: str,
    method: str,
    path: str,
    *,
    token: str = "",
    body: Any | None = None,
    timeout: int = 180,
) -> Any:
    url = base_url.rstrip("/") + path
    data = None
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            if not raw:
                return {}
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} {exc.reason} for {method} {path}. {detail}") from exc


def check_url(url: str, timeout: int = 8) -> int:
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(resp.status)


def authenticate(base_url: str, auth_mode: str, admin_email: str) -> tuple[str, str]:
    api_key = os.environ.get("OPENWEBUI_API_KEY", "").strip()
    password = os.environ.get("OPENWEBUI_ADMIN_PASSWORD", "").strip()

    if auth_mode == "ApiKey" and not api_key:
        raise RuntimeError("AuthMode ApiKey requires OPENWEBUI_API_KEY in the current process environment.")

    if auth_mode in {"Auto", "ApiKey"} and api_key:
        try:
            request_json(
                base_url,
                "GET",
                f"/api/v1/knowledge/search?query={urllib.parse.quote(KNOWLEDGE_NAME)}",
                token=api_key,
                timeout=30,
            )
            return api_key, "api_key"
        except RuntimeError as exc:
            if "401" not in str(exc) or auth_mode == "ApiKey":
                raise RuntimeError(
                    "OPENWEBUI_API_KEY was rejected. Use a real Open WebUI API key, "
                    "not a login password."
                ) from exc

    if auth_mode in {"Auto", "Password"} and password:
        signin = request_json(
            base_url,
            "POST",
            "/api/v1/auths/signin",
            body={"email": admin_email, "password": password},
            timeout=60,
        )
        token = str(signin.get("token", "")).strip()
        role = str(signin.get("role", "")).strip()
        email = str(signin.get("email", "")).strip()
        if not token:
            raise RuntimeError("Open WebUI signin succeeded but returned no token.")
        if email != admin_email:
            raise RuntimeError(f"Signin returned unexpected email: {email}")
        if role != "admin":
            raise RuntimeError(f"Signin user is not admin: {role}")
        return token, "password_signin"

    raise RuntimeError(
        "No usable Open WebUI authentication found. Set OPENWEBUI_API_KEY to a real "
        "API key, or set OPENWEBUI_ADMIN_PASSWORD and rerun with --auth-mode Password."
    )


def model_ids(response: Any) -> list[str]:
    data = response.get("data", response) if isinstance(response, dict) else response
    ids: list[str] = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                model_id = item.get("id") or item.get("name") or item.get("model")
                if model_id:
                    ids.append(str(model_id))
            elif isinstance(item, str):
                ids.append(item)
    return ids


def resolve_model_id(desired: str, available: list[str]) -> str:
    if desired in available:
        return desired
    stem = desired.removesuffix(":latest")
    for candidate in available:
        if candidate == stem or candidate.removesuffix(":latest") == stem:
            return candidate
    return ""


def get_model(base_url: str, token: str, model_id: str) -> Any:
    encoded = urllib.parse.quote(model_id, safe="")
    return request_json(base_url, "GET", f"/api/v1/models/model?id={encoded}", token=token, timeout=60)


def normalize_knowledge_ids(meta: Any) -> list[str]:
    if not isinstance(meta, dict):
        return []
    items = meta.get("knowledge") or []
    ids: list[str] = []
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict) and item.get("id"):
                ids.append(str(item["id"]))
    return ids


def chat_completion(
    base_url: str,
    token: str,
    model: str,
    prompt: str,
    *,
    temperature: float,
    timeout: int,
    max_tokens: int | None = None,
    num_ctx: int | None = None,
) -> str:
    options: dict[str, Any] = {"temperature": temperature}
    if max_tokens is not None:
        options["num_predict"] = max_tokens
    if num_ctx is not None:
        options["num_ctx"] = num_ctx
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": options,
    }
    response = request_json(
        base_url,
        "POST",
        "/api/chat/completions",
        token=token,
        body=payload,
        timeout=timeout,
    )
    choices = response.get("choices") if isinstance(response, dict) else None
    if choices and isinstance(choices, list):
        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        content = message.get("content") if isinstance(message, dict) else None
        if content:
            return str(content).strip()
    if isinstance(response, dict) and response.get("response"):
        return str(response["response"]).strip()
    raise RuntimeError(f"Unexpected chat completion response shape: {json.dumps(response, ensure_ascii=False)[:500]}")


def load_materials() -> dict[str, str]:
    paths = {
        "candidate_score": WORKBENCH_DIR / "03_大纲" / "新书候选评分.md",
        "character_bible": WORKBENCH_DIR / "06_人物" / "人物圣经_借名者.md",
        "chapter_package": WORKBENCH_DIR / "03_大纲" / "借名者_前三章试读包.md",
        "old_outline": WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_细纲.md",
        "accepted_rev1": WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md",
        "accepted_review": WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章重构评审_rev1.md",
    }
    materials: dict[str, str] = {}
    for key, path in paths.items():
        materials[key] = read_text(path, 8000) if path.exists() else ""
    return materials


def build_context(materials: dict[str, str]) -> str:
    return (
        section("新书候选评分", materials["candidate_score"], 3500)
        + section("人物圣经", materials["character_bible"], 4500)
        + section("前三章试读包", materials["chapter_package"], 4500)
        + section("已通过的本地 Ollama 版细纲", materials["old_outline"], 4500)
        + section("已通过的本地 Ollama 版正文 rev1，仅作为参考，不要照抄", materials["accepted_rev1"], 8000)
        + section("已通过的本地 Ollama 版评审 rev1", materials["accepted_review"], 4500)
    )


def get_parameter_profile(profile: str) -> dict[str, dict[str, float | int]]:
    return LIGHT_PARAMETER_PROFILE if profile == "light" else PARAMETER_PROFILE


def latest_openwebui_run_dir() -> Path | None:
    parent = WORKBENCH_DIR / "08_本地总编输出"
    if not parent.exists():
        return None
    candidates = [
        item
        for item in parent.iterdir()
        if item.is_dir() and item.name.startswith("P1-N-8_openwebui_output_")
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.stat().st_mtime)


def output_paths() -> tuple[Path, Path, Path, Path]:
    chapter_path = WORKBENCH_DIR / "05_章节正文" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_openwebui_v3.md"
    outline_path = WORKBENCH_DIR / "04_章节细纲" / "V01_卷一" / "V01_C001_借名者_她在屏幕里道歉_openwebui_v3_细纲.md"
    review_path = WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章_OpenWebUI评审.md"
    report_path = REPORT_DIR / "P1-N-8_openwebui_output_2026-07-15.md"
    return chapter_path, outline_path, review_path, report_path


def save_step(
    run_dir: Path,
    name: str,
    model: str,
    func,
    *,
    resume: bool = False,
) -> tuple[StepResult, str]:
    path = run_dir / name
    if resume and path.exists() and path.stat().st_size > 0:
        text = read_text(path)
        print(f"[resume] {name} from {path}", flush=True)
        return StepResult(name, model, path, True, 0.0), text

    start = time.time()
    try:
        print(f"[run] {name} via {model}", flush=True)
        text = func()
        if not text.strip():
            raise RuntimeError("empty Open WebUI output")
        write_text(path, text)
        print(f"[done] {name} in {time.time() - start:.1f}s", flush=True)
        return StepResult(name, model, path, True, time.time() - start), text
    except Exception as exc:  # noqa: BLE001
        error_path = run_dir / f"{name}.error.txt"
        write_text(error_path, f"{type(exc).__name__}: {exc}")
        print(f"[error] {name}: {exc}", flush=True)
        return StepResult(name, model, error_path, False, time.time() - start, str(exc)), ""


def normalize_chapter(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:markdown|text)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def validation(chapter: str) -> dict[str, Any]:
    compact = re.sub(r"\s+", "", chapter)
    first_500 = compact[:500]
    required = {term: term in chapter for term in REQUIRED_TERMS}
    return {
        "chars_no_space": len(compact),
        "target_3000_4500": 3000 <= len(compact) <= 4500,
        "required_terms": required,
        "required_terms_ok": all(required.values()),
        "first_500_has_protagonist": "许知遥" in first_500,
        "first_500_has_core_abnormal": any(term in first_500 for term in ["视频", "公开视频", "借名", "身份"]),
        "looks_like_analysis": bool(re.search(r"评分|细纲|返修|以下是|作为novel|作为 novel", chapter[:1000])),
    }


def build_report(
    report_path: Path,
    run_dir: Path,
    auth_mode_used: str,
    resolved_models: dict[str, str],
    knowledge_file_count: int,
    chapter_path: Path,
    outline_path: Path,
    review_path: Path,
    validation_result: dict[str, Any],
    steps: list[StepResult],
    review: str,
    comparison: str,
    parameter_profile: dict[str, dict[str, float | int]],
    profile_name: str,
    num_ctx: int,
    compare_status: str,
) -> None:
    lines = [
        "# P1-N-8.2 Open WebUI 参数化写作链路报告",
        "",
        f"- 生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        "- Base URL: http://localhost:3000",
        f"- Auth mode used: {auth_mode_used}",
        f"- Knowledge name: {KNOWLEDGE_NAME}",
        f"- Knowledge ID: {KNOWLEDGE_ID}",
        f"- Knowledge file count: {knowledge_file_count}",
        f"- Profile: {profile_name}",
        f"- num_ctx: {num_ctx}",
        f"- Compare status: {compare_status}",
        f"- 输出目录：`{run_dir}`",
        f"- 正文：`{chapter_path}`",
        f"- 细纲：`{outline_path}`",
        f"- 评审：`{review_path}`",
        "- Password/API key/token stored in report: no",
        "",
        "## Resolved Models",
        "",
    ]
    for desired, actual in resolved_models.items():
        lines.append(f"- {desired} -> {actual}")
    lines.extend(
        [
            "",
            "## Parameter Profile",
            "",
            "```json",
            json.dumps(parameter_profile, ensure_ascii=False, indent=2),
            "```",
            "",
            "## Mechanical Validation",
            "",
            "```json",
            json.dumps(validation_result, ensure_ascii=False, indent=2),
            "```",
            "",
            "## Steps",
            "",
        ]
    )
    for step in steps:
        status = "ok" if step.ok else "failed"
        lines.append(f"- {step.name}: {status}, model={step.model}, seconds={step.elapsed:.1f}, path=`{step.path}`")
        if step.error:
            lines.append(f"  error={step.error}")
    lines.extend(
        [
            "",
            "## Reviewer Summary",
            "",
            review.strip(),
            "",
            "## Ollama Rev1 vs Open WebUI",
            "",
            comparison.strip(),
            "",
            "## Safety",
            "",
            "- Did not read browser cookies, localStorage, database hashes, assets, model weights, media files, or archives.",
            "- Did not call Ollama directly for generation.",
            "- Did not process ComfyUI, Xiaoyang assets, illustration, manga, 3D, video, or game workflows.",
        ]
    )
    write_text(report_path, "\n".join(lines))


def run(args: argparse.Namespace) -> int:
    base_url = args.base_url.rstrip("/")
    check_url(base_url + "/", 8)
    parameter_profile = get_parameter_profile(args.profile)
    if args.num_ctx:
        num_ctx = args.num_ctx
    else:
        num_ctx = 4096 if args.profile == "light" else 8192

    token, auth_mode_used = authenticate(base_url, args.auth_mode, args.admin_email)

    available = model_ids(request_json(base_url, "GET", "/api/models", token=token, timeout=60))
    resolved = {model: resolve_model_id(model, available) for model in REQUIRED_MODELS}
    missing = [model for model, actual in resolved.items() if not actual]
    if missing:
        raise RuntimeError(f"Required Open WebUI models are not visible in /api/models: {', '.join(missing)}")

    query = urllib.parse.quote(KNOWLEDGE_NAME)
    search = request_json(base_url, "GET", f"/api/v1/knowledge/search?query={query}", token=token, timeout=60)
    knowledge_items = search if isinstance(search, list) else search.get("data", search.get("items", []))
    if isinstance(knowledge_items, dict):
        knowledge_items = [knowledge_items]
    knowledge = None
    for item in knowledge_items or []:
        if isinstance(item, dict) and (item.get("name") == KNOWLEDGE_NAME or item.get("id") == KNOWLEDGE_ID):
            knowledge = item
            break
    if knowledge is None:
        knowledge = {"id": KNOWLEDGE_ID, "name": KNOWLEDGE_NAME}
    knowledge_id = str(knowledge.get("id", KNOWLEDGE_ID))
    files_resp = request_json(base_url, "GET", f"/api/v1/knowledge/{knowledge_id}/files", token=token, timeout=60)
    knowledge_files = files_resp.get("items", files_resp) if isinstance(files_resp, dict) else files_resp
    knowledge_file_count = len(knowledge_files) if isinstance(knowledge_files, list) else 0
    if knowledge_file_count < 16:
        raise RuntimeError(f"Knowledge file count is {knowledge_file_count}, expected at least 16.")

    for desired, actual in resolved.items():
        model = get_model(base_url, token, actual)
        bound_ids = normalize_knowledge_ids(model.get("meta", {}) if isinstance(model, dict) else {})
        if knowledge_id not in bound_ids:
            raise RuntimeError(f"Model {actual} is not bound to Knowledge {knowledge_id}.")

    if args.resume and not args.timestamp:
        run_dir = latest_openwebui_run_dir()
        if run_dir is None:
            raise RuntimeError("No previous P1-N-8 Open WebUI output directory found for --resume.")
    else:
        timestamp = args.timestamp or time.strftime("%Y%m%d_%H%M%S")
        run_dir = WORKBENCH_DIR / "08_本地总编输出" / f"P1-N-8_openwebui_output_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    print(f"[config] profile={args.profile} num_ctx={num_ctx} timeout={args.timeout} run_dir={run_dir}", flush=True)
    materials = load_materials()
    context = build_context(materials)
    steps: list[StepResult] = []

    def call(model_key: str, prompt: str, temperature: float, max_tokens: int, timeout: int | None = None) -> str:
        return chat_completion(
            base_url,
            token,
            resolved[model_key],
            prompt,
            temperature=temperature,
            timeout=timeout or args.timeout,
            max_tokens=max_tokens,
            num_ctx=num_ctx,
        )

    chapter_path, outline_path, review_path, report_path = output_paths()

    if args.compare_only:
        if not chapter_path.exists():
            raise RuntimeError(f"Open WebUI chapter not found for --compare-only: {chapter_path}")
        chapter = read_text(chapter_path, 12000)
        review = read_text(review_path, 10000) if review_path.exists() else ""
        current_validation = validation(chapter)
        comparison_prompt = (
            "请作为 novel-reviewer，对比《借名者》第一章两个版本。不要重写正文。"
            "必须按四项比较：开篇清晰度、人物真实感、悬疑钩子、世界观负担。"
            "最后给出：哪个版本更适合进入 P1-N-9，以及唯一原因。不要自动合并版本。\n"
            + section("Open WebUI 版正文", chapter, 11000)
            + section("当前 Ollama rev1 正文", materials["accepted_rev1"], 11000)
            + section("Open WebUI 版评审", review, 4500)
            + section("当前 Ollama rev1 评审", materials["accepted_review"], 4500)
        )
        step, comparison = save_step(
            run_dir,
            "12_ollama_vs_openwebui_comparison.md",
            resolved["novel-reviewer:latest"],
            lambda: call(
                "novel-reviewer:latest",
                comparison_prompt,
                float(parameter_profile["comparison"]["temperature"]),
                int(parameter_profile["comparison"]["num_predict"]),
            ),
            resume=args.resume,
        )
        steps.append(step)
        if not step.ok:
            raise RuntimeError(step.error)
        write_text(
            review_path,
            (read_text(review_path) if review_path.exists() else "# P1-N-8 《借名者》第一章 Open WebUI 评审\n").rstrip()
            + section("Ollama Rev1 vs Open WebUI", comparison, 8000),
        )
        build_report(
            report_path,
            run_dir,
            auth_mode_used,
            resolved,
            knowledge_file_count,
            chapter_path,
            outline_path,
            review_path,
            current_validation,
            steps,
            review,
            comparison,
            parameter_profile,
            args.profile,
            num_ctx,
            "completed_compare_only",
        )
        print(f"COMPARISON_PATH={run_dir / '12_ollama_vs_openwebui_comparison.md'}")
        print(f"REPORT_PATH={report_path}")
        return 0

    knowledge_smoke_prompt = (
        "请使用已绑定的 novel_creation_knowledge_v3。不要写小说正文。"
        "用 5 条短规则说明第一章开篇诊断和读者留存门槛，必须提到前500字、主角困境、核心异常、不可退出理由。"
    )
    step, knowledge_smoke = save_step(
        run_dir,
        "00_knowledge_smoke.md",
        resolved["novel-opening-doctor:latest"],
        lambda: call(
            "novel-opening-doctor:latest",
            knowledge_smoke_prompt,
            float(parameter_profile["knowledge_smoke"]["temperature"]),
            int(parameter_profile["knowledge_smoke"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    master_prompt = (
        "请作为 novel-master-editor，使用已绑定的 novel_creation_knowledge_v3，判断《借名者》第一章是否可用 Open WebUI 重写。"
        "不要写正文。输出：当前材料判断、最大留存风险、推荐 agent 顺序、通过标准。\n"
        + section("Knowledge Smoke", knowledge_smoke, 1600)
        + context
    )
    step, master = save_step(
        run_dir,
        "01_master_editor_dispatch.md",
        resolved["novel-master-editor:latest"],
        lambda: call(
            "novel-master-editor:latest",
            master_prompt,
            float(parameter_profile["master_editor"]["temperature"]),
            int(parameter_profile["master_editor"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    opening_prompt = (
        "请作为 novel-opening-doctor，诊断《借名者》第一章开篇留存问题。重点检查：前500字是否让读者知道主角是谁、"
        "出了什么事、为什么不能退出、这本书主要看什么。只给一个最高优先级修复项，不写正文。\n"
        + context
        + section("Master Editor Dispatch", master, 2500)
    )
    step, opening = save_step(
        run_dir,
        "02_opening_doctor_diagnosis.md",
        resolved["novel-opening-doctor:latest"],
        lambda: call(
            "novel-opening-doctor:latest",
            opening_prompt,
            float(parameter_profile["opening_doctor"]["temperature"]),
            int(parameter_profile["opening_doctor"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    character_prompt = (
        "请作为 novel-character-architect，校准《借名者》第一章核心人物。必须覆盖：许知遥、许栀、借名者、镜声互联现场相关角色。"
        "每人给：欲望、恐惧、错误认知、压力反应、关系张力、变化节点。不要写正文。\n"
        + context
        + section("Opening Doctor Diagnosis", opening, 3200)
    )
    step, characters = save_step(
        run_dir,
        "03_character_architect_calibration.md",
        resolved["novel-character-architect:latest"],
        lambda: call(
            "novel-character-architect:latest",
            character_prompt,
            float(parameter_profile["character_architect"]["temperature"]),
            int(parameter_profile["character_architect"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    planner_prompt = (
        "请作为 novel-planner，生成 Open WebUI 版《借名者》第一章细纲。目标：3000-4500字，分4个场景。"
        "前500字必须出现许知遥的现实困境和核心异常；必须自然包含许栀、公开视频、镜声互联、借你的名字用三小时。"
        "第一章结尾必须给出清晰追查方向，不解释全部真相。不要写正文。\n"
        + context
        + section("Opening Doctor Diagnosis", opening, 3200)
        + section("Character Calibration", characters, 3500)
    )
    step, outline = save_step(
        run_dir,
        "04_openwebui_outline.md",
        resolved["novel-planner:latest"],
        lambda: call(
            "novel-planner:latest",
            planner_prompt,
            float(parameter_profile["planner"]["temperature"]),
            int(parameter_profile["planner"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    scene_specs = [
        "场景1：监护审核大厅，热搜公开视频突然播放；前500字必须清楚许知遥、许栀、审核困境、核心异常。",
        "场景2：窗口交涉，罗岚告知观察状态；许栀的住处、补助、治疗机会受到现实影响。",
        "场景3：许知遥记录证据，公开视频来源指向镜声互联；两年前短期质检单浮现。",
        "场景4：短信“借你的名字用三小时”到来；确认不可退出理由，结尾给出去找现场联系人/追查方向。",
    ]
    scene_texts: list[str] = []
    scene_goal = "600-800" if args.profile == "light" else "700-1000"
    for index, spec in enumerate(scene_specs, start=1):
        writer_prompt = (
            "请作为 novel-writer，只输出小说正文片段，不要解释、不要评分、不要写创作过程。"
            f"片段目标{scene_goal}个中文字符。动作、对白、现实压力优先，世界观名词让位于人物选择。"
            "不要复制参考稿原文，允许保留必要设定词。\n"
            + section("本场景任务", spec, 1200)
            + section("Open WebUI 版细纲", outline, 4200)
            + section("人物校准", characters, 3500)
            + section("开篇诊断", opening, 2500)
        )
        filename = f"05_scene_{index}.md"
        step, scene = save_step(
            run_dir,
            filename,
            resolved["novel-writer:latest"],
            lambda prompt=writer_prompt: call(
                "novel-writer:latest",
                prompt,
                float(parameter_profile["writer_scene"]["temperature"]),
                int(parameter_profile["writer_scene"]["num_predict"]),
                args.timeout,
            ),
            resume=args.resume,
        )
        steps.append(step)
        if not step.ok:
            raise RuntimeError(step.error)
        scene_texts.append(normalize_chapter(scene))

    chapter = "# 她在屏幕里道歉\n\n" + "\n\n".join(scene_texts)
    chapter = normalize_chapter(chapter)
    current_validation = validation(chapter)
    for repair_index in range(1, 4):
        if current_validation["target_3000_4500"] and current_validation["required_terms_ok"]:
            break
        missing_terms = [term for term, ok in current_validation["required_terms"].items() if not ok]
        if current_validation["chars_no_space"] > 4500:
            break
        repair_prompt = (
            "请作为 novel-writer，只输出一个自然衔接的正文补写段落，不要解释。"
            f"当前去空白长度{current_validation['chars_no_space']}。"
            "如果少于3000字，补写400-700个中文字符，补强不可退出理由和镜声互联造成的现实压力。"
            f"如果缺少必需词，自然补入：{', '.join(missing_terms) if missing_terms else '无'}。"
            "不要解释全部真相。\n"
            + section("当前正文", chapter, 9000)
        )
        step, addendum = save_step(
            run_dir,
            f"05r{repair_index}_mechanical_addendum.md",
            resolved["novel-writer:latest"],
            lambda prompt=repair_prompt: call(
                "novel-writer:latest",
                prompt,
                float(parameter_profile["mechanical_addendum"]["temperature"]),
                int(parameter_profile["mechanical_addendum"]["num_predict"]),
                args.timeout,
            ),
            resume=args.resume,
        )
        steps.append(step)
        if not step.ok:
            raise RuntimeError(step.error)
        chapter = (chapter.rstrip() + "\n\n" + normalize_chapter(addendum)).strip()
        current_validation = validation(chapter)

    write_text(chapter_path, chapter)
    write_text(outline_path, outline)
    write_text(run_dir / "06_final_openwebui_chapter.md", chapter)

    review_prompt = (
        "请作为 novel-reviewer，按 novel_creation_knowledge_v3 评审《借名者》第一章 Open WebUI 版。"
        "必须给六项评分：剧情推进、人物一致、悬疑张力、章节功能、文风质量、边界合规；给平均分、是否通过、读者留存风险、唯一最高优先级返修项。"
        "真实读者反馈权重优先，不要因为结构完整就虚高评分。\n"
        + section("正文", chapter, 11000)
        + section("细纲", outline, 4200)
        + section("开篇诊断", opening, 2500)
    )
    step, review = save_step(
        run_dir,
        "07_reviewer_report.md",
        resolved["novel-reviewer:latest"],
        lambda: call(
            "novel-reviewer:latest",
            review_prompt,
            float(parameter_profile["reviewer"]["temperature"]),
            int(parameter_profile["reviewer"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    if not (current_validation["target_3000_4500"] and current_validation["required_terms_ok"]):
        repair_prompt = (
            "请作为 novel-writer，只按 reviewer 的最高优先级问题对正文做一次完整返修。"
            "仍保持3000-4500字；只输出小说正文，不解释。必须保留许知遥、许栀、公开视频、镜声互联、借你的名字用三小时。"
            "\n"
            + section("Reviewer", review, 3500)
            + section("当前正文", chapter, 11000)
        )
        step, revised = save_step(
            run_dir,
            "08_revised_once.md",
            resolved["novel-writer:latest"],
            lambda: call(
                "novel-writer:latest",
                repair_prompt,
                float(parameter_profile["repair"]["temperature"]),
                int(parameter_profile["repair"]["num_predict"]),
                args.timeout,
            ),
            resume=args.resume,
        )
        steps.append(step)
        if step.ok and revised.strip():
            chapter = normalize_chapter(revised)
            current_validation = validation(chapter)
            write_text(chapter_path, chapter)
            write_text(run_dir / "09_final_after_one_repair.md", chapter)
            rereview_prompt = (
                "请作为 novel-reviewer 复评一次返修后的 Open WebUI 版第一章。输出六项评分、平均分、是否通过、唯一后续建议。\n"
                + section("返修后正文", chapter, 11000)
            )
            step, rereview = save_step(
                run_dir,
                "10_reviewer_rereview.md",
                resolved["novel-reviewer:latest"],
                lambda: call(
                    "novel-reviewer:latest",
                    rereview_prompt,
                    float(parameter_profile["reviewer"]["temperature"]),
                    int(parameter_profile["reviewer"]["num_predict"]),
                ),
                resume=args.resume,
            )
            steps.append(step)
            if step.ok:
                review = review + "\n\n# Rereview After One Repair\n\n" + rereview

    audit_prompt = (
        "请作为 novel-continuity-auditor，审计《借名者》第一章 Open WebUI 版。"
        "输出：伏笔表、人物状态、时间线、逻辑风险、下一章只能优先处理的一个连续性问题。\n"
        + section("正文", chapter, 11000)
    )
    step, audit = save_step(
        run_dir,
        "11_continuity_audit.md",
        resolved["novel-continuity-auditor:latest"],
        lambda: call(
            "novel-continuity-auditor:latest",
            audit_prompt,
            float(parameter_profile["continuity_auditor"]["temperature"]),
            int(parameter_profile["continuity_auditor"]["num_predict"]),
        ),
        resume=args.resume,
    )
    steps.append(step)
    if not step.ok:
        raise RuntimeError(step.error)

    if args.run_compare:
        comparison_prompt = (
            "请作为 novel-reviewer，对比《借名者》第一章两个版本。不要重写正文。"
            "必须按四项比较：开篇清晰度、人物真实感、悬疑钩子、世界观负担。"
            "最后给出：哪个版本更适合进入 P1-N-9，以及唯一原因。不要自动合并版本。\n"
            + section("Open WebUI 版正文", chapter, 11000)
            + section("当前 Ollama rev1 正文", materials["accepted_rev1"], 11000)
            + section("Open WebUI 版评审", review, 4500)
            + section("当前 Ollama rev1 评审", materials["accepted_review"], 4500)
        )
        step, comparison = save_step(
            run_dir,
            "12_ollama_vs_openwebui_comparison.md",
            resolved["novel-reviewer:latest"],
            lambda: call(
                "novel-reviewer:latest",
                comparison_prompt,
                float(parameter_profile["comparison"]["temperature"]),
                int(parameter_profile["comparison"]["num_predict"]),
            ),
            resume=args.resume,
        )
        steps.append(step)
        if not step.ok:
            raise RuntimeError(step.error)
        compare_status = "completed"
    else:
        comparison = "Skipped by default. Run again with --run-compare after the Open WebUI chapter passes."
        compare_status = "skipped"

    review_path = WORKBENCH_DIR / "07_伏笔与状态" / "P1-N-8_借名者_第一章_OpenWebUI评审.md"
    write_text(
        review_path,
        "# P1-N-8 《借名者》第一章 Open WebUI 评审\n\n"
        + section("Reviewer", review, 10000)
        + section("Continuity Auditor", audit, 8000)
        + section("Ollama Rev1 vs Open WebUI", comparison, 8000)
        + section("Mechanical Validation", json.dumps(current_validation, ensure_ascii=False, indent=2), 4000),
    )

    build_report(
        report_path,
        run_dir,
        auth_mode_used,
        resolved,
        knowledge_file_count,
        chapter_path,
        outline_path,
        review_path,
        current_validation,
        steps,
        review,
        comparison,
        parameter_profile,
        args.profile,
        num_ctx,
        compare_status,
    )

    print(f"CHAPTER_PATH={chapter_path}")
    print(f"OUTLINE_PATH={outline_path}")
    print(f"REVIEW_PATH={review_path}")
    print(f"REPORT_PATH={report_path}")
    print(f"RUN_DIR={run_dir}")
    print(f"CHARS_NO_SPACE={current_validation['chars_no_space']}")
    print(f"TARGET_3000_4500={current_validation['target_3000_4500']}")
    print(f"REQUIRED_TERMS_OK={current_validation['required_terms_ok']}")
    print(
        "FIRST_500_OK="
        f"{current_validation['first_500_has_protagonist'] and current_validation['first_500_has_core_abnormal']}"
    )
    return 0 if current_validation["target_3000_4500"] and current_validation["required_terms_ok"] else 2


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P1-N-8.2 through Open WebUI API.")
    parser.add_argument("--base-url", default="http://localhost:3000")
    parser.add_argument("--auth-mode", choices=["Auto", "ApiKey", "Password"], default="ApiKey")
    parser.add_argument("--admin-email", default="admin@local.openwebui")
    parser.add_argument("--profile", choices=["normal", "light"], default="normal")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--run-compare", action="store_true")
    parser.add_argument("--compare-only", action="store_true")
    parser.add_argument("--num-ctx", type=int, default=0)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--timestamp", default="")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
