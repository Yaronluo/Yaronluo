#!/usr/bin/env python3
"""Build the static (hand-designed) SVG assets for Yaronluo's profile.

Run locally with the project venv:
    .venv/bin/python scripts/build_static.py

The dynamic cards (stats / rhythm / project tracks) are produced separately
by scripts/generate_cards.py, both locally and by GitHub Actions.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
from svg_common import (  # noqa: E402
    FONT_DIR,
    FONT_FILES,
    avatar_data_uri,
    cupcake,
    font_css,
    guitar,
    guitar_defs,
    hairpins,
    heart,
    note_double,
    note_single,
    star4,
    theme_colors,
)

_FONT_CACHE: dict[tuple[str, int], tuple] = {}


def measure(text: str, family: str, weight: int, size: float) -> float:
    """Approximate advance width of text (no kerning), in user units."""
    key = (family, weight)
    if key not in _FONT_CACHE:
        font = TTFont(FONT_DIR / FONT_FILES[key])
        _FONT_CACHE[key] = (font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm)
    cmap, hmtx, upem = _FONT_CACHE[key]
    total = 0
    for ch in text:
        g = cmap.get(ord(ch))
        if g is not None:
            total += hmtx[g][0]
    return total / upem * size


COMMON_CSS = """
.title-cn{font-family:'ZCOOL KuaiLe','M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.round{font-family:'M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.body{font-family:'Noto Sans SC','M PLUS Rounded 1c',sans-serif;}
"""


def svg_doc(width: int, height: int, defs: str, body: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{label}">\n'
        f"<defs>\n{defs}\n</defs>\n{body}\n</svg>\n"
    )


# ---------------------------------------------------------------------------
# 1. Hero banner
# ---------------------------------------------------------------------------

def build_banner(theme: str) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 700),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 500),
    ]
    css = (
        font_css(fonts)
        + COMMON_CSS
        + """
.float-a{animation:floatA 6.5s ease-in-out infinite}
.float-b{animation:floatB 7.5s ease-in-out infinite}
.twinkle{animation:twinkle 3.4s ease-in-out infinite}
.steam{animation:steam 4.4s ease-in-out infinite}
@keyframes floatA{0%,100%{transform:translate(0,0) rotate(0deg)}50%{transform:translate(0,-8px) rotate(4deg)}}
@keyframes floatB{0%,100%{transform:translate(0,0) rotate(0deg)}50%{transform:translate(2px,-6px) rotate(-5deg)}}
@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes steam{0%{opacity:0;transform:translateY(8px)}35%{opacity:.8}70%{opacity:.45}100%{opacity:0;transform:translateY(-14px)}}
@media (prefers-reduced-motion: reduce){*{animation:none !important}}
"""
    )
    defs = f"""
  <style>{css}</style>
  <linearGradient id="bg-{theme}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c['bg1']}"/>
    <stop offset="1" stop-color="{c['bg2']}"/>
  </linearGradient>
  {guitar_defs(c, 'banner-' + theme)}
"""
    body = f"""
  <rect x="0" y="0" width="1000" height="280" rx="28" fill="url(#bg-{theme})"/>
  <rect x="1" y="1" width="998" height="278" rx="27" fill="none" stroke="{c['border']}" stroke-width="2"/>

  <!-- soft backdrop shapes -->
  <circle cx="850" cy="142" r="108" fill="{c['yellow_soft']}" opacity=".88"/>
  <circle cx="850" cy="142" r="108" fill="none" stroke="{c['white']}" stroke-width="2.4" stroke-dasharray="1 11" stroke-linecap="round" opacity=".5"/>
  <circle cx="927" cy="62" r="29" fill="{c['pink_soft']}" opacity=".8"/>
  <circle cx="744" cy="72" r="10" fill="{c['matcha']}" opacity=".75"/>
  <circle cx="966" cy="232" r="7" fill="{c['pink']}" opacity=".55"/>

  <!-- guitar -->
  <g transform="translate(852 184) rotate(25)">
    {guitar(c, 'banner-' + theme)}
  </g>

  <!-- steam -->
  <path class="steam" d="M 724 168 C 718 154 730 146 724 132 C 718 120 728 112 726 100" fill="none" stroke="{c['steam']}" stroke-width="3.2" stroke-linecap="round"/>
  <path class="steam" style="animation-delay:-1.5s" d="M 742 164 C 736 148 750 140 742 124 C 736 112 746 104 744 92" fill="none" stroke="{c['steam']}" stroke-width="3.2" stroke-linecap="round"/>
  <path class="steam" style="animation-delay:-3s" d="M 760 168 C 754 154 766 146 760 132 C 754 120 764 112 762 100" fill="none" stroke="{c['steam']}" stroke-width="3.2" stroke-linecap="round"/>

  <!-- teacup -->
  <ellipse cx="742" cy="228" rx="52" ry="10" fill="{c['cream']}" stroke="{c['line']}" stroke-width="2"/>
  <ellipse cx="742" cy="227" rx="38" ry="6" fill="{c['white']}" opacity=".55"/>
  <path d="M 780 190 C 804 186 806 210 780 214" fill="none" stroke="{c['cup_stroke']}" stroke-width="6" stroke-linecap="round"/>
  <path d="M 700 180 C 702 208 718 222 742 222 C 766 222 782 208 784 180 Z" fill="{c['cup']}" stroke="{c['cup_stroke']}" stroke-width="2.5"/>
  <ellipse cx="742" cy="180" rx="42" ry="9" fill="#FFE9C9" stroke="{c['cup_stroke']}" stroke-width="2.5"/>
  <ellipse cx="742" cy="181" rx="35" ry="6" fill="{c['tea']}"/>
  {heart(742, 203, 1.3, c['pink'])}

  <!-- floating hairpin badge -->
  <g transform="translate(688 64)">
    <g class="float-a" style="animation-delay:-1.2s">
      <circle r="25" fill="{c['card']}" stroke="{c['yellow_border']}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>
      {hairpins(0, 0, 1.15, -16, c['yellow'], '#C99A3D')}
    </g>
  </g>

  <!-- music notes & sparkles -->
  {note_single(666, 122, 0.95, c['pink_dark'], 'float-b', 'animation-delay:-1.5s')}
  {note_double(900, 98, 0.86, c['yellow_dark'], 'float-a', 'animation-delay:-.8s')}
  {note_single(963, 186, 0.78, c['brown2'], 'float-b', 'animation-delay:-2.6s')}
  {star4(716, 40, 8, c['yellow'], .95, 'class="twinkle" style="animation-delay:-.4s"')}
  {star4(948, 130, 6, c['pink'], .9, 'class="twinkle" style="animation-delay:-1.7s"')}
  {star4(782, 252, 6, c['yellow'], .9, 'class="twinkle" style="animation-delay:-2.3s"')}
  {star4(957, 226, 5, c['matcha'], .9, 'class="twinkle" style="animation-delay:-.9s"')}
  {heart(772, 46, 1.2, c['pink'], .85)}

  <!-- copy -->
  <rect x="64" y="42" width="172" height="34" rx="17" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.5"/>
  <text x="150" y="64" text-anchor="middle" class="round" font-weight="700" font-size="13.5" letter-spacing="1" fill="{c['yellow_text']}">放課後ティータイム</text>
  <rect x="246" y="42" width="126" height="34" rx="17" fill="{c['pink_bg']}" stroke="{c['pink_border']}" stroke-width="1.5"/>
  <text x="309" y="65" text-anchor="middle" class="title-cn" font-size="15.5" fill="{c['pink_text']}">轻音部员档案</text>

  <text x="62" y="142" class="round" font-weight="800" font-size="68" letter-spacing="0.5" fill="{c['brown']}">Yaron Luo</text>
  <path d="M 68 160 C 140 166 250 154 408 160" fill="none" stroke="{c['yellow']}" stroke-width="5" stroke-linecap="round" opacity=".95"/>
  <text x="64" y="202" class="title-cn" font-size="27" fill="{c['accent_text']}">放学后茶会，开始泡茶了♪</text>
  <text x="65" y="238" class="body" font-weight="500" font-size="14.5" fill="{c['muted']}">Guitar &amp; Code · 平泽唯推し · Android / Swift / JavaScript</text>
"""
    return svg_doc(1000, 280, defs, body, "Yaron Luo · 放学后茶会，开始泡茶了")


# ---------------------------------------------------------------------------
# 2. Typing animation
# ---------------------------------------------------------------------------

TYPING_LINES = [
    "平泽唯推し ♪",
    "放学后茶会，来一杯茶吗？",
    "Guitar & Vocal · 吉他手兼主唱",
    "私、軽音部に入ります！",
    'Don\'t say "lazy"!',
    "今天也要元气满满！",
]


def build_typing(theme: str) -> str:
    c = theme_colors(theme)
    fonts = [("ZCOOL KuaiLe", 400), ("M PLUS Rounded 1c", 700), ("Noto Sans SC", 500)]
    slot = 3.6
    cycle = slot * len(TYPING_LINES)
    css = (
        font_css(fonts)
        + COMMON_CSS
        + f"""
.line{{opacity:0;animation:lineFade {cycle}s linear infinite}}
.cursor{{font-family:'Noto Sans SC',sans-serif;animation:blink 1s steps(1,end) infinite}}
@keyframes lineFade{{0%{{opacity:0}}0.5%{{opacity:1}}15.2%{{opacity:1}}16.2%{{opacity:0}}100%{{opacity:0}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@media (prefers-reduced-motion: reduce){{.line{{opacity:1;animation:none}}.cursor{{animation:none}}}}
"""
    )
    defs = f"<style>{css}</style>"
    groups = []
    for i, line in enumerate(TYPING_LINES):
        begin = i * slot
        clip_id = f"typing-clip-{theme}-{i}"
        defs += f"""
  <clipPath id="{clip_id}">
    <rect x="0" y="0" width="0" height="70">
      <animate attributeName="width" values="0;1000;1000;0;0" keyTimes="0;0.32;0.9;0.94;1" dur="{slot}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
    </rect>
  </clipPath>"""
        safe = html.escape(line, quote=False)
        groups.append(
            f'  <g class="line" style="animation-delay:{begin:.2f}s" clip-path="url(#{clip_id})">'
            f'<text x="500" y="43" text-anchor="middle" class="title-cn" font-size="25" fill="{c["accent_text"]}">'
            f'{safe}<tspan class="cursor" dx="3" fill="{c["yellow_dark"]}">▌</tspan></text></g>'
        )
    body = "\n".join(groups)
    return svg_doc(1000, 70, defs, body, "平泽唯推し · 放学后茶会，来一杯茶吗？")


# ---------------------------------------------------------------------------
# 3. Member card
# ---------------------------------------------------------------------------

def build_profile(theme: str) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 700),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 500),
        ("Noto Sans SC", 700),
    ]
    css = font_css(fonts) + COMMON_CSS
    defs = f"""
  <style>{css}</style>
  <linearGradient id="pbg-{theme}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c['bg1']}"/>
    <stop offset="1" stop-color="{c['bg2']}"/>
  </linearGradient>
  <clipPath id="avatar-clip-{theme}"><circle cx="142" cy="214" r="86"/></clipPath>
"""
    # fields: (col, row, label, value, color_key)
    fields = [
        (0, 0, "所属", "樱丘女子高中 · 轻音部（GitHub 分校）", "yellow"),
        (0, 1, "担当", "吉他手 &amp; 主唱 · 全栈开发", "pink"),
        (0, 2, "喜欢", "甜点、红茶、吉他与新项目", "matcha"),
        (1, 0, "常用乐器", "Kotlin · Swift · JavaScript · Python", "matcha"),
        (1, 1, "口头禅", "“先吃块蛋糕再 debug 吧～”", "yellow"),
        (1, 2, "最近在练", "Bgmori · Doki · Luma-TV", "pink"),
    ]
    cols = [286, 652]
    label_ys = [184, 246, 308]
    field_svg = []
    for col, row, label, value, ck in fields:
        x = cols[col]
        ly = label_ys[row]
        lw = measure(label, "Noto Sans SC", 700, 11.5) + 22
        field_svg.append(
            f'  <rect x="{x}" y="{ly - 15}" width="{lw:.1f}" height="21" rx="10.5" fill="{c[ck + "_bg"]}" stroke="{c[ck + "_border"]}" stroke-width="1.2"/>'
            f'<text x="{x + lw / 2:.1f}" y="{ly}" text-anchor="middle" class="body" font-weight="700" font-size="11.5" fill="{c[ck + "_text"]}">{label}</text>'
            f'<text x="{x}" y="{ly + 28}" class="body" font-weight="500" font-size="15.5" fill="{c["brown2"]}">{value}</text>'
        )
        vw = measure(value.replace("&amp;", "&"), "Noto Sans SC", 500, 15.5)
        limit = 960 - x
        if vw > limit:
            print(f"  !! profile value too wide ({vw:.0f} > {limit}): {value}")
    body = f"""
  <rect x="0" y="0" width="1000" height="360" rx="28" fill="url(#pbg-{theme})"/>
  <rect x="1" y="1" width="998" height="358" rx="27" fill="none" stroke="{c['border']}" stroke-width="2"/>
  <circle cx="934" cy="352" r="104" fill="{c['pink_soft']}" opacity=".28"/>

  <!-- title bar -->
  <circle cx="56" cy="46" r="17" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.6"/>
  {note_single(53, 51, 0.7, c['yellow_dark'])}
  <text x="86" y="55" class="title-cn" font-size="25" fill="{c['brown']}">轻音部员档案</text>
  <text x="898" y="54" text-anchor="end" class="round" font-weight="700" font-size="12.5" letter-spacing="1.8" fill="{c['muted']}">MEMBER CARD · No. 001</text>
  <rect x="916" y="27" width="40" height="40" rx="11" fill="{c['pink_bg']}" stroke="{c['pink_border']}" stroke-width="1.8"/>
  <text x="936" y="54" text-anchor="middle" class="title-cn" font-size="21" fill="{c['pink_text']}">茶</text>
  <line x1="40" y1="80" x2="960" y2="80" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".9"/>

  <!-- avatar -->
  <circle cx="142" cy="214" r="101" fill="none" stroke="{c['pink']}" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round" opacity=".6"/>
  <circle cx="142" cy="214" r="94" fill="{c['cream']}" stroke="{c['yellow']}" stroke-width="3"/>
  <image href="{avatar_data_uri()}" x="56" y="128" width="172" height="172" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar-clip-{theme})"/>
  <circle cx="220" cy="134" r="22" fill="{c['card']}" stroke="{c['yellow_border']}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>
  {hairpins(220, 134, 1.05, -18, c['yellow'], '#C99A3D')}

  <!-- name -->
  <text x="286" y="118" class="round" font-weight="800" font-size="33" fill="{c['brown']}">Yaron Luo</text>
  <text x="288" y="142" class="body" font-weight="500" font-size="13.5" fill="{c['muted']}">@Yaronluo · 平泽唯推し</text>
  {heart(288 + measure('@Yaronluo · 平泽唯推し', 'Noto Sans SC', 500, 13.5) + 12, 137, 0.9, c['pink'], .9)}

  <!-- fields -->
{chr(10).join(field_svg)}
"""
    return svg_doc(1000, 360, defs, body, "轻音部员档案 · Yaron Luo")


# ---------------------------------------------------------------------------
# 4. Divider
# ---------------------------------------------------------------------------

def build_divider(theme: str) -> str:
    c = theme_colors(theme)
    defs = f"""
  <linearGradient id="divL-{theme}" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="430" y2="0">
    <stop offset="0" stop-color="{c['line']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{c['line']}" stop-opacity="1"/>
  </linearGradient>
  <linearGradient id="divR-{theme}" gradientUnits="userSpaceOnUse" x1="570" y1="0" x2="960" y2="0">
    <stop offset="0" stop-color="{c['line']}" stop-opacity="1"/>
    <stop offset="1" stop-color="{c['line']}" stop-opacity="0"/>
  </linearGradient>
"""
    body = f"""
  <rect x="40" y="21" width="390" height="2" rx="1" fill="url(#divL-{theme})"/>
  <rect x="570" y="21" width="390" height="2" rx="1" fill="url(#divR-{theme})"/>
  <circle cx="500" cy="22" r="15" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.6"/>
  {heart(500, 24, 1.05, c['pink_dark'])}
  {star4(472, 22, 4, c['pink'], .9)}
  {star4(528, 22, 4, c['yellow'], .9)}
  <circle cx="452" cy="22" r="1.6" fill="{c['line']}"/>
  <circle cx="548" cy="22" r="1.6" fill="{c['line']}"/>
"""
    return svg_doc(1000, 44, defs, body, "装饰分隔线")


# ---------------------------------------------------------------------------
# 5. Footer
# ---------------------------------------------------------------------------

def build_footer(theme: str) -> str:
    c = theme_colors(theme)
    fonts = [("ZCOOL KuaiLe", 400), ("M PLUS Rounded 1c", 700)]
    css = (
        font_css(fonts)
        + COMMON_CSS
        + """
.steam{animation:steam 4.4s ease-in-out infinite}
@keyframes steam{0%{opacity:0;transform:translateY(6px)}35%{opacity:.8}70%{opacity:.45}100%{opacity:0;transform:translateY(-10px)}}
@media (prefers-reduced-motion: reduce){*{animation:none !important}}
"""
    )
    defs = f"<style>{css}</style>"
    mini_cup = f"""
  <g transform="translate(252 70) scale(.78)">
    <path class="steam" d="M -14 -8 C -18 -18 -8 -22 -12 -32" fill="none" stroke="{c['steam']}" stroke-width="2.8" stroke-linecap="round"/>
    <path class="steam" style="animation-delay:-1.8s" d="M 2 -10 C -2 -20 8 -24 4 -34" fill="none" stroke="{c['steam']}" stroke-width="2.8" stroke-linecap="round"/>
    <ellipse cx="0" cy="36" rx="40" ry="8" fill="{c['cream']}" stroke="{c['line']}" stroke-width="2"/>
    <path d="M 30 12 C 48 8 50 28 30 30" fill="none" stroke="{c['cup_stroke']}" stroke-width="5" stroke-linecap="round"/>
    <path d="M -34 0 C -32 24 -18 34 0 34 C 18 34 32 24 34 0 Z" fill="{c['cup']}" stroke="{c['cup_stroke']}" stroke-width="2.4"/>
    <ellipse cx="0" cy="0" rx="34" ry="7" fill="#FFE9C9" stroke="{c['cup_stroke']}" stroke-width="2.4"/>
    <ellipse cx="0" cy="1" rx="28" ry="4.5" fill="{c['tea']}"/>
    {heart(0, 17, 1.0, c['pink'])}
  </g>
"""
    body = f"""
  <rect x="402" y="14" width="196" height="30" rx="15" fill="{c['pink_bg']}" stroke="{c['pink_border']}" stroke-width="1.5"/>
  <text x="500" y="34" text-anchor="middle" class="title-cn" font-size="14.5" fill="{c['pink_text']}">放学后茶会 · Tea Time</text>
  <text x="500" y="84" text-anchor="middle" class="title-cn" font-size="32" fill="{c['brown']}">放学后茶会，明天见！</text>
  <text x="500" y="112" text-anchor="middle" class="round" font-weight="700" font-size="13.5" letter-spacing="1.4" fill="{c['muted']}">Have a nice tea time ♪</text>
  {mini_cup}
  {cupcake(748, 86, 0.8, c)}
  {star4(314, 34, 6, c['yellow'], .9)}
  {star4(690, 36, 5, c['pink'], .9)}
  {star4(776, 62, 5, c['yellow'], .85)}
  {star4(230, 112, 4, c['matcha'], .85)}
  {heart(702, 46, 1.0, c['pink'], .8)}
"""
    return svg_doc(1000, 140, defs, body, "放学后茶会，明天见！")


# ---------------------------------------------------------------------------
# 6. Section heading (projects)
# ---------------------------------------------------------------------------

def build_section_heading(theme: str) -> str:
    c = theme_colors(theme)
    fonts = [("ZCOOL KuaiLe", 400)]
    css = font_css(fonts) + COMMON_CSS
    defs = f"""
  <style>{css}</style>
  <linearGradient id="shL-{theme}" gradientUnits="userSpaceOnUse" x1="170" y1="0" x2="390" y2="0">
    <stop offset="0" stop-color="{c['line']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{c['line']}" stop-opacity="1"/>
  </linearGradient>
  <linearGradient id="shR-{theme}" gradientUnits="userSpaceOnUse" x1="610" y1="0" x2="830" y2="0">
    <stop offset="0" stop-color="{c['line']}" stop-opacity="1"/>
    <stop offset="1" stop-color="{c['line']}" stop-opacity="0"/>
  </linearGradient>
"""
    body = f"""
  <rect x="170" y="28" width="220" height="2" rx="1" fill="url(#shL-{theme})"/>
  <rect x="610" y="28" width="220" height="2" rx="1" fill="url(#shR-{theme})"/>
  {note_single(408, 38, 0.72, c['pink_dark'])}
  {note_double(574, 41, 0.6, c['yellow_dark'])}
  <text x="500" y="39" text-anchor="middle" class="title-cn" font-size="30" fill="{c['brown']}">演奏曲目</text>
  <text x="500" y="69" text-anchor="middle" class="title-cn" font-size="15" fill="{c['muted']}">把喜欢的事，一首一首认真弹好。</text>
  {star4(392, 22, 4, c['yellow'], .9)}
  {star4(612, 30, 4, c['pink'], .9)}
"""
    return svg_doc(1000, 88, defs, body, "演奏曲目")


def main() -> None:
    builders = {
        "banner": build_banner,
        "typing": build_typing,
        "profile-card": build_profile,
        "divider": build_divider,
        "footer": build_footer,
        "section-projects": build_section_heading,
    }
    for name, fn in builders.items():
        for theme in ("light", "dark"):
            out = ASSETS / f"{name}-{theme}.svg"
            out.write_text(fn(theme), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
