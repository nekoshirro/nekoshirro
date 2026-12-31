import argparse
import base64
import json
import math
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "asset"

THEMES = {
    "dark": dict(
        bg="#0c1829",
        surface="#13243b",
        pri="#8cc4ff",
        onpri="#003060",
        pc="#004b93",
        onpc="#d8ebff",
        sc="#1b385c",
        onsc="#cfe4ff",
        ter="#66d9ff",
        tc="#004e68",
        ontc="#c4f0ff",
        text="#eaf2ff",
        sub="#aec6e3",
        blob="#143257",
        blob2="#0f2745",
        outline="#3b628f",
    ),
    "light": dict(
        bg="#eaf4ff",
        surface="#dceeff",
        pri="#005cc5",
        onpri="#ffffff",
        pc="#c5e2ff",
        onpc="#001d42",
        sc="#d4e8fc",
        onsc="#0d2544",
        ter="#006885",
        tc="#bceeff",
        ontc="#00202b",
        text="#0d1d30",
        sub="#3a5270",
        blob="#c3e0ff",
        blob2="#d5eaff",
        outline="#7cb2eb",
    ),
}


def b64_file(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def cookie_path(cx: float, cy: float, r: float, bumps: int = 10, amp: float = 0.085, steps: int = 72) -> str:
    pts = []
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        rr = r * (1 + amp * math.cos(bumps * a))
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "Z"


def star_path(cx: float, cy: float, r: float, n: int = 4, inner: float = 0.38) -> str:
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "Z"


def style_block() -> str:
    # Pure top-to-bottom GPU glide (translate3d + opacity, ZERO center-scale stutter)
    return (
        "<style>"
        ".drop{will-change:transform,opacity;animation:drop .42s cubic-bezier(.2,0,0,1) both}"
        ".spin{transform-box:fill-box;transform-origin:center;will-change:transform;animation:spin 48s linear infinite}"
        ".spin-r{transform-box:fill-box;transform-origin:center;will-change:transform;animation:spin 34s linear infinite reverse}"
        ".spin-s{transform-box:fill-box;transform-origin:center;will-change:transform;animation:spin 22s linear infinite}"
        ".bob{transform-box:fill-box;transform-origin:center;will-change:transform;animation:bob 6.6s cubic-bezier(.45,.05,.55,.95) infinite}"
        ".pulse-bar{transform-box:fill-box;transform-origin:left center;will-change:transform,opacity;animation:pbar 4.2s cubic-bezier(.45,.05,.55,.95) infinite}"
        ".wave{will-change:transform;animation:wave 3s linear infinite}"
        "@keyframes drop{from{opacity:0;transform:translate3d(0,-12px,0)}to{opacity:1;transform:translate3d(0,0,0)}}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        "@keyframes bob{0%,100%{transform:translate3d(0,0,0) rotate(0deg)}50%{transform:translate3d(0,-6px,0) rotate(10deg)}}"
        "@keyframes pbar{0%,100%{transform:scaleX(1);opacity:1}50%{transform:scaleX(1.08);opacity:.85}}"
        "@keyframes wave{from{transform:translate3d(0,0,0)}to{transform:translate3d(-48px,0,0)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        "</style>"
    )


def glyph_elem(glyph: dict, x: float, y: float, fill: str, cls: str = "", delay: float = 0.0) -> str:
    # Wrap animated group outside translate so transform-origin and translate3d stay clean
    path_tag = f'<path d="{glyph["d"]}" fill="{fill}"/>'
    inner = f'<g transform="translate({x:.1f},{y:.1f})">{path_tag}</g>'
    if not cls:
        return inner
    style_attr = f' style="animation-delay:{delay:.2f}s"' if delay else ""
    return f'<g class="{cls}"{style_attr}>{inner}</g>'


def build_banner(theme: str, girl_b64: str, glyphs: dict) -> str:
    p = THEMES[theme]
    w, h = 920, 312
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Hi there. I'm Hafidz Muzakky.">
<title>Hi there. I'm Hafidz Muzakky.</title>
{style_block()}
<defs>
  <clipPath id="banner-clip"><rect width="{w}" height="{h}" rx="32"/></clipPath>
</defs>

<rect width="{w}" height="{h}" rx="32" fill="{p["bg"]}"/>

<g clip-path="url(#banner-clip)">
  <!-- Full-height 1:1 pre-faded Bianca artwork (374x312 == 1150x960 source, zero stretch, zero runtime mask) -->
  <image x="546" y="0" width="374" height="312" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{girl_b64}"/>

  <!-- Material 3 Expressive blue rotating scalloped cookies (optimized 72-pt geometry) -->
  <path class="spin" d="{cookie_path(34, 18, 122, 10, 0.085, 72)}" fill="{p["blob"]}" opacity="0.65"/>
  <path class="spin-r" d="{cookie_path(526, 304, 88, 7, 0.115, 64)}" fill="{p["blob2"]}" opacity="0.78"/>

  <!-- Floating Material 3 Expressive sparkles & accents -->
  <path class="bob" d="{star_path(548, 60, 17, 4, 0.38)}" fill="{p["pri"]}"/>
  <path class="bob" style="animation-delay:-2.3s" d="{star_path(582, 254, 11, 4, 0.4)}" fill="{p["ter"]}"/>
  <circle class="bob" style="animation-delay:-1.2s" cx="518" cy="144" r="6" fill="{p["pri"]}" opacity="0.55"/>
  <path class="bob" style="animation-delay:-3.4s" d="{cookie_path(880, 44, 14, 4, 0.16, 40)}" fill="{p["pri"]}" opacity="0.72"/>

  <!-- Subtle M3E inner hairline frame -->
  <rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="24" fill="none" stroke="{p["pri"]}" stroke-opacity="0.26" stroke-width="1.25"/>
</g>

<!-- Greeting pill: Hi there. (top-to-bottom glide) -->
<g class="drop" style="animation-delay:0s">
  <rect x="48" y="48" width="112" height="34" rx="17" fill="{p["pc"]}"/>
  <circle cx="66" cy="65" r="4.5" fill="{p["pri"]}"/>
  {glyph_elem(glyphs["banner_pill"], 78, 70, p["onpc"])}
</g>

<!-- Headline & Subtitle rendered as crisp Android 17 Google Sans vector outlines (top-to-bottom cascade) -->
{glyph_elem(glyphs["banner_title"], 48, 140, p["text"], "drop", 0.06)}
{glyph_elem(glyphs["banner_sub1"], 48, 182, p["sub"], "drop", 0.12)}
{glyph_elem(glyphs["banner_sub2"], 48, 210, p["sub"], "drop", 0.17)}

<!-- Expressive animated indicator pills -->
<g class="drop" style="animation-delay:.22s"><rect class="pulse-bar" x="48" y="246" width="80" height="8" rx="4" fill="{p["pri"]}"/></g>
<rect class="drop" style="animation-delay:.26s" x="136" y="246" width="28" height="8" rx="4" fill="{p["ter"]}" opacity="0.88"/>
<rect class="drop" style="animation-delay:.30s" x="172" y="246" width="10" height="8" rx="4" fill="{p["pri"]}" opacity="0.42"/>
</svg>'''


def build_wave(theme: str) -> str:
    pri = THEMES[theme]["pri"]
    w = 920
    d = "M0 20 " + " ".join(f"Q{x + 12} 8 {x + 24} 20 T{x + 48} 20" for x in range(0, 960, 48))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="38" viewBox="0 0 {w} 38" role="img" aria-label="animated wavy line">
<title>animated wavy line</title>
{style_block()}
<clipPath id="wc"><rect width="{w}" height="38"/></clipPath>
<g clip-path="url(#wc)">
  <g class="wave"><path d="{d}" stroke="{pri}" stroke-width="4" fill="none" stroke-linecap="round"/></g>
</g>
</svg>'''


def build_bianca_badge(theme: str, mascot_png_b64: str, glyphs: dict) -> str:
    # 392x112 with built-in 6px X / 8px Y transparent margin (392 + 244 = 636px desktop; clean centered wrap on mobile)
    p = THEMES[theme]
    w, h = 392, 112
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Developer of: Bianca Project. Current: Android 17 (CP4A.261205.010)">
<title>Bianca Project — Android 17 (CP4A.261205.010)</title>
{style_block()}
<g class="drop" style="animation-delay:.08s">
  <rect x="6" y="8" width="380" height="96" rx="34" fill="{p["bg"]}" stroke="{p["pri"]}" stroke-opacity="0.30" stroke-width="1.5"/>

  <!-- Rotating 8-lobe M3E scalloped cookie with generous frame around transparent Bianca mascot -->
  <path class="spin" d="{cookie_path(58, 56, 38, 8, 0.105, 64)}" fill="{p["pc"]}" stroke="{p["pri"]}" stroke-width="1.4" stroke-opacity="0.50"/>
  <image x="32" y="30" width="52" height="52" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{mascot_png_b64}"/>

  <!-- Crisp Android 17 Google Sans vector outlines (uniform unbold on Current line) -->
  {glyph_elem(glyphs["bianca_label"], 112, 39, p["pri"])}
  {glyph_elem(glyphs["bianca_title"], 112, 61, p["text"])}
  {glyph_elem(glyphs["bianca_sub"], 112, 82, p["sub"])}

  <!-- External link arrow -->
  <path d="M352 61 L362 51 M353 51 L362 51 L362 60" fill="none" stroke="{p["pri"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
</g>
</svg>'''


def build_views_badge(theme: str, count_str: str, glyphs: dict) -> str:
    # 244x112 with built-in 6px X / 8px Y transparent margin (392 + 244 = 636px exact alignment with stack!)
    p = THEMES[theme]
    digits = glyphs["widget_digits"]
    label_g = glyphs["widget_label"]
    w, h = 244, 112

    digit_elems = []
    cur_x = 0.0
    for ch in count_str:
        g = digits.get(ch)
        if not g:
            continue
        digit_elems.append(f'<g transform="translate({cur_x:.1f},0)"><path d="{g["d"]}" fill="{p["text"]}"/></g>')
        cur_x += g["w"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Profile views: {count_str}">
<title>Profile views: {count_str}</title>
{style_block()}
<defs>
  <clipPath id="vw-clip"><rect x="6" y="8" width="232" height="96" rx="34"/></clipPath>
</defs>
<g class="drop" style="animation-delay:.14s">
  <rect x="6" y="8" width="232" height="96" rx="34" fill="{p["bg"]}" stroke="{p["pri"]}" stroke-opacity="0.30" stroke-width="1.5"/>

  <!-- Subtle rotating M3E scalloped cookie accent in corner -->
  <g clip-path="url(#vw-clip)">
    <path class="spin-r" d="{cookie_path(220, 98, 48, 8, 0.10, 56)}" fill="{p["blob"]}" opacity="0.85"/>
  </g>

  <!-- Top row: Material 3 tonal eye badge + Profile views -->
  <circle cx="38" cy="35" r="13" fill="{p["pc"]}"/>
  <g transform="translate(29.5,26.5) scale(0.71)" fill="none" stroke="{p["onpc"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z"/>
    <circle cx="12" cy="12" r="2.8" fill="{p["onpc"]}" stroke="none"/>
  </g>
  {glyph_elem(label_g, 59, 39.5, p["pri"])}

  <!-- Big expressive Android 17 Google Sans metric -->
  <g transform="translate(28,77)">{"".join(digit_elems)}</g>

  <!-- Expressive pulsing accent bars -->
  <rect class="pulse-bar" x="28" y="87" width="34" height="4.5" rx="2.25" fill="{p["pri"]}"/>
  <rect x="67" y="87" width="12" height="4.5" rx="2.25" fill="{p["ter"]}" opacity="0.85"/>
</g>
</svg>'''


def shape_container(cx: float, cy: float, kind: str, fill: str) -> str:
    if kind == "squircle":
        return f'<rect x="{cx - 24:.1f}" y="{cy - 24:.1f}" width="48" height="48" rx="16" fill="{fill}"/>'
    if kind == "circle":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="24" fill="{fill}"/>'
    return f'<path d="{cookie_path(cx, cy, 24.5, 8, 0.085, 56)}" fill="{fill}"/>'


def build_stack(theme: str, icon_paths: dict) -> str:
    p = THEMES[theme]
    order = ["c", "cpp", "python", "kotlin", "android", "linux", "bash", "llvm", "arch", "git"]
    shapes = ["squircle", "circle", "cookie"]
    tones = [
        (p["pc"], p["onpc"]),
        (p["sc"], p["onsc"]),
        (p["tc"], p["ontc"]),
    ]

    tile_w = 48
    gap = 12
    pad_x = 24
    w = pad_x * 2 + len(order) * tile_w + (len(order) - 1) * gap
    h = 84

    items_svg = []
    for i, key in enumerate(order):
        cx = pad_x + tile_w / 2 + i * (tile_w + gap)
        cy = h / 2
        bg_c, fg_c = tones[i % len(tones)]
        shp = shapes[i % len(shapes)]
        delay = 0.03 + i * 0.022
        d = icon_paths[key]
        tx = cx - 12
        ty = cy - 12
        items_svg.append(
            f'<g class="drop" style="animation-delay:{delay:.2f}s">'
            f'{shape_container(cx, cy, shp, bg_c)}'
            f'<g transform="translate({tx:.1f},{ty:.1f})"><path d="{d}" fill="{fg_c}"/></g>'
            f'</g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="programming languages">
<title>programming languages</title>
{style_block()}
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="28" fill="{p["bg"]}" stroke="{p["pri"]}" stroke-opacity="0.22" stroke-width="1.5"/>
{"".join(items_svg)}
</svg>'''


def build_divider(theme: str) -> str:
    p = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="32" viewBox="0 0 640 32" role="img" aria-label="material 3 expressive divider">
<title>material 3 expressive divider</title>
{style_block()}
<defs>
  <linearGradient id="dl" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{p["pri"]}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{p["pri"]}" stop-opacity="0.78"/>
  </linearGradient>
  <linearGradient id="dr" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{p["pri"]}" stop-opacity="0.78"/>
    <stop offset="100%" stop-color="{p["pri"]}" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect x="16" y="14.5" width="248" height="3" rx="1.5" fill="url(#dl)"/>
<rect x="276" y="12.5" width="16" height="7" rx="3.5" fill="{p["pc"]}"/>
<path class="spin-s" d="{star_path(320, 16, 11, 4, 0.36)}" fill="{p["pri"]}"/>
<rect x="348" y="12.5" width="16" height="7" rx="3.5" fill="{p["tc"]}"/>
<rect x="376" y="14.5" width="248" height="3" rx="1.5" fill="url(#dr)"/>
</svg>'''


def build_social(theme: str, name: str, path_d: str, shape: str, tone_idx: int) -> str:
    p = THEMES[theme]
    tones = [
        (p["pc"], p["onpc"]),
        (p["sc"], p["onsc"]),
        (p["tc"], p["ontc"]),
        (p["pc"], p["onpc"]),
    ]
    bg_c, fg_c = tones[tone_idx % len(tones)]
    if name == "email":
        icon_markup = (
            f'<g transform="translate(21,15) scale(1.0833)">'
            f'<path d="M1.6 8.2v10.2c0 1 .8 1.8 1.8 1.8h2.8V11.8L1.6 8.2z" fill="{fg_c}" opacity="0.88"/>'
            f'<path d="M17.8 20.2h2.8c1 0 1.8-.8 1.8-1.8V8.2l-4.6 3.6v8.4z" fill="{fg_c}" opacity="0.88"/>'
            f'<path d="M17.8 5.2v6.1l4.6-3.6V6.1c0-2-2.2-3.1-3.8-1.9l-.8.6v.4z" fill="{fg_c}" opacity="0.72"/>'
            f'<path d="M1.6 6.1v1.6l4.6 3.6V5.2l-.8-.6C3.8 3.4 1.6 4.5 1.6 6.1z" fill="{fg_c}" opacity="0.72"/>'
            f'<path d="M6.8 5.6L12 9.6l5.2-4v5.7L12 15.3l-5.2-4V5.6z" fill="{fg_c}"/>'
            f'</g>'
        )
    else:
        icon_markup = f'<g transform="translate(22,16)"><path d="{path_d}" fill="{fg_c}"/></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="68" height="56" viewBox="0 0 68 56" role="img" aria-label="{name}">
<title>{name}</title>
{style_block()}
<g class="drop" style="animation-delay:{0.06 + tone_idx * 0.04:.2f}s">
  {shape_container(34, 28, shape, bg_c)}
  {icon_markup}
</g>
</svg>'''


def parse_komarev_views(svg: str) -> str:
    m = re.search(r"PROFILE VIEWS:\s*([0-9,]+)", svg, re.IGNORECASE)
    if m:
        return m.group(1)
    # style=flat omits aria-label/title and renders the count in <text> nodes
    nums = re.findall(r"<text\b[^>]*>\s*([0-9][0-9,]*)\s*</text>", svg)
    if nums:
        return nums[-1]
    raise RuntimeError("Could not parse view count from komarev response")


def fetch_komarev_views(username: str = "nekoshirro") -> str:
    url = f"https://komarev.com/ghpvc/?username={username}&style=flat"
    req = urllib.request.Request(url, headers={"User-Agent": "nekoshirro-readme-builder"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        svg = resp.read().decode("utf-8", errors="replace")
    return parse_komarev_views(svg)


def build_readme() -> str:
    return '''<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./asset/banner-dark.svg">
    <img src="./asset/banner-light.svg" width="100%" alt="Hi there. I'm Hafidz Muzakky.">
  </picture>

  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./asset/wave-dark.svg">
    <img src="./asset/wave-light.svg" width="100%" alt="animated wavy line">
  </picture>

  <p align="center">
    <a href="https://github.com/BiancaShinkaiPrjkt"><picture><source media="(prefers-color-scheme: dark)" srcset="./asset/bianca-dark.svg"><img src="./asset/bianca-light.svg" width="392" alt="Developer of: Bianca Project. Current: Android 17 (CP4A.261205.010)"></picture></a>
    <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/nekoshirro/nekoshirro/views/views-widget-dark.svg"><img src="https://raw.githubusercontent.com/nekoshirro/nekoshirro/views/views-widget-light.svg" width="244" alt="Profile views"></picture>
  </p>

  <p align="center">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./asset/stack-dark.svg">
      <img src="./asset/stack-light.svg" width="636" alt="programming languages">
    </picture>
  </p>

  <p align="center">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./asset/divider-dark.svg">
      <img src="./asset/divider-light.svg" width="640" alt="divider">
    </picture>
  </p>

  <p align="center">
    <a href="mailto:ais.muzakky@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./asset/social-email-dark.svg"><img src="./asset/social-email-light.svg" width="64" alt="email"></picture></a><a href="https://id.linkedin.com/in/hafidz-muzakky"><picture><source media="(prefers-color-scheme: dark)" srcset="./asset/social-linkedin-dark.svg"><img src="./asset/social-linkedin-light.svg" width="64" alt="linkedin"></picture></a><a href="https://www.instagram.com/hfdz.ky/"><picture><source media="(prefers-color-scheme: dark)" srcset="./asset/social-instagram-dark.svg"><img src="./asset/social-instagram-light.svg" width="64" alt="instagram"></picture></a><a href="https://t.me/nekoshirro"><picture><source media="(prefers-color-scheme: dark)" srcset="./asset/social-telegram-dark.svg"><img src="./asset/social-telegram-light.svg" width="64" alt="telegram"></picture></a>
  </p>

  <img src="https://komarev.com/ghpvc/?username=nekoshirro&style=flat" width="1" height="1" alt="" />
</div>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--views-count", default="13,506", help="Formatted profile view count string")
    parser.add_argument("--fetch-views", action="store_true", help="Fetch live count from komarev.com/ghpvc")
    parser.add_argument("--views-only", action="store_true", help="Regenerate only views-{dark,light}.svg")
    parser.add_argument("--out-dir", type=Path, default=OUT, help="Output directory for SVG files")
    args = parser.parse_args()

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    glyphs = json.loads((SRC / "glyphs.json").read_text(encoding="utf-8"))

    count_str = fetch_komarev_views() if args.fetch_views else args.views_count
    for theme in THEMES:
        (out_dir / f"views-widget-{theme}.svg").write_text(build_views_badge(theme, count_str, glyphs), encoding="utf-8")

    if args.views_only:
        print(f"Generated views SVGs (count={count_str}) in {out_dir}")
        return

    girl_b64 = {t: b64_file(SRC / f"bianca-girl-{t}.jpg") for t in THEMES}
    mascot_png_b64 = b64_file(SRC / "bianca-mascot-opt.png")
    icon_paths = json.loads((SRC / "icon_paths.json").read_text(encoding="utf-8"))

    socials = [
        ("email", "squircle", 0),
        ("linkedin", "circle", 1),
        ("instagram", "cookie", 2),
        ("telegram", "squircle", 3),
    ]

    for theme in THEMES:
        (out_dir / f"banner-{theme}.svg").write_text(build_banner(theme, girl_b64[theme], glyphs), encoding="utf-8")
        (out_dir / f"wave-{theme}.svg").write_text(build_wave(theme), encoding="utf-8")
        (out_dir / f"bianca-{theme}.svg").write_text(build_bianca_badge(theme, mascot_png_b64, glyphs), encoding="utf-8")
        (out_dir / f"stack-{theme}.svg").write_text(build_stack(theme, icon_paths), encoding="utf-8")
        (out_dir / f"divider-{theme}.svg").write_text(build_divider(theme), encoding="utf-8")
        for sname, shp, idx in socials:
            (out_dir / f"social-{sname}-{theme}.svg").write_text(
                build_social(theme, sname, icon_paths[sname], shp, idx),
                encoding="utf-8",
            )

    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")
    print(f"Generated {len(list(out_dir.glob('*.svg')))} SVG assets (views={count_str}) + README.md in {ROOT}")


if __name__ == "__main__":
    main()
