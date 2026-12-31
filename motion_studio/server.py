"""Zero-install Python stdlib HTTP server powering Full Studio (Plan A) and Core Studio (Plan B)."""

from __future__ import annotations

import argparse
import html as html_lib
import json
import mimetypes
import os
import re
import subprocess
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .ai_logic import (
    generate_custom_composition,
    plan_storyboard_from_script,
    suggest_template_variables,
)
from .config import (
    APP_ROOT,
    AUDIO_DIR,
    DEFAULT_STREAMLIT_PORT,
    DEFAULT_STUDIO_PORT,
    DEFAULT_TTS_VOICES,
    EXPORTS_DIR,
    FORMAT_PRESETS,
    PACK_DIRS,
    PREVIEWS_DIR,
    PROJECTS_FILE,
    UPLOADS_DIR,
    WEB_DIR,
    WORKSPACE_ROOT,
    check_tooling_status,
    ensure_directories,
    find_free_port,
    get_public_settings,
    read_json,
    save_settings,
    write_json,
)
from .data_parser import (
    get_catalog_summary,
    get_recipes,
    get_template,
    is_valid_slug,
    load_catalog,
    toggle_favorite,
)
from .jobs import job_manager
from .video_engine import (
    list_audio_files,
    list_exports,
    list_uploads,
    postprocess_video,
    render_composition,
    render_sequence,
    stage_preview,
    strip_branding_from_html,
    synthesize_tts,
    transcribe_with_whisper,
)

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("video/mp4", ".mp4")

_STREAMLIT_PROC: subprocess.Popen[str] | None = None
_STREAMLIT_URL: str | None = None


def _safe_under(root: Path, rel_path: str) -> Path | None:
    """Resolve a URL relative path strictly within root, blocking traversal."""
    cleaned = urllib.parse.unquote(rel_path).lstrip("/")
    if not cleaned or ".." in Path(cleaned).parts:
        return None
    target = (root / cleaned).resolve()
    try:
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            return None
    except ValueError:
        return None
    return target


