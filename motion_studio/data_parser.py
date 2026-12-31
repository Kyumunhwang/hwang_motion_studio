"""Template catalog parser for all downloaded CHA motion packs and custom pieces."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from .config import EXPORTS_DIR, FAVORITES_FILE, PACK_DIRS, read_json, write_json

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VARS_ATTR_RE = re.compile(r"data-composition-variables=(['\"])(.*?)\1", re.S)


def is_valid_slug(slug: str) -> bool:
    """Validate that a template slug is safe and flat lowercase kebab-case."""
    return bool(SLUG_RE.fullmatch(slug))


def extract_var_declarations(html_text: str) -> list[dict[str, Any]]:
    """Extract JSON variable declarations from a composition's HTML root element."""
    match = VARS_ATTR_RE.search(html_text)
    if not match:
        return []
    raw_attr = html.unescape(match.group(2))
    try:
        parsed = json.loads(raw_attr)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        return []


def _discover_pack_piece(pack_name: str, meta_path: Path) -> dict[str, Any] | None:
    """Parse a single template directory into a normalized catalog dictionary."""
    piece_dir = meta_path.parent
    index_path = piece_dir / "index.html"
    if not index_path.is_file():
        return None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    slug = str(meta.get("slug") or piece_dir.name).strip()
    if not is_valid_slug(slug):
        return None

    html_text = index_path.read_text(encoding="utf-8", errors="ignore")
    var_decls = extract_var_declarations(html_text)
    declared_vars = list(meta.get("vars") or [v.get("id") for v in var_decls if v.get("id")])

    mp4_dir = PACK_DIRS[pack_name]["mp4s"]
    pre_rendered_mp4 = (mp4_dir / f"{slug}.mp4") if mp4_dir else None
    has_pre_rendered = bool(pre_rendered_mp4 and pre_rendered_mp4.is_file())

    prompt_path = piece_dir / "prompt.md"
    prompt_text = prompt_path.read_text(encoding="utf-8", errors="ignore") if prompt_path.is_file() else ""

    brand_dir = PACK_DIRS[pack_name]["brand"]
    max_chars = meta.get("max_chars") if isinstance(meta.get("max_chars"), dict) else {}

    family = meta.get("family") or {
        "generative": "generative",
        "remix": "remix",
        "custom": "custom",
    }.get(pack_name, "immersive")

    exported_default = EXPORTS_DIR / f"{slug}.mp4"
    preview_mp4_url = (
        f"/media/mp4/{slug}.mp4"
        if has_pre_rendered
        else (f"/exports/{slug}.mp4" if exported_default.is_file() else None)
    )

    return {
        "slug": slug,
        "pack": pack_name,
        "family": family,
        "category": meta.get("category", pack_name),
        "title_ko": meta.get("title_ko", slug),
        "size": meta.get("size", [1080, 830]),
        "duration": float(meta.get("duration", 8.0)),
        "key_at": meta.get("key_at", []),
        "uses": meta.get("uses", []),
        "what": meta.get("what", ""),
        "how_to_use": meta.get("how_to_use", ""),
        "shorts_use": meta.get("shorts_use", ""),
        "distinction": meta.get("distinction", ""),
        "entry_state": meta.get("entry_state", ""),
        "exit_state": meta.get("exit_state", ""),
        "beats": meta.get("beats", []),
        "sfx_cues": meta.get("sfx_cues", []),
        "techniques": meta.get("techniques", []),
        "source_refs": meta.get("source_refs", []),
        "vars": declared_vars,
        "var_declarations": var_decls,
        "max_chars": max_chars,
        "supports_image": "image" in declared_vars,
        "supports_recording": "recording" in declared_vars,
        "source_duration_min": meta.get("source_duration_min"),
        "custom_media_note": meta.get("custom_media_note", ""),
        "prompt_md": prompt_text,
        "has_prerendered_mp4": has_pre_rendered,
        "prerendered_mp4_path": str(pre_rendered_mp4) if has_pre_rendered else None,
        "preview_mp4_url": preview_mp4_url,
        "piece_dir": str(piece_dir),
        "brand_dir": str(brand_dir) if brand_dir else None,
        "live_preview_url": f"/preview/{slug}/index.html",
    }


