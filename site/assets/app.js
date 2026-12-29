/* ==========================================================================
   Orbital Subsurface Atlas — Client-Side Physics Engine & Interactive Portal
   Exact JS port of src/subterra/physics/twolayer_em_model.py + Atlas + Gallery
   ========================================================================== */
(function () {
  "use strict";

  const DATA = window.SUBTERRA_DATA || {};
  const C0 = 299792458.0;
  const NISAR_F_GHZ = 1.2575;
  const LAMBDA0 = C0 / (NISAR_F_GHZ * 1e9); // 0.2384035 m

  // ------------------------------------------------------------------------
  // 1. Exact Two-Layer Electromagnetic + NESZ Physics Functions
  // ------------------------------------------------------------------------
  function cSqrt(re, im) {
    const r = Math.hypot(re, im);
    const u = Math.sqrt(Math.max(0, (r + re) / 2));
    const v = Math.sqrt(Math.max(0, (r - re) / 2)) * (im < 0 ? -1 : 1);
    return [u, v];
  }

  function cDiv(a, b) {
    const den = b[0] * b[0] + b[1] * b[1];
    return [(a[0] * b[0] + a[1] * b[1]) / den, (a[1] * b[0] - a[0] * b[1]) / den];
  }

  // Mätzler (1998) dry quartz sand + Hallikainen (1985) sandy-soil moisture mixing
  function sandPermittivity(mvPct) {
    const rhoB = 1.60;
    const rhoS = 2.65;
    const epsQ = 4.50;
    const fSolid = rhoB / rhoS;
    const nEff = 1.0 + fSolid * (Math.sqrt(epsQ) - 1.0);
    const epsDryRe = nEff * nEff; // 2.8124
    const epsDryIm = epsDryRe * 0.004; // 0.01125
    const mv = Math.max(0, mvPct / 100.0);
    // Hallikainen et al. (1985) 1.4 GHz sandy soil (S=0.92, C=0.02) polynomial increment
    const dRe = 18.2 * mv + 225.0 * mv * mv;
    const dIm = 7.45 * mv + 24.0 * mv * mv;
    return { re: epsDryRe + dRe, im: epsDryIm + dIm };
  }

  function attenuationConstants(epsRe, epsIm) {
    const tanD = epsIm / epsRe;
    const alpha = (2.0 * Math.PI / LAMBDA0) * Math.sqrt((epsRe / 2.0) * (Math.sqrt(1.0 + tanD * tanD) - 1.0));
    const kappaE = 2.0 * alpha;
    const deltaP = kappaE > 1e-9 ? 1.0 / kappaE : 999.0;
    return { alpha, kappaE, deltaP };
  }

  function fresnelTwoWay(incDeg, epsRe, epsIm) {
    const th = (incDeg * Math.PI) / 180.0;
    const cosT = Math.cos(th);
    const sin2 = Math.sin(th) ** 2;
    // Complex convention eps = epsRe - j*epsIm
    const root = cSqrt(epsRe - sin2, -epsIm);
    const rH = cDiv([cosT - root[0], -root[1]], [cosT + root[0], root[1]]);
    const eCos = [epsRe * cosT, -epsIm * cosT];
    const rV = cDiv([eCos[0] - root[0], eCos[1] - root[1]], [eCos[0] + root[0], eCos[1] + root[1]]);
    const rH2 = rH[0] * rH[0] + rH[1] * rH[1];
    const rV2 = rV[0] * rV[0] + rV[1] * rV[1];
    const tHH = (1.0 - rH2) ** 2;
    const tVV = (1.0 - rV2) ** 2;
    const tHV = (1.0 - rH2) * (1.0 - rV2);
    const thetaTDeg = (Math.asin(Math.min(0.9999, Math.sin(th) / Math.sqrt(epsRe))) * 180.0) / Math.PI;
    return {
      tHH, tVV, tHV,
      tHHdb: 10.0 * Math.log10(tHH),
      tVVdb: 10.0 * Math.log10(tVV),
      vvGainDb: 10.0 * Math.log10(tVV / tHH),
      thetaTDeg,
    };
  }

  // Two-layer true contrast under sand optical depth tau & additive NESZ compression
  function evaluateChannelPhysics(sigma0BgDb, neszDb, incDeg, hMeters, mvPct, pol) {
    const eps = sandPermittivity(mvPct);
    const att = attenuationConstants(eps.re, eps.im);
    const tau = att.kappaE * hMeters;
    const fr = fresnelTwoWay(incDeg, eps.re, eps.im);
    const cosTt = Math.cos((fr.thetaTDeg * Math.PI) / 180.0);
    const twoWayAtt = Math.exp((-2.0 * tau) / cosTt);
    const T2 = pol === "VV" ? fr.tVV : fr.tHH;

    // Canonical buried paleochannel model: smooth sand-filled core vs rougher bedrock interfluve
    // Surface sand backscatter floor ~ -27.5 dB; subsurface interfluve backscatter scales with sigma0BgDb
    const sigmaBgLin = 10 ** (sigma0BgDb / 10.0);
    const sigmaSurfLin = 10 ** (-27.5 / 10.0);
    // Intrinsic zero-optical-depth dark-channel contrast = -5.03 dB (Selima/Oman benchmark)
    const cIntrinsicLin = 10 ** (-5.03 / 10.0);
    const bgLayerLin = sigmaSurfLin + Math.max(1e-6, sigmaBgLin - sigmaSurfLin) * T2 * twoWayAtt;
    const chLayerLin = sigmaSurfLin + Math.max(1e-6, sigmaBgLin * cIntrinsicLin - sigmaSurfLin) * T2 * twoWayAtt;
    const cTrueTauDb = 10.0 * Math.log10(chLayerLin / bgLayerLin);

    const neszLin = 10 ** (neszDb / 10.0);
    const etaBg = neszLin / bgLayerLin;
    const headroomDb = 10.0 * Math.log10(sigmaBgLin / neszLin);
    const cObsDb = 10.0 * Math.log10((10 ** (cTrueTauDb / 10.0) + etaBg) / (1.0 + etaBg));
    const cRatio = 10 ** (cTrueTauDb / 10.0);
    const sPred = cRatio / (cRatio + etaBg);

    let regime = "detectable";
    let regimeTitle = "DETECTABLE BURIAL WINDOW";
    let regimeDesc = "|C_obs| >= 3.5 dB: sufficient thermal-noise headroom and thin-sand transmission.";
    if (tau >= 0.85 || Math.abs(cTrueTauDb) < 3.5) {
      regime = "opaque";
      regimeTitle = "OPTICALLY OPAQUE SAND MANTLE";
      regimeDesc = `Two-way dielectric loss (τ = ${tau.toFixed(2)} Np, δ_p = ${att.deltaP.toFixed(2)} m) extinguishes subsurface contrast before thermal noise.`;
    } else if (Math.abs(cObsDb) < 3.5) {
      regime = "clipped";
      regimeTitle = "THERMAL-NOISE (NESZ) CLIPPED";
      regimeDesc = `Additive NESZ (${neszDb.toFixed(1)} dB) compresses contrast to ${cObsDb.toFixed(2)} dB (slope ${sPred.toFixed(2)}). Switch to 5 MHz Mode 0005.`;
    }

    return {
      epsRe: eps.re,
      epsIm: eps.im,
      alpha: att.alpha,
      kappaE: att.kappaE,
      deltaP: att.deltaP,
      tau,
      ...fr,
      headroomDb,
      cTrueTauDb,
      cObsDb,
      sPred,
      regime,
      regimeTitle,
      regimeDesc,
    };
  }

  // Exact analytical contrast at (headroomDb, tau) for 2D Phase Diagram contour
  function phaseContrastAbs(headroomDb, tau) {
    // At nominal reference sigma0_bg = -23.0 dB, surface floor -27.5 dB, intrinsic C = -5.5 dB, cos(theta_t)=0.924
    const bgRef = 10 ** (-22.0 / 10.0);
    const surf = 10 ** (-27.8 / 10.0);
    const subInterf = (bgRef - surf) * Math.exp((-2.0 * tau) / 0.924);
    const subCore = (bgRef * 10 ** (-5.6 / 10.0) - surf * 0.2) * Math.exp((-2.0 * tau) / 0.924);
    const bgTrue = surf + Math.max(0, subInterf);
    const chTrue = surf + Math.max(0, subCore);
    const nesz = bgRef / 10 ** (headroomDb / 10.0);
    return Math.abs(10.0 * Math.log10((chTrue + nesz) / (bgTrue + nesz)));
  }

  // ------------------------------------------------------------------------
  // 2. Theme Toggle & Scroll Progress
  // ------------------------------------------------------------------------
  function initChrome() {
    const html = document.documentElement;
    const saved = localStorage.getItem("atlas_theme");
    if (saved === "light" || saved === "dark") html.setAttribute("data-theme", saved);
    const btn = document.getElementById("themeToggle");
    function syncBtn() {
      if (!btn) return;
      const dark = html.getAttribute("data-theme") !== "light";
      btn.textContent = dark ? "Light" : "Obsidian";
    }
    syncBtn();
    if (btn) {
      btn.addEventListener("click", () => {
        const next = html.getAttribute("data-theme") === "light" ? "dark" : "light";
        html.setAttribute("data-theme", next);
        localStorage.setItem("atlas_theme", next);
        syncBtn();
      });
    }
    const bar = document.getElementById("scrollBar");
    if (bar) {
      window.addEventListener("scroll", () => {
        const h = document.documentElement.scrollHeight - window.innerHeight;
        bar.style.width = h > 0 ? `${Math.min(100, (window.scrollY / h) * 100)}%` : "0%";
      }, { passive: true });
    }
  }

  // ------------------------------------------------------------------------
  // 3. Shared 1800 px 4x Zoom & Pan Lightbox
  // ------------------------------------------------------------------------
  let lbItems = [];
  let lbIdx = 0;
  let lbScale = 1;
  let lbTx = 0;
  let lbTy = 0;
  let lbDrag = false;
  let lbStartX = 0;
  let lbStartY = 0;

  function ensureLightbox() {
    let el = document.getElementById("atlasLightbox");
    if (el) return el;
    el = document.createElement("div");
    el.id = "atlasLightbox";
    el.className = "lightbox";
    el.setAttribute("role", "dialog");
    el.setAttribute("aria-modal", "true");
    el.innerHTML = `
      <div class="lb-bar">
        <div class="lb-title" id="lbTitle"></div>
        <div class="lb-controls">
          <button class="lb-btn" id="lbPrev" type="button">&larr; Prev</button>
          <button class="lb-btn" id="lbNext" type="button">Next &rarr;</button>
          <button class="lb-btn" id="lbZoomOut" type="button">&minus;</button>
          <button class="lb-btn" id="lbZoomReset" type="button">100%</button>
          <button class="lb-btn" id="lbZoomIn" type="button">+</button>
          <a class="lb-btn" id="lbRaw" target="_blank" rel="noopener">300-DPI Source &nearr;</a>
          <button class="lb-btn" id="lbClose" type="button">Close &times;</button>
        </div>
      </div>
      <div class="lb-stage" id="lbStage"><img id="lbImg" alt="" draggable="false" /></div>
      <div class="lb-foot">
        <span id="lbCaption"></span>
        <span class="mono" id="lbMeta" style="font-size:11px;"></span>
      </div>`;
    document.body.appendChild(el);

    const stage = el.querySelector("#lbStage");
    const img = el.querySelector("#lbImg");
    const apply = () => {
      img.style.transform = `translate(${lbTx}px, ${lbTy}px) scale(${lbScale})`;
      el.querySelector("#lbZoomReset").textContent = `${Math.round(lbScale * 100)}%`;
    };
    const reset = () => { lbScale = 1; lbTx = 0; lbTy = 0; apply(); };

    el.querySelector("#lbClose").onclick = () => el.classList.remove("open");
    el.querySelector("#lbZoomIn").onclick = () => { lbScale = Math.min(4, lbScale * 1.35); apply(); };
    el.querySelector("#lbZoomOut").onclick = () => { lbScale = Math.max(1, lbScale / 1.35); if (lbScale === 1) { lbTx = 0; lbTy = 0; } apply(); };
    el.querySelector("#lbZoomReset").onclick = reset;
    el.querySelector("#lbPrev").onclick = () => { if (lbItems.length > 1) { lbIdx = (lbIdx - 1 + lbItems.length) % lbItems.length; renderLightbox(); } };
    el.querySelector("#lbNext").onclick = () => { if (lbItems.length > 1) { lbIdx = (lbIdx + 1) % lbItems.length; renderLightbox(); } };

    stage.addEventListener("wheel", (e) => {
      e.preventDefault();
      lbScale = Math.min(4, Math.max(1, lbScale * (e.deltaY < 0 ? 1.18 : 0.85)));
      if (lbScale === 1) { lbTx = 0; lbTy = 0; }
      apply();
    }, { passive: false });

    stage.addEventListener("mousedown", (e) => {
      if (lbScale <= 1) return;
      lbDrag = true;
      lbStartX = e.clientX - lbTx;
      lbStartY = e.clientY - lbTy;
      stage.classList.add("dragging");
    });
    window.addEventListener("mousemove", (e) => {
      if (!lbDrag) return;
      lbTx = e.clientX - lbStartX;
      lbTy = e.clientY - lbStartY;
      apply();
    });
    window.addEventListener("mouseup", () => { lbDrag = false; stage.classList.remove("dragging"); });

    window.addEventListener("keydown", (e) => {
      if (!el.classList.contains("open")) return;
      if (e.key === "Escape") el.classList.remove("open");
      if (e.key === "ArrowLeft" && lbItems.length > 1) { lbIdx = (lbIdx - 1 + lbItems.length) % lbItems.length; renderLightbox(); }
      if (e.key === "ArrowRight" && lbItems.length > 1) { lbIdx = (lbIdx + 1) % lbItems.length; renderLightbox(); }
    });

    el._reset = reset;
    return el;
  }

  function renderLightbox() {
    const el = ensureLightbox();
    const item = lbItems[lbIdx];
    if (!item) return;
    el._reset();
    el.querySelector("#lbTitle").textContent = item.title || "";
    el.querySelector("#lbImg").src = item.full;
    el.querySelector("#lbImg").alt = item.title || "";
    el.querySelector("#lbCaption").textContent = item.caption || item.subtitle || "";
    const meta = [];
    if (item.basin) meta.push(item.basin);
    if (item.verdict) meta.push(item.verdict);
    if (item.full_w && item.full_h) meta.push(`${item.full_w}×${item.full_h} WebP`);
    el.querySelector("#lbMeta").textContent = meta.join(" · ");
    const rawA = el.querySelector("#lbRaw");
    if (item.github_url) { rawA.href = item.github_url; rawA.style.display = "inline-flex"; }
    else { rawA.style.display = "none"; }
    el.querySelector("#lbPrev").style.display = lbItems.length > 1 ? "inline-flex" : "none";
    el.querySelector("#lbNext").style.display = lbItems.length > 1 ? "inline-flex" : "none";
    el.classList.add("open");
  }

  function openLightbox(items, idx) {
    lbItems = items;
    lbIdx = idx || 0;
    renderLightbox();
  }

  // ------------------------------------------------------------------------
  // 4. Section 2: Interactive Two-Layer EM + NESZ Detectability Lab
  // ------------------------------------------------------------------------
  function initPhysicsLab() {
    const slBg = document.getElementById("slBg");
    if (!slBg) return;

    const slNesz = document.getElementById("slNesz");
    const slInc = document.getElementById("slInc");
    const slH = document.getElementById("slH");
    const slMv = document.getElementById("slMv");
    const btn2005 = document.getElementById("mode2005Btn");
    const btn0005 = document.getElementById("mode0005Btn");
    let pol = "VV";

    function setMode(mode) {
      if (mode === "2005") {
        pol = "HH";
        slNesz.value = "-23.5";
        btn2005.classList.add("active");
        btn0005.classList.remove("active");
      } else {
        pol = "VV";
        slNesz.value = "-32.0";
        btn0005.classList.add("active");
        btn2005.classList.remove("active");
      }
      updateLab();
    }

    btn2005.addEventListener("click", () => setMode("2005"));
    btn0005.addEventListener("click", () => setMode("0005"));
    [slBg, slNesz, slInc, slH, slMv].forEach((el) => el.addEventListener("input", updateLab));

    function renderPhaseSvg(res) {
      const svg = document.getElementById("phaseSvg");
      if (!svg) return;
      const W = 680, H = 310;
      const ml = 56, mr = 20, mt = 18, mb = 44;
      const pw = W - ml - mr, ph = H - mt - mb;
      const xMin = -4.0, xMax = 15.0;
      const yMin = 0.0, yMax = 2.0;
      const sx = (x) => ml + ((Math.max(xMin, Math.min(xMax, x)) - xMin) / (xMax - xMin)) * pw;
      const sy = (y) => mt + ph - ((Math.max(yMin, Math.min(yMax, y)) - yMin) / (yMax - yMin)) * ph;

      // Compute exact |C_obs| = 3.5 dB boundary curve
      const curvePts = [];
      for (let i = 0; i <= 76; i++) {
        const hdr = xMin + (i / 76) * (xMax - xMin);
        // Binary search max tau where phaseContrastAbs(hdr, tau) >= 3.5
        if (phaseContrastAbs(hdr, 0.0) < 3.5) continue;
        let lo = 0.0, hi = 2.0;
        for (let k = 0; k < 18; k++) {
          const mid = 0.5 * (lo + hi);
          if (phaseContrastAbs(hdr, mid) >= 3.5) lo = mid;
          else hi = mid;
        }
        curvePts.push([sx(hdr), sy(lo)]);
      }

      let fillPath = "";
      let linePath = "";
      if (curvePts.length > 1) {
        linePath = "M " + curvePts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" L ");
        fillPath = linePath + ` L ${curvePts[curvePts.length - 1][0].toFixed(1)},${sy(0).toFixed(1)} L ${curvePts[0][0].toFixed(1)},${sy(0).toFixed(1)} Z`;
      }

      const basins = DATA.round21_phase_basins || [];
      const colMap = {
        verified: "#34D399",
        replication: "#A78BFA",
        noise_clipped: "#F59E0B",
        surface_exposed: "#38BDF8",
        optically_opaque: "#F87171",
      };

      const xTicks = [-4, -2, 0, 2, 4, 6, 8, 10, 12, 14];
      const yTicks = [0, 0.4, 0.8, 1.2, 1.6, 2.0];

      let out = `<rect x="${ml}" y="${mt}" width="${pw}" height="${ph}" fill="rgba(10,13,18,0.55)" stroke="rgba(148,163,184,0.22)" />`;
      // Shaded noise-clipped left band (headroom < 0)
      out += `<rect x="${ml}" y="${mt}" width="${(sx(0) - ml).toFixed(1)}" height="${ph}" fill="rgba(245,158,11,0.09)" />`;
      // Shaded opaque top band (tau > 0.85)
      out += `<rect x="${ml}" y="${mt}" width="${pw}" height="${(sy(0.85) - mt).toFixed(1)}" fill="rgba(248,113,113,0.07)" />`;
      // Detectable window fill + boundary line
      if (fillPath) {
        out += `<path d="${fillPath}" fill="rgba(52,211,153,0.16)" />`;
        out += `<path d="${linePath}" fill="none" stroke="#34D399" stroke-width="2" stroke-dasharray="5 3" />`;
      }
      // Grid & ticks
      xTicks.forEach((v) => {
        const x = sx(v);
        out += `<line x1="${x.toFixed(1)}" y1="${mt}" x2="${x.toFixed(1)}" y2="${mt + ph}" stroke="rgba(148,163,184,0.13)" />`;
        out += `<text x="${x.toFixed(1)}" y="${mt + ph + 16}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="middle">${v > 0 ? "+" + v : v}</text>`;
      });
      yTicks.forEach((v) => {
        const y = sy(v);
        out += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${ml + pw}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.13)" />`;
        out += `<text x="${ml - 8}" y="${(y + 3.5).toFixed(1)}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="end">${v.toFixed(1)}</text>`;
      });
      out += `<line x1="${sx(0).toFixed(1)}" y1="${mt}" x2="${sx(0).toFixed(1)}" y2="${mt + ph}" stroke="rgba(245,158,11,0.5)" stroke-dasharray="3 3" />`;

      // Zone labels
      out += `<text x="${sx(9.5).toFixed(1)}" y="${sy(0.45).toFixed(1)}" fill="#34D399" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="middle" opacity="0.9">DETECTABLE WINDOW (|C_obs| ≥ 3.5 dB)</text>`;
      out += `<text x="${sx(-2.0).toFixed(1)}" y="${sy(1.15).toFixed(1)}" fill="#F59E0B" font-family="JetBrains Mono,monospace" font-size="9.5" text-anchor="middle">NESZ CLIPPED</text>`;
      out += `<text x="${sx(10.0).toFixed(1)}" y="${sy(1.78).toFixed(1)}" fill="#F87171" font-family="JetBrains Mono,monospace" font-size="9.5" text-anchor="middle">OPTICALLY OPAQUE (τ ≳ 0.85 Np)</text>`;

      // Axis labels
      out += `<text x="${(ml + pw / 2).toFixed(1)}" y="${H - 8}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle">Thermal-Noise Headroom  σ⁰_bg − NESZ_H5  (dB)</text>`;
      out += `<text x="16" y="${(mt + ph / 2).toFixed(1)}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(mt + ph / 2).toFixed(1)})">One-Way Optical Depth  τ = κ_e h  (Np)</text>`;

      // Plot all global calibrated basins (clickable presets!)
      const labelOffsets = {
        S5_2005: [-4, -10],
        S5_0005: [6, -9],
        S2_2005: [6, 13],
        G1_2005: [-6, 13],
        G1_0005: [6, 13],
        G2_2005: [-6, -21],
        A3_2005: [6, -12],
        A3E_2005: [6, 13],
        K1_0005: [-8, -10],
        G3_2005: [8, -6],
        WT_2005: [8, 12],
      };
      basins.forEach((b) => {
        const cx = sx(b.headroom_db);
        const cy = sy(b.tau);
        const col = colMap[b.status] || "#CBD5E1";
        const off = labelOffsets[b.id] || [6, -8];
        out += `<g class="phase-basin" data-basin-id="${b.id}" style="cursor:pointer;">`;
        out += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="5.2" fill="${col}" stroke="#0A0D12" stroke-width="1.3"><title>${b.name}: ${b.note}</title></circle>`;
        out += `<text x="${(cx + off[0]).toFixed(1)}" y="${(cy + off[1]).toFixed(1)}" fill="#E2E8F0" font-family="JetBrains Mono,monospace" font-size="9" text-anchor="${off[0] < 0 ? "end" : "start"}">${b.name}</text>`;
        out += `</g>`;
      });

      // Live slider crosshair
      const lx = sx(res.headroomDb);
      const ly = sy(res.tau);
      out += `<line x1="${lx.toFixed(1)}" y1="${mt}" x2="${lx.toFixed(1)}" y2="${mt + ph}" stroke="#38BDF8" stroke-width="1.2" stroke-dasharray="3 2" opacity="0.85" />`;
      out += `<line x1="${ml}" y1="${ly.toFixed(1)}" x2="${ml + pw}" y2="${ly.toFixed(1)}" stroke="#38BDF8" stroke-width="1.2" stroke-dasharray="3 2" opacity="0.85" />`;
      out += `<circle cx="${lx.toFixed(1)}" cy="${ly.toFixed(1)}" r="8.5" fill="none" stroke="#38BDF8" stroke-width="1.8" />`;
      out += `<circle cx="${lx.toFixed(1)}" cy="${ly.toFixed(1)}" r="3.2" fill="#7DD3FC" />`;

      svg.innerHTML = out;
      svg.querySelectorAll(".phase-basin").forEach((g) => {
        g.addEventListener("click", () => {
          const b = basins.find((x) => x.id === g.getAttribute("data-basin-id"));
          if (!b) return;
          slBg.value = b.sigma0_bg.toFixed(1);
          slNesz.value = b.nesz_db.toFixed(1);
          slInc.value = b.inc_deg.toFixed(1);
          slH.value = Math.min(8.0, b.h_m).toFixed(2);
          slMv.value = "0.0";
          pol = b.pol;
          btn2005.classList.toggle("active", b.mode === "2005");
          btn0005.classList.toggle("active", b.mode === "0005");
          updateLab();
        });
      });
    }

    function renderFresnelSvg(res, incDeg) {
      const svg = document.getElementById("fresnelSvg");
      if (!svg) return;
      const W = 680, H = 200;
      const ml = 56, mr = 20, mt = 16, mb = 38;
      const pw = W - ml - mr, ph = H - mt - mb;
      const sx = (deg) => ml + ((deg - 20.0) / 50.0) * pw;
      const sy = (db) => mt + ph - ((db - (-3.0)) / 3.2) * ph;

      const vvPts = [], hhPts = [];
      for (let d = 20; d <= 70; d += 1) {
        const fr = fresnelTwoWay(d, res.epsRe, res.epsIm);
        vvPts.push(`${sx(d).toFixed(1)},${sy(fr.tVVdb).toFixed(1)}`);
        hhPts.push(`${sx(d).toFixed(1)},${sy(fr.tHHdb).toFixed(1)}`);
      }

      const brewster = (Math.atan(Math.sqrt(res.epsRe)) * 180.0) / Math.PI;
      let out = `<rect x="${ml}" y="${mt}" width="${pw}" height="${ph}" fill="rgba(10,13,18,0.55)" stroke="rgba(148,163,184,0.22)" />`;
      // NISAR operational swath shading (34-47 deg)
      out += `<rect x="${sx(34).toFixed(1)}" y="${mt}" width="${(sx(47) - sx(34)).toFixed(1)}" height="${ph}" fill="rgba(56,189,248,0.10)" />`;
      out += `<text x="${sx(40.5).toFixed(1)}" y="${mt + 13}" fill="#7DD3FC" font-family="JetBrains Mono,monospace" font-size="9" text-anchor="middle">NISAR SWATH (34°–47°)</text>`;

      [-3.0, -2.0, -1.0, 0.0].forEach((db) => {
        const y = sy(db);
        out += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${ml + pw}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.13)" />`;
        out += `<text x="${ml - 8}" y="${(y + 3.5).toFixed(1)}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="end">${db.toFixed(1)}</text>`;
      });
      [20, 30, 40, 50, 60, 70].forEach((d) => {
        const x = sx(d);
        out += `<line x1="${x.toFixed(1)}" y1="${mt}" x2="${x.toFixed(1)}" y2="${mt + ph}" stroke="rgba(148,163,184,0.13)" />`;
        out += `<text x="${x.toFixed(1)}" y="${mt + ph + 15}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="middle">${d}°</text>`;
      });

      if (brewster >= 20 && brewster <= 70) {
        out += `<line x1="${sx(brewster).toFixed(1)}" y1="${mt}" x2="${sx(brewster).toFixed(1)}" y2="${mt + ph}" stroke="#D9A45B" stroke-dasharray="3 3" opacity="0.7" />`;
        out += `<text x="${(sx(brewster) - 4).toFixed(1)}" y="${mt + ph - 6}" fill="#F0C98D" font-family="JetBrains Mono,monospace" font-size="9" text-anchor="end">θ_B = ${brewster.toFixed(1)}°</text>`;
      }

      out += `<polyline fill="none" stroke="#38BDF8" stroke-width="2.2" points="${vvPts.join(" ")}" />`;
      out += `<polyline fill="none" stroke="#D9A45B" stroke-width="2.0" stroke-dasharray="6 3" points="${hhPts.join(" ")}" />`;

      // Active incidence angle markers
      const ix = sx(incDeg);
      out += `<line x1="${ix.toFixed(1)}" y1="${mt}" x2="${ix.toFixed(1)}" y2="${mt + ph}" stroke="#E2E8F0" stroke-width="1" opacity="0.55" />`;
      out += `<circle cx="${ix.toFixed(1)}" cy="${sy(res.tVVdb).toFixed(1)}" r="4.5" fill="#38BDF8" stroke="#0A0D12" stroke-width="1.2" />`;
      out += `<circle cx="${ix.toFixed(1)}" cy="${sy(res.tHHdb).toFixed(1)}" r="4.5" fill="#D9A45B" stroke="#0A0D12" stroke-width="1.2" />`;

      // Legend & axis titles
      out += `<text x="${ml + 10}" y="${mt + ph - 18}" fill="#7DD3FC" font-family="JetBrains Mono,monospace" font-size="9.5">━━ T²_VV (Brewster gain +${res.vvGainDb.toFixed(2)} dB)</text>`;
      out += `<text x="${ml + 10}" y="${mt + ph - 6}" fill="#F0C98D" font-family="JetBrains Mono,monospace" font-size="9.5">╌╌ T²_HH</text>`;
      out += `<text x="${(ml + pw / 2).toFixed(1)}" y="${H - 6}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle">Radar Incidence Angle  θ_i  (deg)</text>`;
      out += `<text x="16" y="${(mt + ph / 2).toFixed(1)}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(mt + ph / 2).toFixed(1)})">T²_pp (dB)</text>`;
      svg.innerHTML = out;
    }

    function updateLab() {
      const bg = parseFloat(slBg.value);
      const nesz = parseFloat(slNesz.value);
      const inc = parseFloat(slInc.value);
      const h = parseFloat(slH.value);
      const mv = parseFloat(slMv.value);

      document.getElementById("valBg").textContent = `${bg.toFixed(1)} dB`;
      document.getElementById("valNesz").textContent = `${nesz.toFixed(1)} dB (${pol})`;
      document.getElementById("valInc").textContent = `${inc.toFixed(1)}°`;
      document.getElementById("valH").textContent = `${h.toFixed(2)} m`;
      document.getElementById("valMv").textContent = `${mv.toFixed(1)}%`;

      const res = evaluateChannelPhysics(bg, nesz, inc, h, mv, pol);
      document.getElementById("outHeadroom").textContent = `${res.headroomDb >= 0 ? "+" : ""}${res.headroomDb.toFixed(2)} dB`;
      document.getElementById("outCobs").textContent = `${res.cObsDb.toFixed(2)} dB`;
      document.getElementById("outSpred").textContent = res.sPred.toFixed(3);
      document.getElementById("outTau").textContent = `${res.tau.toFixed(3)} Np`;
      document.getElementById("outDeltaP").textContent = `${res.deltaP.toFixed(2)} m`;
      document.getElementById("outVvGain").textContent = `+${res.vvGainDb.toFixed(2)} dB`;
      document.getElementById("outEps").textContent = `${res.epsRe.toFixed(2)} − j${res.epsIm.toFixed(4)}`;
      document.getElementById("outSnell").textContent = `${res.thetaTDeg.toFixed(1)}°`;

      const rb = document.getElementById("regimeBanner");
      rb.className = `regime-banner ${res.regime}`;
      rb.innerHTML = `<strong>${res.regimeTitle}</strong><span>${res.regimeDesc}</span>`;

      renderPhaseSvg(res);
      renderFresnelSvg(res, inc);
    }

    // Populate 19-orbit HDF5 Calibration Table verbatim
    const tbody = document.getElementById("neszCalibBody");
    if (tbody && DATA.round21_nesz_calibration) {
      tbody.innerHTML = DATA.round21_nesz_calibration.map((r) => `
        <tr>
          <td><strong>${r.target_id.split("_")[0]}</strong> <span style="color:var(--ink-muted)">${r.region.replaceAll("_", " ")}</span></td>
          <td class="mono">${r.mode_label.replace("NISAR ", "")}</td>
          <td class="num">${Number(r.official_h5_inc_deg).toFixed(2)}</td>
          <td class="num">${Number(r.official_h5_nesz_db).toFixed(2)}</td>
          <td class="num">${Number(r.inferred_bg_true_db).toFixed(2)}</td>
          <td class="num" style="color:${r.nesz_headroom_db < 0 ? "var(--amber)" : "var(--emerald)"}">${r.nesz_headroom_db >= 0 ? "+" : ""}${Number(r.nesz_headroom_db).toFixed(2)}</td>
          <td class="num">${Number(r.c_obs_dark_tail_db).toFixed(2)}</td>
          <td class="num">${Number(r.c_pred_dark_tail_db).toFixed(2)}</td>
          <td class="num">${Number(r.c_pred_ext_palsar2_db).toFixed(2)}</td>
          <td class="num">${Number(r.deming_obs).toFixed(3)} / ${Number(r.deming_pred).toFixed(3)}</td>
        </tr>`).join("");
    }

    updateLab();
  }

  // ------------------------------------------------------------------------
  // 5. Section 3: Interactive 3-Continent Subsurface Atlas
  // ------------------------------------------------------------------------
  function initSubsurfaceAtlas() {
    const tabBar = document.getElementById("atlasTabs");
    const stage = document.getElementById("atlasStage");
    if (!tabBar || !stage || !DATA.round21_atlas_basins) return;

    const basins = DATA.round21_atlas_basins;
    let activeId = basins[0].id;

    function render() {
      tabBar.innerHTML = basins.map((b) => `
        <button class="basin-tab ${b.id === activeId ? "active" : ""}" data-id="${b.id}" type="button">
          <span class="basin-dot dot-${b.badge_class}"></span>
          <span>${b.title.split(" (")[0]}</span>
        </button>`).join("");

      tabBar.querySelectorAll(".basin-tab").forEach((btn) => {
        btn.addEventListener("click", () => { activeId = btn.getAttribute("data-id"); render(); });
      });

      const b = basins.find((x) => x.id === activeId) || basins[0];
      const tagClass = { verified: "tag-emerald", replication: "tag-violet", clipped: "tag-amber", surface: "tag-cyan", opaque: "tag-rose" }[b.badge_class] || "tag-sand";
      stage.innerHTML = `
        <div class="card">
          <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:0.85rem;">
            <span class="tag ${tagClass}">${b.regime}</span>
            <span class="tag">${b.continent}</span>
          </div>
          <h3 style="margin:0 0 0.25rem;font-family:var(--font-serif);font-size:1.55rem;font-weight:500;">${b.title}</h3>
          <div class="mono" style="font-size:12px;color:var(--ink-muted);margin-bottom:0.9rem;">${b.coords}</div>
          <p style="margin:0;color:var(--ink-dim);font-size:14px;">${b.summary}</p>
          <div class="atlas-meta-grid">
            <div class="tele-cell"><div class="tele-k">Verified Buried</div><div class="tele-v" style="font-size:12.5px;">${b.verified_reaches}</div></div>
            <div class="tele-cell"><div class="tele-k">NESZ Headroom</div><div class="tele-v" style="font-size:12.5px;">${b.headroom}</div></div>
            <div class="tele-cell"><div class="tele-k">Topographic Relief</div><div class="tele-v" style="font-size:12.5px;">${b.relief_2km}</div></div>
            <div class="tele-cell"><div class="tele-k">Multi-Mission Match</div><div class="tele-v" style="font-size:12.5px;">${b.corr_11yr}</div></div>
          </div>
          <div style="font-size:12px;color:var(--ink-muted);border-top:1px solid var(--border);padding-top:0.7rem;">
            <strong>Primary Context:</strong> ${b.reference}
          </div>
        </div>
        <div class="atlas-media-stack">
          <div class="plate-frame" id="atlasImg1">
            <img src="${b.primary_img_thumb}" alt="${b.primary_caption}" loading="lazy" />
            <div class="plate-cap"><span>${b.primary_caption}</span><span class="zoom-hint">1800px Zoom &nearr;</span></div>
          </div>
          <div class="plate-frame" id="atlasImg2">
            <img src="${b.secondary_img_thumb}" alt="${b.secondary_caption}" loading="lazy" />
            <div class="plate-cap"><span>${b.secondary_caption}</span><span class="zoom-hint">1800px Zoom &nearr;</span></div>
          </div>
        </div>`;

      const lbPair = [
        { title: `${b.title} — Primary Plate`, full: b.primary_img_full, caption: b.primary_caption, basin: b.continent, verdict: b.regime },
        { title: `${b.title} — Six-Panel Audit`, full: b.secondary_img_full, caption: b.secondary_caption, basin: b.continent, verdict: b.regime },
      ];
      stage.querySelector("#atlasImg1").onclick = () => openLightbox(lbPair, 0);
      stage.querySelector("#atlasImg2").onclick = () => openLightbox(lbPair, 1);
    }

    // Populate Verified 22 Reaches + G1 Replication table
    const vBody = document.getElementById("verifiedCatalogBody");
    if (vBody && DATA.v3_verified_22) {
      const rows = DATA.v3_verified_22.map((r) => `
        <tr>
          <td class="mono">${r.candidate_id}</td>
          <td>${r.region}</td>
          <td class="mono">${r.sensor_mode || (String(r.candidate_id).includes("S5") ? "Mode 0005 L-VV" : "Mode 2005 L-HH")}</td>
          <td class="num">${Number(r.length_km).toFixed(3)}</td>
          <td class="num">${Number(r.c_joint_db).toFixed(2)}</td>
          <td class="num">${Number(r.r_palsarmed_nisar2026_nonzero || r.r_palsar2_nisar2026_nz || r.r_11yr_nz || 0).toFixed(4)}</td>
          <td><span class="tag tag-emerald">Unique Verified</span></td>
        </tr>`).join("");
      const g1Row = `
        <tr>
          <td class="mono">G1_BirSafsaf_Tushka_0005-MS-DARK-C1935</td>
          <td>Southern Egypt (G1)</td>
          <td class="mono">Mode 0005 L-VV</td>
          <td class="num">8.705 (0.000 new)</td>
          <td class="num">-4.46</td>
          <td class="num">0.9602</td>
          <td><span class="tag tag-violet">Cross-Tile Replication (S5)</span></td>
        </tr>`;
      vBody.innerHTML = rows + g1Row;
    }

    render();
  }

  // ------------------------------------------------------------------------
  // 6. Section 4: Post-Cyclone Dielectric Inversion Interactive Chart
  // ------------------------------------------------------------------------
  function initCycloneSection() {
    const svg = document.getElementById("cycloneSvg");
    if (!svg || !DATA.r20_cyclone_timeseries) return;
    let mode = "backscatter";
    const btnBs = document.getElementById("cycBtnBs");
    const btnTau = document.getElementById("cycBtnTau");

    function draw() {
      const W = 680, H = 285;
      const ml = 58, mr = 24, mt = 24, mb = 44;
      const pw = W - ml - mr, ph = H - mt - mb;
      let out = `<rect x="${ml}" y="${mt}" width="${pw}" height="${ph}" fill="rgba(10,13,18,0.55)" stroke="rgba(148,163,184,0.22)" />`;

      if (mode === "backscatter") {
        const ts = DATA.r20_cyclone_timeseries.filter((r) => r.oman_interfl_hh_db !== null);
        const epochs = ts.map((r) => String(r.epoch));
        const sx = (i) => ml + (i / (epochs.length - 1)) * pw;
        const yMin = -22.5, yMax = -14.5;
        const sy = (v) => mt + ph - ((v - yMin) / (yMax - yMin)) * ph;

        // Mekunu (May 2018) vertical marker between 2018 (idx 2) and 2019 (idx 3)
        const mekX = 0.5 * (sx(2) + sx(3));
        out += `<line x1="${mekX.toFixed(1)}" y1="${mt}" x2="${mekX.toFixed(1)}" y2="${mt + ph}" stroke="#F59E0B" stroke-width="1.4" stroke-dasharray="4 3" />`;
        out += `<text x="${(mekX + 5).toFixed(1)}" y="${mt + 13}" fill="#F59E0B" font-family="JetBrains Mono,monospace" font-size="9.5">Cyclone Mekunu (May 2018)</text>`;

        // ARB01 (May 2020) marker between 2020-01-15 (idx 4) and 2021-01-13 (idx 5)
        const arbX = 0.5 * (sx(4) + sx(5));
        out += `<line x1="${arbX.toFixed(1)}" y1="${mt}" x2="${arbX.toFixed(1)}" y2="${mt + ph}" stroke="#94A3B8" stroke-width="1.1" stroke-dasharray="2 3" />`;
        out += `<text x="${(arbX + 4).toFixed(1)}" y="${mt + ph - 7}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="8.8">ARB01 (May 2020; after 2020-01-15)</text>`;

        [-22, -20, -18, -16, -15].forEach((v) => {
          const y = sy(v);
          out += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${ml + pw}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.13)" />`;
          out += `<text x="${ml - 8}" y="${(y + 3.5).toFixed(1)}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="end">${v} dB</text>`;
        });

        const omanPts = ts.map((r, i) => `${sx(i).toFixed(1)},${sy(r.oman_interfl_hh_db).toFixed(1)}`);
        const selPts = ts.map((r, i) => `${sx(i).toFixed(1)},${sy(r.selima_interfl_hh_db).toFixed(1)}`);
        out += `<polyline fill="none" stroke="#38BDF8" stroke-width="2.4" points="${omanPts.join(" ")}" />`;
        out += `<polyline fill="none" stroke="#D9A45B" stroke-width="2.0" stroke-dasharray="6 3" points="${selPts.join(" ")}" />`;

        ts.forEach((r, i) => {
          const x = sx(i);
          out += `<circle cx="${x.toFixed(1)}" cy="${sy(r.oman_interfl_hh_db).toFixed(1)}" r="4.5" fill="#38BDF8" stroke="#0A0D12" stroke-width="1.2" />`;
          out += `<circle cx="${x.toFixed(1)}" cy="${sy(r.selima_interfl_hh_db).toFixed(1)}" r="4.0" fill="#D9A45B" stroke="#0A0D12" stroke-width="1.2" />`;
          out += `<text x="${x.toFixed(1)}" y="${mt + ph + 16}" fill="#CBD5E1" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="middle">${r.epoch}</text>`;
        });

        out += `<text x="${ml + 10}" y="${mt + ph - 22}" fill="#7DD3FC" font-family="JetBrains Mono,monospace" font-size="9.8">━━ Oman Interfluve L-HH (n=16; recovers by 2026 NISAR)</text>`;
        out += `<text x="${ml + 10}" y="${mt + ph - 8}" fill="#F0C98D" font-family="JetBrains Mono,monospace" font-size="9.8">╌╌ Selima Control S2-C863 L-HH (flat hyper-arid baseline)</text>`;
        out += `<text x="16" y="${(mt + ph / 2).toFixed(1)}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(mt + ph / 2).toFixed(1)})">Interfluve σ⁰_HH (dB)</text>`;
      } else {
        const meds = (DATA.round21_cyclone_epoch_medians || []).filter((r) => r.region === "Oman_Dhofar_Nejd");
        const selMeds = (DATA.round21_cyclone_epoch_medians || []).filter((r) => r.region === "Selima_Control");
        const xs = [0, 1, 2];
        const sx = (i) => ml + 95 + i * ((pw - 190) / 2);
        const yMin = 0.0, yMax = 0.72;
        const sy = (v) => mt + ph - ((v - yMin) / (yMax - yMin)) * ph;

        [0, 0.2, 0.4, 0.6].forEach((v) => {
          const y = sy(v);
          out += `<line x1="${ml}" y1="${y.toFixed(1)}" x2="${ml + pw}" y2="${y.toFixed(1)}" stroke="rgba(148,163,184,0.13)" />`;
          out += `<text x="${ml - 8}" y="${(y + 3.5).toFixed(1)}" fill="#94A3B8" font-family="JetBrains Mono,monospace" font-size="10" text-anchor="end">${v.toFixed(1)}</text>`;
        });

        meds.forEach((m, i) => {
          const x = sx(i);
          const barW = 54;
          const topY = sy(m.delta_tau_mle);
          const barH = sy(0) - topY;
          out += `<rect x="${(x - barW / 2 - 16).toFixed(1)}" y="${topY.toFixed(1)}" width="${barW}" height="${barH.toFixed(1)}" fill="rgba(56,189,248,0.32)" stroke="#38BDF8" stroke-width="1.5" rx="3" />`;
          // 95% CI whisker
          out += `<line x1="${(x - 16).toFixed(1)}" y1="${sy(m.delta_tau_ci95_lo).toFixed(1)}" x2="${(x - 16).toFixed(1)}" y2="${sy(m.delta_tau_ci95_hi).toFixed(1)}" stroke="#E2E8F0" stroke-width="1.6" />`;
          out += `<text x="${(x - 16).toFixed(1)}" y="${(sy(m.delta_tau_ci95_hi) - 6).toFixed(1)}" fill="#7DD3FC" font-family="JetBrains Mono,monospace" font-size="9.5" text-anchor="middle">Δτ=${m.delta_tau_mle.toFixed(3)} · m_v=${m.delta_mv_hallikainen_pct}%</text>`;

          const sm = selMeds[i];
          if (sm) {
            const stY = sy(sm.delta_tau_mle);
            out += `<rect x="${(x + 20).toFixed(1)}" y="${stY.toFixed(1)}" width="30" height="${Math.max(2, sy(0) - stY).toFixed(1)}" fill="rgba(217,164,91,0.45)" stroke="#D9A45B" stroke-width="1.4" rx="2" />`;
          }
          const epNote = m.epoch === 2020 ? "2020 (Jan 15)" : String(m.epoch);
          out += `<text x="${x.toFixed(1)}" y="${mt + ph + 16}" fill="#CBD5E1" font-family="JetBrains Mono,monospace" font-size="10.5" text-anchor="middle">${epNote}</text>`;
        });

        out += `<text x="${ml + 12}" y="${mt + 16}" fill="#7DD3FC" font-family="JetBrains Mono,monospace" font-size="9.5">■ Oman Post-Mekunu Δτ (95% CI; Hallikainen m_v shown for h=0.4 m)</text>`;
        out += `<text x="${ml + 12}" y="${mt + 30}" fill="#F0C98D" font-family="JetBrains Mono,monospace" font-size="9.5">■ Selima Hyper-Arid Control (median Δτ = 0.020 Np)</text>`;
        out += `<text x="16" y="${(mt + ph / 2).toFixed(1)}" fill="#CBD5E1" font-family="Inter,sans-serif" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(mt + ph / 2).toFixed(1)})">Optical Depth Δτ (Np)</text>`;
      }

      svg.innerHTML = out;
    }

    btnBs.onclick = () => { mode = "backscatter"; btnBs.classList.add("active"); btnTau.classList.remove("active"); draw(); };
    btnTau.onclick = () => { mode = "tau"; btnTau.classList.add("active"); btnBs.classList.remove("active"); draw(); };
    draw();

    // Wire clickable plates on index.html
    document.querySelectorAll("[data-lightbox-id]").forEach((el) => {
      el.addEventListener("click", () => {
        const id = el.getAttribute("data-lightbox-id");
        const item = (DATA.gallery || []).find((g) => g.id === id);
        if (item) openLightbox([item], 0);
      });
    });
  }

  // ------------------------------------------------------------------------
  // 7. BibTeX Copy Button
  // ------------------------------------------------------------------------
  function initCopyBib() {
    const btn = document.getElementById("copyBibBtn");
    const pre = document.getElementById("bibtexBlock");
    if (!btn || !pre) return;
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(pre.textContent.trim());
        btn.textContent = "Copied BibTeX";
        setTimeout(() => { btn.textContent = "Copy BibTeX"; }, 1800);
      } catch (_) {}
    });
  }

  // ------------------------------------------------------------------------
  // 8. Upgraded Visual Archive (site/gallery.html) by Basin & Physical Regime
  // ------------------------------------------------------------------------
  function initGallery() {
    const grid = document.getElementById("atlasGalleryGrid");
    if (!grid || !DATA.gallery) return;

    const all = DATA.gallery;
    const basinRow = document.getElementById("basinPills");
    const regimeRow = document.getElementById("regimePills");
    const searchEl = document.getElementById("gallerySearch");
    const countEl = document.getElementById("galleryCount");

    const basinOrder = [
      "All Basins",
      "Global Physics Plates",
      "Eastern Sahara · Selima & Bir Safsaf",
      "Arabia · Dhofar–Nejd Oman",
      "Western Sahara · Mauritania",
      "Central Asia · Taklamakan",
      "Libyan Sahara · Kufrah",
      "South Asia · Thar & Kutch",
    ];
    const regimeOrder = [
      "All Regimes",
      "Theory & Calibration",
      "Verified Buried Channel",
      "Cross-Tile Replication",
      "Surface / Bedrock / Wadi",
      "Deep Dunes / High Optical Depth",
      "Archival Dual-Band & Controls",
    ];

    let activeBasin = "All Basins";
    let activeRegime = "All Regimes";
    let query = "";

    function renderPills() {
      basinRow.innerHTML = `<span class="pill-label">Basin</span>` + basinOrder.map((b) => {
        const n = b === "All Basins" ? all.length : all.filter((x) => x.basin === b).length;
        return `<button class="filter-pill ${activeBasin === b ? "active" : ""}" data-b="${b}" type="button">${b} (${n})</button>`;
      }).join("");
      regimeRow.innerHTML = `<span class="pill-label">Regime</span>` + regimeOrder.map((r) => {
        const n = r === "All Regimes" ? all.length : all.filter((x) => x.regime === r).length;
        return `<button class="filter-pill ${activeRegime === r ? "active" : ""}" data-r="${r}" type="button">${r} (${n})</button>`;
      }).join("");

      basinRow.querySelectorAll("button").forEach((btn) => {
        btn.onclick = () => { activeBasin = btn.getAttribute("data-b"); renderPills(); renderCards(); };
      });
      regimeRow.querySelectorAll("button").forEach((btn) => {
        btn.onclick = () => { activeRegime = btn.getAttribute("data-r"); renderPills(); renderCards(); };
      });
    }

    function renderCards() {
      const q = query.trim().toLowerCase();
      const filtered = all.filter((g) => {
        if (activeBasin !== "All Basins" && g.basin !== activeBasin) return false;
        if (activeRegime !== "All Regimes" && g.regime !== activeRegime) return false;
        if (q) {
          const hay = `${g.id} ${g.title} ${g.subtitle} ${g.basin} ${g.regime} ${g.verdict} ${g.note || ""}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      countEl.textContent = `Showing ${filtered.length} of ${all.length} plates & six-panel audits`;
      grid.innerHTML = filtered.map((g, idx) => {
        const tc = g.regime === "Verified Buried Channel" ? "tag-emerald"
          : g.regime === "Cross-Tile Replication" ? "tag-violet"
          : g.regime === "Theory & Calibration" ? "tag-cyan"
          : g.regime === "Deep Dunes / High Optical Depth" ? "tag-rose"
          : g.regime === "Surface / Bedrock / Wadi" ? "tag-amber" : "";
        const metricsHtml = (g.metrics || []).slice(0, 4).map(([k, v]) => `<div><strong>${k}</strong>${v}</div>`).join("");
        return `
          <article class="g-card" data-idx="${idx}">
            <div class="g-thumb-wrap"><img src="${g.thumb}" alt="${g.title}" loading="lazy" /></div>
            <div class="g-body">
              <div class="g-top">
                <span class="tag ${tc}">${g.regime}</span>
                <span class="mono" style="font-size:10.5px;color:var(--ink-muted);">${g.round || ""}</span>
              </div>
              <h3 class="g-title">${g.title}</h3>
              <p class="g-sub">${g.subtitle}</p>
              <div class="g-metrics">${metricsHtml}</div>
            </div>
          </article>`;
      }).join("");

      grid.querySelectorAll(".g-card").forEach((card) => {
        card.onclick = () => openLightbox(filtered, parseInt(card.getAttribute("data-idx"), 10));
      });
    }

    searchEl.addEventListener("input", () => { query = searchEl.value; renderCards(); });
    document.querySelectorAll("[data-cols]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-cols]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const c = btn.getAttribute("data-cols");
        grid.className = "gallery-grid" + (c === "2" ? " cols-2" : c === "4" ? " cols-4" : "");
      });
    });

    renderPills();
    renderCards();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initChrome();
    initPhysicsLab();
    initSubsurfaceAtlas();
    initCycloneSection();
    initCopyBib();
    initGallery();
  });
})();