class MotionStudioHandler(BaseHTTPRequestHandler):
    """REST API + static asset + Range-streaming MP4 handler for Motion Studio."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console output crisp and non-noisy during polling.
        if args and isinstance(args[0], str) and ("/api/jobs" in args[0] or "/favicon" in args[0]):
            return
        sys.stdout.write(f"[Studio] {self.address_string()} - {format % args}\n")

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_error_json(self, message: str, status: int = 400) -> None:
        self._send_json({"error": message}, status=status)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        return data if isinstance(data, dict) else {}

    def _send_preview_html(self, path: Path, strip_branding: bool = True) -> None:
        raw = path.read_text(encoding="utf-8", errors="replace")
        if strip_branding:
            raw = strip_branding_from_html(raw)
        # HyperFrames pre-initializes window.__timelines and sizes the viewport to 1080x830;
        # mirror both so #stage { height: 100% } never collapses to 0px in standalone iframes.
        shim = (
            "<script>window.__timelines=window.__timelines||{};</script>"
            "<style id='cha-preview-shim'>html,body{width:1080px;height:830px;margin:0;overflow:hidden;background:#0a0a0a;}</style>"
        )
        if re.search(r"<head[^>]*>", raw, re.I):
            patched = re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + shim, raw, count=1, flags=re.I)
        else:
            patched = shim + raw
        body = patched.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, allow_cache: bool = False) -> None:
        mime, _ = mimetypes.guess_type(str(path))
        content_type = mime or "application/octet-stream"
        if content_type.startswith(("text/", "application/javascript", "application/json")):
            if "charset=" not in content_type:
                content_type += "; charset=utf-8"
        file_size = path.stat().st_size
        range_header = self.headers.get("Range")

        if range_header and range_header.startswith("bytes="):
            match = re.match(r"bytes=(\d*)-(\d*)", range_header.strip())
            if match:
                start = int(match.group(1)) if match.group(1) else 0
                end = int(match.group(2)) if match.group(2) else file_size - 1
                end = min(end, file_size - 1)
                if start >= file_size or start > end:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                chunk_len = end - start + 1
                self.send_response(HTTPStatus.PARTIAL_CONTENT)
                self.send_header("Content-Type", content_type)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(chunk_len))
                self.end_headers()
                with path.open("rb") as handle:
                    handle.seek(start)
                    remaining = chunk_len
                    while remaining > 0:
                        data = handle.read(min(65536, remaining))
                        if not data:
                            break
                        self.wfile.write(data)
                        remaining -= len(data)
                return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(file_size))
        self.send_header(
            "Cache-Control",
            "public, max-age=3600" if allow_cache else "no-store",
        )
        self.end_headers()
        with path.open("rb") as handle:
            while chunk := handle.read(65536):
                self.wfile.write(chunk)

    def _serve_manual_html(self) -> None:
        manual_path = WORKSPACE_ROOT / "MANUAL_KO.md"
        if not manual_path.is_file():
            self._send_error_json("MANUAL_KO.md not found", 404)
            return
        raw_md = manual_path.read_text(encoding="utf-8")
        escaped = html_lib.escape(raw_md)
        page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Hwang Motion Studio · Manual (KO)</title>
<link rel="stylesheet" href="/static/styles.css" />
<style>
.manual-wrap {{ max-width: 1020px; margin: 0 auto; padding: 36px 24px 80px; }}
.manual-bar {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:24px; border-bottom:1px solid var(--border-2); padding-bottom:16px; }}
.manual-pre {{ white-space: pre-wrap; word-break: keep-all; line-height: 1.75; background: var(--surface-1); border: 1px solid var(--border-2); border-radius: 14px; padding: 28px; font-family: var(--mono); font-size: 13.5px; color: var(--fg-2); }}
</style>
</head>
<body>
<div class="manual-wrap">
  <div class="manual-bar">
    <div><span class="rail-tag">DOCUMENTATION · MANUAL_KO.MD</span><h1 style="margin:6px 0 0;font-size:28px;">제작 상세 매뉴얼</h1></div>
    <div style="display:flex;gap:10px;">
      <a class="btn btn-secondary" href="/">← Full Studio (A안)</a>
      <a class="btn btn-secondary" href="/b-studio">Core Studio (B안)</a>
      <a class="btn btn-primary" href="/manual/raw" download="MANUAL_KO.md">Download .md</a>
    </div>
  </div>
  <pre class="manual-pre">{escaped}</pre>
</div>
</body>
</html>"""
        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/healthz":
            self._send_json({"ok": True})
            return
        if path == "/" or path == "/index.html":
            self._send_file(WEB_DIR / "index.html")
            return
        if path in ("/b-studio", "/b-studio/", "/b-studio.html"):
            self._send_file(WEB_DIR / "b_studio.html")
            return
        if path == "/manual":
            self._serve_manual_html()
            return
        if path == "/manual/raw":
            manual_path = WORKSPACE_ROOT / "MANUAL_KO.md"
            if manual_path.is_file():
                self._send_file(manual_path)
            else:
                self._send_error_json("MANUAL_KO.md not found", 404)
            return
        if path.startswith("/static/"):
            target = _safe_under(WEB_DIR, path[len("/static/") :])
            if target:
                self._send_file(target)
            else:
                self._send_error_json("Not found", 404)
            return
        if path.startswith("/brand/"):
            rest = path[len("/brand/") :]
            if "/" in rest:
                pack_name, sub = rest.split("/", 1)
                brand_root = PACK_DIRS.get(pack_name, {}).get("brand")
                if brand_root:
                    target = _safe_under(brand_root, sub)
                    if target:
                        self._send_file(target, allow_cache=True)
                        return
            self._send_error_json("Brand asset not found", 404)
            return
        if path.startswith("/preview/"):
            rest = path[len("/preview/") :]
            if "/" in rest:
                slug, sub = rest.split("/", 1)
                tpl = get_template(slug, include_internal_paths=True)
                if tpl:
                    if sub.startswith("brand/"):
                        target = _safe_under(Path(tpl["brand_dir"]), sub[len("brand/") :])
                    else:
                        target = _safe_under(Path(tpl["piece_dir"]), sub)
                    if target:
                        if target.suffix.lower() == ".html":
                            keep_brand = query.get("keep_brand", ["0"])[0] == "1"
                            self._send_preview_html(target, strip_branding=not keep_brand)
                        else:
                            self._send_file(target)
                        return
            self._send_error_json("Preview asset not found", 404)
            return
        if path.startswith("/preview-live/"):
            target = _safe_under(PREVIEWS_DIR, path[len("/preview-live/") :])
            if target:
                if target.suffix.lower() == ".html":
                    keep_brand = query.get("keep_brand", ["0"])[0] == "1"
                    self._send_preview_html(target, strip_branding=not keep_brand)
                else:
                    self._send_file(target)
            else:
                self._send_error_json("Live preview not found", 404)
            return
        if path.startswith("/media/mp4/"):
            mp4_root = PACK_DIRS["immersive"]["mp4s"]
            target = _safe_under(mp4_root, path[len("/media/mp4/") :]) if mp4_root else None
            if target:
                self._send_file(target, allow_cache=True)
            else:
                self._send_error_json("MP4 not found", 404)
            return
        if path.startswith("/exports/"):
            target = _safe_under(EXPORTS_DIR, path[len("/exports/") :])
            if target:
                self._send_file(target)
            else:
                self._send_error_json("Export not found", 404)
            return
        if path.startswith("/audio/"):
            target = _safe_under(AUDIO_DIR, path[len("/audio/") :])
            if target:
                self._send_file(target)
            else:
                self._send_error_json("Audio/subtitle file not found", 404)
            return
        if path.startswith("/uploads/"):
            target = _safe_under(UPLOADS_DIR, path[len("/uploads/") :])
            if target:
                self._send_file(target)
            else:
                self._send_error_json("Upload not found", 404)
            return

        # --- JSON API GET routes ---
        if path == "/api/status":
            status = check_tooling_status()
            status["catalog"] = get_catalog_summary()
            status["settings"] = get_public_settings()
            status["streamlit_running"] = bool(
                _STREAMLIT_PROC and _STREAMLIT_PROC.poll() is None
            )
            status["streamlit_url"] = _STREAMLIT_URL if status["streamlit_running"] else None
            self._send_json(status)
            return
        if path == "/api/templates":
            items = load_catalog(include_internal_paths=False)
            q = (query.get("q", [""])[0] or "").strip().lower()
            pack = (query.get("pack", ["all"])[0] or "all").strip()
            family = (query.get("family", ["all"])[0] or "all").strip()
            fav_only = query.get("fav", ["0"])[0] == "1"
            filtered = []
            for item in items:
                if pack != "all" and item["pack"] != pack:
                    continue
                if family != "all" and item["family"] != family:
                    continue
                if fav_only and not item["favorite"]:
                    continue
                if q and q not in json.dumps(item, ensure_ascii=False).lower():
                    continue
                filtered.append(item)
            self._send_json({"count": len(filtered), "items": filtered})
            return
        if path.startswith("/api/templates/"):
            slug = path[len("/api/templates/") :].strip()
            tpl = get_template(slug, include_internal_paths=False)
            if tpl:
                self._send_json(tpl)
            else:
                self._send_error_json("Template not found", 404)
            return
        if path == "/api/recipes":
            self._send_json({"items": get_recipes()})
            return
        if path == "/api/voices":
            self._send_json({"items": DEFAULT_TTS_VOICES})
            return
        if path == "/api/formats":
            self._send_json({"items": list(FORMAT_PRESETS.values())})
            return
        if path == "/api/exports":
            self._send_json({"items": list_exports()})
            return
        if path == "/api/audio-files":
            self._send_json({"items": list_audio_files()})
            return
        if path == "/api/uploads":
            self._send_json({"items": list_uploads()})
            return
        if path == "/api/projects":
            self._send_json({"items": read_json(PROJECTS_FILE, [])})
            return
        if path == "/api/jobs":
            self._send_json({"items": job_manager.list_recent(40)})
            return
        if path.startswith("/api/jobs/"):
            job_id = path[len("/api/jobs/") :].strip()
            job = job_manager.get(job_id)
            if job:
                self._send_json(job)
            else:
                self._send_error_json("Job not found", 404)
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        self._send_error_json(f"Unknown route: {path}", 404)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            if path == "/api/upload":
                self._handle_binary_upload()
                return

            body = self._read_json_body()

            if path == "/api/favorites/toggle":
                slug = str(body.get("slug") or "")
                favs = toggle_favorite(slug)
                self._send_json({"favorites": favs})
                return

            if path == "/api/settings":
                updated = save_settings(body)
                self._send_json({"settings": get_public_settings(), "saved": bool(updated)})
                return

            if path == "/api/projects":
                projects = read_json(PROJECTS_FILE, [])
                if not isinstance(projects, list):
                    projects = []
                name = str(body.get("name") or "Untitled Sequence").strip()[:80]
                scenes = body.get("scenes") if isinstance(body.get("scenes"), list) else []
                record = {
                    "name": name,
                    "format": body.get("format", "shorts"),
                    "headline": body.get("headline", ""),
                    "footer": body.get("footer", ""),
                    "scenes": scenes,
                }
                projects = [p for p in projects if p.get("name") != name]
                projects.insert(0, record)
                write_json(PROJECTS_FILE, projects[:30])
                self._send_json({"saved": record, "items": projects[:30]})
                return

            if path == "/api/preview-stage":
                slug = str(body.get("slug") or "")
                result = stage_preview(
                    slug=slug,
                    variables=body.get("variables") if isinstance(body.get("variables"), dict) else {},
                    image_file=body.get("image_file") or None,
                    recording_file=body.get("recording_file") or None,
                    strip_branding=bool(body.get("strip_branding", True)),
                )
                self._send_json(result)
                return

            if path == "/api/render":
                slug = str(body.get("slug") or "")
                if not is_valid_slug(slug) or not get_template(slug, include_internal_paths=False):
                    self._send_error_json(f"Unknown template slug: {slug}", 404)
                    return
                fmt = str(body.get("format") or "native")
                job = job_manager.submit(
                    job_type="render",
                    title=f"Render {slug} ({fmt})",
                    meta={"slug": slug, "format": fmt},
                    worker=lambda log: render_composition(
                        slug=slug,
                        variables=body.get("variables") if isinstance(body.get("variables"), dict) else {},
                        quality=str(body.get("quality") or "looks"),
                        fps=int(body.get("fps") or 30),
                        format_preset=fmt,
                        image_file=body.get("image_file") or None,
                        recording_file=body.get("recording_file") or None,
                        run_check=bool(body.get("run_check", True)),
                        enforce_limits=bool(body.get("enforce_limits", True)),
                        tts_text=str(body.get("tts_text") or ""),
                        voice=str(body.get("voice") or "ko-KR-SunHiNeural"),
                        tts_rate=str(body.get("tts_rate") or "+0%"),
                        audio_file=body.get("audio_file") or None,
                        srt_file=body.get("srt_file") or None,
                        use_whisper=bool(body.get("use_whisper", False)),
                        whisper_model=str(body.get("whisper_model") or "small"),
                        burn_subtitles=bool(body.get("burn_subtitles", False)),
                        headline=str(body.get("headline") or ""),
                        footer=str(body.get("footer") or ""),
                        loudnorm=bool(body.get("loudnorm", True)),
                        output_name=body.get("output_name") or None,
                        workers=int(body.get("workers") or 1),
                        strip_branding=bool(body.get("strip_branding", True)),
                        progress=log,
                    ),
                )
                self._send_json(job, status=202)
                return

            if path == "/api/tts":
                text = str(body.get("text") or "")
                voice = str(body.get("voice") or "ko-KR-SunHiNeural")
                job = job_manager.submit(
                    job_type="tts",
                    title=f"Edge TTS ({voice})",
                    worker=lambda log: synthesize_tts(
                        text=text,
                        voice=voice,
                        rate=str(body.get("rate") or "+0%"),
                        pitch=str(body.get("pitch") or "+0Hz"),
                        output_stem=body.get("output_stem") or None,
                        progress=log,
                    ),
                )
                self._send_json(job, status=202)
                return

            if path == "/api/whisper":
                source_kind = str(body.get("source_kind") or "audio")
                filename = Path(str(body.get("filename") or "")).name
                folder = {"audio": AUDIO_DIR, "export": EXPORTS_DIR, "upload": UPLOADS_DIR}.get(
                    source_kind, AUDIO_DIR
                )
                target = (folder / filename).resolve()
                if not target.is_relative_to(folder.resolve()) or not target.is_file():
                    self._send_error_json(f"Source file not found: {filename}", 404)
                    return
                model = str(body.get("model") or "small")
                lang = str(body.get("language") or "ko")
                fmt = str(body.get("format") or "srt")
                job = job_manager.submit(
                    job_type="whisper",
                    title=f"Whisper ({model}) · {filename}",
                    worker=lambda log: transcribe_with_whisper(
                        input_path=target,
                        language=lang,
                        model=model,
                        output_format=fmt,
                        progress=log,
                    ),
                )
                self._send_json(job, status=202)
                return

            if path == "/api/mux":
                source_kind = str(body.get("source_kind") or "export")
                video_name = Path(str(body.get("video_filename") or "")).name
                video_root = (
                    PACK_DIRS["immersive"]["mp4s"]
                    if source_kind == "prerendered"
                    else (UPLOADS_DIR if source_kind == "upload" else EXPORTS_DIR)
                )
                video_path = (video_root / video_name).resolve() if video_root else None
                if not video_path or not video_path.is_file():
                    self._send_error_json(f"Video not found: {video_name}", 404)
                    return
                audio_name = Path(str(body.get("audio_filename") or "")).name
                audio_path = (
                    (AUDIO_DIR / audio_name)
                    if audio_name and (AUDIO_DIR / audio_name).is_file()
                    else ((UPLOADS_DIR / audio_name) if audio_name and (UPLOADS_DIR / audio_name).is_file() else None)
                )
                srt_name = Path(str(body.get("srt_filename") or "")).name
                srt_path = (
                    (AUDIO_DIR / srt_name)
                    if srt_name and (AUDIO_DIR / srt_name).is_file()
                    else ((UPLOADS_DIR / srt_name) if srt_name and (UPLOADS_DIR / srt_name).is_file() else None)
                )
                fmt = str(body.get("format") or "shorts")
                out_stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", Path(str(body.get("output_name") or f"mux_{video_path.stem}")).stem)[:60]
                out_path = EXPORTS_DIR / f"{out_stem}_{fmt}.mp4"
                job = job_manager.submit(
                    job_type="mux",
                    title=f"FFmpeg {fmt} · {video_name}",
                    worker=lambda log: postprocess_video(
                        input_video=video_path,
                        output_path=out_path,
                        format_preset=fmt,
                        audio_path=audio_path,
                        srt_path=srt_path,
                        burn_subtitles=bool(body.get("burn_subtitles", False)),
                        headline=str(body.get("headline") or ""),
                        footer=str(body.get("footer") or ""),
                        loudnorm=bool(body.get("loudnorm", True)),
                        fps=int(body.get("fps") or 30),
                        crf=int(body.get("crf") or 18),
                        progress=log,
                    ),
                )
                self._send_json(job, status=202)
                return

            if path == "/api/sequence/render":
                scenes = body.get("scenes") if isinstance(body.get("scenes"), list) else []
                fmt = str(body.get("format") or "shorts")
                name = str(body.get("output_name") or "shorts_sequence")
                job = job_manager.submit(
                    job_type="sequence",
                    title=f"Sequence ({len(scenes)} scenes · {fmt})",
                    worker=lambda log: render_sequence(
                        scenes=scenes,
                        output_name=name,
                        format_preset=fmt,
                        quality=str(body.get("quality") or "looks"),
                        fps=int(body.get("fps") or 30),
                        headline=str(body.get("headline") or ""),
                        footer=str(body.get("footer") or ""),
                        voice=str(body.get("voice") or "ko-KR-SunHiNeural"),
                        tts_rate=str(body.get("tts_rate") or "+0%"),
                        burn_subtitles=bool(body.get("burn_subtitles", True)),
                        use_whisper=bool(body.get("use_whisper", False)),
                        whisper_model=str(body.get("whisper_model") or "small"),
                        loudnorm=bool(body.get("loudnorm", True)),
                        strip_branding=bool(body.get("strip_branding", True)),
                        progress=log,
                    ),
                )
                self._send_json(job, status=202)
                return

            if path == "/api/ai/suggest-vars":
                res = suggest_template_variables(
                    slug=str(body.get("slug") or ""),
                    script_text=str(body.get("script") or ""),
                    language=str(body.get("language") or "ko"),
                    model=body.get("model") or None,
                    api_key=body.get("api_key") or None,
                )
                self._send_json(res)
                return

            if path == "/api/ai/storyboard":
                res = plan_storyboard_from_script(
                    script_text=str(body.get("script") or ""),
                    scene_count=int(body.get("scene_count") or 3),
                    model=body.get("model") or None,
                    api_key=body.get("api_key") or None,
                )
                self._send_json(res)
                return

            if path == "/api/ai/generate-piece":
                slug = str(body.get("slug") or "custom-ai-scene")
                job = job_manager.submit(
                    job_type="ai-piece",
                    title=f"AI Generate {slug}",
                    worker=lambda log: (
                        log("Calling Gemini API to generate deterministic HyperFrames composition...", 25),
                        generate_custom_composition(
                            slug=slug,
                            title_ko=str(body.get("title_ko") or ""),
                            idea_prompt=str(body.get("prompt") or ""),
                            duration=float(body.get("duration") or 8.0),
                            model=body.get("model") or None,
                            api_key=body.get("api_key") or None,
                        ),
                    )[1],
                )
                self._send_json(job, status=202)
                return

            if path == "/api/launch-streamlit":
                self._send_json(launch_streamlit_app())
                return

            self._send_error_json(f"Unknown route: {path}", 404)
        except Exception as exc:
            self._send_error_json(str(exc), 400)

    def do_DELETE(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/api/exports/"):
            filename = Path(urllib.parse.unquote(parsed.path[len("/api/exports/") :])).name
            target = (EXPORTS_DIR / filename).resolve()
            if not target.is_relative_to(EXPORTS_DIR.resolve()) or not target.is_file():
                self._send_error_json("Export not found", 404)
                return
            target.unlink()
            self._send_json({"deleted": filename})
            return
        if parsed.path.startswith("/api/jobs/"):
            job_id = urllib.parse.unquote(parsed.path[len("/api/jobs/") :]).strip()
            ok, reason = job_manager.delete(job_id)
            if ok:
                self._send_json({"deleted": job_id})
                return
            if reason == "active":
                self._send_error_json(
                    "Cannot delete an active job while it is queued or running.", 409
                )
                return
            self._send_error_json("Job not found", 404)
            return
        self._send_error_json("Not found", 404)

    def _handle_binary_upload(self) -> None:
        ensure_directories()
        raw_name = urllib.parse.unquote(self.headers.get("X-Filename") or "upload.bin")
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 250 * 1024 * 1024:
            self._send_error_json("Upload size must be between 1 byte and 250 MB.", 400)
            return
        safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", Path(raw_name).name)
        if not safe_name:
            safe_name = "upload.bin"
        dest = UPLOADS_DIR / safe_name
        if dest.exists():
            dest = UPLOADS_DIR / f"{dest.stem}_{int(len(list(UPLOADS_DIR.iterdir())))}{dest.suffix}"
        remaining = length
        with dest.open("wb") as handle:
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                handle.write(chunk)
                remaining -= len(chunk)
        self._send_json(
            {
                "filename": dest.name,
                "url": f"/uploads/{dest.name}",
                "size_bytes": dest.stat().st_size,
            }
        )


def launch_streamlit_app() -> dict[str, Any]:
    """Launch Plan B Streamlit app on a free port if Streamlit is installed."""
    global _STREAMLIT_PROC, _STREAMLIT_URL
    status = check_tooling_status()
    if not status["python"]["streamlit"]:
        err_detail = status["python"].get("streamlit_error", "")
        is_import_mismatch = "starlette" in err_detail.lower() or "ImportError" in err_detail
        install_cmd = "pip install -U starlette streamlit" if is_import_mismatch else "pip install streamlit"
        msg = (
            f"Streamlit is installed but failed to import ({err_detail}). Run '{install_cmd}' once, then click Launch again."
            if is_import_mismatch
            else "Streamlit is not installed yet. Run 'pip install streamlit' once, then click Launch again (or run start_streamlit_b.bat)."
        )
        return {
            "started": False,
            "reason": "streamlit_import_error" if is_import_mismatch else "streamlit_not_installed",
            "install_command": install_cmd,
            "error_detail": err_detail,
            "app_file": str(APP_ROOT / "streamlit_app.py"),
            "batch_file": str(WORKSPACE_ROOT / "start_streamlit_b.bat"),
            "message": msg,
        }

    if _STREAMLIT_PROC and _STREAMLIT_PROC.poll() is None and _STREAMLIT_URL:
        return {"started": True, "already_running": True, "url": _STREAMLIT_URL}

    port = find_free_port(DEFAULT_STREAMLIT_PORT)
    url = f"http://127.0.0.1:{port}"
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(APP_ROOT / "streamlit_app.py"),
        "--server.port",
        str(port),
        "--server.address",
        "127.0.0.1",
        "--server.headless",
        "true",
    ]
    _STREAMLIT_PROC = subprocess.Popen(
        cmd,
        cwd=str(WORKSPACE_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    _STREAMLIT_URL = url
    return {"started": True, "already_running": False, "url": url, "port": port}


def main() -> None:
    """Start the Motion Studio HTTP server (Render $PORT / 0.0.0.0 or local 3001-3999)."""
    env_port = os.environ.get("PORT", "").strip()
    default_host = os.environ.get("HOST", "0.0.0.0" if env_port else "127.0.0.1")
    default_port = int(env_port) if env_port.isdigit() else DEFAULT_STUDIO_PORT

    parser = argparse.ArgumentParser(description="Hwang Motion Studio Local Server")
    parser.add_argument("--port", type=int, default=default_port)
    parser.add_argument("--host", default=default_host)
    args = parser.parse_args()

    ensure_directories()
    # On managed PaaS (Render), bind strictly to the injected $PORT.
    port = args.port if env_port.isdigit() else find_free_port(args.port, args.host)
    server = ThreadingHTTPServer((args.host, port), MotionStudioHandler)
    print(f"============================================================", flush=True)
    print(f" Hwang Motion Studio (Plan A · Full Studio): http://{args.host}:{port}/", flush=True)
    print(f" CHA Core Studio   (Plan B · KO 1080x830): http://{args.host}:{port}/b-studio", flush=True)
    print(f" Manual (KO)                             : http://{args.host}:{port}/manual", flush=True)
    print(f"============================================================", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Motion Studio server.", flush=True)
        server.server_close()


if __name__ == "__main__":
    main()
