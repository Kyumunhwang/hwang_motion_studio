"""Global configuration, tool paths, port allocation, and JSON persistence."""

from __future__ import annotations

import json
import os
import shutil
import socket
import sys
import tempfile
from pathlib import Path
from typing import Any

WORKSPACE_ROOT: Path = Path(__file__).resolve().parents[1]
APP_ROOT: Path = Path(__file__).resolve().parent
WEB_DIR: Path = APP_ROOT / "web"
DATA_DIR: Path = APP_ROOT / "data"
CUSTOM_PIECES_DIR: Path = APP_ROOT / "custom_pieces"
UPLOADS_DIR: Path = APP_ROOT / "uploads"
WORK_DIR: Path = APP_ROOT / "workspace"
BUILDS_DIR: Path = WORK_DIR / "builds"
PREVIEWS_DIR: Path = WORK_DIR / "previews"
LOGS_DIR: Path = WORK_DIR / "logs"
RECEIPTS_DIR: Path = WORK_DIR / "receipts"
AUDIO_DIR: Path = WORK_DIR / "audio"
EXPORTS_DIR: Path = APP_ROOT / "exports"

# Read-only downloaded source packs (never modified in place).
PACK_DIRS: dict[str, dict[str, Path | None]] = {
    "generative": {
        "pieces": WORKSPACE_ROOT / "generative-5-source",
        "brand": WORKSPACE_ROOT / "generative-5-source" / "brand",
        "mp4s": None,
    },
    "remix": {
        "pieces": WORKSPACE_ROOT / "remix-7-source",
        "brand": WORKSPACE_ROOT / "remix-7-source" / "brand",
        "mp4s": None,
    },
    "immersive": {
        "pieces": WORKSPACE_ROOT / "immersive-61-source" / "scripts" / "motion-kit" / "pieces",
        "brand": WORKSPACE_ROOT / "immersive-61-source" / "scripts" / "motion-kit" / "brand",
        "mp4s": WORKSPACE_ROOT / "immersive-61-mp4" / "renders",
    },
    "custom": {
        "pieces": CUSTOM_PIECES_DIR,
        "brand": WORKSPACE_ROOT / "immersive-61-source" / "scripts" / "motion-kit" / "brand",
        "mp4s": None,
    },
}

def _resolve_binary(env_name: str, win_path: Path, cmd_name: str) -> Path:
    """Resolve a video engine binary cross-platform (env override -> Windows global path -> PATH)."""
    override = os.environ.get(env_name, "").strip()
    if override:
        return Path(override)
    if sys.platform == "win32" and win_path.is_file():
        return win_path
    found = shutil.which(cmd_name)
    if found:
        return Path(found)
    return win_path if sys.platform == "win32" else Path(cmd_name)


# Global video engine binaries (Windows 11 absolute paths locally; PATH binaries on Linux/Render).
_WIN_FFMPEG_DIR: Path = Path(
    r"C:\Users\hwang\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin"
)
FFMPEG_EXE: Path = _resolve_binary("FFMPEG_EXE", _WIN_FFMPEG_DIR / "ffmpeg.exe", "ffmpeg")
FFPROBE_EXE: Path = _resolve_binary("FFPROBE_EXE", _WIN_FFMPEG_DIR / "ffprobe.exe", "ffprobe")
FFMPEG_BIN_DIR: Path = FFMPEG_EXE.parent if FFMPEG_EXE.is_absolute() else _WIN_FFMPEG_DIR
EDGE_TTS_EXE: Path = _resolve_binary(
    "EDGE_TTS_EXE", Path(r"C:\DevTools\VideoEngine\venv\Scripts\edge-tts.exe"), "edge-tts"
)
WHISPER_EXE: Path = _resolve_binary(
    "WHISPER_EXE", Path(r"C:\DevTools\VideoEngine\venv\Scripts\whisper.exe"), "whisper"
)
HYPERFRAMES_CMD: Path = _resolve_binary(
    "HYPERFRAMES_CMD", Path(r"C:\Users\hwang\AppData\Roaming\npm\hyperframes.cmd"), "hyperframes"
)
ASS_KO_FONT: str = os.environ.get(
    "ASS_KO_FONT", "Malgun Gothic" if sys.platform == "win32" else "NanumGothic"
)

# Server port range enforced by repository policy (3001-3999, never 3000).
PORT_MIN: int = 3001
PORT_MAX: int = 3999
DEFAULT_STUDIO_PORT: int = 3410
DEFAULT_STREAMLIT_PORT: int = 3411

DEFAULT_TTS_VOICES: list[dict[str, str]] = [
    {"id": "ko-KR-SunHiNeural", "label": "Korean Female · SunHi (Default)", "lang": "ko"},
    {"id": "ko-KR-InJoonNeural", "label": "Korean Male · InJoon (Default)", "lang": "ko"},
    {"id": "ko-KR-HyunsuNeural", "label": "Korean Male · Hyunsu", "lang": "ko"},
    {"id": "en-US-AriaNeural", "label": "English Female · Aria", "lang": "en"},
    {"id": "en-US-GuyNeural", "label": "English Male · Guy", "lang": "en"},
]

