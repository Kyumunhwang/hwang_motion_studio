"""Gemini AI integration using the google-genai SDK for variables and custom pieces."""

from __future__ import annotations

import json
import re
from typing import Any

from .config import CUSTOM_PIECES_DIR, load_settings, resolve_gemini_api_key, write_json
from .data_parser import get_template, is_valid_slug, load_catalog


def _get_client(api_key: str | None = None) -> Any:
    """Instantiate the google-genai Client with resolved credentials."""
    key = resolve_gemini_api_key(api_key)
    if not key:
        raise ValueError(
            "GEMINI_API_KEY is not configured. Add it in Settings or in workspace .env "
            "(Google AI Studio free tier supported)."
        )
    try:
        from google import genai
    except ImportError as exc:
        raise RuntimeError(
            "google-genai SDK is not installed in the active Python environment."
        ) from exc
    return genai.Client(api_key=key)


def _strip_code_fences(raw: str) -> str:
    """Remove outer Markdown code fences from LLM text output."""
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def suggest_template_variables(
    slug: str,
    script_text: str,
    language: str = "ko",
    model: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Map a user script into valid JSON variable overrides for a chosen template.

    Enforces declared variable names and character limits from meta.json so the
    resulting JSON can be injected directly into HyperFrames without layout break.
    """
    template = get_template(slug, include_internal_paths=False)
    if not template:
        raise ValueError(f"Unknown template slug: {slug}")
    if not script_text.strip():
        raise ValueError("Script or topic text is required.")

    from google.genai import types

    client = _get_client(api_key)
    chosen_model = model or load_settings().get("default_gemini_model", "gemini-2.5-flash")

    editable_decls = [
        d for d in template.get("var_declarations", []) if d.get("id") not in ("image", "recording", "recording_poster")
    ]
    max_chars = template.get("max_chars", {})
    lang_label = "Korean" if language == "ko" else "English"

    system_instruction = (
        "You are a senior motion graphics director creating concise copy for a "
        "1080x830 CHA Volt Lime HyperFrames composition. Output ONLY a valid JSON object "
        "containing keys from the provided variable schema. Never invent new keys. "
        "Strictly respect max_chars limits so text never overflows or clips. "
        "Do not include image, recording, or recording_poster keys."
    )
    prompt = json.dumps(
        {
            "task": f"Rewrite the template variables in {lang_label} to match the user script.",
            "template_slug": slug,
            "template_what": template.get("what", ""),
            "variables_schema": editable_decls,
            "max_chars": max_chars,
            "user_script": script_text.strip(),
        },
        ensure_ascii=False,
        indent=2,
    )

    response = client.models.generate_content(
        model=chosen_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.5,
        ),
    )
    parsed = json.loads(_strip_code_fences(response.text or "{}"))
    if not isinstance(parsed, dict):
        raise ValueError("Gemini did not return a JSON object.")

    allowed = set(template["vars"]) - {"image", "recording", "recording_poster"}
    filtered = {k: str(v) for k, v in parsed.items() if k in allowed and v is not None}
    return {
        "slug": slug,
        "model": chosen_model,
        "variables": filtered,
        "warnings": [
            f"{k} length {len(v)} exceeds recommended limit {max_chars[k]}"
            for k, v in filtered.items()
            if k in max_chars and len(v) > int(max_chars[k])
        ],
    }


def plan_storyboard_from_script(
    script_text: str,
    scene_count: int = 3,
    model: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Recommend a multi-scene template sequence and narration splits from a script."""
    if not script_text.strip():
        raise ValueError("Script or topic text is required.")
    scene_count = max(1, min(8, int(scene_count)))

    from google.genai import types

    catalog_index = [
        {
            "slug": item["slug"],
            "family": item["family"],
            "duration": item["duration"],
            "title_ko": item["title_ko"],
            "vars": [v for v in item["vars"] if v not in ("image", "recording", "recording_poster")],
        }
        for item in load_catalog(include_internal_paths=False)
    ]

    client = _get_client(api_key)
    chosen_model = model or load_settings().get("default_gemini_model", "gemini-2.5-flash")

    system_instruction = (
        "You are a YouTube Shorts creative producer. Select the best sequence of motion "
        "templates strictly from the provided catalog JSON to tell the user's story. "
        "Return ONLY valid JSON with shape: "
        '{"title": "...", "scenes": [{"slug": "...", "narration": "...", "variables": {...}}]}. '
        "Every slug MUST exist verbatim in the catalog."
    )
    prompt = json.dumps(
        {
            "requested_scene_count": scene_count,
            "user_script": script_text.strip(),
            "catalog": catalog_index,
        },
        ensure_ascii=False,
    )

    response = client.models.generate_content(
        model=chosen_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.4,
        ),
    )
    plan = json.loads(_strip_code_fences(response.text or "{}"))
    valid_slugs = {item["slug"] for item in catalog_index}
    cleaned_scenes = [
        scene
        for scene in plan.get("scenes", [])
        if isinstance(scene, dict) and scene.get("slug") in valid_slugs
    ]
    return {
        "title": str(plan.get("title") or "AI Storyboard"),
        "model": chosen_model,
        "scenes": cleaned_scenes,
    }


