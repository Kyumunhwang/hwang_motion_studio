"""Streamlit Plan B App for Hwang Motion Studio (100% English UI).

Run via:
    python -m streamlit run motion_studio/streamlit_app.py --server.port 3411
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

import streamlit as st

from motion_studio.ai_logic import suggest_template_variables
from motion_studio.config import (
    AUDIO_DIR,
    DEFAULT_TTS_VOICES,
    FORMAT_PRESETS,
    UPLOADS_DIR,
    check_tooling_status,
    ensure_directories,
)
from motion_studio.data_parser import load_catalog
from motion_studio.video_engine import (
    list_exports,
    render_composition,
    synthesize_tts,
    transcribe_with_whisper,
)


def _save_uploaded(uploaded_file: Any) -> str:
    """Persist a Streamlit uploaded file inside motion_studio/uploads/."""
    ensure_directories()
    dest = UPLOADS_DIR / Path(uploaded_file.name).name
    dest.write_bytes(uploaded_file.getbuffer())
    return dest.name


def main() -> None:
    """Render the complete Streamlit Plan B single-clip Motion Studio interface."""
    ensure_directories()
    st.set_page_config(page_title="Hwang Motion Studio · Streamlit (Plan B)", layout="wide")
    st.title("Hwang Motion Studio · Streamlit Edition (Plan B)")
    st.caption(
        "Local HyperFrames 0.10.80 + Edge TTS + Whisper + FFmpeg 9.1 pipeline · "
        "Zero paid SaaS required"
    )

    status = check_tooling_status()
    cols = st.columns(5)
    for col, (label, info) in zip(cols, status["tools"].items()):
        col.metric(label.upper(), "READY" if info["exists"] else "MISSING")

    catalog = load_catalog(include_internal_paths=False)
    if not catalog:
        st.error("No motion templates found in workspace.")
        return

    with st.sidebar:
        st.header("Template Filter")
        pack_filter = st.selectbox("Pack", ["all", "immersive", "remix", "generative", "custom"])
        query = st.text_input("Search", placeholder="morph, prompt, loupe...")
        filtered = [
            item
            for item in catalog
            if (pack_filter == "all" or item["pack"] == pack_filter)
            and (not query or query.lower() in json.dumps(item, ensure_ascii=False).lower())
        ]
        st.write(f"Showing **{len(filtered)}** templates")
        labels = [f"{t['slug']} — {t['title_ko']}" for t in filtered]
        if not labels:
            st.warning("No matching templates.")
            return
        selected_idx = st.selectbox("Select Template", range(len(labels)), format_func=lambda i: labels[i])
        selected = filtered[selected_idx]

    tab_render, tab_audio, tab_exports = st.tabs(["Render Clip", "Audio & Whisper", "Exports"])

    with tab_render:
        left, right = st.columns([1.2, 1.0])
        with left:
            st.subheader(selected["title_ko"])
            st.code(f"Slug: {selected['slug']} | Pack: {selected['pack']} | Duration: {selected['duration']}s")
            st.write(selected.get("what", ""))
            if selected.get("preview_mp4_url"):
                mp4_path = WORKSPACE_ROOT / "immersive-61-mp4" / "renders" / f"{selected['slug']}.mp4"
                if mp4_path.is_file():
                    st.video(str(mp4_path))
            else:
                st.info("This template uses live HTML/GSAP (no pre-rendered MP4). Render below to generate one.")
            if selected.get("prompt_md"):
                with st.expander("Recreate Prompt (prompt.md)"):
                    st.text(selected["prompt_md"])

        with right:
            st.subheader("Customize Variables")
            ai_brief = st.text_input("Optional Gemini Script (Auto-fill)", placeholder="Topic or short script...")
            if st.button("Auto-fill Variables with Gemini"):
                with st.spinner("Calling Gemini API..."):
                    try:
                        res = suggest_template_variables(selected["slug"], ai_brief, language="ko")
                        for k, v in res["variables"].items():
                            st.session_state[f"var_{selected['slug']}_{k}"] = v
                        st.success("Variables filled by Gemini.")
                    except Exception as exc:
                        st.error(str(exc))

            edited_vars: dict[str, Any] = {}
            for decl in selected.get("var_declarations", []):
                vid = decl.get("id")
                if not vid or vid in ("image", "recording", "recording_poster"):
                    continue
                state_key = f"var_{selected['slug']}_{vid}"
                default_val = st.session_state.get(state_key, str(decl.get("default", "")))
                edited_vars[vid] = st.text_area(
                    f"{vid} ({decl.get('label', '')})",
                    value=default_val,
                    height=68 if len(default_val) < 60 else 110,
                    key=state_key,
                )

            image_name: str | None = None
            rec_name: str | None = None
            if selected.get("supports_image"):
                up_img = st.file_uploader("Custom Image (PNG/JPG/WebP)", type=["png", "jpg", "jpeg", "webp"])
                if up_img:
                    image_name = _save_uploaded(up_img)
            if selected.get("supports_recording"):
                up_rec = st.file_uploader("Screen Recording (MP4/MOV/WebM)", type=["mp4", "mov", "webm", "m4v"])
                if up_rec:
                    rec_name = _save_uploaded(up_rec)

            c1, c2, c3 = st.columns(3)
            fmt = c1.selectbox("Format", list(FORMAT_PRESETS.keys()))
            quality = c2.selectbox("Quality", ["draft", "looks", "delivery"], index=1)
            fps = c3.selectbox("FPS", [30, 60], index=0)
            headline = st.text_input("Frame Headline (9:16 / 16:9)", value=selected["title_ko"])
            tts_text = st.text_area("Narration Script (Optional Edge TTS)", height=80)
            voice_ids = [v["id"] for v in DEFAULT_TTS_VOICES]
            voice = st.selectbox("Voice", voice_ids)
            burn_srt = st.checkbox("Burn Subtitles", value=True)
            use_whisper = st.checkbox("Refine SRT with Whisper", value=False)
            loudnorm = st.checkbox("Normalize Audio (-14 LUFS)", value=True)

            if st.button("Render Motion Graphic", type="primary"):
                with st.spinner(f"Rendering {selected['slug']}..."):
                    try:
                        result = render_composition(
                            slug=selected["slug"],
                            variables=edited_vars,
                            quality=quality,
                            fps=int(fps),
                            format_preset=fmt,
                            image_file=image_name,
                            recording_file=rec_name,
                            tts_text=tts_text,
                            voice=voice,
                            use_whisper=use_whisper,
                            burn_subtitles=burn_srt,
                            headline=headline,
                            loudnorm=loudnorm,
                        )
                        st.success(f"Render complete: {result['output_filename']}")
                        st.video(result["output_path"])
                    except Exception as exc:
                        st.error(str(exc))

    with tab_audio:
        st.subheader("Standalone Edge TTS")
        raw_tts = st.text_area("Text to Speak", placeholder="Enter Korean or English narration...")
        raw_voice = st.selectbox("TTS Voice", [v["id"] for v in DEFAULT_TTS_VOICES], key="tab_voice")
        if st.button("Synthesize MP3 + VTT + SRT"):
            with st.spinner("Running Edge TTS..."):
                try:
                    tts = synthesize_tts(raw_tts, voice=raw_voice)
                    st.success(f"Created {tts['audio_filename']} ({tts['duration']}s)")
                    st.audio(tts["audio_path"])
                    if tts.get("srt_path"):
                        st.code(Path(tts["srt_path"]).read_text(encoding="utf-8"))
                except Exception as exc:
                    st.error(str(exc))

        st.divider()
        st.subheader("Standalone Whisper Transcription")
        audio_files = sorted(p.name for p in AUDIO_DIR.glob("*.mp3"))
        if audio_files:
            chosen = st.selectbox("Audio File", audio_files)
            w_model = st.selectbox("Whisper Model", ["tiny", "base", "small", "medium"], index=2)
            if st.button("Run Whisper"):
                with st.spinner("Transcribing with Whisper..."):
                    try:
                        w_res = transcribe_with_whisper(AUDIO_DIR / chosen, language="ko", model=w_model)
                        st.success(f"Saved {w_res['subtitle_filename']}")
                        st.code(w_res["preview"])
                    except Exception as exc:
                        st.error(str(exc))
        else:
            st.info("Generate an MP3 above first to transcribe it with Whisper.")

    with tab_exports:
        st.subheader("Exported Videos")
        exports = list_exports()
        if not exports:
            st.info("No exported MP4 files yet.")
        for item in exports:
            st.markdown(f"**{item['filename']}** ({item['size_bytes'] / 1048576:.2f} MB)")
            st.video(str(WORKSPACE_ROOT / "motion_studio" / "exports" / item["filename"]))


if __name__ == "__main__":
    main()
