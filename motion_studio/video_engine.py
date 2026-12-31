"""Global Windows 11 video tool adapters: HyperFrames, Edge TTS, Whisper, FFmpeg."""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any, Callable

from .config import (
    ASS_KO_FONT,
    AUDIO_DIR,
    BUILDS_DIR,
    EDGE_TTS_EXE,
    EXPORTS_DIR,
    FFMPEG_EXE,
    FFPROBE_EXE,
    FORMAT_PRESETS,
    HYPERFRAMES_CMD,
    LOGS_DIR,
    PREVIEWS_DIR,
    RECEIPTS_DIR,
    UPLOADS_DIR,
    WHISPER_EXE,
    build_tool_env,
    ensure_directories,
    resolve_windows_ko_font,
    write_json,
)
from .data_parser import get_template

ProgressFn = Callable[[str, int | None], None]
ALLOWED_QUALITIES = {"draft", "looks", "delivery"}
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_VIDEO_EXTS = {".mp4", ".mov", ".webm", ".m4v"}


def _noop_progress(message: str, progress: int | None = None) -> None:
    return


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_filename(name: str, default: str = "output") -> str:
    stem = Path(name).stem
    cleaned = re.sub(r"[^a-zA-Z0-9가-힣_-]+", "_", stem).strip("_")
    return cleaned[:64] or default


def _run_cmd(
    args: list[str],
    log_path: Path | None = None,
    cwd: Path | None = None,
    timeout: int = 900,
) -> str:
    """Execute an external tool binary with FFmpeg injected into PATH."""
    env = build_tool_env()
    proc = subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(combined, encoding="utf-8")
    if proc.returncode != 0:
        tail = combined.strip()[-2500:]
        raise RuntimeError(
            f"Command failed (exit {proc.returncode}): {' '.join(args[:4])}...\n{tail}"
        )
    return combined


def probe_media(path: Path) -> dict[str, Any]:
    """Inspect a local video or audio file via global ffprobe.exe."""
    if not FFPROBE_EXE.is_file():
        raise RuntimeError(f"FFprobe not found: {FFPROBE_EXE}")
    out = _run_cmd(
        [
            str(FFPROBE_EXE),
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,sample_rate:format=duration,size",
            "-of",
            "json",
            str(path),
        ],
        timeout=60,
    )
    return json.loads(out)


def get_media_duration(path: Path) -> float:
    """Return media duration in seconds via ffprobe."""
    info = probe_media(path)
    return float(info.get("format", {}).get("duration", 0.0))


def _resolve_local_upload(file_ref: str | None) -> Path | None:
    """Resolve an uploaded filename strictly within UPLOADS_DIR."""
    if not file_ref:
        return None
    candidate = Path(file_ref)
    if candidate.is_absolute():
        resolved = candidate.resolve()
        if resolved.is_file():
            return resolved
        raise ValueError(f"File not found: {file_ref}")
    resolved = (UPLOADS_DIR / candidate.name).resolve()
    if not resolved.is_relative_to(UPLOADS_DIR.resolve()) or not resolved.is_file():
        raise ValueError(f"Uploaded file not found: {file_ref}")
    return resolved


