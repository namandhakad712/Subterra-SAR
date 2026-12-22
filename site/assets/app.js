/* SubTerra-SAR v3.0.0 — Interactive Controller, GSAP Choreography, Evidence Explorer & Pro Lightbox */
(function () {
  "use strict";

  const DATA = window.SUBTERRA_DATA || {};
  const GALLERY = DATA.gallery || [];
  const GALLERY_BY_ID = Object.fromEntries(GALLERY.map((g) => [g.id, g]));
  const REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- 1. Theme Toggle ---------- */
  const root = document.documentElement;
  const savedTheme = localStorage.getItem("subterra-theme");
  if (savedTheme === "light" || savedTheme === "dark") {
    root.setAttribute("data-theme", savedTheme);
  }
  function updateThemeBtn() {
    const btn = document.getElementById("themeToggle");
    if (!btn) return;
    const isLight = root.getAttribute("data-theme") === "light";
    btn.textContent = isLight ? "☾ Dark" : "☀ Light";
    btn.setAttribute("aria-label", isLight ? "Switch to dark theme" : "Switch to light theme");
  }
  updateThemeBtn();
  const themeBtn = document.getElementById("themeToggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      localStorage.setItem("subterra-theme", next);
      updateThemeBtn();
    });
  }

  /* ---------- 2. Toast Utility ---------- */
  function showToast(msg) {
    let el = document.getElementById("toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.remove("show"), 2300);
  }
  window.copyText = function (text, label) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => showToast("Copied " + (label || "text") + " to clipboard"));
    } else {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast("Copied " + (label || "text"));
    }
  };

  /* ---------- 3. Ambient Interferometric Phase / Topographic Canvas ---------- */
  function initRadarCanvas() {
    const canvas = document.getElementById("radarCanvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    let w = 0, h = 0, raf = 0, t = 0;

    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      canvas.width = Math.max(1, Math.floor(w * dpr));
      canvas.height = Math.max(1, Math.floor(h * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();
    window.addEventListener("resize", resize, { passive: true });

    function drawFrame() {
      ctx.clearRect(0, 0, w, h);
      const isLight = root.getAttribute("data-theme") === "light";
      const rows = 14;
      for (let r = 0; r < rows; r++) {
        const yBase = (h / (rows + 1)) * (r + 1);
        ctx.beginPath();
        const isLBand = r % 2 === 0;
        ctx.strokeStyle = isLBand
          ? (isLight ? "rgba(15, 118, 110, 0.28)" : "rgba(45, 212, 191, 0.24)")
          : (isLight ? "rgba(180, 83, 9, 0.22)" : "rgba(232, 155, 72, 0.20)");
        ctx.lineWidth = isLBand ? 1.25 : 0.9;
        for (let x = 0; x <= w; x += 18) {
          const nx = x / Math.max(w, 1);
          const wave =
            Math.sin(nx * 6.2 + t * 0.55 + r * 0.42) * 14 +
            Math.cos(nx * 11.5 - t * 0.35 + r * 0.7) * 6;
          const y = yBase + wave;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      if (!REDUCED_MOTION) {
        t += 0.012;
        raf = requestAnimationFrame(drawFrame);
      }
    }
    drawFrame();
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) cancelAnimationFrame(raf);
      else if (!REDUCED_MOTION) raf = requestAnimationFrame(drawFrame);
    });
  }
  initRadarCanvas();

  /* ---------- 4. GSAP 3 + ScrollTrigger Choreography ---------- */
  function initGSAP() {
    const progressEl = document.getElementById("scrollProgress");
    if (progressEl) {
      window.addEventListener("scroll", () => {
        const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        progressEl.style.width = ((window.scrollY / max) * 100).toFixed(2) + "%";
      }, { passive: true });
    }

    if (REDUCED_MOTION || !window.gsap) return;
    const gsap = window.gsap;
    if (window.ScrollTrigger) gsap.registerPlugin(window.ScrollTrigger);

    // Hero entrance
    const heroItems = document.querySelectorAll(".gsap-hero");
    if (heroItems.length) {
      gsap.from(heroItems, {
        y: 22,
        opacity: 0,
        duration: 0.72,
        stagger: 0.08,
        ease: "power3.out",
        clearProps: "transform,opacity",
      });
    }

    if (!window.ScrollTrigger) return;

    // Animated KPI counters
    document.querySelectorAll("[data-count]").forEach((el) => {
      const target = parseFloat(el.getAttribute("data-count"));
      const decimals = parseInt(el.getAttribute("data-decimals") || "0", 10);
      const prefix = el.getAttribute("data-prefix") || "";
      const suffix = el.getAttribute("data-suffix") || "";
      const obj = { val: 0 };
      window.ScrollTrigger.create({
        trigger: el,
        start: "top 92%",
        once: true,
        onEnter: () => {
          gsap.to(obj, {
            val: target,
            duration: 1.15,
            ease: "power2.out",
            onUpdate: () => {
              el.textContent = prefix + obj.val.toFixed(decimals) + suffix;
            },
          });
        },
      });
    });

    // Falsification funnel bars
    document.querySelectorAll(".funnel-bar[data-pct]").forEach((bar) => {
      const pct = bar.getAttribute("data-pct");
      gsap.fromTo(
        bar,
        { width: "0%" },
        {
          width: pct + "%",
          duration: 0.95,
          ease: "power3.out",
          scrollTrigger: { trigger: bar, start: "top 90%", once: true },
        }
      );
    });

    // Section card reveals
    document.querySelectorAll(".gsap-reveal-group").forEach((group) => {
      const items = group.querySelectorAll(".gsap-reveal");
      if (!items.length) return;
      gsap.from(items, {
        y: 24,
        opacity: 0,
        duration: 0.62,
        stagger: 0.07,
        ease: "power2.out",
        clearProps: "transform,opacity",
        scrollTrigger: { trigger: group, start: "top 86%", once: true },
      });
    });
  }

  /* ---------- 5. Pro Scientific Lightbox (Zoom / Pan / Keyboard) ---------- */
  const lb = {
    list: GALLERY,
    index: 0,
    scale: 1,
    tx: 0,
    ty: 0,
    dragging: false,
    startX: 0,
    startY: 0,
  };

  function ensureLightboxDOM() {
    if (document.getElementById("lightbox")) return;
    const div = document.createElement("div");
    div.id = "lightbox";
    div.className = "lightbox";
    div.setAttribute("role", "dialog");
    div.setAttribute("aria-modal", "true");
    div.innerHTML = `
      <div class="lb-stage">
        <button class="lb-nav-btn lb-prev" id="lbPrev" aria-label="Previous proof">&#8592;</button>
        <div class="lb-img-wrap" id="lbImgWrap">
          <img id="lbImg" alt="" draggable="false" />
        </div>
        <button class="lb-nav-btn lb-next" id="lbNext" aria-label="Next proof">&#8594;</button>
        <div class="lb-controls">
          <button class="lb-btn" id="lbZoomOut" title="Zoom out (-)">−</button>
          <span class="mono" id="lbZoomVal" style="font-size:12px;padding:0 6px;color:#cbd5e1;">100%</span>
          <button class="lb-btn" id="lbZoomIn" title="Zoom in (+)">+</button>
          <button class="lb-btn" id="lbReset" title="Reset view (0)">Reset</button>
          <span class="mono" id="lbCounter" style="font-size:11px;padding-left:6px;color:#94a3b8;">1 / 1</span>
        </div>
      </div>
      <aside class="lb-sidebar">
        <div class="lb-close-row">
          <span class="chip-badge copper" id="lbRound"></span>
          <button class="lb-btn" id="lbClose" aria-label="Close lightbox">✕ Esc</button>
        </div>
        <div id="lbVerdictWrap"></div>
        <h3 id="lbTitle"></h3>
        <p id="lbSubtitle"></p>
        <div class="lb-metrics" id="lbMetrics"></div>
        <div class="lb-note" id="lbNote"></div>
        <div class="mono" id="lbFileMeta" style="font-size:11px;color:#94a3b8;"></div>
        <div class="lb-actions">
          <a class="btn btn-primary" id="lbRawLink" target="_blank" rel="noopener" style="justify-content:center;">Open Archival 300-DPI PNG ↗</a>
          <a class="btn" id="lbGhLink" target="_blank" rel="noopener" style="justify-content:center;">Inspect File in GitHub Repository</a>
        </div>
      </aside>
    `;
    document.body.appendChild(div);

    const imgWrap = document.getElementById("lbImgWrap");
    const img = document.getElementById("lbImg");

    function applyTransform() {
      img.style.transform = `translate(${lb.tx}px, ${lb.ty}px) scale(${lb.scale})`;
      document.getElementById("lbZoomVal").textContent = Math.round(lb.scale * 100) + "%";
      imgWrap.classList.toggle("zoomed", lb.scale > 1.01);
    }
    function setZoom(nextScale) {
      lb.scale = Math.max(1, Math.min(4, nextScale));
      if (lb.scale <= 1.01) { lb.tx = 0; lb.ty = 0; }
      applyTransform();
    }

    document.getElementById("lbClose").addEventListener("click", closeLightbox);
    document.getElementById("lbPrev").addEventListener("click", () => stepLightbox(-1));
    document.getElementById("lbNext").addEventListener("click", () => stepLightbox(1));
    document.getElementById("lbZoomIn").addEventListener("click", () => setZoom(lb.scale + 0.75));
    document.getElementById("lbZoomOut").addEventListener("click", () => setZoom(lb.scale - 0.75));
    document.getElementById("lbReset").addEventListener("click", () => setZoom(1));

    imgWrap.addEventListener("dblclick", () => setZoom(lb.scale > 1.2 ? 1 : 2.25));
    imgWrap.addEventListener("wheel", (e) => {
      e.preventDefault();
      setZoom(lb.scale + (e.deltaY < 0 ? 0.35 : -0.35));
    }, { passive: false });

    imgWrap.addEventListener("mousedown", (e) => {
      if (lb.scale <= 1.01) return;
      lb.dragging = true;
      lb.startX = e.clientX - lb.tx;
      lb.startY = e.clientY - lb.ty;
      imgWrap.classList.add("dragging");
    });
    window.addEventListener("mousemove", (e) => {
      if (!lb.dragging) return;
      lb.tx = e.clientX - lb.startX;
      lb.ty = e.clientY - lb.startY;
      applyTransform();
    });
    window.addEventListener("mouseup", () => {
      lb.dragging = false;
      imgWrap.classList.remove("dragging");
    });

    document.addEventListener("keydown", (e) => {
      const el = document.getElementById("lightbox");
      if (!el || !el.classList.contains("open")) return;
      if (e.key === "Escape") closeLightbox();
      else if (e.key === "ArrowLeft") stepLightbox(-1);
      else if (e.key === "ArrowRight") stepLightbox(1);
      else if (e.key === "+" || e.key === "=") setZoom(lb.scale + 0.75);
      else if (e.key === "-") setZoom(lb.scale - 0.75);
      else if (e.key === "0") setZoom(1);
    });

    lb._applyTransform = applyTransform;
  }

  function verdictPillClass(v) {
    const s = (v || "").toLowerCase();
    if (s.includes("verified") || s.includes("negative control")) return "pass";
    if (s.includes("falsified") || s.includes("reject") || s.includes("superseded")) return "fail";
    if (s.includes("honest zero") || s.includes("l-only")) return "warn";
    return "info";
  }

  function renderLightboxItem() {
    const item = lb.list[lb.index];
    if (!item) return;
    lb.scale = 1; lb.tx = 0; lb.ty = 0;
    if (lb._applyTransform) lb._applyTransform();

    const img = document.getElementById("lbImg");
    img.src = item.full;
    img.alt = item.title;
    document.getElementById("lbRound").textContent = item.round;
    document.getElementById("lbVerdictWrap").innerHTML =
      `<span class="pill ${verdictPillClass(item.verdict)}">${escapeHTML(item.verdict)}</span>`;
    document.getElementById("lbTitle").textContent = item.title;
    document.getElementById("lbSubtitle").textContent = item.subtitle;
    document.getElementById("lbNote").textContent = item.note;
    document.getElementById("lbCounter").textContent = `${lb.index + 1} / ${lb.list.length}`;
    document.getElementById("lbFileMeta").textContent =
      `Optimized WebP: ${item.full_w}×${item.full_h} (${item.full_kb} KB) · Archival PNG: ${item.orig_w}×${item.orig_h} (${item.orig_kb} KB) · Path: ${item.repo_path}`;
    document.getElementById("lbRawLink").href = item.raw_url;
    document.getElementById("lbGhLink").href = item.github_url;

    const mEl = document.getElementById("lbMetrics");
    mEl.innerHTML = (item.metrics || [])
      .map(([k, v]) => `<div class="lb-metric"><span>${escapeHTML(k)}</span><strong>${escapeHTML(v)}</strong></div>`)
      .join("");
  }

  function openLightbox(id, activeList) {
    ensureLightboxDOM();
    lb.list = (activeList && activeList.length) ? activeList : GALLERY;
    const idx = lb.list.findIndex((g) => g.id === id);
    lb.index = idx >= 0 ? idx : 0;
    renderLightboxItem();
    document.getElementById("lightbox").classList.add("open");
    document.body.style.overflow = "hidden";
  }
  function closeLightbox() {
    const el = document.getElementById("lightbox");
    if (el) el.classList.remove("open");
    document.body.style.overflow = "";
  }
  function stepLightbox(delta) {
    if (!lb.list.length) return;
    lb.index = (lb.index + delta + lb.list.length) % lb.list.length;
    renderLightboxItem();
  }
  window.openProof = function (id) { openLightbox(id, GALLERY); };

  function escapeHTML(str) {
    return String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  /* ---------- 6. Index Page: 11-Tab Ground-Truth Evidence Explorer ---------- */
  function initEvidenceExplorer() {
    const tableEl = document.getElementById("evidenceTable");
    if (!tableEl) return;

    const tabs = {
      v3_verified_22: {
        cols: [
          { k: "reach_id", label: "Reach ID" },
          { k: "round", label: "Rnd" },
          { k: "region", label: "Region" },
          { k: "mode", label: "NISAR Mode" },
          { k: "length_km", label: "Len (km)" },
          { k: "sinuosity", label: "SI" },
          { k: "c_joint_db", label: "|C_joint| (dB)" },
          { k: "prom_1km_db", label: "Prom_1km (dB)" },
          { k: "r_all", label: "11-Yr r" },
          { k: "r_nz", label: "11-Yr r_nz" },
          { k: "ndvi_max_3yr", label: "3-Yr NDVI" },
          { k: "novelty", label: "Novelty" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.v3_verified_22 || [],
        renderCell: (r, col) => {
          if (col === "reach_id") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "round") return `<span class="pill ${r[col] === "R20" ? "pass" : "info"}">${escapeHTML(r[col])}</span>`;
          if (col === "r_nz") return `<span class="pill pass">${Number(r[col]).toFixed(4)}</span>`;
          if (col === "novelty") return `<span class="pill ${r[col].includes("Newly") ? "pass" : "info"}">${escapeHTML(r[col])}</span>`;
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r20_nesz_benchmark: {
        cols: [
          { k: "target", label: "Basin" },
          { k: "sensor_mode", label: "Sensor / Mode" },
          { k: "bw_mhz", label: "BW (MHz)" },
          { k: "dark_tail_sigma0_db", label: "Dark-Tail σ⁰ (dB)" },
          { k: "official_h5_nesz_db", label: "Official NESZ (dB)" },
          { k: "official_h5_inc_deg", label: "Inc (°)" },
          { k: "snr_db", label: "SNR (dB)" },
          { k: "deming_slope", label: "Deming Slope" },
          { k: "r_vs_palsar2", label: "r vs P2" },
          { k: "dark_tail_frac_pct", label: "Tail <= −3.5 dB (%)" },
          { k: "verified_reaches", label: "Verified" },
          { k: "chip_id", label: "Plate" },
        ],
        rows: DATA.r20_nesz_benchmark || [],
        renderCell: (r, col) => {
          if (col === "sensor_mode") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "official_h5_nesz_db" || col === "official_h5_inc_deg" || col === "bw_mhz") {
            return `<span class="mono">${r[col] === null ? "—" : escapeHTML(r[col])}</span>`;
          }
          if (col === "snr_db") {
            if (r[col] === null) return `<span class="mono">—</span>`;
            const cls = r[col] >= 3.0 ? "pass" : "fail";
            return `<span class="pill ${cls}">${r[col] >= 0 ? "+" : ""}${Number(r[col]).toFixed(2)} dB</span>`;
          }
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">NESZ Plate</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r20_cyclone_timeseries: {
        cols: [
          { k: "year", label: "Epoch" },
          { k: "date_utc", label: "Date (UTC, N19E054)" },
          { k: "flag", label: "Flag" },
          { k: "oman_core_hh_db", label: "Oman Core HH (dB)" },
          { k: "oman_interfl_hh_db", label: "Oman Interfl. HH (dB)" },
          { k: "oman_interfl_hv_db", label: "Oman Interfl. HV (dB)" },
          { k: "oman_c10km_db", label: "Oman C10km (dB)" },
          { k: "era5_365d_mm", label: "ERA5 365d (mm)" },
          { k: "selima_interfl_hh_db", label: "Selima Interfl. HH (dB)" },
          { k: "linci_drift_deg", label: "linci Drift" },
          { k: "chip_id", label: "Plate" },
        ],
        rows: DATA.r20_cyclone_timeseries || [],
        renderCell: (r, col) => {
          if (col === "year") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "flag") return `<span class="pill ${r[col] === "VALID" ? "pass" : "warn"}">${escapeHTML(r[col])}</span>`;
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">Hydro Plate</button>`;
          return `<span class="mono">${r[col] === null ? "—" : escapeHTML(r[col])}</span>`;
        },
      },
      r18_verified: {
        cols: [
          { k: "candidate_id", label: "Paleochannel ID" },
          { k: "region", label: "Region" },
          { k: "length_km", label: "Len (km)" },
          { k: "sinuosity", label: "SI" },
          { k: "desc_signed_dB", label: "DESC Δσ (dB)" },
          { k: "asc_signed_dB", label: "ASC Δσ (dB)" },
          { k: "prom_1km_dB", label: "Prom_1km (dB)" },
          { k: "coh_mean", label: "Coh 12d" },
          { k: "ndvi_max_3yr", label: "3-Yr NDVI" },
          { k: "osm_overlap_150m_pct", label: "OSM 150m (%)" },
          { k: "g25_status", label: "Gate 2.5" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.round18_verified || [],
        renderCell: (r, col) => {
          if (col === "candidate_id") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "osm_overlap_150m_pct") return `<span class="pill pass">${Number(r[col]).toFixed(2)}%</span>`;
          if (col === "g25_status") {
            const s = r[col] || "";
            const lbl = s.includes("PASS") ? "PASS" : (s.includes("ABSTAIN") ? "ABSTAIN (flat)" : "SOFT->G4 Clear");
            return `<span class="pill ${s.includes("PASS") ? "pass" : "info"}">${lbl}</span>`;
          }
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r18_targets: {
        cols: [
          { k: "target_id", label: "Window ID" },
          { k: "region", label: "Region" },
          { k: "area_km2", label: "Area (km²)" },
          { k: "bare_sand_km2", label: "Bare Sand (km²)" },
          { k: "bare_sand_pct", label: "Bare (%)" },
          { k: "glo30_relief_2km_m", label: "Relief 2km (m)" },
          { k: "cross_orbit_r_20m", label: "Cross-Orbit r" },
          { k: "coh_mean_scene", label: "Coh 12d" },
          { k: "osm_way_count", label: "OSM Ways (PBF)" },
          { k: "g4_verified", label: "Verified" },
        ],
        rows: DATA.round18_targets || [],
        renderCell: (r, col) => {
          if (col === "target_id") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "g4_verified") return `<span class="pill ${r[col] > 0 ? "pass" : "warn"}">${r[col]}</span>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r18_audit: {
        cols: [
          { k: "candidate_id", label: "Candidate ID" },
          { k: "polarity", label: "Pol" },
          { k: "length_km", label: "Len (km)" },
          { k: "desc_signed_dB", label: "DESC (dB)" },
          { k: "asc_signed_dB", label: "ASC (dB)" },
          { k: "coh_mean", label: "Coh 12d" },
          { k: "osm_overlap_150m_pct", label: "OSM 150m (%)" },
          { k: "gate4_verdict", label: "Gate 4 Verdict" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.round18_audit || [],
        renderCell: (r, col) => {
          if (col === "candidate_id") return `<span class="mono" style="font-weight:600;">${escapeHTML(r[col])}</span>`;
          if (col === "gate4_verdict") return `<span class="pill ${r.verified ? "pass" : "fail"}">${escapeHTML(r[col].replaceAll("_", " "))}</span>`;
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      catalog: {
        cols: [
          { k: "candidate_id", label: "Feature ID" },
          { k: "target_id", label: "Site" },
          { k: "length_km", label: "Length (km)" },
          { k: "sinuosity", label: "Sinuosity" },
          { k: "mean_contrast_db", label: "L-Contrast (dB)" },
          { k: "ls_delta_db", label: "Live |L−S| (dB)" },
          { k: "depth_estimate_m", label: "Depth (m)" },
          { k: "tier", label: "Status / Tier" },
        ],
        rows: DATA.verified_catalog || [],
        renderCell: (r, col) => {
          if (col === "candidate_id") return `<span class="mono" style="font-weight:600;">${escapeHTML(r[col])}</span>`;
          if (col === "depth_estimate_m") return `<span class="mono" style="color:var(--ink-soft);">null</span>`;
          if (col === "ls_delta_db") return r[col] != null ? `<span class="mono">${r[col]} dB</span>` : `<span class="mono" style="color:var(--ink-soft);">0 S-band</span>`;
          if (col === "tier") {
            const isSahara = r.target_id.includes("sahara");
            return `<span class="pill ${isSahara ? "fail" : "warn"}">${isSahara ? "Falsified Nile Floodplain (R18M2)" : "L-Only Surface (~1 dB)"}</span>`;
          }
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r16: {
        cols: [
          { k: "reach_id", label: "Reach" },
          { k: "corridor", label: "Corridor" },
          { k: "length_km", label: "Len (km)" },
          { k: "sinuosity", label: "SI" },
          { k: "ndvi_max_3yr", label: "3-Yr NDVImax" },
          { k: "tpi_500m", label: "TPI_500m (m)" },
          { k: "nearest_osm", label: "Nearest OSM" },
          { k: "visual_class", label: "Gate 4 Optical Class" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.round16_audit || [],
        renderCell: (r, col) => {
          if (col === "reach_id") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "visual_class") return `<span class="pill fail">${escapeHTML(r[col].replaceAll("_", " "))}</span>`;
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r17_9: {
        cols: [
          { k: "reach_id", label: "Reach" },
          { k: "corridor", label: "Corridor" },
          { k: "median_abs_ls_db", label: "med |L−S| (dB)" },
          { k: "in_band_pct", label: "In [3.5,9.5] (%)" },
          { k: "l_hh_med_db", label: "L_HH (dB)" },
          { k: "s_hh_med_db", label: "S_HH (dB)" },
          { k: "qpdh_H", label: "QPDH H" },
          { k: "qpdh_alpha_deg", label: "QPDH α (°)" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.round17_r01_r09 || [],
        renderCell: (r, col) => {
          if (col === "reach_id") return `<span class="mono" style="font-weight:700;">${escapeHTML(r[col])}</span>`;
          if (col === "qpdh_alpha_deg") {
            const dih = r[col] >= 60;
            return `<span class="pill ${dih ? "fail" : "info"}">${r[col]}°${dih ? " Dihedral" : ""}</span>`;
          }
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">Inspect</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r17_wt: {
        cols: [
          { k: "candidate_id", label: "Candidate ID" },
          { k: "mode", label: "Mode" },
          { k: "length_km", label: "Len (km)" },
          { k: "sinuosity", label: "SI" },
          { k: "med_abs_ls_db", label: "med |L−S| (dB)" },
          { k: "prom_delta_db", label: "PromΔ (dB)" },
          { k: "slope_deg", label: "Slope (°)" },
          { k: "tpi_500m", label: "TPI (m)" },
          { k: "qpdh_alpha_deg", label: "QPDH α (°)" },
          { k: "chip_id", label: "Gate 4" },
        ],
        rows: DATA.round17_wt_candidates || [],
        renderCell: (r, col) => {
          if (col === "candidate_id") return `<span class="mono" style="font-weight:600;">${escapeHTML(r[col])}</span>`;
          if (col === "chip_id") {
            return r[col]
              ? `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`
              : `<span class="pill fail">Pre-G4 Reject</span>`;
          }
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
      r17_g4: {
        cols: [
          { k: "candidate_id", label: "Candidate ID" },
          { k: "mode", label: "Mode" },
          { k: "visual_class", label: "Visual Class" },
          { k: "med_abs_ls_db", label: "|L−S| (dB)" },
          { k: "slope_deg", label: "Slope (°)" },
          { k: "tpi_500m", label: "TPI (m)" },
          { k: "qpdh_alpha_deg", label: "QPDH α (°)" },
          { k: "verdict", label: "Verdict" },
          { k: "chip_id", label: "Proof" },
        ],
        rows: DATA.round17_gate4 || [],
        renderCell: (r, col) => {
          if (col === "candidate_id") return `<span class="mono" style="font-weight:600;">${escapeHTML(r[col])}</span>`;
          if (col === "verdict") return `<span class="pill fail">${escapeHTML(r[col])}</span>`;
          if (col === "visual_class") return `<span class="mono" style="font-size:11.5px;">${escapeHTML(r[col].replaceAll("_", " "))}</span>`;
          if (col === "chip_id") return `<button class="chip-inspect-btn" data-open-proof="${escapeHTML(r[col])}">6-Panel Chip</button>`;
          return `<span class="mono">${escapeHTML(r[col])}</span>`;
        },
      },
    };

    let activeTab = "v3_verified_22";
    let query = "";
    let sortKey = null;
    let sortAsc = true;

    function renderTable() {
      const cfg = tabs[activeTab];
      let rows = cfg.rows.slice();
      if (query) {
        const q = query.toLowerCase();
        rows = rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q));
      }
      if (sortKey) {
        rows.sort((a, b) => {
          const va = a[sortKey], vb = b[sortKey];
          if (typeof va === "number" && typeof vb === "number") return sortAsc ? va - vb : vb - va;
          return sortAsc ? String(va ?? "").localeCompare(String(vb ?? "")) : String(vb ?? "").localeCompare(String(va ?? ""));
        });
      }
      const thead = `<thead><tr>${cfg.cols.map((c) => `<th data-sort="${c.k}">${escapeHTML(c.label)}${sortKey === c.k ? (sortAsc ? " ↑" : " ↓") : ""}</th>`).join("")}</tr></thead>`;
      const tbody = `<tbody>${
        rows.length
          ? rows.map((r) => `<tr>${cfg.cols.map((c) => `<td>${cfg.renderCell(r, c.k)}</td>`).join("")}</tr>`).join("")
          : `<tr><td colspan="${cfg.cols.length}" style="text-align:center;color:var(--ink-soft);padding:1.6rem;">No matching records for "${escapeHTML(query)}".</td></tr>`
      }</tbody>`;
      tableEl.innerHTML = thead + tbody;

      tableEl.querySelectorAll("th[data-sort]").forEach((th) => {
        th.addEventListener("click", () => {
          const k = th.getAttribute("data-sort");
          if (sortKey === k) sortAsc = !sortAsc;
          else { sortKey = k; sortAsc = true; }
          renderTable();
        });
      });
      tableEl.querySelectorAll("[data-open-proof]").forEach((btn) => {
        btn.addEventListener("click", () => openLightbox(btn.getAttribute("data-open-proof"), GALLERY));
      });
    }

    document.querySelectorAll(".tab-btn[data-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn[data-tab]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        activeTab = btn.getAttribute("data-tab");
        sortKey = null;
        renderTable();
      });
    });
    const searchEl = document.getElementById("evidenceSearch");
    if (searchEl) {
      searchEl.addEventListener("input", (e) => {
        query = e.target.value.trim();
        renderTable();
      });
    }
    renderTable();
  }

  /* ---------- 7. Index Page: Featured Plates Preview & Citation Switcher ---------- */
  function initFeaturedPlates() {
    const grid = document.getElementById("featuredPlatesGrid");
    if (!grid) return;
    const featuredIds = [
      "fig_round20_fig1_nasv_vs_2005_nesz_unlock",
      "fig_round20_fig2_oman_east_extension_mosaic",
      "fig_round20_fig3_cyclone_mekunu_hydro_radar_transient",
      "fig_round18_fig1_thin_sand_physics_regime",
      "fig_round18_fig2_verified_paleochannel_showcase",
      "fig_round17_fig1_western_thar_dualband_ls_qpdh_plate",
    ];
    const items = featuredIds.map((id) => GALLERY_BY_ID[id]).filter(Boolean);
    grid.innerHTML = items.map((item) => buildProofCardHTML(item)).join("");
    grid.querySelectorAll(".proof-card").forEach((card) => {
      card.addEventListener("click", () => openLightbox(card.getAttribute("data-id"), items));
    });

    const r1920Strip = document.getElementById("r1920VerifiedChipsGrid");
    if (r1920Strip) {
      const r1920Chips = GALLERY.filter((g) => g.category === "r19_20_verified");
      r1920Strip.innerHTML = r1920Chips.map((item) => buildProofCardHTML(item, true)).join("");
      r1920Strip.querySelectorAll(".proof-card").forEach((card) => {
        card.addEventListener("click", () => openLightbox(card.getAttribute("data-id"), r1920Chips));
      });
    }

    const r18Strip = document.getElementById("r18VerifiedChipsGrid");
    if (r18Strip) {
      const r18Chips = GALLERY.filter((g) => g.category === "r18_verified");
      r18Strip.innerHTML = r18Chips.map((item) => buildProofCardHTML(item, true)).join("");
      r18Strip.querySelectorAll(".proof-card").forEach((card) => {
        card.addEventListener("click", () => openLightbox(card.getAttribute("data-id"), r18Chips));
      });
    }

    const chipStrip = document.getElementById("r17ChipsGrid");
    if (chipStrip) {
      const chips = GALLERY.filter((g) => g.category === "r17_chips");
      chipStrip.innerHTML = chips.map((item) => buildProofCardHTML(item, true)).join("");
      chipStrip.querySelectorAll(".proof-card").forEach((card) => {
        card.addEventListener("click", () => openLightbox(card.getAttribute("data-id"), chips));
      });
    }
  }

  function buildProofCardHTML(item, compact) {
    const kv = (item.metrics || []).slice(0, compact ? 2 : 3)
      .map(([k, v]) => `<span class="proof-kv">${escapeHTML(k)}: <strong>${escapeHTML(v)}</strong></span>`)
      .join("");
    return `
      <article class="proof-card gsap-reveal" data-id="${escapeHTML(item.id)}" tabindex="0" role="button" aria-label="Inspect ${escapeHTML(item.title)}">
        <div class="proof-media">
          <img src="${escapeHTML(item.thumb)}" width="${item.thumb_w}" height="${item.thumb_h}" alt="${escapeHTML(item.title)}" loading="lazy" decoding="async" />
          <span class="proof-round-tag">${escapeHTML(item.round)}</span>
          <span class="proof-res-tag">${item.orig_w}×${item.orig_h} · ${item.thumb_kb} KB WebP</span>
        </div>
        <div class="proof-body">
          <div><span class="pill ${verdictPillClass(item.verdict)}">${escapeHTML(item.verdict)}</span></div>
          <h3>${escapeHTML(item.title)}</h3>
          <p>${escapeHTML(item.subtitle)}</p>
          <div class="proof-meta-strip">${kv}</div>
        </div>
      </article>
    `;
  }

  function initCitationWidget() {
    const pre = document.getElementById("citationCode");
    if (!pre) return;
    const formats = {
      bibtex: `@software{dhakad_subterra_sar_2026_v3,
  author       = {Dhakad, Naman},
  title        = {{SubTerra-SAR (v3.0.0 / SubTerra-SAR-Bench): Pure-Physics Multi-Mission L-Band & Dual-Frequency NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Adversarial Falsification}},
  version      = {3.0.0},
  year         = {2026},
  month        = dec,
  publisher    = {GitHub / EarthArXiv},
  doi          = {10.31223/X5KV6K},
  url          = {https://github.com/namandhakad712/Subterra-SAR},
  note         = {Release tag v3.0.0 (superseding v2.0.0 & v1.0.0); 22 verified buried paleochannels (73.814 km; 28.634 km R18 + 45.180 km R19-20; R18M2/R20M1/R20M2); 164 WebP proofs; CC-BY-4.0 dataset / MIT code; 360 passed, 4 local-OSM skipped}
}`,
      preprint: `@article{dhakad_subterra_sar_2026_eartharxiv,
  author       = {Dhakad, Naman},
  title        = {SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification},
  journal      = {EarthArXiv (Non-Peer-Reviewed Preprint, Version 2; SubTerra-SAR v3.0.0)},
  year         = {2026},
  doi          = {10.31223/X5KV6K},
  url          = {https://doi.org/10.31223/X5KV6K}
}`,
      apa: `Dhakad, N. (2026). SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification (Version 2 / Release v3.0.0). EarthArXiv. https://doi.org/10.31223/X5KV6K`,
      ieee: `N. Dhakad, "SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification," EarthArXiv Preprint Version 2 (Release v3.0.0), Dec. 2026, doi: 10.31223/X5KV6K.`,
    };
    let current = "bibtex";
    pre.textContent = formats[current];
    document.querySelectorAll(".tab-btn[data-cite]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn[data-cite]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        current = btn.getAttribute("data-cite");
        pre.textContent = formats[current];
      });
    });
    const copyBtn = document.getElementById("copyCiteBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", () => window.copyText(formats[current], current.toUpperCase() + " citation"));
    }
  }

  /* ---------- 8. Dedicated Gallery Page Controller (gallery.html) ---------- */
  function initGalleryPage() {
    const grid = document.getElementById("fullGalleryGrid");
    if (!grid) return;

    const categories = [
      { id: "all", label: "All Proofs" },
      { id: "hero", label: "Hero Publication Plates" },
      { id: "r19_20_verified", label: "Rounds 19–20 Verified Buried (13)" },
      { id: "r19_20_rejected", label: "Rounds 19–20 Gate 4 Rejected (33)" },
      { id: "r18_verified", label: "Round 18 Verified Buried Paleochannels (9)" },
      { id: "r18_chips_rejected", label: "Round 18 Rejected & Erratum Chips (25)" },
      { id: "verified", label: "Legacy Round-9 Controls & Catalog" },
      { id: "r17_chips", label: "Round 17 Gate 4 Chips (WT1)" },
      { id: "r16_chips", label: "Round 16 Gate 4 Chips (R01–R18)" },
      { id: "dualband_sweeps", label: "Round 10–11 L−S Sweeps & Chips" },
      { id: "r14_archive", label: "Round 14 S-Band ML (Falsified)" },
      { id: "calibration", label: "Synthetic & Baseline Scans" },
    ];

    const pillsEl = document.getElementById("categoryPills");
    const countEl = document.getElementById("galleryCount");
    const searchEl = document.getElementById("gallerySearch");
    const verdictEl = document.getElementById("verdictFilter");

    let activeCat = new URLSearchParams(window.location.search).get("cat") || "all";
    if (!categories.some((c) => c.id === activeCat)) activeCat = "all";
    let activeVerdict = "all";
    let searchQuery = "";
    let filtered = GALLERY.slice();

    pillsEl.innerHTML = categories.map((c) => {
      const n = c.id === "all" ? GALLERY.length : GALLERY.filter((g) => g.category === c.id).length;
      return `<button class="filter-pill ${c.id === activeCat ? "active" : ""}" data-cat="${c.id}">${escapeHTML(c.label)} <span class="mono" style="opacity:0.75;">(${n})</span></button>`;
    }).join("");

    function applyFilter() {
      const q = searchQuery.toLowerCase();
      filtered = GALLERY.filter((item) => {
        if (activeCat !== "all" && item.category !== activeCat) return false;
        if (activeVerdict !== "all") {
          const cls = verdictPillClass(item.verdict);
          if (activeVerdict === "verified" && cls !== "pass") return false;
          if (activeVerdict === "falsified" && cls !== "fail") return false;
          if (activeVerdict === "zero" && cls !== "warn") return false;
          if (activeVerdict === "diag" && cls !== "info") return false;
        }
        if (q) {
          const blob = [item.id, item.round, item.title, item.subtitle, item.verdict, item.note, item.repo_path, JSON.stringify(item.metrics)].join(" ").toLowerCase();
          if (!blob.includes(q)) return false;
        }
        return true;
      });

      countEl.textContent = `Showing ${filtered.length} of ${GALLERY.length} verified scientific proofs`;
      if (!filtered.length) {
        grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:3rem;color:var(--ink-soft);border:1px dashed var(--border-strong);border-radius:14px;">No proofs match the active filters. Try clearing your search query or switching category.</div>`;
        return;
      }
      grid.innerHTML = filtered.map((item) => buildProofCardHTML(item, false)).join("");
      grid.querySelectorAll(".proof-card").forEach((card) => {
        const open = () => openLightbox(card.getAttribute("data-id"), filtered);
        card.addEventListener("click", open);
        card.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
      });

      if (!REDUCED_MOTION && window.gsap) {
        window.gsap.from(grid.querySelectorAll(".proof-card"), {
          y: 16, opacity: 0, duration: 0.42, stagger: 0.025, ease: "power2.out", clearProps: "transform,opacity"
        });
      }
    }

    pillsEl.querySelectorAll(".filter-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        pillsEl.querySelectorAll(".filter-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        activeCat = btn.getAttribute("data-cat");
        applyFilter();
      });
    });
    if (searchEl) {
      searchEl.addEventListener("input", (e) => { searchQuery = e.target.value.trim(); applyFilter(); });
    }
    if (verdictEl) {
      verdictEl.addEventListener("change", (e) => { activeVerdict = e.target.value; applyFilter(); });
    }
    document.querySelectorAll("[data-cols]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-cols]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        grid.classList.remove("cols-2", "cols-4");
        const c = btn.getAttribute("data-cols");
        if (c === "2") grid.classList.add("cols-2");
        if (c === "4") grid.classList.add("cols-4");
      });
    });

    applyFilter();

    // Support deep link ?proof=<id>
    const deepId = new URLSearchParams(window.location.search).get("proof");
    if (deepId && GALLERY_BY_ID[deepId]) {
      openLightbox(deepId, GALLERY);
    }
  }

  /* ---------- Bootstrap ---------- */
  document.addEventListener("DOMContentLoaded", () => {
    initEvidenceExplorer();
    initFeaturedPlates();
    initCitationWidget();
    initGalleryPage();
    initGSAP();
  });
})();