FORMAT_PRESETS: dict[str, dict[str, Any]] = {
    "native": {
        "id": "native",
        "label_en": "Native Module (1080×830)",
        "label_ko": "원본 모듈 (1080×830)",
        "width": 1080,
        "height": 830,
        "description_en": "Original CHA Motion Kit media-box canvas for editors or web.",
        "description_ko": "편집기·웹 삽입용 원본 CHA 모션 미디어 박스 규격.",
    },
    "shorts": {
        "id": "shorts",
        "label_en": "YouTube Shorts / Reels (1080×1920 · 9:16)",
        "label_ko": "유튜브 쇼츠 / 릴스 (1080×1920 · 9:16)",
        "width": 1080,
        "height": 1920,
        "description_en": "Vertical #0A0A0A frame with top headline rail, centered 1080×830 motion, and bottom caption safe area.",
        "description_ko": "차콜 배경 + 상단 헤드라인 + 중앙 1080×830 모션 + 하단 자막 안전 영역.",
    },
    "landscape": {
        "id": "landscape",
        "label_en": "YouTube Landscape (1920×1080 · 16:9)",
        "label_ko": "유튜브 가로형 (1920×1080 · 16:9)",
        "width": 1920,
        "height": 1080,
        "description_en": "Widescreen #0A0A0A frame with scaled motion box and bottom caption safe area.",
        "description_ko": "차콜 와이드 배경 + 중앙 모션 배치 + 하단 자막 안전 영역.",
    },
}

DEFAULT_SETTINGS: dict[str, Any] = {
    "ui_language": "en",
    "default_quality": "looks",
    "default_fps": 30,
    "default_format": "native",
    "default_voice": "ko-KR-SunHiNeural",
    "default_whisper_model": "small",
    "default_gemini_model": "gemini-2.5-flash",
    "loudnorm_enabled": True,
    "workers": 1,
    "gemini_api_key": "",
}

SETTINGS_FILE: Path = DATA_DIR / "settings.json"
FAVORITES_FILE: Path = DATA_DIR / "favorites.json"
JOBS_FILE: Path = DATA_DIR / "jobs.json"
PROJECTS_FILE: Path = DATA_DIR / "projects.json"


def ensure_directories() -> None:
    """Create all runtime directories required by Motion Studio."""
    for directory in (
        DATA_DIR,
        CUSTOM_PIECES_DIR,
        UPLOADS_DIR,
        WORK_DIR,
        BUILDS_DIR,
        PREVIEWS_DIR,
        LOGS_DIR,
        RECEIPTS_DIR,
        AUDIO_DIR,
        EXPORTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)


def load_dotenv_key(key_name: str = "GEMINI_API_KEY") -> str:
    """Load an API key from process environment or workspace .env file."""
    env_val = os.environ.get(key_name) or os.environ.get("GOOGLE_API_KEY")
    if env_val:
        return env_val.strip()
    env_file = WORKSPACE_ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            k, v = stripped.split("=", 1)
            if k.strip() in (key_name, "GOOGLE_API_KEY"):
                return v.strip().strip('"').strip("'")
    return ""


def read_json(path: Path, default: Any) -> Any:
    """Read a UTF-8 JSON file safely, returning default on missing or corrupt data."""
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path: Path, payload: Any) -> None:
    """Atomically write UTF-8 JSON data to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=path.name + ".",
        suffix=".tmp",
        delete=False,
    ) as handle:
        handle.write(raw)
        tmp_path = Path(handle.name)
    tmp_path.replace(path)


def load_settings() -> dict[str, Any]:
    """Load persisted studio settings merged with defaults."""
    ensure_directories()
    stored = read_json(SETTINGS_FILE, {})
    merged = dict(DEFAULT_SETTINGS)
    if isinstance(stored, dict):
        merged.update(stored)
    return merged


def save_settings(updates: dict[str, Any]) -> dict[str, Any]:
    """Merge and persist studio settings without clearing existing API key on blank mask."""
    current = load_settings()
    for key, value in updates.items():
        if key not in DEFAULT_SETTINGS:
            continue
        if key == "gemini_api_key" and value is None:
            continue
        current[key] = value
    write_json(SETTINGS_FILE, current)
    return current


def get_public_settings() -> dict[str, Any]:
    """Return settings safe for HTTP responses (masks secrets)."""
    settings = load_settings()
    resolved_key = resolve_gemini_api_key()
    public = {k: v for k, v in settings.items() if k != "gemini_api_key"}
    public["gemini_configured"] = bool(resolved_key)
    public["gemini_key_source"] = (
        "settings"
        if settings.get("gemini_api_key")
        else ("env" if load_dotenv_key() else "none")
    )
    return public


def resolve_gemini_api_key(explicit_key: str | None = None) -> str:
    """Resolve Gemini API key from explicit arg, saved settings, or environment/.env."""
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    settings = load_settings()
    if isinstance(settings.get("gemini_api_key"), str) and settings["gemini_api_key"].strip():
        return settings["gemini_api_key"].strip()
    return load_dotenv_key("GEMINI_API_KEY")


def is_port_free(port: int, host: str = "127.0.0.1") -> bool:
    """Check whether a local TCP port is available for binding."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)
        try:
            sock.bind((host, port))
            return True
        except OSError:
            return False