def _patch_html_variables(
    entry_html: Path,
    values: dict[str, Any],
    custom_image: bool = False,
) -> None:
    """Bake variable defaults and inject a CHA.vars override wrapper into staged HTML."""
    markup = entry_html.read_text(encoding="utf-8")
    if custom_image:
        markup = markup.replace("설명용 재연 · 원본 벡터 아트", "설명용 재연 · 사용자 이미지")
    match = re.search(r"data-composition-variables=(['\"])(.*?)\1", markup, re.S)
    if match:
        declarations = json.loads(html.unescape(match.group(2)))
        for field in declarations:
            if field.get("id") in values:
                field["default"] = values[field["id"]]
        attr = (
            "data-composition-variables='"
            + html.escape(json.dumps(declarations, ensure_ascii=False), quote=True)
            + "'"
        )
        markup = markup[: match.start()] + attr + markup[match.end() :]
    payload = (
        json.dumps(values, ensure_ascii=False)
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    override = (
        "<script>(()=>{const _read=CHA.vars;"
        f"CHA.vars=d=>Object.assign({{}},_read(d),{payload});}})();</script>"
    )
    markup, count = re.subn(r"<script\s*>", lambda _: override + "<script>", markup, count=1)
    if count != 1:
        raise ValueError("Template index.html is missing the expected inline <script> block.")
    entry_html.write_text(markup, encoding="utf-8")


_CHA_PREFIX_RE = re.compile(r"^\s*CHA\s*(?:[·/\-]|MOTION|IMMERSIVE)", re.I)


def strip_branding_from_html(html_text: str) -> str:
    """Remove source-pack brand/category rails (CHA / IMMERSIVE, EXPLAIN, CREATE, etc.).

    Leaves layout positions untouched because all CHA motion headers/footers are
    absolutely positioned, and preserves user-authored headlines, results, and motion.
    """
    cleaned = html_text
    # explain-* / record-*: <div class="rail"><span>CHA / IMMERSIVE</span><span>EXPLAIN|RECORDING</span></div>
    cleaned = re.sub(
        r'<div\s+class="rail">\s*<span>\s*CHA\s*/\s*IMMERSIVE\s*</span>\s*<span>[^<]*</span>\s*</div>',
        "",
        cleaned,
        flags=re.I | re.S,
    )
    # create-*: <div class="ic-head"><span>CREATE / ...</span><span>CHA MOTION</span></div>
    cleaned = re.sub(
        r'<div\s+class="ic-head">.*?CHA\s*MOTION.*?</div>',
        "",
        cleaned,
        flags=re.I | re.S,
    )
    # create-*: <div class="ic-foot"><span>설명용 재연...</span><span>EDITABLE / ...</span></div>
    cleaned = re.sub(
        r'<div\s+class="ic-foot">\s*<span>[^<]*설명용\s*재연[^<]*</span>\s*<span>\s*EDITABLE[^<]*</span>\s*</div>',
        "",
        cleaned,
        flags=re.I | re.S,
    )
    # demo-*: remove SCREEN / XX badge, DEMO RECREATION badge, and CHA MOTION / SCREEN WORKFLOW footer label
    cleaned = re.sub(
        r'<div\s+class="sw-number">\s*SCREEN\s*/[^<]*</div>',
        "",
        cleaned,
        flags=re.I | re.S,
    )
    cleaned = re.sub(
        r'<span[^>]*>\s*DEMO\s+RECREATION\s*</span>',
        "",
        cleaned,
        flags=re.I | re.S,
    )
    cleaned = re.sub(
        r'<span>\s*CHA\s*MOTION\s*/\s*SCREEN\s*WORKFLOW\s*</span>',
        "<span></span>",
        cleaned,
        flags=re.I | re.S,
    )
    # generative-* / remix-*: blank any rail_left or rail_right default that starts with "CHA · ..."
    cleaned = re.sub(
        r'("id"\s*:\s*"rail_(?:left|right)"[^}]*?"default"\s*:\s*")\s*CHA\s*[·/\-][^"]*(")',
        r"\1\2",
        cleaned,
        flags=re.I | re.S,
    )
    cleaned = re.sub(
        r'(&quot;id&quot;\s*:\s*&quot;rail_(?:left|right)&quot;.*?&quot;default&quot;\s*:\s*&quot;)\s*CHA\s*[·/\-](?:(?!&quot;).)*(&quot;)',
        r"\1\2",
        cleaned,
        flags=re.I | re.S,
    )
    cleaned = re.sub(
        r'(rail_(?:left|right)\s*:\s*")\s*CHA\s*[·/\-][^"]*(")',
        r"\1\2",
        cleaned,
        flags=re.I,
    )
    # create-workflow-oner internal mockup rail
    cleaned = re.sub(r"CREATE\s*/\s*CANVAS\s*", "CANVAS ", cleaned, flags=re.I)
    # Also blank any literal inline fallback >CHA · ...< or >CHA / ...<
    cleaned = re.sub(r">\s*CHA\s*(?:[·/]\s*[^<]{0,60}|MOTION[^<]{0,40})<", "><", cleaned, flags=re.I)
    return cleaned


def _normalize_staged_for_hf010(dest: Path, strip_branding: bool = True) -> None:
    """Adapt staged 0.8.105 assets for HyperFrames 0.10.80 without touching source packs.

    Replaces legacy [style*="font-size:..."] attribute selectors in immersive-life.css
    (banned by HyperFrames 0.10.80 inline_style_attribute_selector lint) and applies
    the identical type-floor size bumps directly to inline styles in staged index.html.
    Also strips CHA/IMMERSIVE source-pack rails when strip_branding is True.
    """
    life_css = dest / "brand" / "immersive-life.css"
    has_life_css_fix = False
    if life_css.is_file():
        css_text = life_css.read_text(encoding="utf-8", errors="ignore")
        if "[style*=" in css_text:
            kept_lines = [line for line in css_text.splitlines() if "[style*=" not in line]
            life_css.write_text("\n".join(kept_lines) + "\n", encoding="utf-8")
            has_life_css_fix = True

    entry_html = dest / "index.html"
    if entry_html.is_file():
        html_text = entry_html.read_text(encoding="utf-8", errors="ignore")
        if has_life_css_fix:
            replacements = [
                (r"font-size\s*:\s*12px\b", "font-size:15px"),
                (r"font-size\s*:\s*1[567]px\b", "font-size:18px"),
            ]
            for pattern, target in replacements:
                html_text = re.sub(pattern, target, html_text, flags=re.I)
        if strip_branding:
            html_text = strip_branding_from_html(html_text)
        entry_html.write_text(html_text, encoding="utf-8")


def stage_composition(
    slug: str,
    variables: dict[str, Any] | None = None,
    image_file: str | None = None,
    recording_file: str | None = None,
    enforce_limits: bool = True,
    target_root: Path | None = None,
    stage_id: str | None = None,
    strip_branding: bool = True,
) -> tuple[Path, dict[str, Any], dict[str, Any]]:
    """Copy a template and its pack-specific brand runtime into an isolated build dir."""
    ensure_directories()
    template = get_template(slug, include_internal_paths=True)
    if not template:
        raise ValueError(f"Unknown template slug: {slug}")

    piece_dir = Path(template["piece_dir"])
    brand_dir = Path(template["brand_dir"])
    values: dict[str, Any] = {}
    if variables:
        allowed = set(template["vars"])
        for k, v in variables.items():
            if k in ("recording", "recording_poster", "image"):
                continue
            if k not in allowed:
                continue
            values[k] = v

    if enforce_limits:
        for key, limit in template.get("max_chars", {}).items():
            if key == "image":
                continue
            val = values.get(key)
            if isinstance(val, str) and len(val) > int(limit):
                raise ValueError(
                    f"Variable '{key}' exceeds {limit} chars ({len(val)}). "
                    "Shorten the text or disable strict character limit."
                )

    img_path = _resolve_local_upload(image_file)
    rec_path = _resolve_local_upload(recording_file)
    if img_path and img_path.suffix.lower() not in ALLOWED_IMAGE_EXTS:
        raise ValueError("Custom image must be PNG, JPEG, or WebP.")
    if rec_path:
        if "recording" not in template["vars"]:
            raise ValueError(f"Template '{slug}' does not accept a screen recording.")
        if rec_path.suffix.lower() not in ALLOWED_VIDEO_EXTS:
            raise ValueError("Screen recording must be MP4, MOV, WebM, or M4V.")
        rec_info = probe_media(rec_path)
        rec_dur = float(rec_info.get("format", {}).get("duration", 0.0))
        min_dur = float(template.get("source_duration_min") or template["duration"])
        if rec_dur + 0.05 < min_dur:
            raise ValueError(
                f"Recording is {rec_dur:.2f}s; template '{slug}' requires at least {min_dur:.2f}s."
            )
        video_streams = [s for s in rec_info.get("streams", []) if s.get("codec_type") == "video"]
        if video_streams and "recording_aspect" in template["vars"]:
            w = float(video_streams[0].get("width", 16))
            h = float(video_streams[0].get("height", 9)) or 9.0
            values["recording_aspect"] = round(w / h, 4)

    build_key = stage_id or f"{slug}-{uuid.uuid4().hex[:8]}"
    root = target_root or BUILDS_DIR
    dest = root / build_key
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(piece_dir, dest)
    shutil.copytree(brand_dir, dest / "brand")

    if img_path:
        (dest / "input").mkdir(exist_ok=True)
        img_name = "image" + img_path.suffix.lower()
        shutil.copyfile(img_path, dest / "input" / img_name)
        values["image"] = f"input/{img_name}"

    if rec_path:
        (dest / "input").mkdir(exist_ok=True)
        rec_name = "recording" + rec_path.suffix.lower()
        shutil.copyfile(rec_path, dest / "input" / rec_name)
        values["recording"] = f"input/{rec_name}"
        if "recording_poster" in template["vars"]:
            poster_path = dest / "input" / "recording-poster.jpg"
            _run_cmd(
                [
                    str(FFMPEG_EXE),
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    str(rec_path),
                    "-frames:v",
                    "1",
                    str(poster_path),
                ],
                timeout=60,
            )
            values["recording_poster"] = "input/recording-poster.jpg"

    if strip_branding:
        # Clear default "CHA · ..." rail_left / rail_right values unless the user entered custom text.
        for rail_key in ("rail_left", "rail_right"):
            if rail_key in template["vars"]:
                raw_rail = values.get(rail_key)
                if raw_rail is None or (isinstance(raw_rail, str) and _CHA_PREFIX_RE.match(raw_rail)):
                    values[rail_key] = ""

    if values:
        write_json(dest / "variables.json", values)
        _patch_html_variables(dest / "index.html", values, custom_image=bool(img_path))

    _normalize_staged_for_hf010(dest, strip_branding=strip_branding)
    return dest, template, values


def stage_preview(
    slug: str,
    variables: dict[str, Any] | None = None,
    image_file: str | None = None,
    recording_file: str | None = None,
    strip_branding: bool = True,
) -> dict[str, Any]:
    """Create a disposable staged build under PREVIEWS_DIR for live browser playback."""
    token = f"prev-{uuid.uuid4().hex[:10]}"
    # Prune old preview directories beyond the most recent 20.
    existing = sorted(
        [p for p in PREVIEWS_DIR.iterdir() if p.is_dir()],
        key=lambda p: p.stat().st_mtime,
    )
    for stale in existing[:-20]:
        shutil.rmtree(stale, ignore_errors=True)

    dest, template, values = stage_composition(
        slug=slug,
        variables=variables,
        image_file=image_file,
        recording_file=recording_file,
        enforce_limits=False,
        target_root=PREVIEWS_DIR,
        stage_id=token,
        strip_branding=strip_branding,
    )
    return {
        "token": token,
        "slug": slug,
        "duration": template["duration"],
        "preview_url": f"/preview-live/{token}/index.html",
        "variables": values,
        "staged_dir": str(dest),
    }


def _vtt_to_srt(raw_text: str) -> str:
    """Normalize Edge TTS subtitle output (WebVTT or SRT-indexed) into valid SRT."""
    lines = raw_text.lstrip("\ufeff").replace("\r\n", "\n").splitlines()
    blocks: list[str] = []
    current_cue: list[str] = []
    idx = 1

    def flush() -> None:
        nonlocal idx, current_cue
        if not current_cue:
            return
        # Handle both WebVTT cues (timing on line 0) and SRT cues (index on line 0, timing on line 1).
        timing_pos = -1
        for pos, line in enumerate(current_cue):
            if "-->" in line:
                timing_pos = pos
                break
        if timing_pos >= 0:
            timing = current_cue[timing_pos].replace(".", ",")
            text_lines = [ln for ln in current_cue[timing_pos + 1 :] if ln.strip()]
            if text_lines:
                blocks.append(f"{idx}\n{timing}\n" + "\n".join(text_lines))
                idx += 1
        current_cue = []

    for raw in lines:
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("WEBVTT") or line.startswith("NOTE"):
            continue
        current_cue.append(line)
    flush()
    return "\n\n".join(blocks).strip() + ("\n" if blocks else "")


def synthesize_tts(
    text: str,
    voice: str = "ko-KR-SunHiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    output_stem: str | None = None,
    progress: ProgressFn = _noop_progress,
) -> dict[str, Any]:
    """Synthesize speech MP3 plus VTT/SRT subtitles via global edge-tts.exe."""
    ensure_directories()
    if not EDGE_TTS_EXE.is_file():
        raise RuntimeError(f"Edge TTS not found: {EDGE_TTS_EXE}")
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("TTS script text cannot be empty.")

    stem = _safe_filename(output_stem or f"tts_{int(time.time())}", "tts")
    uid = uuid.uuid4().hex[:6]
    base = f"{stem}_{uid}"
    mp3_path = AUDIO_DIR / f"{base}.mp3"
    vtt_path = AUDIO_DIR / f"{base}.vtt"
    srt_path = AUDIO_DIR / f"{base}.srt"

    progress(f"Synthesizing TTS with {voice}...", 30)
    _run_cmd(
        [
            str(EDGE_TTS_EXE),
            "--voice",
            voice,
            f"--rate={rate}",
            f"--pitch={pitch}",
            "--text",
            clean_text,
            "--write-media",
            str(mp3_path),
            "--write-subtitles",
            str(vtt_path),
        ],
        log_path=LOGS_DIR / f"{base}-tts.log",
        timeout=180,
    )
    if vtt_path.is_file():
        srt_text = _vtt_to_srt(vtt_path.read_text(encoding="utf-8", errors="ignore"))
        srt_path.write_text(srt_text, encoding="utf-8")

    duration = get_media_duration(mp3_path)
    progress(f"TTS complete ({duration:.2f}s).", 90)
    return {
        "audio_filename": mp3_path.name,
        "audio_url": f"/audio/{mp3_path.name}",
        "audio_path": str(mp3_path),
        "vtt_filename": vtt_path.name if vtt_path.is_file() else None,
        "vtt_url": f"/audio/{vtt_path.name}" if vtt_path.is_file() else None,
        "srt_filename": srt_path.name if srt_path.is_file() else None,
        "srt_url": f"/audio/{srt_path.name}" if srt_path.is_file() else None,
        "srt_path": str(srt_path) if srt_path.is_file() else None,
        "duration": round(duration, 3),
        "voice": voice,
    }


def transcribe_with_whisper(
    input_path: Path,
    language: str = "ko",
    model: str = "small",
    output_format: str = "srt",
    progress: ProgressFn = _noop_progress,
) -> dict[str, Any]:
    """Generate accurate timestamped subtitles via global whisper.exe."""
    ensure_directories()
    if not WHISPER_EXE.is_file():
        raise RuntimeError(f"Whisper not found: {WHISPER_EXE}")
    if not input_path.is_file():
        raise ValueError(f"Input file not found for Whisper: {input_path}")

    allowed_models = {"tiny", "base", "small", "medium", "large", "turbo"}
    chosen_model = model if model in allowed_models else "small"
    fmt = output_format if output_format in {"srt", "vtt", "txt", "json"} else "srt"
    out_dir = AUDIO_DIR / f"whisper_{uuid.uuid4().hex[:6]}"
    out_dir.mkdir(parents=True, exist_ok=True)

    progress(f"Running Whisper ({chosen_model}, lang={language})...", 35)
    args = [
        str(WHISPER_EXE),
        str(input_path),
        "--model",
        chosen_model,
        "--output_format",
        fmt,
        "--output_dir",
        str(out_dir),
    ]
    if language and language != "auto":
        args += ["--language", language]

    _run_cmd(args, log_path=LOGS_DIR / f"{out_dir.name}-whisper.log", timeout=900)

    produced = next(out_dir.glob(f"*.{fmt}"), None)
    if not produced:
        raise RuntimeError("Whisper finished without creating a subtitle file.")

    final_name = f"{_safe_filename(input_path.stem)}_{chosen_model}_{uuid.uuid4().hex[:5]}.{fmt}"
    final_path = AUDIO_DIR / final_name
    shutil.copyfile(produced, final_path)
    shutil.rmtree(out_dir, ignore_errors=True)
    text_preview = final_path.read_text(encoding="utf-8", errors="ignore")[:4000]
    progress(f"Whisper transcription ready: {final_name}", 95)
    return {
        "subtitle_filename": final_name,
        "subtitle_url": f"/audio/{final_name}",
        "subtitle_path": str(final_path),
        "format": fmt,
        "model": chosen_model,
        "preview": text_preview,
    }


def _create_frame_overlay_png(
    preset_id: str,
    width: int,
    height: int,
    headline: str = "",
    footer: str = "",
    output_path: Path | None = None,
) -> Path | None:
    """Render crisp transparent header/footer chrome PNG via Pillow for 9:16 or 16:9 exports."""
    if preset_id == "native" or (not headline.strip() and not footer.strip()):
        return None
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font_bold_path = resolve_windows_ko_font(bold=True)
    font_reg_path = resolve_windows_ko_font(bold=False)

    def load_font(path: Path | None, size: int) -> Any:
        if path and path.is_file():
            return ImageFont.truetype(str(path), size=size)
        return ImageFont.load_default()

    lime = (212, 245, 39, 255)
    white = (255, 255, 255, 255)
    muted = (161, 161, 161, 255)
    line = (42, 42, 42, 255)

    if preset_id == "shorts":
        # Top safe zone: y=140..490, center 1080x830 video: y=545..1375, captions below.
        draw.rectangle([72, 206, 138, 214], fill=lime)
        if headline.strip():
            f_head = load_font(font_bold_path, 58)
            lines = _wrap_text_lines(draw, headline.strip(), f_head, width - 144)
            y_cursor = 248
            for ln in lines[:3]:
                draw.text((72, y_cursor), ln, font=f_head, fill=white)
                y_cursor += 76
        draw.line([72, 518, width - 72, 518], fill=line, width=2)
        draw.line([72, 1402, width - 72, 1402], fill=line, width=2)
        if footer.strip():
            f_foot = load_font(font_reg_path, 26)
            draw.text((72, height - 132), footer.strip(), font=f_foot, fill=muted)
    else:
        # Landscape 1920x1080: top minimal rail, motion centered.
        draw.rectangle([80, 44, 128, 50], fill=lime)
        if headline.strip():
            f_head = load_font(font_bold_path, 34)
            draw.text((146, 26), headline.strip()[:60], font=f_head, fill=white)
        if footer.strip():
            f_foot = load_font(font_reg_path, 22)
            draw.text((80, height - 52), footer.strip()[:80], font=f_foot, fill=muted)

    dest = output_path or (BUILDS_DIR / f"overlay_{uuid.uuid4().hex[:8]}.png")
    img.save(dest, "PNG")
    return dest


def _wrap_text_lines(draw: Any, text: str, font: Any, max_width: int) -> list[str]:
    """Wrap Korean/English headline text cleanly within pixel max_width."""
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _srt_to_ass(srt_text: str, width: int, height: int, preset_id: str) -> str:
    """Convert SRT cues to an explicit-resolution ASS file for pixel-exact Korean typography."""
    if preset_id == "shorts":
        font_size, margin_v, margin_lr, outline = 50, 265, 84, 3
    elif preset_id == "landscape":
        font_size, margin_v, margin_lr, outline = 42, 86, 120, 3
    else:
        font_size, margin_v, margin_lr, outline = 34, 34, 60, 2

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{ASS_KO_FONT},{font_size},&H00FFFFFF,&H0000FFFF,&H000A0A0A,"
        f"&H880A0A0A,-1,0,0,0,100,100,0,0,1,{outline},0,2,{margin_lr},{margin_lr},{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    def to_ass_time(sec: float) -> str:
        cs_total = max(0, int(round(sec * 100)))
        hrs, rem = divmod(cs_total, 360000)
        mins, rem = divmod(rem, 6000)
        secs, cs = divmod(rem, 100)
        return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"

    events: list[str] = []
    for chunk in re.split(r"\n\s*\n", srt_text.lstrip("\ufeff").replace("\r\n", "\n").strip()):
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        if not lines:
            continue
        t_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), -1)
        if t_idx < 0:
            continue
        start_raw, end_raw = [p.strip() for p in lines[t_idx].split("-->", 1)]
        try:
            start_s = _parse_srt_ts(start_raw)
            end_s = _parse_srt_ts(end_raw.split()[0])
        except ValueError:
            continue
        cue_text = r"\N".join(lines[t_idx + 1 :])
        if cue_text:
            events.append(
                f"Dialogue: 0,{to_ass_time(start_s)},{to_ass_time(end_s)},Default,,0,0,0,,{cue_text}"
            )
    return header + "\n".join(events) + "\n"


