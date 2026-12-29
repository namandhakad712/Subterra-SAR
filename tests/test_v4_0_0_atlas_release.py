"""Release v4.0.0 Orbital Subsurface Atlas portal, DOM, 182-plate WebP, physics-first hygiene, and security tests."""
from __future__ import annotations

import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DOI = "10.31223/X5KV6K"
V3_TAG_SHA = "f06e1025d4bcd6c23efd96081a40fa60fb5f0032"

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img",
    "input", "link", "meta", "param", "source", "track", "wbr",
}


class _DOMValidator(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.ids: set[str] = set()
        self.imgs: list[str] = []
        self.lb_ids: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = dict(attrs)
        if ad.get("id"):
            self.ids.add(str(ad["id"]))
        if tag == "img" and ad.get("src"):
            self.imgs.append(str(ad["src"]))
        if ad.get("data-lightbox-id"):
            self.lb_ids.append(str(ad["data-lightbox-id"]))
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = dict(attrs)
        if ad.get("id"):
            self.ids.add(str(ad["id"]))
        if tag == "img" and ad.get("src"):
            self.imgs.append(str(ad["src"]))

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"Unexpected </{tag}>; stack={self.stack[-4:]}")
        else:
            self.stack.pop()


def _load_site_data() -> dict:
    raw = (SITE / "assets" / "data.js").read_text(encoding="utf-8")
    return json.loads(raw.split("window.SUBTERRA_DATA = ", 1)[1].rstrip(";\n "))


def test_v4_html_dom_balanced_and_five_cohesive_sections():
    index_html = (SITE / "index.html").read_text(encoding="utf-8")
    gallery_html = (SITE / "gallery.html").read_text(encoding="utf-8")

    for name, content in (("site/index.html", index_html), ("site/gallery.html", gallery_html)):
        v = _DOMValidator()
        v.feed(content)
        assert not v.errors, f"{name} DOM errors: {v.errors}"
        assert not v.stack, f"{name} unclosed tags: {v.stack}"

    v_idx = _DOMValidator()
    v_idx.feed(index_html)
    for req_id in (
        "top",
        "physics-lab",
        "subsurface-atlas",
        "cyclone-inversion",
        "archive",
        "reproducibilityDrawer",
        "phaseSvg",
        "fresnelSvg",
        "atlasTabs",
        "atlasStage",
        "cycloneSvg",
        "neszCalibBody",
        "verifiedCatalogBody",
        "themeToggle",
    ):
        assert req_id in v_idx.ids, f"Missing DOM ID in site/index.html: {req_id}"

    v_gal = _DOMValidator()
    v_gal.feed(gallery_html)
    for req_id in ("basinPills", "regimePills", "gallerySearch", "galleryCount", "atlasGalleryGrid"):
        assert req_id in v_gal.ids, f"Missing DOM ID in site/gallery.html: {req_id}"


def test_v4_physics_first_hygiene_zero_software_jargon_in_hero_and_main_narrative():
    index_html = (SITE / "index.html").read_text(encoding="utf-8")
    gallery_html = (SITE / "gallery.html").read_text(encoding="utf-8")

    # Separate main narrative (above bottom Reproducibility drawer)
    main_narrative = index_html.split('id="reproducibilityDrawer"', 1)[0]

    for headline in (
        "0.463 dB",
        "0.492 dB",
        "73.81",
        "73.814",
        "+81.8",
        "93 / 93",
        DOI,
        "2020-01-15",
        "ARB01",
    ):
        assert headline in index_html, f"Missing headline metric/caveat in site/index.html: {headline}"

    forbidden_narrative = (
        "modality firewall",
        "360 tests",
        "360 passed",
        "R15M3",
        "R16M1",
        "R18M1",
        "R18M2",
        "R20M1",
        "R20M2",
        "R11M4",
        "pytest",
    )
    for bad in forbidden_narrative:
        assert bad.lower() not in main_narrative.lower(), f"Jargon/rule code '{bad}' leaked into Hero/main narrative"
        assert bad.lower() not in gallery_html.lower(), f"Jargon/rule code '{bad}' leaked into site/gallery.html"

    # Zero leaked citation tokens across site and Round 21 physics verdict
    ks_tok = "cite:" + " ks_"
    for rel in (
        "site/index.html",
        "site/gallery.html",
        "site/assets/app.js",
        "site/assets/styles.css",
        "docs/ROUND21_PHYSICS_VERDICT.md",
    ):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        assert ks_tok not in txt, f"Leaked citation token in {rel}"