def load_catalog(include_internal_paths: bool = False) -> list[dict[str, Any]]:
    """Scan all configured packs plus custom pieces and return sorted metadata list."""
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    favorites = set(load_favorites())

    for pack_name in ("generative", "remix", "immersive", "custom"):
        pieces_root = PACK_DIRS[pack_name]["pieces"]
        if not pieces_root or not pieces_root.is_dir():
            continue
        for meta_path in sorted(pieces_root.glob("*/meta.json")):
            entry = _discover_pack_piece(pack_name, meta_path)
            if not entry or entry["slug"] in seen:
                continue
            seen.add(entry["slug"])
            entry["favorite"] = entry["slug"] in favorites
            if not include_internal_paths:
                entry = {
                    k: v
                    for k, v in entry.items()
                    if k not in ("piece_dir", "brand_dir", "prerendered_mp4_path")
                }
            items.append(entry)
    return items


def get_template(slug: str, include_internal_paths: bool = True) -> dict[str, Any] | None:
    """Look up a single template record by slug."""
    if not is_valid_slug(slug):
        return None
    for entry in load_catalog(include_internal_paths=include_internal_paths):
        if entry["slug"] == slug:
            return entry
    return None


def get_catalog_summary() -> dict[str, Any]:
    """Return pack and capability counts for dashboard metrics."""
    items = load_catalog(include_internal_paths=False)
    by_pack: dict[str, int] = {}
    by_family: dict[str, int] = {}
    for item in items:
        by_pack[item["pack"]] = by_pack.get(item["pack"], 0) + 1
        by_family[item["family"]] = by_family.get(item["family"], 0) + 1
    return {
        "total": len(items),
        "prerendered_mp4": sum(1 for x in items if x["has_prerendered_mp4"]),
        "supports_image": sum(1 for x in items if x["supports_image"]),
        "supports_recording": sum(1 for x in items if x["supports_recording"]),
        "by_pack": by_pack,
        "by_family": by_family,
    }


def load_favorites() -> list[str]:
    """Load favorite template slugs from local JSON storage."""
    data = read_json(FAVORITES_FILE, [])
    return [str(x) for x in data if isinstance(x, str)] if isinstance(data, list) else []


def toggle_favorite(slug: str) -> list[str]:
    """Toggle a template slug in favorites.json and return the updated list."""
    if not is_valid_slug(slug):
        raise ValueError(f"Invalid slug: {slug}")
    favs = load_favorites()
    if slug in favs:
        favs.remove(slug)
    else:
        favs.append(slug)
    write_json(FAVORITES_FILE, sorted(favs))
    return sorted(favs)


def get_recipes() -> list[dict[str, Any]]:
    """Return curated multi-scene starter recipes mapped to local template slugs."""
    return [
        {
            "id": "workflow-demo-3",
            "title_en": "3-Step Software Workflow",
            "title_ko": "화면 설명 3단계 구성",
            "description_en": "Command palette → node execution → split editor result.",
            "description_ko": "명령 찾기 → 실행 흐름 연결 → 결과 확인",
            "slugs": [
                "demo-command-palette-dive",
                "demo-node-connect-run",
                "demo-split-editor-preview",
            ],
        },
        {
            "id": "prompt-to-poster-3",
            "title_en": "Prompt to Final Visual",
            "title_ko": "프롬프트→결과물 공개",
            "description_en": "4-image grid → still-to-motion strip → typography poster.",
            "description_ko": "이미지 시안 4장 → 영상 전환 → 포스터 완성",
            "slugs": [
                "create-prompt-image-grid",
                "create-still-to-motion-strip",
                "create-image-to-type-poster",
            ],
        },
        {
            "id": "remix-hook-pack",
            "title_en": "Viral Hook & Physics Pack",
            "title_ko": "시선 강탈 리믹스 훅",
            "description_en": "One-shape 10-state morph → token bucket → live text reflow.",
            "description_ko": "10단 UI 모프 → 토큰 버킷 → 실시간 텍스트 리플로우",
            "slugs": ["rx-morph-ui", "rx-token-bucket", "gen-text-reflow"],
        },
        {
            "id": "recording-proof-3",
            "title_en": "Real Screen Proof Tour",
            "title_ko": "실제 녹화 증거 시연",
            "description_en": "Camera tour → linked magnifying loupe → punch hold return.",
            "description_ko": "카메라 투어 → 연결 돋보기 → 확대·복귀 강조",
            "slugs": ["record-camera-tour", "record-linked-loupe", "record-punch-hold-return"],
        },
    ]