def find_free_port(preferred: int = DEFAULT_STUDIO_PORT, host: str = "127.0.0.1") -> int:
    """Return the first available port in [preferred..PORT_MAX], wrapping to PORT_MIN."""
    candidates = list(range(max(PORT_MIN, preferred), PORT_MAX + 1)) + list(
        range(PORT_MIN, max(PORT_MIN, preferred))
    )
    for port in candidates:
        if is_port_free(port, host):
            return port
    raise RuntimeError(f"No free port found in range {PORT_MIN}-{PORT_MAX}")


def build_tool_env() -> dict[str, str]:
    """Ensure the global FFmpeg bin directory (when present) is prepended to PATH."""
    env = os.environ.copy()
    if FFMPEG_BIN_DIR.is_dir():
        ffmpeg_str = str(FFMPEG_BIN_DIR)
        existing_path = env.get("PATH", "")
        if ffmpeg_str.lower() not in existing_path.lower():
            env["PATH"] = f"{ffmpeg_str}{os.pathsep}{existing_path}"
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


_STREAMLIT_PROBE_CACHE: tuple[bool, str] | None = None


def _probe_streamlit() -> tuple[bool, str]:
    """Check Streamlit import health in an isolated subprocess without polluting server memory."""
    global _STREAMLIT_PROBE_CACHE
    if _STREAMLIT_PROBE_CACHE is not None:
        return _STREAMLIT_PROBE_CACHE
    import subprocess
    import sys

    try:
        proc = subprocess.run(
            [sys.executable, "-c", "import streamlit"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        if proc.returncode == 0:
            _STREAMLIT_PROBE_CACHE = (True, "")
        else:
            last_line = (proc.stderr or proc.stdout or "").strip().splitlines()
            _STREAMLIT_PROBE_CACHE = (False, last_line[-1] if last_line else "import failed")
    except Exception as exc:
        _STREAMLIT_PROBE_CACHE = (False, f"{type(exc).__name__}: {exc}")
    return _STREAMLIT_PROBE_CACHE


def check_tooling_status() -> dict[str, Any]:
    """Report availability of all global video tools, Python SDKs, and Streamlit."""
    streamlit_available, streamlit_error = _probe_streamlit()

    genai_available = False
    genai_version = ""
    try:
        import importlib.metadata

        genai_version = importlib.metadata.version("google-genai")
        genai_available = True
    except Exception:
        genai_available = False

    pil_available = shutil.which("python") is not None
    try:
        import importlib.util

        pil_available = importlib.util.find_spec("PIL") is not None
    except Exception:
        pil_available = False

    return {
        "tools": {
            "hyperframes": {"path": str(HYPERFRAMES_CMD), "exists": HYPERFRAMES_CMD.is_file()},
            "ffmpeg": {"path": str(FFMPEG_EXE), "exists": FFMPEG_EXE.is_file()},
            "ffprobe": {"path": str(FFPROBE_EXE), "exists": FFPROBE_EXE.is_file()},
            "edge_tts": {"path": str(EDGE_TTS_EXE), "exists": EDGE_TTS_EXE.is_file()},
            "whisper": {"path": str(WHISPER_EXE), "exists": WHISPER_EXE.is_file()},
        },
        "python": {
            "google_genai": genai_available,
            "google_genai_version": genai_version,
            "pillow": pil_available,
            "streamlit": streamlit_available,
            "streamlit_error": streamlit_error,
        },
        "gemini_configured": bool(resolve_gemini_api_key()),
        "ffmpeg_bin_dir": str(FFMPEG_BIN_DIR),
        "workspace_root": str(WORKSPACE_ROOT),
    }


def resolve_windows_ko_font(bold: bool = False) -> Path | None:
    """Locate a reliable Korean TrueType/OpenType font on Windows or Linux (Render)."""
    if sys.platform == "win32":
        fonts_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        candidates = (
            [fonts_dir / n for n in ("malgunbd.ttf", "Pretendard-Bold.ttf", "NotoSansKR-Bold.ttf", "arialbd.ttf")]
            if bold
            else [fonts_dir / n for n in ("malgun.ttf", "Pretendard-Regular.ttf", "NotoSansKR-Regular.ttf", "arial.ttf")]
        )
    else:
        candidates = (
            [
                Path("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"),
                Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
                Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            ]
            if bold
            else [
                Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
                Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            ]
        )
    for path in candidates:
        if path.is_file():
            return path
    return None
