# Hwang Motion Studio

Local & Render-ready motion graphics studio built on 73 editable HyperFrames HTML/GSAP compositions, Edge TTS, FFmpeg, optional Whisper, and optional Gemini AI (`google-genai`).

- **Plan A · Full Studio (`/`)**: 73 template catalog, live HTML preview & timeline scrubber, multi-format exports (`1080×830`, `1080×1920` Shorts 9:16, `1920×1080` 16:9), TTS/FFmpeg Lab, Multi-Scene Sequence Stitcher, Gemini AI Generator (`EN / KO` UI toggle).
- **Plan B · Core Studio (`/b-studio`)**: Streamlined Korean `1080×830` single-clip renderer (zero Gemini calls).
- **Detailed Manual (`/manual`)**: See [MANUAL_KO.md](MANUAL_KO.md).

## Deploy on Render

1. Connect this repository on Render as a **Web Service** (Docker) or use **Blueprints** (`render.yaml`).
2. Set `GEMINI_API_KEY` in Environment Variables only if you want AI variable fill / storyboard / custom template generation.
3. Instance sizing:
   - `512 MB` (Free): Live HTML preview, Edge TTS, FFmpeg mux/reframe, Gemini AI.
   - `2 GB+` (Starter/Standard): Recommended for Headless Chrome `HyperFrames` rendering.
   - `4 GB+`: Required if building with `--build-arg INSTALL_WHISPER=1`.

## Local Run (Windows 11)

Double-click `start_motion_studio.bat` or run:

```powershell
python -m motion_studio.server --port 3410
```

Open `http://127.0.0.1:3410/`.

## Credits & Licenses

Original motion template sources derive from Career Hacker Alex's CHA Motion Kit; see `immersive-61-source/THIRD-PARTY-NOTICES.md` and `immersive-61-source/licenses/` for third-party font (Pretendard, Geist OFL) and GSAP license notices.