def generate_custom_composition(
    slug: str,
    title_ko: str,
    idea_prompt: str,
    duration: float = 8.0,
    model: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Generate a deterministic CHA-style HyperFrames HTML composition via Gemini.

    Saves index.html, meta.json, and prompt.md under motion_studio/custom_pieces/<slug>/
    so it immediately appears in the studio catalog and renders through hyperframes.cmd.
    """
    normalized_slug = re.sub(r"[^a-z0-9-]+", "-", slug.strip().lower()).strip("-")
    if not normalized_slug.startswith("custom-"):
        normalized_slug = f"custom-{normalized_slug}"
    if not is_valid_slug(normalized_slug):
        raise ValueError(f"Invalid slug after normalization: {normalized_slug}")
    if not idea_prompt.strip():
        raise ValueError("Design brief / prompt is required.")
    duration = max(3.0, min(20.0, float(duration)))

    from google.genai import types

    client = _get_client(api_key)
    chosen_model = model or load_settings().get("default_gemini_model", "gemini-2.5-flash")

    system_instruction = (
        "You are an expert HyperFrames motion graphics engineer building a 1080x830 "
        "deterministic HTML + CSS + GSAP composition matching the CHA Volt Lime design system.\n"
        "Strict render contract rules:\n"
        "1. Load local assets using relative paths: "
        '<link rel="stylesheet" href="brand/cha.css" />, '
        '<script src="brand/gsap.min.js"></script>, '
        '<script src="brand/cha-motion.js"></script>.\n'
        "2. Root element MUST be: "
        f'<div id="stage" class="cha" data-composition-id="{normalized_slug}" '
        f'data-start="0" data-duration="{duration}" data-width="1080" data-height="830" '
        "data-composition-variables='[...valid JSON array...]'>.\n"
        "3. Include ONE inline <script> block reading variables via CHA.vars({...}), "
        "building ONE paused GSAP timeline: const tl = gsap.timeline({ paused: true }); "
        f'window.__timelines = window.__timelines || {{}}; window.__timelines["{normalized_slug}"] = tl;\n'
        "4. End the timeline with tl.set({}, {}, " + f"{duration}" + "); tl.seek(0);\n"
        "5. ZERO Date.now(), unseeded Math.random(), fetch(), timers, setInterval, or repeat:-1.\n"
        "6. Colors: charcoal ink #0A0A0A background, paper #F4F3EE cards, ONLY ONE Volt Lime #D4F527 signal per frame. "
        "Typography weights 400-600 using var(--sans) / var(--mono) (Pretendard & Geist local fonts).\n"
        "7. Output ONLY a JSON object with keys: html (complete <!doctype html>... string), "
        "vars (list of variable id strings matching data-composition-variables), "
        "what (short description), how_to_use (short usage guide), prompt_md (Korean recreate prompt)."
    )

    prompt = (
        f"Slug: {normalized_slug}\n"
        f"Korean Title: {title_ko or normalized_slug}\n"
        f"Duration: {duration} seconds\n"
        f"User Brief:\n{idea_prompt.strip()}\n"
    )

    response = client.models.generate_content(
        model=chosen_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.45,
        ),
    )
    payload = json.loads(_strip_code_fences(response.text or "{}"))
    html_code = str(payload.get("html") or "")
    if "<!doctype html" not in html_code.lower() or "__timelines" not in html_code:
        raise ValueError("Generated HTML failed HyperFrames contract validation (__timelines missing).")

    piece_dir = CUSTOM_PIECES_DIR / normalized_slug
    piece_dir.mkdir(parents=True, exist_ok=True)
    (piece_dir / "index.html").write_text(html_code, encoding="utf-8")

    var_ids = payload.get("vars")
    if not isinstance(var_ids, list) or not var_ids:
        var_ids = ["headline", "body"]

    meta = {
        "slug": normalized_slug,
        "title_ko": title_ko.strip() or normalized_slug,
        "category": "custom",
        "pack": "custom-ai",
        "family": "custom",
        "size": [1080, 830],
        "duration": duration,
        "key_at": [round(duration * 0.2, 2), round(duration * 0.55, 2), round(duration * 0.85, 2)],
        "uses": ["shorts", "ad", "longform", "web"],
        "what": str(payload.get("what") or idea_prompt.strip()),
        "how_to_use": str(payload.get("how_to_use") or "Edit variables in Motion Studio and render locally."),
        "vars": [str(v) for v in var_ids],
        "techniques": ["gemini-generated", "deterministic-gsap", "cha-volt-lime"],
    }
    write_json(piece_dir / "meta.json", meta)
    (piece_dir / "prompt.md").write_text(
        str(payload.get("prompt_md") or idea_prompt.strip()) + "\n",
        encoding="utf-8",
    )
    return {"slug": normalized_slug, "model": chosen_model, "meta": meta, "piece_dir": str(piece_dir)}
