/* Hwang Motion Studio — Plan A Full Studio Client (EN default / KO toggle) */
(() => {
  const I18N = {
    en: {
      plan_a_badge: "PLAN A · FULL STUDIO",
      open_plan_b_core: "Plan B · Core App (KO)",
      open_plan_b_streamlit: "Plan B · Streamlit",
      btn_manual: "Manual (KO)",
      btn_settings: "Settings",
      tab_catalog: "Catalog",
      tab_studio: "Studio & Render",
      tab_audio: "Audio & FFmpeg Lab",
      tab_sequence: "Sequence Stitcher",
      tab_ai: "AI Generator",
      tab_outputs: "Outputs & Jobs",
      hero_title: "Build <em>Broadcast-Grade</em> Motion Graphics Locally.",
      hero_sub: "Powered by your 73 downloaded CHA templates, HyperFrames 0.10.80, Edge TTS, Whisper, FFmpeg 9.1, and optional Gemini AI. Zero paid SaaS required.",
      hero_btn_b: "Launch Plan B Core App (KO · 1080×830) ↗",
      hero_btn_st: "Launch Plan B Streamlit App",
      hero_btn_manual: "Read Detailed Manual (KO)",
      metric_total: "Templates",
      metric_mp4: "Ready MP4s",
      metric_img: "Image Swaps",
      metric_rec: "Recording Inputs",
      search_placeholder: "Search slug, title, technique, prompt...",
      pack_all: "All Packs",
      fam_all: "All",
      fam_screen: "Screen Demo",
      fam_create: "Creative",
      fam_record: "Recording",
      fam_remix: "Remix",
      fam_gen: "Generative",
      fam_custom: "Custom AI",
      fam_fav: "★ Favorites",
      mode_live: "Live HTML",
      mode_mp4: "Pre-rendered MP4",
      btn_add_seq: "+ Add to Sequence",
      lbl_what: "WHAT IT DOES",
      lbl_beats: "BEATS",
      lbl_prompt_md: "RECREATE PROMPT (PROMPT.MD)",
      btn_copy: "Copy",
      sec_vars: "Template Variables",
      btn_ai_fill: "AI Fill",
      btn_update_preview: "Update Live Preview",
      sec_media: "CUSTOM MEDIA INPUT",
      lbl_custom_img: "Custom Image (PNG/JPG/WebP)",
      lbl_custom_rec: "Screen Recording (MP4/MOV/WebM)",
      sec_render_opts: "RENDER & EXPORT OPTIONS",
      lbl_format: "Format",
      lbl_quality: "Quality",
      lbl_fps: "FPS",
      lbl_frame_headline: "Frame Headline (9:16 / 16:9)",
      lbl_frame_footer: "Frame Footer",
      lbl_output_name: "Output Filename (optional)",
      sec_narration: "OPTIONAL NARRATION & SUBTITLES",
      lbl_tts_text: "Narration Script (Edge TTS)",
      lbl_voice: "Voice",
      lbl_rate: "Speech Rate",
      chk_whisper: "Refine SRT via Whisper",
      chk_burn: "Burn Subtitles",
      chk_loudnorm: "Loudnorm -14 LUFS",
      chk_check: "HyperFrames Check",
      chk_strict: "Strict Char Limits",
      chk_strip_brand: "Hide CHA/IMMERSIVE Labels",
      btn_render: "Render Video",
      lab_tts_title: "Edge TTS Synthesizer",
      btn_gen_tts: "Generate MP3 + VTT + SRT",
      lab_whisper_title: "Whisper Subtitle Extractor",
      lbl_source_kind: "Source Type",
      lbl_source_file: "Select File",
      btn_run_whisper: "Extract Subtitles",
      lab_mux_title: "FFmpeg Mux & Reframe",
      lbl_vid_src: "Video Source",
      lbl_video_file: "Video File",
      lbl_audio_file: "Audio (optional)",
      lbl_srt_file: "SRT (optional)",
      btn_run_mux: "Mux & Export MP4",
      sec_audio_files: "Generated Audio & Subtitle Files",
      btn_refresh: "Refresh",
      seq_title: "Multi-Scene Timeline",
      btn_save_proj: "Save Project",
      btn_clear: "Clear",
      seq_settings: "Sequence Export Settings",
      lbl_proj_name: "Project / Filename",
      btn_seq_render: "Stitch & Render Sequence",
      lbl_saved_projects: "SAVED PROJECTS",
      ai_sb_title: "AI Storyboard Planner (Gemini)",
      ai_sb_desc: "Paste your topic or script. Gemini picks templates from your 73 local assets, writes narration splits, and maps variables.",
      lbl_ai_script: "Topic / Script",
      lbl_scene_cnt: "Scene Count",
      btn_ai_sb: "Generate Storyboard Plan",
      ai_gen_title: "Generate Custom HyperFrames Template",
      ai_gen_desc: "Creates a deterministic CHA Volt Lime HTML/GSAP piece inside custom_pieces/ so it appears immediately in your Catalog.",
      lbl_title_ko: "Korean Title",
      lbl_duration: "Duration (s)",
      lbl_brief: "Design Brief / Motion Prompt",
      btn_ai_gen: "Generate & Register Template",
      sec_jobs: "Background Jobs & Logs",
      sec_exports: "Exported MP4 Gallery",
      settings_title: "Studio Settings & Plan A / B Apps",
      btn_save: "Save Settings",
      empty_seq: "No scenes yet. Load a recipe from Catalog or click '+ Add Template Scene'.",
    },
    ko: {
      plan_a_badge: "A안 · 풀 스튜디오",
      open_plan_b_core: "B안 · 코어 앱 (한국어)",
      open_plan_b_streamlit: "B안 · Streamlit 실행",
      btn_manual: "상세 매뉴얼",
      btn_settings: "설정",
      tab_catalog: "카탈로그",
      tab_studio: "스튜디오 · 렌더",
      tab_audio: "오디오 · FFmpeg 랩",
      tab_sequence: "다중 씬 시퀀서",
      tab_ai: "AI 생성기",
      tab_outputs: "결과물 · 작업",
      hero_title: "로컬에서 <em>방송급</em> 모션그래픽 제작",
      hero_sub: "다운로드된 73개 CHA 템플릿, HyperFrames 0.10.80, Edge TTS, Whisper, FFmpeg 9.1, Gemini AI(선택)로 유료 SaaS 없이 고퀄리티 영상을 만드세요.",
      hero_btn_b: "B안 간편 앱 열기 (한국어 · 1080×830) ↗",
      hero_btn_st: "B안 Streamlit 앱 실행",
      hero_btn_manual: "상세 제작 매뉴얼 읽기",
      metric_total: "전체 템플릿",
      metric_mp4: "즉시재생 MP4",
      metric_img: "이미지 교체",
      metric_rec: "녹화 교체",
      search_placeholder: "슬러그, 제목, 기법, 프롬프트 검색...",
      pack_all: "전체 팩",
      fam_all: "전체",
      fam_screen: "화면 데모",
      fam_create: "생성·변환",
      fam_record: "녹화·설명",
      fam_remix: "리믹스",
      fam_gen: "제너레이티브",
      fam_custom: "AI 커스텀",
      fam_fav: "★ 즐겨찾기",
      mode_live: "라이브 HTML",
      mode_mp4: "사전 렌더 MP4",
      btn_add_seq: "+ 시퀀스에 추가",
      lbl_what: "동작 설명",
      lbl_beats: "장면 구성",
      lbl_prompt_md: "재현 프롬프트 (PROMPT.MD)",
      btn_copy: "복사",
      sec_vars: "템플릿 변수 편집",
      btn_ai_fill: "AI 자동 채우기",
      btn_update_preview: "라이브 미리보기 갱신",
      sec_media: "커스텀 미디어 교체",
      lbl_custom_img: "이미지 파일 (PNG/JPG/WebP)",
      lbl_custom_rec: "화면녹화 (MP4/MOV/WebM)",
      sec_render_opts: "렌더링 · 출력 설정",
      lbl_format: "출력 규격",
      lbl_quality: "품질",
      lbl_fps: "FPS",
      lbl_frame_headline: "상단 헤드라인 (9:16/16:9)",
      lbl_frame_footer: "하단 푸터",
      lbl_output_name: "출력 파일명 (선택)",
      sec_narration: "나레이션 · 자막 (선택)",
      lbl_tts_text: "나레이션 대본 (Edge TTS)",
      lbl_voice: "음성",
      lbl_rate: "말하기 속도",
      chk_whisper: "Whisper 정밀 자막 추출",
      chk_burn: "자막 번인",
      chk_loudnorm: "음량 -14 LUFS 보정",
      chk_check: "HyperFrames 검증",
      chk_strict: "글자 수 제한 엄수",
      chk_strip_brand: "CHA/IMMERSIVE 문구 숨김",
      btn_render: "영상 렌더링 시작",
      lab_tts_title: "Edge TTS 음성 합성",
      btn_gen_tts: "MP3 + VTT + SRT 생성",
      lab_whisper_title: "Whisper 자막 추출기",
      lbl_source_kind: "소스 종류",
      lbl_source_file: "파일 선택",
      btn_run_whisper: "자막 추출 실행",
      lab_mux_title: "FFmpeg 병합 · 리프레임",
      lbl_vid_src: "영상 소스",
      lbl_video_file: "영상 파일",
      lbl_audio_file: "오디오 (선택)",
      lbl_srt_file: "SRT 자막 (선택)",
      btn_run_mux: "병합 및 MP4 출력",
      sec_audio_files: "생성된 오디오 · 자막 목록",
      btn_refresh: "새로고침",
      seq_title: "다중 씬 타임라인",
      btn_save_proj: "프로젝트 저장",
      btn_clear: "비우기",
      seq_settings: "시퀀스 출력 설정",
      lbl_proj_name: "프로젝트 / 파일명",
      btn_seq_render: "전체 시퀀스 병합 렌더",
      lbl_saved_projects: "저장된 프로젝트",
      ai_sb_title: "AI 스토리보드 기획 (Gemini)",
      ai_sb_desc: "주제나 대본을 넣으면 73개 템플릿 중 최적 조합을 선택하고 나레이션·변수를 자동 설계합니다.",
      lbl_ai_script: "주제 / 대본",
      lbl_scene_cnt: "장면 수",
      btn_ai_sb: "스토리보드 생성",
      ai_gen_title: "신규 HyperFrames 템플릿 생성",
      ai_gen_desc: "custom_pieces/에 결정론적 CHA 볼트라임 HTML/GSAP 템플릿을 생성해 카탈로그에 즉시 추가합니다.",
      lbl_title_ko: "한국어 제목",
      lbl_duration: "길이 (초)",
      lbl_brief: "모션 설계 프롬프트",
      btn_ai_gen: "템플릿 생성 및 등록",
      sec_jobs: "백그라운드 작업 · 로그",
      sec_exports: "렌더링된 MP4 갤러리",
      settings_title: "스튜디오 설정 · A안/B안 실행",
      btn_save: "설정 저장",
      empty_seq: "장면이 없습니다. 카탈로그 레시피를 불러오거나 '+ Add Template Scene'을 클릭하세요.",
    },
  };

  const state = {
    lang: "en",
    templates: [],
    recipes: [],
    voices: [],
    exports: [],
    audioFiles: [],
    uploads: [],
    jobs: [],
    projects: [],
    family: "all",
    favOnly: false,
    selected: null,
    previewMode: "live",
    uploadedImage: null,
    uploadedRec: null,
    sequence: [],
    tlTimer: null,
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function toast(msg, isError = false) {
    const box = document.createElement("div");
    box.className = "toast" + (isError ? " error" : "");
    box.textContent = msg;
    $("#toasts").appendChild(box);
    setTimeout(() => box.remove(), isError ? 5200 : 3200);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function applyI18n() {
    const dict = I18N[state.lang] || I18N.en;
    document.documentElement.lang = state.lang;
    $$("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });
    $$("[data-i18n-html]").forEach((el) => {
      const k = el.getAttribute("data-i18n-html");
      if (dict[k]) el.innerHTML = dict[k];
    });
    $$("[data-i18n-placeholder]").forEach((el) => {
      const k = el.getAttribute("data-i18n-placeholder");
      if (dict[k]) el.placeholder = dict[k];
    });
    renderRecipes();
    renderCatalog();
    renderSequence();
  }

  function switchTab(tabName) {
    $$(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
    $$(".view-panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${tabName}`));
    window.scrollTo({ top: 0, behavior: "smooth" });
    if (tabName === "studio") scaleIframe();
    if (tabName === "audio") { refreshAudioFiles(); populateLabSelects(); }
    if (tabName === "outputs") { refreshJobs(); refreshExports(); }
  }

  function scaleIframe() {
    const shell = $("#stage-shell");
    const iframe = $("#live-iframe");
    if (!shell || !iframe) return;
    const scale = shell.clientWidth / 1080;
    iframe.style.transform = `scale(${scale})`;
  }
  window.addEventListener("resize", scaleIframe);

  async function refreshStatus() {
    const st = await api("/api/status");
    const tools = st.tools || {};
    const chips = [
      ["HF", tools.hyperframes?.exists],
      ["TTS", tools.edge_tts?.exists],
      ["WHISPER", tools.whisper?.exists],
      ["FFMPEG", tools.ffmpeg?.exists],
      ["GEMINI", st.gemini_configured],
    ];
    $("#tool-strip").innerHTML = chips
      .map(([name, ok]) => `<span class="status-chip ${ok ? "ok" : "missing"}"><i></i>${name}</span>`)
      .join("");
    $("#m-total").textContent = st.catalog?.total ?? 0;
    $("#m-mp4").textContent = st.catalog?.prerendered_mp4 ?? 0;
    $("#m-img").textContent = st.catalog?.supports_image ?? 0;
    $("#m-rec").textContent = st.catalog?.supports_recording ?? 0;
    $("#badge-total").textContent = st.catalog?.total ?? 0;
    $("#key-status").textContent = st.gemini_configured
      ? `configured (${st.settings?.gemini_key_source || "ok"})`
      : "not configured";
    if (st.settings?.default_gemini_model) {
      $("#set-gemini-model").value = st.settings.default_gemini_model;
      $("#ai-sb-model").value = st.settings.default_gemini_model;
    }
  }

  async function loadInitialData() {
    const [tplRes, recRes, voiceRes, projRes] = await Promise.all([
      api("/api/templates"),
      api("/api/recipes"),
      api("/api/voices"),
      api("/api/projects"),
    ]);
    state.templates = tplRes.items || [];
    state.recipes = recRes.items || [];
    state.voices = voiceRes.items || [];
    state.projects = projRes.items || [];

    const voiceOpts = state.voices
      .map((v) => `<option value="${v.id}">${v.label}</option>`)
      .join("");
    ["#opt-voice", "#lab-tts-voice", "#seq-voice", "#set-voice"].forEach((s) => {
      $(s).innerHTML = voiceOpts;
    });

    await Promise.all([refreshStatus(), refreshExports(), refreshAudioFiles(), refreshUploads(), refreshJobs()]);
    applyI18n();
    renderProjects();
    if (state.templates.length && !state.selected) {
      const starter = state.templates.find((x) => x.slug === "rx-morph-ui") || state.templates[0];
      selectTemplate(starter.slug, false);
    }
  }

  function renderRecipes() {
    const el = $("#recipes-strip");
    if (!el) return;
    el.innerHTML = state.recipes
      .map((r) => {
        const title = state.lang === "ko" ? r.title_ko : r.title_en;
        const desc = state.lang === "ko" ? r.description_ko : r.description_en;
        return `<div class="recipe-card">
          <span class="rail-tag">RECIPE · ${r.slugs.length} SCENES</span>
          <strong>${title}</strong>
          <small>${desc}</small>
          <button class="btn btn-sm btn-outline-lime" data-load-recipe="${r.id}">
            ${state.lang === "ko" ? "시퀀서에 불러오기 →" : "Load into Sequence →"}
          </button>
        </div>`;
      })
      .join("");
    $$("[data-load-recipe]").forEach((btn) => {
      btn.onclick = () => {
        const recipe = state.recipes.find((r) => r.id === btn.dataset.loadRecipe);
        if (!recipe) return;
        state.sequence = recipe.slugs.map((slug) => ({
          source_type: "template",
          slug,
          narration: "",
          variables: {},
          use_prerendered: true,
        }));
        renderSequence();
        switchTab("sequence");
        toast(state.lang === "ko" ? "레시피를 시퀀서에 추가했습니다." : "Recipe loaded into Sequence Stitcher.");
      };
    });
  }

  function renderCatalog() {
    const q = ($("#search-input").value || "").trim().toLowerCase();
    const pack = $("#pack-filter").value;
    const filtered = state.templates.filter((t) => {
      if (pack !== "all" && t.pack !== pack) return false;
      if (state.family !== "all" && t.family !== state.family) return false;
      if (state.favOnly && !t.favorite) return false;
      if (q && !JSON.stringify(t).toLowerCase().includes(q)) return false;
      return true;
    });
    $("#catalog-count").textContent =
      state.lang === "ko"
        ? `${filtered.length}개 템플릿 · 마우스를 올리면 미리보기 · 클릭하면 스튜디오 열기`
        : `${filtered.length} templates · Hover MP4 cards to preview · Click any card to customize & render`;

    const grid = $("#catalog-grid");
    grid.innerHTML = "";
    for (const t of filtered) {
      const card = document.createElement("article");
      card.className = "tpl-card";
      const visual = document.createElement("div");
      visual.className = "tpl-visual";
      if (t.preview_mp4_url) {
        const vid = document.createElement("video");
        vid.src = t.preview_mp4_url;
        vid.muted = true;
        vid.loop = true;
        vid.playsInline = true;
        vid.preload = "none";
        visual.appendChild(vid);
        visual.onmouseenter = () => vid.play().catch(() => {});
        visual.onmouseleave = () => { vid.pause(); vid.currentTime = 0; };
      } else {
        const ph = document.createElement("div");
        ph.className = "tpl-live-placeholder";
        ph.innerHTML = `<span class="tag lime">LIVE HTML · GSAP</span><strong>${t.slug}</strong><span class="muted">${t.duration}s · 1080×830</span>`;
        visual.appendChild(ph);
        const lb = document.createElement("span");
        lb.className = "tpl-badge live";
        lb.textContent = "LIVE";
        visual.appendChild(lb);
      }
      const badge = document.createElement("span");
      badge.className = "tpl-badge";
      badge.textContent = `${t.duration}s`;
      visual.appendChild(badge);
      visual.onclick = () => selectTemplate(t.slug, true);

      const body = document.createElement("div");
      body.className = "tpl-body";
      const tags = [`<span class="tag">${t.pack}</span>`];
      if (t.supports_image) tags.push(`<span class="tag lime">IMG</span>`);
      if (t.supports_recording) tags.push(`<span class="tag lime">REC</span>`);
      body.innerHTML = `
        <h3 class="tpl-title">${escapeHtml(t.title_ko)}</h3>
        <div class="tpl-slug">${escapeHtml(t.slug)}</div>
        <p class="tpl-desc">${escapeHtml((t.shorts_use || t.what || "").slice(0, 96))}</p>
        <div class="tpl-meta">
          ${tags.join("")}
          <button class="fav-btn ${t.favorite ? "active" : ""}" data-fav="${t.slug}" title="Favorite">${t.favorite ? "★" : "☆"}</button>
        </div>`;
      body.querySelector(".fav-btn").onclick = async (e) => {
        e.stopPropagation();
        const r = await api("/api/favorites/toggle", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ slug: t.slug }),
        });
        const favSet = new Set(r.favorites || []);
        state.templates.forEach((x) => { x.favorite = favSet.has(x.slug); });
        renderCatalog();
      };
      body.querySelector(".tpl-title").style.cursor = "pointer";
      body.querySelector(".tpl-title").onclick = () => selectTemplate(t.slug, true);
      card.append(visual, body);
      grid.appendChild(card);
    }
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function selectTemplate(slug, openTab = true) {
    const t = state.templates.find((x) => x.slug === slug);
    if (!t) return;
    state.selected = t;
    state.uploadedImage = null;
    state.uploadedRec = null;
    $("#lbl-img-name").textContent = "default";
    $("#lbl-rec-name").textContent = "default";
    $("#input-image-file").value = "";
    $("#input-rec-file").value = "";

    $("#st-meta-rail").textContent = `${t.pack.toUpperCase()} · ${t.family.toUpperCase()} · ${t.duration}S · 1080×830`;
    $("#st-title").textContent = t.title_ko;
    $("#st-what").textContent = t.what || "";
    $("#st-prompt").textContent = t.prompt_md || "";
    $("#opt-headline").value = t.title_ko;

    const beats = $("#st-beats");
    beats.innerHTML = (t.beats || [])
      .map((b) => `<li>${typeof b === "string" ? escapeHtml(b) : `${b.at ?? b.time ?? ""}s · ${escapeHtml(b.action || b.description || "")}`}</li>`)
      .join("") || `<li class="muted">—</li>`;

    const varsBox = $("#vars-form");
    varsBox.innerHTML = "";
    const editableDecls = (t.var_declarations || []).filter(
      (d) => !["image", "recording", "recording_poster"].includes(d.id)
    );
    if (!editableDecls.length) {
      varsBox.innerHTML = `<p class="muted" style="font-size:12.5px;">No editable text variables declared.</p>`;
    } else {
      editableDecls.forEach((d) => {
        const limit = t.max_chars?.[d.id];
        const val = d.default ?? "";
        const wrap = document.createElement("div");
        wrap.className = "field";
        const isLong = String(val).length > 56;
        wrap.innerHTML = `
          <label class="field-label">
            <span>${escapeHtml(d.id)} <small class="muted">${escapeHtml(d.label || "")}</small></span>
            <span class="char-count" data-cc="${d.id}">${String(val).length}${limit ? " / " + limit : ""}</span>
          </label>
          ${isLong
            ? `<textarea class="textarea" data-var="${d.id}">${escapeHtml(val)}</textarea>`
            : `<input class="input" data-var="${d.id}" value="${escapeHtml(val)}" />`}`;
        const input = wrap.querySelector("[data-var]");
        input.oninput = () => {
          const cc = wrap.querySelector(`[data-cc="${d.id}"]`);
          const len = input.value.length;
          cc.textContent = limit ? `${len} / ${limit}` : `${len}`;
          cc.classList.toggle("over", Boolean(limit && len > limit));
        };
        varsBox.appendChild(wrap);
      });
    }

    const showMedia = t.supports_image || t.supports_recording;
    $("#media-swap-box").style.display = showMedia ? "block" : "none";
    $("#image-upload-field").style.display = t.supports_image ? "block" : "none";
    $("#recording-upload-field").style.display = t.supports_recording ? "block" : "none";

    $("#tl-scrubber").max = String(t.duration);
    $("#tl-scrubber").value = "0";
    $("#tl-time").textContent = `0.00 / ${t.duration.toFixed(2)}s`;

    setPreviewMode("live", t.live_preview_url);
    if (openTab) switchTab("studio");
    setTimeout(scaleIframe, 40);
  }

  function setPreviewMode(mode, liveUrlOverride = null) {
    if (!state.selected) return;
    state.previewMode = mode;
    const iframe = $("#live-iframe");
    const vid = $("#mp4-preview");
    const controls = $("#live-controls");
    if (mode === "mp4" && state.selected.preview_mp4_url) {
      stopTimelineSync();
      iframe.style.display = "none";
      vid.style.display = "block";
      vid.src = state.selected.preview_mp4_url;
      controls.style.display = "none";
      $("#mode-mp4-btn").classList.add("btn-primary");
      $("#mode-live-btn").classList.remove("btn-primary");
    } else {
      vid.pause();
      vid.style.display = "none";
      iframe.style.display = "block";
      iframe.src = liveUrlOverride || state.selected.live_preview_url;
      controls.style.display = "flex";
      $("#mode-live-btn").classList.add("btn-primary");
      $("#mode-mp4-btn").classList.remove("btn-primary");
      iframe.onload = () => {
        scaleIframe();
        state.pendingAutoPlay = true;
        startTimelineSync();
      };
    }
  }

  function getTimeline() {
    try {
      const win = $("#live-iframe").contentWindow;
      if (!win || !win.__timelines) return null;
      return win.__timelines[state.selected?.slug] || Object.values(win.__timelines)[0] || null;
    } catch {
      return null;
    }
  }

  function startTimelineSync() {
    stopTimelineSync();
    state.tlTimer = setInterval(() => {
      const tl = getTimeline();
      if (!tl || !state.selected) return;
      if (state.pendingAutoPlay && typeof tl.play === "function") {
        state.pendingAutoPlay = false;
        try { tl.play(0); } catch {}
      }
      const dur = state.selected.duration || 10;
      const t = typeof tl.time === "function" ? tl.time() : 0;
      $("#tl-scrubber").value = String(Math.min(dur, t));
      $("#tl-time").textContent = `${t.toFixed(2)} / ${dur.toFixed(2)}s`;
    }, 80);
  }
  function stopTimelineSync() {
    if (state.tlTimer) { clearInterval(state.tlTimer); state.tlTimer = null; }
  }

  function collectVars() {
    const out = {};
    $$("#vars-form [data-var]").forEach((el) => { out[el.dataset.var] = el.value; });
    return out;
  }

  async function uploadBinaryFile(file) {
    const res = await fetch("/api/upload", {
      method: "POST",
      headers: { "X-Filename": encodeURIComponent(file.name) },
      body: file,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Upload failed");
    return data;
  }

  async function refreshPreviewWithEdits() {
    if (!state.selected) return;
    try {
      const r = await api("/api/preview-stage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          slug: state.selected.slug,
          variables: collectVars(),
          image_file: state.uploadedImage,
          recording_file: state.uploadedRec,
          strip_branding: $("#opt-strip-brand").checked,
        }),
      });
      const pvUrl = $("#opt-strip-brand").checked ? r.preview_url : `${r.preview_url}?keep_brand=1`;
      setPreviewMode("live", pvUrl);
      toast(state.lang === "ko" ? "라이브 미리보기 갱신 완료" : "Live preview updated.");
    } catch (err) {
      toast(err.message, true);
    }
  }

  async function triggerRender() {
    if (!state.selected) return;
    try {
      const job = await api("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          slug: state.selected.slug,
          variables: collectVars(),
          image_file: state.uploadedImage,
          recording_file: state.uploadedRec,
          format: $("#opt-format").value,
          quality: $("#opt-quality").value,
          fps: Number($("#opt-fps").value),
          headline: $("#opt-headline").value,
          footer: $("#opt-footer").value,
          output_name: $("#opt-output-name").value,
          tts_text: $("#opt-tts-text").value,
          voice: $("#opt-voice").value,
          tts_rate: $("#opt-rate").value,
          use_whisper: $("#opt-whisper").checked,
          burn_subtitles: $("#opt-burn-srt").checked,
          loudnorm: $("#opt-loudnorm").checked,
          run_check: $("#opt-run-check").checked,
          enforce_limits: $("#opt-strict-chars").checked,
          strip_branding: $("#opt-strip-brand").checked,
        }),
      });
      toast(`Queued: ${job.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) {
      toast(err.message, true);
    }
  }

  async function aiFillVariables() {
    if (!state.selected) return;
    const script = prompt(
      state.lang === "ko"
        ? "이 장면에 맞게 문구를 채울 주제/대본을 입력하세요 (GEMINI_API_KEY 필요):"
        : "Enter topic or script to auto-fill template variables (requires GEMINI_API_KEY):"
    );
    if (!script) return;
    try {
      toast("Asking Gemini...");
      const res = await api("/api/ai/suggest-vars", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: state.selected.slug, script, language: state.lang }),
      });
      Object.entries(res.variables || {}).forEach(([k, v]) => {
        const el = document.querySelector(`#vars-form [data-var="${k}"]`);
        if (el) { el.value = v; el.dispatchEvent(new Event("input")); }
      });
      toast("Variables updated by Gemini!");
      await refreshPreviewWithEdits();
    } catch (err) {
      toast(err.message, true);
    }
  }

  async function refreshAudioFiles() {
    const r = await api("/api/audio-files");
    state.audioFiles = r.items || [];
    $("#audio-files-list").innerHTML = state.audioFiles.length
      ? state.audioFiles
          .map(
            (f) => `<div class="audio-row">
              <div><span class="tag">${f.ext.toUpperCase()}</span> <strong class="mono">${escapeHtml(f.filename)}</strong></div>
              <div style="display:flex;gap:8px;align-items:center;">
                ${f.ext === "mp3" || f.ext === "wav" ? `<audio controls src="${f.url}" style="height:30px;"></audio>` : ""}
                <a class="btn btn-sm" href="${f.url}" download="${escapeHtml(f.filename)}">Download</a>
              </div>
            </div>`
          )
          .join("")
      : `<p class="muted">No audio or subtitle files generated yet.</p>`;
    populateLabSelects();
  }

  async function refreshUploads() {
    const r = await api("/api/uploads");
    state.uploads = r.items || [];
    populateLabSelects();
  }

  function populateLabSelects() {
    const kind = $("#lab-wh-kind").value;
    const whSel = $("#lab-wh-file");
    if (kind === "audio") {
      whSel.innerHTML = state.audioFiles
        .filter((f) => ["mp3", "wav", "m4a"].includes(f.ext))
        .map((f) => `<option value="${f.filename}">${f.filename}</option>`)
        .join("");
    } else if (kind === "export") {
      whSel.innerHTML = state.exports.map((f) => `<option value="${f.filename}">${f.filename}</option>`).join("");
    } else {
      whSel.innerHTML = state.uploads.map((f) => `<option value="${f.filename}">${f.filename}</option>`).join("");
    }

    const vKind = $("#lab-mux-vkind").value;
    const vSel = $("#lab-mux-video");
    if (vKind === "prerendered") {
      vSel.innerHTML = state.templates
        .filter((t) => t.has_prerendered_mp4)
        .map((t) => `<option value="${t.slug}.mp4">${t.slug}.mp4 — ${escapeHtml(t.title_ko)}</option>`)
        .join("");
    } else if (vKind === "export") {
      vSel.innerHTML = state.exports.map((f) => `<option value="${f.filename}">${f.filename}</option>`).join("");
    } else {
      vSel.innerHTML = state.uploads
        .filter((f) => f.kind === "video")
        .map((f) => `<option value="${f.filename}">${f.filename}</option>`)
        .join("");
    }

    $("#lab-mux-audio").innerHTML =
      `<option value="">(silent / none)</option>` +
      state.audioFiles
        .filter((f) => ["mp3", "wav", "m4a"].includes(f.ext))
        .map((f) => `<option value="${f.filename}">${f.filename}</option>`)
        .join("");
    $("#lab-mux-srt").innerHTML =
      `<option value="">(none)</option>` +
      state.audioFiles
        .filter((f) => f.ext === "srt")
        .map((f) => `<option value="${f.filename}">${f.filename}</option>`)
        .join("");
  }

  function renderSequence() {
    const box = $("#seq-scenes-list");
    const empty = $("#seq-empty");
    empty.textContent = I18N[state.lang].empty_seq;
    empty.style.display = state.sequence.length ? "none" : "block";
    const optionsHtml = state.templates
      .map((t) => `<option value="${t.slug}">${t.slug} (${t.duration}s) — ${escapeHtml(t.title_ko)}</option>`)
      .join("");

    box.innerHTML = state.sequence
      .map((s, idx) => {
        return `<div class="scene-row">
          <div class="scene-head">
            <span class="scene-num">SCENE ${idx + 1}</span>
            <select class="select" style="flex:1;min-width:220px;" data-seq-slug="${idx}">${optionsHtml}</select>
            <button class="btn btn-sm" data-seq-up="${idx}">↑</button>
            <button class="btn btn-sm" data-seq-dn="${idx}">↓</button>
            <button class="btn btn-sm btn-danger" data-seq-del="${idx}">✕</button>
          </div>
          <div class="field">
            <label class="field-label">Narration (Edge TTS)</label>
            <input class="input" data-seq-nar="${idx}" value="${escapeHtml(s.narration || "")}" placeholder="Optional Korean/English narration for this scene..." />
          </div>
          <div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap;">
            <label class="check-row"><input type="checkbox" data-seq-pre="${idx}" ${s.use_prerendered !== false ? "checked" : ""} /> Reuse pre-rendered MP4 if no custom vars</label>
          </div>
        </div>`;
      })
      .join("");

    state.sequence.forEach((s, idx) => {
      const sel = box.querySelector(`[data-seq-slug="${idx}"]`);
      if (sel) { sel.value = s.slug; sel.onchange = () => { state.sequence[idx].slug = sel.value; }; }
      const nar = box.querySelector(`[data-seq-nar="${idx}"]`);
      if (nar) nar.oninput = () => { state.sequence[idx].narration = nar.value; };
      const pre = box.querySelector(`[data-seq-pre="${idx}"]`);
      if (pre) pre.onchange = () => { state.sequence[idx].use_prerendered = pre.checked; };
    });
    box.querySelectorAll("[data-seq-up]").forEach((b) => {
      b.onclick = () => {
        const i = Number(b.dataset.seqUp);
        if (i > 0) { [state.sequence[i - 1], state.sequence[i]] = [state.sequence[i], state.sequence[i - 1]]; renderSequence(); }
      };
    });
    box.querySelectorAll("[data-seq-dn]").forEach((b) => {
      b.onclick = () => {
        const i = Number(b.dataset.seqDn);
        if (i < state.sequence.length - 1) { [state.sequence[i + 1], state.sequence[i]] = [state.sequence[i], state.sequence[i + 1]]; renderSequence(); }
      };
    });
    box.querySelectorAll("[data-seq-del]").forEach((b) => {
      b.onclick = () => { state.sequence.splice(Number(b.dataset.seqDel), 1); renderSequence(); };
    });
  }

  function renderProjects() {
    $("#saved-projects-list").innerHTML = state.projects.length
      ? state.projects
          .map(
            (p, idx) => `<div class="audio-row">
              <div><strong>${escapeHtml(p.name)}</strong> <span class="tag">${(p.scenes || []).length} scenes</span></div>
              <button class="btn btn-sm" data-load-proj="${idx}">Load</button>
            </div>`
          )
          .join("")
      : `<p class="muted" style="font-size:12px;">No saved projects yet.</p>`;
    $$("[data-load-proj]").forEach((b) => {
      b.onclick = () => {
        const p = state.projects[Number(b.dataset.loadProj)];
        if (!p) return;
        $("#seq-name").value = p.name;
        $("#seq-format").value = p.format || "shorts";
        $("#seq-headline").value = p.headline || "";
        $("#seq-footer").value = p.footer || "";
        state.sequence = p.scenes || [];
        renderSequence();
        toast(`Loaded project: ${p.name}`);
      };
    });
  }

  async function refreshJobs() {
    const r = await api("/api/jobs");
    state.jobs = r.items || [];
    const active = state.jobs.filter((j) => j.status === "running" || j.status === "queued").length;
    $("#badge-jobs").textContent = active ? `${active} RUN` : String(state.jobs.length);
    $("#jobs-list").innerHTML = state.jobs.length
      ? state.jobs
          .map((j) => {
            const isActive = j.status === "running" || j.status === "queued";
            return `<div class="job-item">
              <div class="job-top">
                <strong>${escapeHtml(j.title)}</strong>
                <div style="display:flex;align-items:center;gap:8px;">
                  <span class="job-status ${j.status}">${j.status} · ${j.progress}%</span>
                  <button class="btn btn-sm btn-danger" data-del-job="${escapeHtml(j.id)}" ${isActive ? 'disabled title="Wait for job to finish"' : ""}>${state.lang === "ko" ? "삭제" : "Delete"}</button>
                </div>
              </div>
              <div class="progress-track"><div class="progress-fill" style="width:${j.progress}%"></div></div>
              <div class="muted" style="font-size:12px;">${escapeHtml(j.message || "")}</div>
              ${j.result?.output_url ? `<div style="margin-top:6px;"><a class="btn btn-sm btn-outline-lime" href="${j.result.output_url}" target="_blank" rel="noopener">Open MP4 ↗</a></div>` : ""}
              ${j.error ? `<div class="job-log" style="color:#ff8fa0;">${escapeHtml(j.error)}</div>` : ""}
              ${(j.logs || []).length ? `<details style="margin-top:6px;"><summary class="muted" style="cursor:pointer;font-size:11.5px;">Logs (${j.logs.length})</summary><div class="job-log">${escapeHtml(j.logs.join("\n"))}</div></details>` : ""}
            </div>`;
          })
          .join("")
      : `<p class="muted">No jobs run yet.</p>`;
    $$("[data-del-job]").forEach((b) => {
      b.onclick = async () => {
        try {
          await api(`/api/jobs/${encodeURIComponent(b.dataset.delJob)}`, { method: "DELETE" });
          toast(state.lang === "ko" ? "작업 로그를 삭제했습니다." : "Job record deleted.");
          refreshJobs();
        } catch (err) {
          toast(err.message, true);
        }
      };
    });
  }

  async function refreshExports() {
    const r = await api("/api/exports");
    state.exports = r.items || [];
    $("#exports-grid").innerHTML = state.exports.length
      ? state.exports
          .map(
            (f) => `<div class="card export-card" style="padding:12px;">
              <video src="${f.url}" controls preload="metadata"></video>
              <div class="mono" style="font-size:11.5px;word-break:break-all;margin-bottom:6px;">${escapeHtml(f.filename)}</div>
              <div class="muted" style="font-size:11.5px;margin-bottom:10px;">${(f.size_bytes / 1048576).toFixed(2)} MB · ${f.format || "mp4"} ${f.fps ? `· ${f.fps}fps` : ""}</div>
              <div style="display:flex;gap:8px;">
                <a class="btn btn-sm btn-primary" href="${f.url}" download="${escapeHtml(f.filename)}">Download</a>
                <button class="btn btn-sm btn-danger" data-del-exp="${escapeHtml(f.filename)}">Delete</button>
              </div>
            </div>`
          )
          .join("")
      : `<p class="muted">Rendered MP4s will appear here.</p>`;
    $$("[data-del-exp]").forEach((b) => {
      b.onclick = async () => {
        if (!confirm(`Delete ${b.dataset.delExp}?`)) return;
        await api(`/api/exports/${encodeURIComponent(b.dataset.delExp)}`, { method: "DELETE" });
        refreshExports();
      };
    });
    populateLabSelects();
  }

  async function launchStreamlit() {
    try {
      const r = await api("/api/launch-streamlit", { method: "POST" });
      if (r.started && r.url) {
        toast(`Streamlit Plan B started: ${r.url}`);
        window.open(r.url, "_blank", "noopener");
      } else {
        $("#st-modal-msg").textContent = r.message || "Streamlit is not installed.";
        $("#st-modal-cmd").textContent = r.install_command || "pip install streamlit";
        $("#streamlit-modal").showModal();
      }
    } catch (err) {
      toast(err.message, true);
    }
  }

  // Wire events
  $$(".tab-btn").forEach((b) => { b.onclick = () => switchTab(b.dataset.tab); });
  $("#btn-lang-toggle").onclick = () => { state.lang = state.lang === "en" ? "ko" : "en"; applyI18n(); };
  $("#search-input").oninput = renderCatalog;
  $("#pack-filter").onchange = renderCatalog;
  $$("#family-chips .chip").forEach((c) => {
    c.onclick = () => {
      state.family = c.dataset.family;
      $$("#family-chips .chip").forEach((x) => x.classList.toggle("active", x === c));
      renderCatalog();
    };
  });
  $("#btn-fav-filter").onclick = (e) => {
    state.favOnly = !state.favOnly;
    e.target.classList.toggle("active", state.favOnly);
    renderCatalog();
  };

  $("#mode-live-btn").onclick = () => setPreviewMode("live");
  $("#mode-mp4-btn").onclick = () => setPreviewMode("mp4");
  $("#btn-tl-play").onclick = () => { const tl = getTimeline(); if (tl) { tl.play(); startTimelineSync(); } };
  $("#btn-tl-pause").onclick = () => { const tl = getTimeline(); if (tl) { tl.pause(); stopTimelineSync(); } };
  $("#btn-tl-restart").onclick = () => { const tl = getTimeline(); if (tl) { tl.restart(); startTimelineSync(); } };
  $("#tl-scrubber").oninput = (e) => {
    const tl = getTimeline();
    const val = Number(e.target.value);
    if (tl) { tl.pause(); tl.seek(val); }
    $("#tl-time").textContent = `${val.toFixed(2)} / ${(state.selected?.duration || 0).toFixed(2)}s`;
  };
  $("#btn-copy-prompt").onclick = async () => {
    try { await navigator.clipboard.writeText($("#st-prompt").textContent); toast("Prompt copied!"); } catch { toast("Copy blocked", true); }
  };
  $("#btn-refresh-preview").onclick = refreshPreviewWithEdits;
  $("#btn-render-now").onclick = triggerRender;
  $("#btn-ai-fill-vars").onclick = aiFillVariables;
  $("#btn-add-to-seq").onclick = () => {
    if (!state.selected) return;
    state.sequence.push({
      source_type: "template",
      slug: state.selected.slug,
      narration: "",
      variables: collectVars(),
      use_prerendered: false,
    });
    renderSequence();
    toast(`Added '${state.selected.slug}' to Sequence Stitcher.`);
  };

  $("#input-image-file").onchange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const up = await uploadBinaryFile(file);
      state.uploadedImage = up.filename;
      $("#lbl-img-name").textContent = up.filename;
      toast(`Uploaded image: ${up.filename}`);
    } catch (err) { toast(err.message, true); }
  };
  $("#input-rec-file").onchange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const up = await uploadBinaryFile(file);
      state.uploadedRec = up.filename;
      $("#lbl-rec-name").textContent = up.filename;
      toast(`Uploaded recording: ${up.filename}`);
    } catch (err) { toast(err.message, true); }
  };

  // Audio & FFmpeg Lab
  $("#lab-wh-kind").onchange = populateLabSelects;
  $("#lab-mux-vkind").onchange = populateLabSelects;
  $("#btn-refresh-audio").onclick = refreshAudioFiles;
  $("#btn-lab-tts").onclick = async () => {
    try {
      const j = await api("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: $("#lab-tts-text").value,
          voice: $("#lab-tts-voice").value,
          rate: $("#lab-tts-rate").value,
          output_stem: $("#lab-tts-stem").value,
        }),
      });
      toast(`TTS queued: ${j.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };
  $("#btn-lab-whisper").onclick = async () => {
    try {
      const j = await api("/api/whisper", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source_kind: $("#lab-wh-kind").value,
          filename: $("#lab-wh-file").value,
          model: $("#lab-wh-model").value,
          language: $("#lab-wh-lang").value,
          format: $("#lab-wh-fmt").value,
        }),
      });
      toast(`Whisper queued: ${j.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };
  $("#btn-lab-mux").onclick = async () => {
    try {
      const j = await api("/api/mux", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source_kind: $("#lab-mux-vkind").value,
          video_filename: $("#lab-mux-video").value,
          audio_filename: $("#lab-mux-audio").value,
          srt_filename: $("#lab-mux-srt").value,
          format: $("#lab-mux-format").value,
          headline: $("#lab-mux-headline").value,
          footer: $("#lab-mux-footer").value,
          burn_subtitles: $("#lab-mux-burn").checked,
          loudnorm: $("#lab-mux-loud").checked,
        }),
      });
      toast(`FFmpeg mux queued: ${j.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };

  // Sequence Stitcher
  $("#btn-seq-add").onclick = () => {
    state.sequence.push({
      source_type: "template",
      slug: state.templates[0]?.slug || "create-prompt-image-grid",
      narration: "",
      variables: {},
      use_prerendered: true,
    });
    renderSequence();
  };
  $("#btn-seq-clear").onclick = () => { state.sequence = []; renderSequence(); };
  $("#btn-seq-save").onclick = async () => {
    const r = await api("/api/projects", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: $("#seq-name").value,
        format: $("#seq-format").value,
        headline: $("#seq-headline").value,
        footer: $("#seq-footer").value,
        scenes: state.sequence,
      }),
    });
    state.projects = r.items || [];
    renderProjects();
    toast("Project saved.");
  };
  $("#btn-seq-render").onclick = async () => {
    try {
      const j = await api("/api/sequence/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          scenes: state.sequence,
          output_name: $("#seq-name").value,
          format: $("#seq-format").value,
          quality: $("#seq-quality").value,
          fps: Number($("#seq-fps").value),
          headline: $("#seq-headline").value,
          footer: $("#seq-footer").value,
          voice: $("#seq-voice").value,
          burn_subtitles: $("#seq-burn").checked,
          use_whisper: $("#seq-whisper").checked,
          loudnorm: $("#seq-loud").checked,
        }),
      });
      toast(`Sequence queued: ${j.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };

  // AI Studio
  $("#btn-ai-storyboard").onclick = async () => {
    try {
      toast("Generating storyboard with Gemini...");
      const res = await api("/api/ai/storyboard", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          script: $("#ai-sb-script").value,
          scene_count: Number($("#ai-sb-count").value || 3),
          model: $("#ai-sb-model").value,
        }),
      });
      const el = $("#ai-sb-result");
      el.innerHTML = `<div class="divider"></div>
        <strong>${escapeHtml(res.title)}</strong>
        <div class="list-compact" style="margin:10px 0;">
          ${(res.scenes || []).map((s, i) => `<div class="audio-row"><div><span class="tag lime">S${i + 1}</span> <span class="mono">${escapeHtml(s.slug)}</span><div class="muted" style="font-size:12px;">${escapeHtml(s.narration || "")}</div></div></div>`).join("")}
        </div>
        <button class="btn btn-outline-lime btn-sm" id="btn-send-sb">Send to Sequence Stitcher →</button>`;
      $("#btn-send-sb").onclick = () => {
        state.sequence = (res.scenes || []).map((s) => ({
          source_type: "template",
          slug: s.slug,
          narration: s.narration || "",
          variables: s.variables || {},
          use_prerendered: !Object.keys(s.variables || {}).length,
        }));
        renderSequence();
        switchTab("sequence");
      };
      toast("Storyboard ready!");
    } catch (err) { toast(err.message, true); }
  };
  $("#btn-ai-generate").onclick = async () => {
    try {
      const j = await api("/api/ai/generate-piece", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          slug: $("#ai-gen-slug").value,
          title_ko: $("#ai-gen-title").value,
          duration: Number($("#ai-gen-dur").value || 8),
          prompt: $("#ai-gen-prompt").value,
        }),
      });
      toast(`AI generation queued: ${j.title}`);
      switchTab("outputs");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };

  // Outputs / Modals / Launchers
  $("#btn-refresh-jobs").onclick = refreshJobs;
  $("#btn-refresh-exports").onclick = refreshExports;
  $("#btn-launch-streamlit").onclick = launchStreamlit;
  $("#btn-hero-streamlit").onclick = launchStreamlit;
  $("#btn-modal-streamlit").onclick = launchStreamlit;
  $("#btn-open-settings").onclick = () => $("#settings-modal").showModal();
  $("#btn-close-settings").onclick = () => $("#settings-modal").close();
  $("#btn-close-st").onclick = () => $("#streamlit-modal").close();
  $("#btn-copy-st-cmd").onclick = async () => {
    const cmd = $("#st-modal-cmd").textContent;
    await navigator.clipboard.writeText(cmd);
    toast(`Copied: ${cmd}`);
  };
  $("#btn-save-settings").onclick = async () => {
    const keyVal = $("#set-gemini-key").value.trim();
    const payload = {
      default_gemini_model: $("#set-gemini-model").value.trim() || "gemini-2.5-flash",
      default_voice: $("#set-voice").value,
    };
    if (keyVal) payload.gemini_api_key = keyVal;
    await api("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("#set-gemini-key").value = "";
    await refreshStatus();
    toast("Settings saved.");
    $("#settings-modal").close();
  };

  // Background polling for active jobs
  setInterval(async () => {
    const hasActive = state.jobs.some((j) => j.status === "running" || j.status === "queued");
    if (hasActive) {
      await refreshJobs();
      const nowActive = state.jobs.some((j) => j.status === "running" || j.status === "queued");
      if (!nowActive) {
        await Promise.all([refreshExports(), refreshAudioFiles(), refreshStatus()]);
        const tplRes = await api("/api/templates");
        state.templates = tplRes.items || [];
        renderCatalog();
        toast("Background job finished!");
      }
    }
  }, 2500);

  loadInitialData().catch((err) => toast(err.message, true));
})();
