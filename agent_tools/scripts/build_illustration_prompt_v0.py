"""Build text-only illustration prompt assets for novel scenes.

This v0 pipeline stays inside the current safety boundary:
- read only novel role cards and chapter markdown;
- write only JSON/Markdown prompt assets;
- do not read media, training material, model weights, or ComfyUI outputs;
- do not train LoRA or launch image generation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(r"D:\sd.webui")
WORKBENCH_DIR = ROOT / "novel_workbench"
ROLE_DIR = WORKBENCH_DIR / "01_角色库"
DEFAULT_SERIES_ID = "借名者"
DEFAULT_CHARACTER_BIBLE = ROLE_DIR / "P1-N-5_借名者_人物圣经.md"
DEFAULT_CHAPTER = (
    WORKBENCH_DIR
    / "05_章节正文"
    / "V01_卷一"
    / "V01_C001_借名者_她在屏幕里道歉_rev_opening_v3_rev1.md"
)
DEFAULT_OUTPUT_DIR = WORKBENCH_DIR / "09_插画提示词流程"

FORBIDDEN_PARTS = {
    "train_material",
    "douyin_download",
    "bili",
    "models_hub",
    "models",
    "raw_images",
    "raw_videos",
    "selected",
    "generated",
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
    ".bin",
    ".gguf",
}

ADULT_MARKERS = {
    "肉便器",
    "性奴",
    "迷奸",
    "强奸",
    "下药",
    "药物影响",
    "炮友",
    "高潮",
    "快感",
    "ahegao",
    "hardcore",
    "屈辱",
    "精神控制",
    "身体敏感",
    "彻底屈服",
    "服从欲",
    "性行为",
    "裸露",
    "裸体",
    "阴部",
    "肛",
    "精液",
}
ADULT_REPLACEMENTS = [
    (re.compile(r"[A-Za-z0-9]+罩杯"), ""),
    (re.compile(r"圆润翘臀"), ""),
    (re.compile(r"翘臀"), ""),
    (re.compile(r"胸部[^，。；,;]*"), ""),
    (re.compile(r"乳[^，。；,;]*"), ""),
]

VISUAL_KEY_HINTS = {
    "外貌",
    "身高体型",
    "脸部特征",
    "发型",
    "常见服装",
    "标志性道具",
    "年龄",
}
IDENTITY_KEY_HINTS = {"身份", "叙事功能"}
WARDROBE_KEY_HINTS = {"服装", "常见服装", "道具", "标志性道具", "穿"}
HAIR_KEY_HINTS = {"发型", "头发", "脸部特征"}
EXPRESSION_KEY_HINTS = {"压力下反应", "稳定行为模式", "外在表现"}
NON_VISUAL_KEYS = {"真实目标", "身体状态", "心理状态", "弱点", "欲望", "恐惧", "说话习惯"}

GENERIC_NEGATIVE = [
    "low quality",
    "blurry",
    "bad anatomy",
    "extra fingers",
    "broken hands",
    "deformed face",
    "different character",
    "wrong identity",
    "watermark",
    "screenshot UI",
    "garbled text",
]


def safe_path(path: Path) -> Path:
    path = path if path.is_absolute() else ROOT / path
    lowered_parts = {part.lower() for part in path.parts}
    if lowered_parts & FORBIDDEN_PARTS:
        raise RuntimeError(f"Refusing forbidden path: {path}")
    if path.suffix.lower() in FORBIDDEN_SUFFIXES:
        raise RuntimeError(f"Refusing media/model path: {path}")
    return path


def read_text(path: Path) -> str:
    path = safe_path(path)
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path = safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, data: Any) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def stable_hash(data: Any) -> str:
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def clean_punctuation(value: str) -> str:
    value = re.sub(r"[，,；;]\s*([，,；;])+", "，", value)
    value = re.sub(r"\s+", " ", value).strip(" ，,；;。")
    return value


def scrub_adult_text(value: str) -> str:
    cleaned = value
    for pattern, replacement in ADULT_REPLACEMENTS:
        cleaned = pattern.sub(replacement, cleaned)
    lowered = cleaned.lower()
    if any(marker.lower() in lowered for marker in ADULT_MARKERS):
        return ""
    return clean_punctuation(cleaned)


def strip_markdown(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^\s*[-*]\s*", "", value)
    value = value.replace("**", "").replace("__", "")
    value = re.sub(r"`([^`]+)`", r"\1", value)
    return value.strip()


def parse_key_values(text: str) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for line in text.splitlines():
        line = strip_markdown(line)
        if not line or line.startswith("|") or line.startswith("#"):
            continue
        match = re.match(r"([^：:]{1,24})[：:]\s*(.+)$", line)
        if not match:
            continue
        key = strip_markdown(match.group(1))
        value = scrub_adult_text(strip_markdown(match.group(2)))
        if key and value:
            records.append({"key": key, "value": value})
    return records


def markdown_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("#"):
            title = line.lstrip("#").strip()
            if title:
                title = re.split(r"[｜|]", title)[0].strip()
                title = title.strip("《》 ")
                return title or fallback
    return fallback


def split_character_bible(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    for match in re.finditer(r"^###\s+(.+?)\s*$", text, flags=re.MULTILINE):
        name = match.group(1).strip()
        start = match.end()
        next_match = re.search(r"^(###|##)\s+", text[start:], flags=re.MULTILINE)
        end = start + next_match.start() if next_match else len(text)
        body = text[start:end].strip()
        if name and body:
            sections.append((name, body))
    return sections


def values_for(records: list[dict[str, str]], hints: set[str]) -> list[str]:
    values: list[str] = []
    seen: set[str] = set()
    for record in records:
        key = record["key"]
        value = record["value"]
        if any(hint in key for hint in hints):
            normalized = value.lower()
            if normalized not in seen:
                values.append(value)
                seen.add(normalized)
    return values


def expression_tag(value: str) -> str:
    tags: list[str] = []
    if any(term in value for term in ["克制", "冷静", "整理证据", "记时间", "截屏"]):
        tags.append("克制理性，先行动后情绪")
    if any(term in value for term in ["紧张", "压力", "语气变短", "动作更快"]):
        tags.append("紧张但控制住表情，动作利落")
    if any(term in value for term in ["亲和", "温柔", "开放", "成熟"]):
        tags.append("成熟亲和，表情自然")
    if any(term in value for term in ["礼貌", "越紧张越礼貌"]):
        tags.append("礼貌克制，紧张时表情更收敛")
    if any(term in value for term in ["强硬", "不安"]):
        tags.append("外表强硬，眼神带不安")
    if tags:
        return "，".join(dict.fromkeys(tags))
    return value if len(value) <= 40 and "“" not in value else "表情服从当前剧情情绪，避免夸张失真"


def expression_values(records: list[dict[str, str]]) -> list[str]:
    values = values_for(records, EXPRESSION_KEY_HINTS)
    output: list[str] = []
    seen: set[str] = set()
    for value in values:
        tag = expression_tag(value)
        if tag and tag not in seen:
            output.append(tag)
            seen.add(tag)
    return output


def first_values(records: list[dict[str, str]], limit: int = 4) -> list[str]:
    values: list[str] = []
    seen: set[str] = set()
    for record in records:
        if record["key"] in NON_VISUAL_KEYS:
            continue
        value = record["value"]
        normalized = value.lower()
        if normalized not in seen:
            values.append(value)
            seen.add(normalized)
        if len(values) >= limit:
            break
    return values


def make_profile(role_name: str, source_file: Path, source_kind: str, body: str) -> dict[str, Any]:
    records = parse_key_values(body)
    appearance = values_for(records, VISUAL_KEY_HINTS)
    narrative_identity = values_for(records, IDENTITY_KEY_HINTS)
    wardrobe = values_for(records, WARDROBE_KEY_HINTS)
    hair = values_for(records, HAIR_KEY_HINTS)
    expression = expression_values(records)
    fallback = first_values(records, 5)

    if not appearance:
        appearance = [f"{role_name}，视觉外貌锚点待补充，先使用克制、清晰的现代角色设计"]
    if not wardrobe:
        wardrobe = ["服装未锁定，按当前场景选择朴素、清晰、不过度抢戏的造型"]
    if not hair:
        hair = ["发型未锁定，生成前需人工补充发型锚点"]
    if not expression:
        expression = ["表情服从当前剧情情绪，避免夸张失真"]

    identity_notes = "；".join(narrative_identity[:2])
    identity_block = clean_punctuation(
        f"adult fictional character named {role_name}, same character identity, "
        + "；".join(appearance[:4])
    )
    wardrobe_block = clean_punctuation("；".join(wardrobe[:3]))
    expression_block = clean_punctuation("；".join(expression[:3]))

    forbidden_drift = [
        "不要改变角色身份",
        "不要把角色画成陌生人",
        "不要生成截图 UI、水印、乱码文字",
        "不要加入未在场景规格中出现的成人/显性元素",
    ]

    return {
        "schema_version": "visual_role_profile_v0",
        "role_name": role_name,
        "source_file": rel(source_file),
        "source_kind": source_kind,
        "visual_role_profile": {
            "identity_anchor": identity_block,
            "narrative_identity_note": identity_notes,
            "appearance_anchor": appearance,
            "hair_anchor": hair,
            "wardrobe_anchor": wardrobe,
            "expression_anchor": expression,
            "forbidden_drift": forbidden_drift,
        },
        "prompt_blocks": {
            "identity_block": identity_block,
            "wardrobe_block": wardrobe_block,
            "expression_block": expression_block,
            "negative_identity_block": ", ".join(forbidden_drift),
        },
    }


def load_profiles_from_file(path: Path) -> list[dict[str, Any]]:
    path = safe_path(path)
    text = read_text(path)
    title = markdown_title(text, path.stem.replace("_角色卡", ""))
    if "人物圣经" in title:
        return [
            make_profile(name, path, "character_bible_entry", body)
            for name, body in split_character_bible(text)
        ]
    role_name = title.replace("角色卡", "").strip("｜| ")
    return [make_profile(role_name, path, "single_role_card", text)]


def dedupe_profiles(profiles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    seen: set[str] = set()
    for profile in profiles:
        name = profile["role_name"]
        if name in seen:
            continue
        seen.add(name)
        output.append(profile)
    return output


def load_role_profiles(role_dir: Path, exclude_files: set[Path] | None = None) -> list[dict[str, Any]]:
    role_dir = safe_path(role_dir)
    exclude_files = {safe_path(path).resolve() for path in (exclude_files or set())}
    profiles: list[dict[str, Any]] = []
    for path in sorted(role_dir.glob("*.md")):
        if path.resolve() in exclude_files:
            continue
        profiles.extend(load_profiles_from_file(path))
    return dedupe_profiles(profiles)


def default_style_card() -> dict[str, Any]:
    return {
        "schema_version": "manga_style_card_v0",
        "style_id": "default_manga_style_v0",
        "source_policy": "text-only style card; reference comics are summarized manually, not used as training data",
        "linework": "clean manga linework, readable silhouettes, controlled facial detail",
        "color": "soft but clear color blocks, restrained saturation, cinematic contrast",
        "composition": "single readable focal point, foreground subject separated from background",
        "camera_language": "medium close-up, over-shoulder, establishing shot, and keyframe close-up are preferred for v0",
        "rendering": "illustration, not photo-realistic, no copied panel layout",
        "guardrails": [
            "do not copy exact manga panels",
            "do not use reference images as training data",
            "style affects linework, color, composition, and camera only",
            "style must not overwrite character identity",
        ],
    }


def first_heading(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("#"):
            title = line.lstrip("#").strip()
            if title:
                return title
    return fallback


def content_paragraphs(text: str, limit: int = 12) -> list[str]:
    paragraphs: list[str] = []
    for chunk in re.split(r"\n\s*\n", text):
        chunk = re.sub(r"\s+", " ", chunk).strip()
        if not chunk or chunk.startswith("#"):
            continue
        paragraphs.append(chunk)
        if len(paragraphs) >= limit:
            break
    return paragraphs


def infer_location(text: str) -> str:
    rules = [
        (("大厅", "审核窗口", "电子屏"), "公共服务大厅，审核窗口，墙面电子屏"),
        (("公寓", "住处"), "临时住处或公寓室内"),
        (("雨夜", "雨"), "雨夜街道，湿润反光地面"),
        (("办公室", "电脑"), "办公室或工作台前"),
        (("手机", "短信"), "手机屏幕近景与人物手部"),
    ]
    for keys, value in rules:
        if any(key in text for key in keys):
            return value
    return "当前章节场景，环境细节待人工补充"


def infer_time_light(text: str) -> str:
    if "雨夜" in text or "夜" in text:
        return "夜间，冷色环境光，局部暖光"
    if "大厅" in text or "窗口" in text:
        return "室内公共照明，冷白顶光，电子屏反光"
    return "自然叙事光线，明暗关系清晰"


def active_roles(text: str, profiles: list[dict[str, Any]], focus_role: str | None = None) -> list[str]:
    names = [profile["role_name"] for profile in profiles]
    if focus_role:
        return [focus_role]
    matched = [name for name in names if name and name in text]
    return matched[:4] or names[:1]


def build_scene_specs(chapter_text: str, profiles: list[dict[str, Any]], focus_role: str | None = None) -> list[dict[str, Any]]:
    title = first_heading(chapter_text, "未命名章节")
    paragraphs = content_paragraphs(chapter_text, 8)
    summary = " ".join(paragraphs[:3])[:420]
    roles = active_roles(chapter_text, profiles, focus_role)
    focus = roles[0] if roles else "主角"
    location = infer_location(chapter_text)
    light = infer_time_light(chapter_text)

    base = {
        "chapter_title": title,
        "source_summary": summary,
        "characters": roles,
        "location": location,
        "lighting": light,
        "must_not": [
            "不要加入章节未出现的成人/显性内容",
            "不要把角色身份画错",
            "不要生成乱码文字或截图界面",
        ],
    }

    return [
        {
            **base,
            "scene_id": "half_body_character",
            "image_goal": "半身角色插画",
            "visual_moment": f"{focus}在压力下保持克制，手中保留关键材料或手机",
            "pose_action": "upper body, tense shoulders, one hand holding documents or phone, controlled expression",
            "emotion": "克制、紧张、强行保持理性",
            "composition": "单人半身，人物占画面主体，背景信息简化但可辨",
            "camera": "medium close-up, eye-level camera, slight foreground document detail",
        },
        {
            **base,
            "scene_id": "scene_illustration",
            "image_goal": "场景插画",
            "visual_moment": f"{location}中，公开视频或系统提示打断原本流程",
            "pose_action": "main character standing near the service counter, surrounding people turning toward the screen",
            "emotion": "公共压力、凝固的空气、被围观感",
            "composition": "宽幅场景，角色、窗口、电子屏形成三角构图",
            "camera": "wide shot, slightly elevated angle, clear environment storytelling",
        },
        {
            **base,
            "scene_id": "story_keyframe",
            "image_goal": "剧情关键帧",
            "visual_moment": "手机或屏幕出现关键消息，角色意识到事件背后有人操盘",
            "pose_action": "close view of phone in hand, character face partially visible in reflection or background",
            "emotion": "震动、寒意、线索突然落地",
            "composition": "近景关键道具，手机屏幕和角色眼神形成视觉焦点",
            "camera": "close-up, shallow depth of field, dramatic but readable framing",
        },
    ]


def profile_by_name(profiles: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {profile["role_name"]: profile for profile in profiles}


def compile_prompt_group(scene: dict[str, Any], profiles: list[dict[str, Any]], style_card: dict[str, Any], seed: int) -> dict[str, Any]:
    by_name = profile_by_name(profiles)
    role_names = scene.get("characters") or []
    role_blocks = [by_name[name]["prompt_blocks"] for name in role_names if name in by_name]
    identity_block = "；".join(block["identity_block"] for block in role_blocks) or "adult fictional character, identity pending"
    wardrobe_block = "；".join(block["wardrobe_block"] for block in role_blocks if block.get("wardrobe_block"))
    expression_block = "；".join(block["expression_block"] for block in role_blocks if block.get("expression_block"))

    style_block = ", ".join(
        [
            style_card["linework"],
            style_card["color"],
            style_card["composition"],
            style_card["camera_language"],
            style_card["rendering"],
        ]
    )
    pose_action_block = ", ".join([scene["pose_action"], scene["emotion"], expression_block]).strip(", ")
    scene_block = ", ".join([scene["location"], scene["lighting"], scene["visual_moment"]])
    camera_block = ", ".join([scene["camera"], scene["composition"]])

    negative_terms = list(GENERIC_NEGATIVE)
    for block in role_blocks:
        negative_terms.extend(str(block.get("negative_identity_block", "")).split(", "))
    negative_terms.extend(scene.get("must_not", []))
    negative_block = ", ".join(dict.fromkeys(term for term in negative_terms if term))

    positive_prompt = ", ".join(
        part
        for part in [
            identity_block,
            wardrobe_block,
            pose_action_block,
            scene_block,
            camera_block,
            style_block,
            "high quality single illustration",
        ]
        if part
    )

    return {
        "scene_id": scene["scene_id"],
        "image_goal": scene["image_goal"],
        "prompt_blocks": {
            "identity_block": identity_block,
            "wardrobe_block": wardrobe_block or "wardrobe pending, keep clothing simple and scene-appropriate",
            "pose_action_block": pose_action_block,
            "scene_block": scene_block,
            "camera_block": camera_block,
            "style_block": style_block,
            "negative_block": negative_block,
            "comfyui_params": {
                "workflow_target": "text2img_single_illustration_v0",
                "seed": seed,
                "steps": 28,
                "cfg": 6.5,
                "sampler": "dpmpp_2m_sde",
                "scheduler": "karras",
                "width": 1024,
                "height": 1536 if scene["scene_id"] == "half_body_character" else 1024,
                "notes": "Prompt text only. No LoRA, no batch generation, no model file access in v0.",
            },
        },
        "positive_prompt": positive_prompt,
        "negative_prompt": negative_block,
    }


def markdown_report(run: dict[str, Any]) -> str:
    lines = [
        f"# 插画提示词 v0 最小验证：{run['chapter_title']}",
        "",
        f"- 生成时间：{run['generated_at']}",
        f"- 章节来源：`{run['chapter_source']}`",
        f"- 角色库数量：{run['role_profile_count']}",
        f"- 稳定性检查：`{run['stability_check']['status']}`",
        "",
        "## 场景规格",
        "",
    ]
    for scene in run["scene_specs"]:
        lines.extend(
            [
                f"### {scene['scene_id']}｜{scene['image_goal']}",
                f"- 角色：{'、'.join(scene['characters'])}",
                f"- 画面目标：{scene['visual_moment']}",
                f"- 姿势动作：{scene['pose_action']}",
                f"- 镜头构图：{scene['camera']}；{scene['composition']}",
                f"- 光线场景：{scene['location']}；{scene['lighting']}",
                "",
            ]
        )
    lines.append("## Prompt Blocks")
    lines.append("")
    for group in run["prompt_groups"]:
        blocks = group["prompt_blocks"]
        lines.extend(
            [
                f"### {group['scene_id']}｜{group['image_goal']}",
                "",
                "**Positive Prompt**",
                "",
                "```text",
                group["positive_prompt"],
                "```",
                "",
                "**Negative Prompt**",
                "",
                "```text",
                group["negative_prompt"],
                "```",
                "",
                "**ComfyUI Params**",
                "",
                "```json",
                json.dumps(blocks["comfyui_params"], ensure_ascii=False, indent=2),
                "```",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def save_profiles(output_dir: Path, profiles: list[dict[str, Any]]) -> None:
    profile_dir = output_dir / "visual_role_profiles"
    profile_dir.mkdir(parents=True, exist_ok=True)
    for old_profile in profile_dir.glob("*.visual_role_profile.json"):
        old_profile.unlink()
    index_entries = []
    for profile in profiles:
        safe_name = re.sub(r'[<>:"/\\|?*\s]+', "_", profile["role_name"]).strip("_")
        path = profile_dir / f"{safe_name}.visual_role_profile.json"
        write_json(path, profile)
        index_entries.append(
            {
                "role_name": profile["role_name"],
                "profile_path": rel(path),
                "source_file": profile["source_file"],
                "source_kind": profile["source_kind"],
            }
        )
    write_json(
        output_dir / "visual_role_index.json",
        {
            "schema_version": "visual_role_index_v0",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "count": len(index_entries),
            "roles": index_entries,
        },
    )


def build_run(args: argparse.Namespace) -> dict[str, Any]:
    output_dir = safe_path(
        Path(args.output_dir)
        if args.output_dir
        else DEFAULT_OUTPUT_DIR / "series" / args.series_id
    )
    character_bible_path = safe_path(Path(args.character_bible))
    profiles = load_profiles_from_file(character_bible_path)
    if args.include_legacy_role_cards:
        profiles.extend(load_role_profiles(Path(args.roles_dir), exclude_files={character_bible_path}))
    profiles = dedupe_profiles(profiles)
    save_profiles(output_dir, profiles)

    style_card = default_style_card()
    style_card_path = output_dir / "style_cards" / "default_manga_style_v0.json"
    write_json(style_card_path, style_card)

    chapter_path = safe_path(Path(args.chapter))
    chapter_text = read_text(chapter_path)
    scene_specs = build_scene_specs(chapter_text, profiles, args.focus_role)

    stability_hashes = []
    for _ in range(args.repeat):
        stability_hashes.append(stable_hash(build_scene_specs(chapter_text, profiles, args.focus_role)))
    stability_status = "passed" if len(set(stability_hashes)) == 1 else "failed"

    prompt_groups = [
        compile_prompt_group(scene, profiles, style_card, args.seed + index)
        for index, scene in enumerate(scene_specs)
    ]
    run = {
        "schema_version": "illustration_prompt_run_v0",
        "series_id": args.series_id,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "output_dir": rel(output_dir),
        "chapter_title": first_heading(chapter_text, chapter_path.stem),
        "chapter_source": rel(chapter_path),
        "character_bible": rel(character_bible_path),
        "include_legacy_role_cards": bool(args.include_legacy_role_cards),
        "role_profile_count": len(profiles),
        "style_card": rel(style_card_path),
        "scene_specs": scene_specs,
        "prompt_groups": prompt_groups,
        "stability_check": {
            "repeat": args.repeat,
            "hashes": stability_hashes,
            "status": stability_status,
        },
        "boundary": {
            "text_only": True,
            "no_lora_training": True,
            "no_media_read": True,
            "no_batch_generation": True,
        },
    }
    run_dir = output_dir / "smoke_tests" / args.run_id
    write_json(run_dir / "scene_specs.json", scene_specs)
    write_json(run_dir / "visual_prompt_blocks.json", run)
    write_text(run_dir / "visual_prompt_blocks.md", markdown_report(run))
    return run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build novel-to-illustration prompt blocks v0.")
    parser.add_argument("--series-id", default=DEFAULT_SERIES_ID, help="Series id used for isolated output folders.")
    parser.add_argument(
        "--character-bible",
        default=str(DEFAULT_CHARACTER_BIBLE),
        help="Series-specific character bible or role card markdown file.",
    )
    parser.add_argument(
        "--include-legacy-role-cards",
        action="store_true",
        help="Explicitly include other role cards from --roles-dir for reusable legacy references.",
    )
    parser.add_argument(
        "--roles-dir",
        default=str(ROLE_DIR),
        help="Legacy role-card directory; only used with --include-legacy-role-cards.",
    )
    parser.add_argument("--chapter", default=str(DEFAULT_CHAPTER), help="Chapter markdown used for the smoke test.")
    parser.add_argument("--output-dir", default=None, help="Prompt asset output directory. Default: 09_插画提示词流程/series/<series-id>.")
    parser.add_argument("--focus-role", default=None, help="Optional role name to force as primary character.")
    parser.add_argument("--run-id", default="smoke_test_v0", help="Output folder name under smoke_tests.")
    parser.add_argument("--repeat", type=int, default=3, help="Deterministic prompt-only smoke repeat count.")
    parser.add_argument("--seed", type=int, default=123456, help="Base seed recorded in ComfyUI params.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run = build_run(args)
    print(json.dumps(
        {
            "ok": True,
            "series_id": run["series_id"],
            "chapter_title": run["chapter_title"],
            "role_profile_count": run["role_profile_count"],
            "prompt_group_count": len(run["prompt_groups"]),
            "stability": run["stability_check"]["status"],
            "output": str(ROOT / run["output_dir"] / "smoke_tests" / args.run_id),
        },
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