def test_v4_182_webp_plates_and_three_continent_atlas_assets_resolve():
    data = _load_site_data()
    gallery = data["gallery"]
    assert len(gallery) == 182, f"Expected 182 gallery proofs, got {len(gallery)}"

    thumbs = sorted((SITE / "assets" / "gallery" / "thumbs").glob("*.webp"))
    fulls = sorted((SITE / "assets" / "gallery" / "full").glob("*.webp"))
    assert len(thumbs) == 182 and len(fulls) == 182

    gal_ids = {g["id"] for g in gallery}
    for r21_fig in (
        "round21_fig1_twolayer_em_nesz_theory_vs_obs",
        "round21_fig2_cyclone_dielectric_inversion",
        "round21_fig3_global_ood_validation_triptych",
        "round21_fig4_global_catalog_summary",
    ):
        assert r21_fig in gal_ids, f"Missing Round 21 figure in data.js gallery: {r21_fig}"

    r21_chips = [g for g in gallery if str(g["id"]).startswith("r21_g4_")]
    assert len(r21_chips) == 14, f"Expected 14 Round 21 Gate-4 chips, got {len(r21_chips)}"

    for item in gallery:
        tp = SITE / item["thumb"]
        fp = SITE / item["full"]
        assert tp.exists() and tp.stat().st_size > 1000, item["thumb"]
        assert fp.exists() and fp.stat().st_size > 2000, item["full"]

    assert len(data["round21_nesz_calibration"]) == 19
    assert all("c_pred_ext_palsar2_db" in r for r in data["round21_nesz_calibration"])
    assert len(data["round21_atlas_basins"]) == 7
    assert len(data["round21_phase_basins"]) == 11
    for b in data["round21_atlas_basins"]:
        for key in ("primary_img_thumb", "primary_img_full", "secondary_img_thumb", "secondary_img_full"):
            p = SITE / b[key]
            assert p.exists() and p.stat().st_size > 1000, f"Missing atlas media {b['id']}.{key}: {b[key]}"

    v = _DOMValidator()
    v.feed((SITE / "index.html").read_text(encoding="utf-8"))
    for src in v.imgs:
        p = SITE / src
        assert p.exists() and p.stat().st_size > 1000, f"Broken img src in site/index.html: {src}"
    for lid in v.lb_ids:
        assert lid in gal_ids, f"Broken data-lightbox-id in site/index.html: {lid}"


def test_v4_js_physics_engine_and_zero_secrets_and_v3_tag_untouched():
    app_js = (SITE / "assets" / "app.js").read_text(encoding="utf-8")
    for token in ("NISAR_F_GHZ = 1.2575", "sandPermittivity", "fresnelTwoWay", "evaluateChannelPhysics", "phaseContrastAbs"):
        assert token in app_js, f"Missing physics engine function/constant in site/assets/app.js: {token}"

    secret_re = re.compile(
        r"(eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"
    )
    for rel in (
        "site/index.html",
        "site/gallery.html",
        "site/assets/styles.css",
        "site/assets/app.js",
        "site/assets/data.js",
        "docs/ROUND21_PHYSICS_VERDICT.md",
        "tests/test_v4_0_0_atlas_release.py",
    ):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        assert secret_re.search(txt) is None, f"Secret token leaked in {rel}"

    if (ROOT / ".git").exists():
        tags = subprocess.check_output(["git", "tag", "-l", "v3.0.0"], cwd=ROOT, text=True).strip()
        if tags == "v3.0.0":
            sha = subprocess.check_output(["git", "rev-parse", "v3.0.0^{commit}"], cwd=ROOT, text=True).strip()
            assert sha == V3_TAG_SHA, f"v3.0.0 tag moved! Expected {V3_TAG_SHA}, got {sha}"
