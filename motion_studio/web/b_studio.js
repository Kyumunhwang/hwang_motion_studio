/* CHA 코어 스튜디오 — B안 간편판 (한국어 UI · 1080×830 단일 클립) */
(() => {
  const state = {
    templates: [],
    selected: null,
    imageFile: null,
    recFile: null,
    jobs: [],
    tlTimer: null,
  };

  const $ = (s) => document.querySelector(s);

  function toast(msg, isError = false) {
    const el = document.createElement("div");
    el.className = "toast" + (isError ? " error" : "");
    el.textContent = msg;
    $("#b-toasts").appendChild(el);
    setTimeout(() => el.remove(), isError ? 5000 : 3000);
  }

  async function api(url, opts = {}) {
    const r = await fetch(url, opts);
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || `HTTP ${r.status}`);
    return d;
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function scaleFrame() {
    const shell = $("#b-stage");
    const iframe = $("#b-iframe");
    if (!shell || !iframe) return;
    iframe.style.transform = `scale(${shell.clientWidth / 1080})`;
  }
  window.addEventListener("resize", scaleFrame);

  async function init() {
    const [st, tpls, voices] = await Promise.all([
      api("/api/status"),
      api("/api/templates"),
      api("/api/voices"),
    ]);
    const t = st.tools || {};
    $("#b-tool-strip").innerHTML = [
      ["HyperFrames", t.hyperframes?.exists],
      ["Edge TTS", t.edge_tts?.exists],
      ["Whisper", t.whisper?.exists],
      ["FFmpeg", t.ffmpeg?.exists],
    ]
      .map(([n, ok]) => `<span class="status-chip ${ok ? "ok" : "missing"}"><i></i>${n}</span>`)
      .join("");
    $("#b-voice").innerHTML = (voices.items || []).map((v) => `<option value="${v.id}">${v.label}</option>`).join("");
    state.templates = tpls.items || [];
    $("#b-count").textContent = state.templates.length;
    renderList();
    if (state.templates.length) select(state.templates[0].slug);
    refreshJobs();
    refreshExports();
  }

  function renderList() {
    const q = ($("#b-search").value || "").toLowerCase();
    const list = state.templates.filter((t) => !q || `${t.slug} ${t.title_ko} ${t.pack} ${t.family}`.toLowerCase().includes(q));
    $("#b-template-list").innerHTML = list
      .map((t) => {
        const active = state.selected?.slug === t.slug;
        return `<button class="btn ${active ? "btn-outline-lime" : ""}" style="justify-content:flex-start;text-align:left;padding:9px 11px;display:block;white-space:normal;" data-slug="${t.slug}">
          <div style="font-weight:600;font-size:12.5px;">${escapeHtml(t.title_ko)}</div>
          <div class="mono muted" style="font-size:10.5px;">${t.slug} · ${t.duration}s</div>
        </button>`;
      })
      .join("");
    document.querySelectorAll("[data-slug]").forEach((b) => {
      b.onclick = () => select(b.dataset.slug);
    });
  }

  function select(slug) {
    const t = state.templates.find((x) => x.slug === slug);
    if (!t) return;
    state.selected = t;
    state.imageFile = null;
    state.recFile = null;
    $("#b-img-name").textContent = "기본";
    $("#b-rec-name").textContent = "기본";
    $("#b-sel-slug").textContent = `${t.pack.toUpperCase()} · ${t.slug} · ${t.duration}초`;
    $("#b-sel-title").textContent = t.title_ko;
    $("#b-scrub").max = String(t.duration);
    $("#b-time").textContent = `0.00 / ${t.duration.toFixed(2)}s`;

    const vars = (t.var_declarations || []).filter((d) => !["image", "recording", "recording_poster"].includes(d.id));
    $("#b-vars").innerHTML = vars.length
      ? vars
          .map((d) => {
            const val = String(d.default ?? "");
            return `<div class="field">
              <label class="field-label"><span>${escapeHtml(d.id)}</span><span class="mono muted">${escapeHtml(d.label || "")}</span></label>
              ${val.length > 50
                ? `<textarea class="textarea" data-bvar="${d.id}">${escapeHtml(val)}</textarea>`
                : `<input class="input" data-bvar="${d.id}" value="${escapeHtml(val)}" />`}
            </div>`;
          })
          .join("")
      : `<p class="muted" style="font-size:12.5px;">편집 가능한 텍스트 변수가 없습니다.</p>`;

    $("#b-media").style.display = t.supports_image || t.supports_recording ? "block" : "none";
    $("#b-img-wrap").style.display = t.supports_image ? "block" : "none";
    $("#b-rec-wrap").style.display = t.supports_recording ? "block" : "none";
    setMode("live", t.live_preview_url);
    renderList();
  }

  function getTl() {
    try {
      const w = $("#b-iframe").contentWindow;
      return w?.__timelines?.[state.selected?.slug] || (w?.__timelines ? Object.values(w.__timelines)[0] : null);
    } catch { return null; }
  }

  let pendingAutoPlay = false;

  function syncTl() {
    if (state.tlTimer) clearInterval(state.tlTimer);
    state.tlTimer = setInterval(() => {
      const tl = getTl();
      if (!tl || !state.selected) return;
      if (pendingAutoPlay && typeof tl.play === "function") {
        pendingAutoPlay = false;
        try { tl.play(0); } catch {}
      }
      const cur = tl.time ? tl.time() : 0;
      $("#b-scrub").value = String(Math.min(state.selected.duration, cur));
      $("#b-time").textContent = `${cur.toFixed(2)} / ${state.selected.duration.toFixed(2)}s`;
    }, 80);
  }

  function setMode(mode, liveUrl = null) {
    if (!state.selected) return;
    if (mode === "mp4" && state.selected.preview_mp4_url) {
      clearInterval(state.tlTimer);
      $("#b-iframe").style.display = "none";
      $("#b-video").style.display = "block";
      $("#b-video").src = state.selected.preview_mp4_url;
      $("#b-controls").style.display = "none";
    } else {
      $("#b-video").pause();
      $("#b-video").style.display = "none";
      $("#b-iframe").style.display = "block";
      $("#b-iframe").src = liveUrl || state.selected.live_preview_url;
      $("#b-controls").style.display = "flex";
      $("#b-iframe").onload = () => {
        scaleFrame();
        pendingAutoPlay = true;
        syncTl();
      };
    }
  }

  function collectVars() {
    const out = {};
    document.querySelectorAll("[data-bvar]").forEach((el) => { out[el.dataset.bvar] = el.value; });
    return out;
  }

  async function upload(file) {
    const r = await fetch("/api/upload", {
      method: "POST",
      headers: { "X-Filename": encodeURIComponent(file.name) },
      body: file,
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "업로드 실패");
    return d.filename;
  }

  async function refreshJobs() {
    const r = await api("/api/jobs");
    state.jobs = (r.items || []).slice(0, 4);
    $("#b-jobs").innerHTML = state.jobs
      .map(
        (j) => `<div class="job-item" style="padding:9px 11px;">
          <div class="job-top" style="margin-bottom:3px;">
            <strong style="font-size:12px;">${escapeHtml(j.title)}</strong>
            <span class="job-status ${j.status}">${j.progress}%</span>
          </div>
          <div class="progress-track"><div class="progress-fill" style="width:${j.progress}%"></div></div>
          <div class="muted" style="font-size:11px;">${escapeHtml(j.message || "")}</div>
        </div>`
      )
      .join("");
  }

  async function refreshExports() {
    const r = await api("/api/exports");
    $("#b-exports").innerHTML = (r.items || [])
      .slice(0, 5)
      .map(
        (f) => `<div class="audio-row">
          <span class="mono" style="font-size:11.5px;word-break:break-all;">${escapeHtml(f.filename)}</span>
          <a class="btn btn-sm btn-outline-lime" href="${f.url}" download="${escapeHtml(f.filename)}">다운로드</a>
        </div>`
      )
      .join("");
  }

  $("#b-search").oninput = renderList;
  $("#b-mode-live").onclick = () => setMode("live");
  $("#b-mode-mp4").onclick = () => setMode("mp4");
  $("#b-play").onclick = () => { const tl = getTl(); if (tl) { tl.play(); syncTl(); } };
  $("#b-pause").onclick = () => { const tl = getTl(); if (tl) { tl.pause(); clearInterval(state.tlTimer); } };
  $("#b-restart").onclick = () => { const tl = getTl(); if (tl) { tl.restart(); syncTl(); } };
  $("#b-scrub").oninput = (e) => {
    const tl = getTl();
    const t = Number(e.target.value);
    if (tl) { tl.pause(); tl.seek(t); }
    $("#b-time").textContent = `${t.toFixed(2)} / ${(state.selected?.duration || 0).toFixed(2)}s`;
  };
  $("#b-img-file").onchange = async (e) => {
    const f = e.target.files?.[0]; if (!f) return;
    try { state.imageFile = await upload(f); $("#b-img-name").textContent = state.imageFile; toast("이미지 업로드 완료"); } catch (err) { toast(err.message, true); }
  };
  $("#b-rec-file").onchange = async (e) => {
    const f = e.target.files?.[0]; if (!f) return;
    try { state.recFile = await upload(f); $("#b-rec-name").textContent = state.recFile; toast("녹화 파일 업로드 완료"); } catch (err) { toast(err.message, true); }
  };
  $("#b-update-prev").onclick = async () => {
    if (!state.selected) return;
    try {
      const r = await api("/api/preview-stage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: state.selected.slug, variables: collectVars(), image_file: state.imageFile, recording_file: state.recFile, strip_branding: $("#b-strip-brand").checked }),
      });
      const pvUrl = $("#b-strip-brand").checked ? r.preview_url : `${r.preview_url}?keep_brand=1`;
      setMode("live", pvUrl);
      toast("미리보기 갱신 완료!");
    } catch (err) { toast(err.message, true); }
  };
  $("#b-render").onclick = async () => {
    if (!state.selected) return;
    try {
      await api("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          slug: state.selected.slug,
          variables: collectVars(),
          image_file: state.imageFile,
          recording_file: state.recFile,
          format: "native",
          quality: $("#b-quality").value,
          fps: Number($("#b-fps").value),
          tts_text: $("#b-tts").value,
          voice: $("#b-voice").value,
          use_whisper: $("#b-whisper").checked,
          burn_subtitles: $("#b-burn").checked,
          loudnorm: $("#b-loud").checked,
          output_name: $("#b-outname").value,
          run_check: true,
          enforce_limits: true,
          strip_branding: $("#b-strip-brand").checked,
        }),
      });
      toast("1080×830 렌더링 작업을 시작했습니다.");
      refreshJobs();
    } catch (err) { toast(err.message, true); }
  };
  $("#b-btn-streamlit").onclick = async () => {
    const r = await api("/api/launch-streamlit", { method: "POST" });
    if (r.started && r.url) window.open(r.url, "_blank", "noopener");
    else toast("Streamlit 미설치: 터미널에서 'pip install streamlit' 실행 후 다시 시도하세요.", true);
  };

  setInterval(async () => {
    if (state.jobs.some((j) => j.status === "running" || j.status === "queued")) {
      await refreshJobs();
      if (!state.jobs.some((j) => j.status === "running" || j.status === "queued")) {
        refreshExports();
        toast("렌더링 완료!");
      }
    }
  }, 2500);

  init().catch((err) => toast(err.message, true));
})();