def postprocess_video(
    input_video: Path,
    output_path: Path,
    format_preset: str = "native",
    audio_path: Path | None = None,
    srt_path: Path | None = None,
    burn_subtitles: bool = False,
    headline: str = "",
    footer: str = "",
    loudnorm: bool = True,
    fps: int = 30,
    crf: int = 18,
    progress: ProgressFn = _noop_progress,
) -> dict[str, Any]:
    """Apply format framing (1080x830 / 1080x1920 / 1920x1080), audio mux, loudnorm, and subtitles."""
    ensure_directories()
    if not FFMPEG_EXE.is_file():
        raise RuntimeError(f"FFmpeg not found: {FFMPEG_EXE}")
    if not input_video.is_file():
        raise ValueError(f"Source video not found: {input_video}")

    preset = FORMAT_PRESETS.get(format_preset, FORMAT_PRESETS["native"])
    preset_id = preset["id"]
    out_w, out_h = int(preset["width"]), int(preset["height"])

    tmp_dir = BUILDS_DIR / f"pp_{uuid.uuid4().hex[:8]}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    try:
        local_video = tmp_dir / f"src{input_video.suffix.lower() or '.mp4'}"
        shutil.copyfile(input_video, local_video)

        vid_dur = get_media_duration(local_video)
        target_dur = vid_dur
        local_audio: Path | None = None
        if audio_path and audio_path.is_file():
            local_audio = tmp_dir / f"audio{audio_path.suffix.lower() or '.mp3'}"
            shutil.copyfile(audio_path, local_audio)
            aud_dur = get_media_duration(local_audio)
            # Hold final frame smoothly if narration runs longer than the clip.
            if aud_dur > vid_dur + 0.1:
                target_dur = aud_dur + 0.35

        local_ass: Path | None = None
        if burn_subtitles and srt_path and srt_path.is_file():
            srt_content = srt_path.read_text(encoding="utf-8", errors="ignore").strip()
            if "-->" in srt_content:
                ass_content = _srt_to_ass(srt_content, out_w, out_h, preset_id)
                local_ass = tmp_dir / "captions.ass"
                local_ass.write_text(ass_content, encoding="utf-8")

        overlay_png = _create_frame_overlay_png(
            preset_id=preset_id,
            width=out_w,
            height=out_h,
            headline=headline,
            footer=footer,
            output_path=tmp_dir / "overlay.png",
        )

        # Build filter graph using relative filenames (cwd=tmp_dir) to avoid Windows escaping issues.
        extra_pad = max(0.0, target_dur - vid_dur)
        chain_steps: list[str] = []
        if extra_pad > 0.05:
            chain_steps.append(f"tpad=stop_mode=clone:stop_duration={extra_pad:.3f}")

        if preset_id == "shorts":
            chain_steps.append("scale=1080:830:flags=lanczos")
            chain_steps.append("pad=1080:1920:0:545:color=0x0A0A0A")
        elif preset_id == "landscape":
            chain_steps.append(
                "scale=1920:900:force_original_aspect_ratio=decrease:flags=lanczos"
            )
            chain_steps.append("pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0A0A0A")
        else:
            chain_steps.append(f"scale={out_w}:{out_h}:flags=lanczos")

        chain_steps.append(f"fps={int(fps)}")
        filter_parts: list[str] = [f"[0:v]{','.join(chain_steps)}[vbase]"]
        current_label = "[vbase]"

        args = [str(FFMPEG_EXE), "-v", "error", "-y", "-i", local_video.name]
        next_idx = 1

        audio_idx: int | None = None
        if local_audio:
            args += ["-i", local_audio.name]
            audio_idx = next_idx
            next_idx += 1

        if overlay_png and overlay_png.is_file():
            args += ["-i", overlay_png.name]
            ov_idx = next_idx
            next_idx += 1
            filter_parts.append(f"{current_label}[{ov_idx}:v]overlay=0:0[vov]")
            current_label = "[vov]"

        if local_ass:
            filter_parts.append(f"{current_label}ass=captions.ass[vsub]")
            current_label = "[vsub]"

        filter_parts.append(f"{current_label}format=yuv420p[vout]")

        args += ["-filter_complex", ";".join(filter_parts), "-map", "[vout]"]
        if audio_idx is not None:
            args += ["-map", f"{audio_idx}:a:0"]
            if loudnorm:
                args += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11,apad"]
            else:
                args += ["-af", "apad"]
            args += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        else:
            args += ["-an"]

        args += [
            "-t",
            f"{target_dur:.3f}",
            "-c:v",
            "libx264",
            "-crf",
            str(crf),
            "-preset",
            "medium",
            "-movflags",
            "+faststart",
            str(output_path),
        ]

        progress(f"FFmpeg post-processing ({out_w}×{out_h}, {fps}fps)...", 75)
        _run_cmd(
            args,
            log_path=LOGS_DIR / f"{output_path.stem}-ffmpeg.log",
            cwd=tmp_dir,
            timeout=600,
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    info = probe_media(output_path)
    return {
        "output_filename": output_path.name,
        "output_path": str(output_path),
        "output_url": f"/exports/{output_path.name}",
        "format": preset_id,
        "width": out_w,
        "height": out_h,
        "duration": round(float(info.get("format", {}).get("duration", 0.0)), 3),
        "size_bytes": output_path.stat().st_size,
        "probe": info,
    }


def render_composition(
    slug: str,
    variables: dict[str, Any] | None = None,
    quality: str = "looks",
    fps: int = 30,
    format_preset: str = "native",
    image_file: str | None = None,
    recording_file: str | None = None,
    run_check: bool = True,
    enforce_limits: bool = True,
    tts_text: str = "",
    voice: str = "ko-KR-SunHiNeural",
    tts_rate: str = "+0%",
    audio_file: str | None = None,
    srt_file: str | None = None,
    use_whisper: bool = False,
    whisper_model: str = "small",
    burn_subtitles: bool = False,
    headline: str = "",
    footer: str = "",
    loudnorm: bool = True,
    output_name: str | None = None,
    workers: int = 1,
    strip_branding: bool = True,
    progress: ProgressFn = _noop_progress,
) -> dict[str, Any]:
    """End-to-end single-clip pipeline: stage -> check -> HyperFrames render -> TTS/Whisper -> FFmpeg."""
    ensure_directories()
    if not HYPERFRAMES_CMD.is_file():
        raise RuntimeError(f"HyperFrames CLI not found: {HYPERFRAMES_CMD}")

    chosen_quality = quality if quality in ALLOWED_QUALITIES else "looks"
    chosen_fps = 60 if int(fps) >= 50 else 30
    chosen_workers = max(1, min(4, int(workers)))

    progress(f"Staging template '{slug}'...", 10)
    build_dir, template, staged_vars = stage_composition(
        slug=slug,
        variables=variables,
        image_file=image_file,
        recording_file=recording_file,
        enforce_limits=enforce_limits,
        strip_branding=strip_branding,
    )

    stamp = time.strftime("%Y%m%d_%H%M%S")
    stem = _safe_filename(output_name or f"{slug}_{format_preset}_{stamp}", slug)
    raw_mp4 = build_dir / "raw_render.mp4"
    final_mp4 = EXPORTS_DIR / f"{stem}.mp4"

    if run_check:
        progress("Running HyperFrames verification (check)...", 20)
        try:
            _run_cmd(
                [
                    str(HYPERFRAMES_CMD),
                    "check",
                    str(build_dir),
                    "--samples",
                    "5",
                    "--timeout",
                    "45000",
                    "--json",
                ],
                log_path=LOGS_DIR / f"{stem}-check.json",
                timeout=300,
            )
        except RuntimeError as exc:
            # Record audit warning in log without losing ability to diagnose.
            progress(f"Check reported issues; inspect log {stem}-check.json", 25)
            raise RuntimeError(f"HyperFrames check failed for '{slug}': {exc}") from exc

    progress(f"Rendering '{slug}' ({chosen_quality}, {chosen_fps}fps)...", 40)
    render_args = [
        str(HYPERFRAMES_CMD),
        "render",
        str(build_dir),
        "--quality",
        chosen_quality,
        "--fps",
        str(chosen_fps),
        "--workers",
        str(chosen_workers),
        "-o",
        str(raw_mp4),
    ]
    vars_file = build_dir / "variables.json"
    if vars_file.is_file():
        render_args += ["--variables-file", str(vars_file)]

    _run_cmd(render_args, log_path=LOGS_DIR / f"{stem}-render.log", timeout=900)
    if not raw_mp4.is_file() or raw_mp4.stat().st_size == 0:
        raise RuntimeError("HyperFrames finished without producing a non-empty MP4.")

    # Optional TTS narration or user-supplied audio.
    resolved_audio: Path | None = None
    resolved_srt: Path | None = None
    tts_result: dict[str, Any] | None = None
    whisper_result: dict[str, Any] | None = None

    if tts_text.strip():
        tts_result = synthesize_tts(
            text=tts_text,
            voice=voice,
            rate=tts_rate,
            output_stem=stem,
            progress=progress,
        )
        resolved_audio = Path(tts_result["audio_path"])
        if tts_result.get("srt_path"):
            resolved_srt = Path(tts_result["srt_path"])
    elif audio_file:
        candidate = (AUDIO_DIR / Path(audio_file).name)
        if candidate.is_file():
            resolved_audio = candidate
        else:
            resolved_audio = _resolve_local_upload(audio_file)

    if srt_file:
        candidate = AUDIO_DIR / Path(srt_file).name
        if candidate.is_file():
            resolved_srt = candidate
        else:
            resolved_srt = _resolve_local_upload(srt_file)

    if use_whisper and resolved_audio:
        whisper_result = transcribe_with_whisper(
            input_path=resolved_audio,
            language="ko" if voice.startswith("ko-") else "auto",
            model=whisper_model,
            output_format="srt",
            progress=progress,
        )
        resolved_srt = Path(whisper_result["subtitle_path"])

    needs_post = (
        format_preset != "native"
        or resolved_audio is not None
        or (burn_subtitles and resolved_srt is not None)
        or chosen_fps != 30
    )

    if needs_post:
        crf = 16 if chosen_quality == "delivery" else (18 if chosen_quality == "looks" else 23)
        post_result = postprocess_video(
            input_video=raw_mp4,
            output_path=final_mp4,
            format_preset=format_preset,
            audio_path=resolved_audio,
            srt_path=resolved_srt,
            burn_subtitles=burn_subtitles,
            headline=headline or template["title_ko"],
            footer=footer,
            loudnorm=loudnorm,
            fps=chosen_fps,
            crf=crf,
            progress=progress,
        )
    else:
        shutil.copyfile(raw_mp4, final_mp4)
        info = probe_media(final_mp4)
        post_result = {
            "output_filename": final_mp4.name,
            "output_path": str(final_mp4),
            "output_url": f"/exports/{final_mp4.name}",
            "format": "native",
            "width": template["size"][0],
            "height": template["size"][1],
            "duration": round(float(info.get("format", {}).get("duration", 0.0)), 3),
            "size_bytes": final_mp4.stat().st_size,
            "probe": info,
        }

    receipt = {
        "slug": slug,
        "output_filename": final_mp4.name,
        "output_sha256": _sha256(final_mp4),
        "quality": chosen_quality,
        "fps": chosen_fps,
        "format": format_preset,
        "variables": staged_vars,
        "tts": tts_result,
        "whisper": whisper_result,
        "created_at": time.time(),
    }
    write_json(RECEIPTS_DIR / f"{final_mp4.stem}.json", receipt)
    progress(f"Saved export: {final_mp4.name}", 100)
    return {**post_result, "receipt": receipt, "tts": tts_result, "whisper": whisper_result}


def _resolve_scene_source_video(
    scene: dict[str, Any],
    default_quality: str,
    default_fps: int,
    progress: ProgressFn,
    idx: int,
    total: int,
    strip_branding: bool = True,
) -> Path:
    """Produce or locate an MP4 clip for a single storyboard scene."""
    source_type = scene.get("source_type", "template")
    if source_type == "export" and scene.get("export_filename"):
        path = (EXPORTS_DIR / Path(str(scene["export_filename"])).name).resolve()
        if not path.is_relative_to(EXPORTS_DIR.resolve()) or not path.is_file():
            raise ValueError(f"Scene {idx + 1} export not found: {scene['export_filename']}")
        return path

    slug = str(scene.get("slug") or "")
    template = get_template(slug, include_internal_paths=True)
    if not template:
        raise ValueError(f"Scene {idx + 1} template not found: {slug}")

    # Fast path: reuse pre-rendered MP4 only when branding stripping is off and no custom overrides exist.
    has_custom = bool(scene.get("variables")) or bool(scene.get("image_file")) or bool(scene.get("recording_file"))
    if (
        not strip_branding
        and not has_custom
        and scene.get("use_prerendered", True)
        and template.get("prerendered_mp4_path")
        and Path(template["prerendered_mp4_path"]).is_file()
    ):
        progress(f"Scene {idx + 1}/{total}: using pre-rendered '{slug}'", int(10 + idx * (50 / max(total, 1))))
        return Path(template["prerendered_mp4_path"])

    progress(f"Scene {idx + 1}/{total}: rendering '{slug}'...", int(10 + idx * (50 / max(total, 1))))
    res = render_composition(
        slug=slug,
        variables=scene.get("variables") or {},
        quality=scene.get("quality") or default_quality,
        fps=int(scene.get("fps") or default_fps),
        format_preset="native",
        image_file=scene.get("image_file"),
        recording_file=scene.get("recording_file"),
        run_check=False,
        enforce_limits=False,
        strip_branding=strip_branding,
        output_name=f"seq_part_{idx + 1}_{slug}_{uuid.uuid4().hex[:4]}",
        progress=lambda msg, _p: progress(f"[S{idx + 1}] {msg}", None),
    )
    return Path(res["output_path"])


def render_sequence(
    scenes: list[dict[str, Any]],
    output_name: str = "shorts_sequence",
    format_preset: str = "shorts",
    quality: str = "looks",
    fps: int = 30,
    headline: str = "",
    footer: str = "",
    voice: str = "ko-KR-SunHiNeural",
    tts_rate: str = "+0%",
    burn_subtitles: bool = True,
    use_whisper: bool = False,
    whisper_model: str = "small",
    loudnorm: bool = True,
    strip_branding: bool = True,
    progress: ProgressFn = _noop_progress,
) -> dict[str, Any]:
    """Stitch multiple motion clips with per-scene TTS narration and subtitles into one MP4."""
    ensure_directories()
    if not scenes:
        raise ValueError("Add at least one scene to render a sequence.")
    if not FFMPEG_EXE.is_file():
        raise RuntimeError(f"FFmpeg not found: {FFMPEG_EXE}")

    chosen_fps = 60 if int(fps) >= 50 else 30
    crf = 16 if quality == "delivery" else (18 if quality == "looks" else 23)
    tmp_dir = BUILDS_DIR / f"seq_{uuid.uuid4().hex[:8]}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    normalized_parts: list[Path] = []
    combined_srt_blocks: list[str] = []
    timeline_offset = 0.0
    srt_index = 1

    try:
        total = len(scenes)
        for idx, scene in enumerate(scenes):
            src_video = _resolve_scene_source_video(
                scene, quality, chosen_fps, progress, idx, total, strip_branding=strip_branding
            )
            narration = str(scene.get("narration") or "").strip()
            scene_audio: Path | None = None
            scene_srt: Path | None = None
            if narration:
                tts = synthesize_tts(
                    text=narration,
                    voice=scene.get("voice") or voice,
                    rate=scene.get("rate") or tts_rate,
                    output_stem=f"seq_{idx + 1}",
                    progress=progress,
                )
                scene_audio = Path(tts["audio_path"])
                if tts.get("srt_path"):
                    scene_srt = Path(tts["srt_path"])

            vid_dur = get_media_duration(src_video)
            aud_dur = get_media_duration(scene_audio) if scene_audio else 0.0
            part_dur = max(vid_dur, aud_dur + (0.35 if aud_dur > 0 else 0.0))
            extra_pad = max(0.0, part_dur - vid_dur)

            part_path = tmp_dir / f"part_{idx:02d}.mp4"
            local_src = tmp_dir / f"src_{idx:02d}.mp4"
            shutil.copyfile(src_video, local_src)

            v_filters = []
            if extra_pad > 0.05:
                v_filters.append(f"tpad=stop_mode=clone:stop_duration={extra_pad:.3f}")
            v_filters += [
                "scale=1080:830:force_original_aspect_ratio=decrease:flags=lanczos",
                "pad=1080:830:(ow-iw)/2:(oh-ih)/2:color=0x0A0A0A",
                f"fps={chosen_fps}",
                "format=yuv420p",
            ]
            args = [str(FFMPEG_EXE), "-v", "error", "-y", "-i", local_src.name]
            if scene_audio:
                local_aud = tmp_dir / f"aud_{idx:02d}.mp3"
                shutil.copyfile(scene_audio, local_aud)
                args += ["-i", local_aud.name, "-af", "apad", "-map", "0:v:0", "-map", "1:a:0"]
            else:
                args += [
                    "-f",
                    "lavfi",
                    "-i",
                    "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                ]
            args += [
                "-vf",
                ",".join(v_filters),
                "-t",
                f"{part_dur:.3f}",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-preset",
                "fast",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-ac",
                "2",
                part_path.name,
            ]
            progress(f"Normalizing scene {idx + 1}/{total} ({part_dur:.1f}s)...", int(60 + idx * (15 / max(total, 1))))
            _run_cmd(args, cwd=tmp_dir, timeout=300)
            normalized_parts.append(part_path)

            if scene_srt and scene_srt.is_file():
                shifted, srt_index = _shift_srt(
                    scene_srt.read_text(encoding="utf-8", errors="ignore"),
                    timeline_offset,
                    srt_index,
                )
                if shifted:
                    combined_srt_blocks.append(shifted)
            timeline_offset += part_dur

        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.name}'" for p in normalized_parts) + "\n",
            encoding="utf-8",
        )
        merged_native = tmp_dir / "merged_native.mp4"
        progress("Concatenating scenes...", 80)
        _run_cmd(
            [
                str(FFMPEG_EXE),
                "-v",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                concat_list.name,
                "-c",
                "copy",
                merged_native.name,
            ],
            cwd=tmp_dir,
            timeout=300,
        )

        # Combine audio track extraction if Whisper refinement is requested.
        srt_path: Path | None = None
        if combined_srt_blocks:
            srt_path = AUDIO_DIR / f"{_safe_filename(output_name)}_{uuid.uuid4().hex[:5]}.srt"
            srt_path.write_text("\n\n".join(combined_srt_blocks) + "\n", encoding="utf-8")

        if use_whisper:
            extracted_wav = tmp_dir / "merged_audio.wav"
            _run_cmd(
                [str(FFMPEG_EXE), "-v", "error", "-y", "-i", merged_native.name, "-vn", extracted_wav.name],
                cwd=tmp_dir,
                timeout=120,
            )
            w_res = transcribe_with_whisper(
                input_path=extracted_wav,
                language="ko" if voice.startswith("ko-") else "auto",
                model=whisper_model,
                output_format="srt",
                progress=progress,
            )
            srt_path = Path(w_res["subtitle_path"])

        stamp = time.strftime("%Y%m%d_%H%M%S")
        final_mp4 = EXPORTS_DIR / f"{_safe_filename(output_name)}_{format_preset}_{stamp}.mp4"
        has_any_audio = any(str(s.get("narration") or "").strip() for s in scenes)
        audio_in: Path | None = None
        if has_any_audio:
            audio_in = tmp_dir / "merged_audio.m4a"
            _run_cmd(
                [
                    str(FFMPEG_EXE),
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    merged_native.name,
                    "-vn",
                    "-c:a",
                    "copy",
                    audio_in.name,
                ],
                cwd=tmp_dir,
                timeout=120,
            )

        result = postprocess_video(
            input_video=merged_native,
            output_path=final_mp4,
            format_preset=format_preset,
            audio_path=audio_in,
            srt_path=srt_path,
            burn_subtitles=burn_subtitles and bool(srt_path),
            headline=headline,
            footer=footer,
            loudnorm=loudnorm,
            fps=chosen_fps,
            crf=crf,
            progress=progress,
        )
        result["srt_filename"] = srt_path.name if srt_path else None
        result["srt_url"] = f"/audio/{srt_path.name}" if srt_path else None
        result["scene_count"] = len(scenes)
        return result
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _format_srt_ts(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _parse_srt_ts(raw: str) -> float:
    hms, ms = raw.strip().replace(".", ",").split(",")
    h, m, s = [int(x) for x in hms.split(":")]
    return h * 3600 + m * 60 + s + int(ms) / 1000.0


def _shift_srt(srt_text: str, offset: float, start_index: int) -> tuple[str, int]:
    """Offset all timestamps in an SRT snippet and renumber sequentially."""
    blocks: list[str] = []
    idx = start_index
    for chunk in re.split(r"\n\s*\n", srt_text.replace("\r\n", "\n").strip()):
        lines = [ln for ln in chunk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        timing_line_idx = 1 if "-->" in lines[1] else (0 if "-->" in lines[0] else -1)
        if timing_line_idx < 0:
            continue
        start_raw, end_raw = [x.strip() for x in lines[timing_line_idx].split("-->", 1)]
        try:
            start_s = _parse_srt_ts(start_raw) + offset
            end_s = _parse_srt_ts(end_raw.split()[0]) + offset
        except ValueError:
            continue
        text_lines = lines[timing_line_idx + 1 :]
        if text_lines:
            blocks.append(f"{idx}\n{_format_srt_ts(start_s)} --> {_format_srt_ts(end_s)}\n" + "\n".join(text_lines))
            idx += 1
    return "\n\n".join(blocks), idx


def list_exports() -> list[dict[str, Any]]:
    """List exported MP4 files sorted newest first."""
    ensure_directories()
    items: list[dict[str, Any]] = []
    for path in sorted(EXPORTS_DIR.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True):
        receipt_path = RECEIPTS_DIR / f"{path.stem}.json"
        receipt = None
        if receipt_path.is_file():
            try:
                receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                receipt = None
        items.append(
            {
                "filename": path.name,
                "url": f"/exports/{path.name}",
                "size_bytes": path.stat().st_size,
                "modified_at": path.stat().st_mtime,
                "format": receipt.get("format") if isinstance(receipt, dict) else "unknown",
                "slug": receipt.get("slug") if isinstance(receipt, dict) else None,
                "fps": receipt.get("fps") if isinstance(receipt, dict) else None,
            }
        )
    return items


def list_audio_files() -> list[dict[str, Any]]:
    """List generated TTS/Whisper audio and subtitle artifacts."""
    ensure_directories()
    items: list[dict[str, Any]] = []
    for path in sorted(AUDIO_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if path.is_file() and path.suffix.lower() in {".mp3", ".wav", ".m4a", ".srt", ".vtt", ".txt"}:
            items.append(
                {
                    "filename": path.name,
                    "ext": path.suffix.lower().lstrip("."),
                    "url": f"/audio/{path.name}",
                    "size_bytes": path.stat().st_size,
                    "modified_at": path.stat().st_mtime,
                }
            )
    return items


def list_uploads() -> list[dict[str, Any]]:
    """List user-uploaded image/video/audio assets."""
    ensure_directories()
    items: list[dict[str, Any]] = []
    for path in sorted(UPLOADS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        kind = "image" if ext in ALLOWED_IMAGE_EXTS else ("video" if ext in ALLOWED_VIDEO_EXTS else "audio")
        items.append(
            {
                "filename": path.name,
                "kind": kind,
                "url": f"/uploads/{path.name}",
                "size_bytes": path.stat().st_size,
                "modified_at": path.stat().st_mtime,
            }
        )
    return items
