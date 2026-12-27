"""Shared helpers for the Yaronluo profile SVG builders."""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
AVATAR = ROOT / "avatar-240.png"

# (css family, weight) -> file
FONT_FILES = {
    ("ZCOOL KuaiLe", 400): "zcool-kuaile.woff2",
    ("M PLUS Rounded 1c", 700): "mplus-700.woff2",
    ("M PLUS Rounded 1c", 800): "mplus-800.woff2",
    ("Noto Sans SC", 400): "noto-400.woff2",
    ("Noto Sans SC", 500): "noto-500.woff2",
    ("Noto Sans SC", 700): "noto-700.woff2",
}

LIGHT = {
    "bg1": "#FFFBF2",
    "bg2": "#FFF1DC",
    "border": "#F0DEC2",
    "card": "#FFFDF8",
    "brown": "#5B4030",
    "brown2": "#7B5B43",
    "muted": "#9B826C",
    "muted2": "#B39A82",
    "yellow": "#F5C84C",
    "yellow_dark": "#D9A52E",
    "yellow_text": "#A8771A",
    "yellow_soft": "#FFE9A8",
    "yellow_bg": "#FFF3D6",
    "yellow_border": "#F0D9AE",
    "pink": "#F7A8B8",
    "pink_dark": "#D97F93",
    "pink_text": "#C2607A",
    "pink_soft": "#FFD9E0",
    "pink_bg": "#FFEFF2",
    "pink_border": "#F8CDD5",
    "matcha": "#A9C98F",
    "matcha_dark": "#7FA65A",
    "matcha_text": "#5F8A45",
    "matcha_bg": "#EEF5E4",
    "matcha_border": "#D4E4C1",
    "rose": "#C97B8E",
    "cream": "#FFF9EC",
    "white": "#FFFFFF",
    "line": "#E7D3B8",
    "shadow": "#7B5B43",
    "shadow_opacity": "0.12",
    "accent_text": "#B0745A",
    "guitar1": "#D9574F",
    "guitar2": "#F2A04B",
    "guitar3": "#8E3A2C",
    "cup": "#FFFDF8",
    "cup_stroke": "#D9B48A",
    "tea": "#D99A5B",
    "steam": "#C9A98A",
    "dot0": "#F4EBDD",
}

DARK = {
    "bg1": "#2C221D",
    "bg2": "#392B23",
    "border": "#4E3B2F",
    "card": "#352A23",
    "brown": "#FFF1D6",
    "brown2": "#F3DFC2",
    "muted": "#C9B49C",
    "muted2": "#A9927B",
    "yellow": "#F5C84C",
    "yellow_dark": "#F0C659",
    "yellow_text": "#F0C659",
    "yellow_soft": "#6B5334",
    "yellow_bg": "#3E3025",
    "yellow_border": "#5E4835",
    "pink": "#F0A3B4",
    "pink_dark": "#F3B7C2",
    "pink_text": "#F3B7C2",
    "pink_soft": "#5B3A42",
    "pink_bg": "#402E2C",
    "pink_border": "#5E4340",
    "matcha": "#9DBE84",
    "matcha_dark": "#B4D19B",
    "matcha_text": "#B4D19B",
    "matcha_bg": "#2F3A2A",
    "matcha_border": "#4A5A3F",
    "rose": "#E58CA0",
    "cream": "#FFF1D6",
    "white": "#FFF9EC",
    "line": "#5A4638",
    "shadow": "#000000",
    "shadow_opacity": "0.35",
    "accent_text": "#F5C84C",
    "guitar1": "#D9574F",
    "guitar2": "#F2A04B",
    "guitar3": "#7A2F25",
    "cup": "#FFF7E6",
    "cup_stroke": "#D9B48A",
    "tea": "#D99A5B",
    "steam": "#D8B99A",
    "dot0": "#3A2E28",
}

FONT_CACHE: dict[str, str] = {}


def _b64(name: str) -> str:
    if name not in FONT_CACHE:
        data = (FONT_DIR / name).read_bytes()
        FONT_CACHE[name] = base64.b64encode(data).decode("ascii")
    return FONT_CACHE[name]


def font_css(families: list[tuple[str, int]]) -> str:
    """Return @font-face declarations (data URIs) for the given families."""
    out = []
    for fam, weight in families:
        filename = FONT_FILES[(fam, weight)]
        out.append(
            "@font-face{font-family:'%s';font-style:normal;font-weight:%d;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}"
            % (fam, weight, _b64(filename))
        )
    return "\n".join(out)


def avatar_data_uri() -> str:
    return "data:image/png;base64," + base64.b64encode(AVATAR.read_bytes()).decode("ascii")


def theme_colors(theme: str) -> dict[str, str]:
    return LIGHT if theme == "light" else DARK


# ---------------------------------------------------------------------------
# Reusable vector icons (drawn, never relying on emoji fonts)
# ---------------------------------------------------------------------------

def star4(x: float, y: float, s: float, fill: str, opacity: float = 1.0, extra: str = "") -> str:
    """Four-point sparkle centred at (x, y) with size s (half-width)."""
    return (
        f'<path d="M {x} {y - s} Q {x + s * 0.16} {y - s * 0.16} {x + s} {y} '
        f'Q {x + s * 0.16} {y + s * 0.16} {x} {y + s} '
        f'Q {x - s * 0.16} {y + s * 0.16} {x - s} {y} '
        f'Q {x - s * 0.16} {y - s * 0.16} {x} {y - s} Z" '
        f'fill="{fill}" opacity="{opacity}" {extra}/>'
    )


def note_single(x: float, y: float, s: float, fill: str, cls: str = "", style: str = "") -> str:
    """A single eighth note, origin roughly at the note head."""
    return (
        f'<g transform="translate({x} {y}) scale({s})"><g class="{cls}" style="{style}">'
        f'<ellipse cx="0" cy="0" rx="7.2" ry="5.2" transform="rotate(-20)" fill="{fill}"/>'
        f'<rect x="5.2" y="-27" width="2.8" height="27" rx="1.4" fill="{fill}"/>'
        f'<path d="M 8 -27 C 17 -24 20 -15 14 -6 C 16 -14 13 -19 8 -20 Z" fill="{fill}"/>'
        f"</g></g>"
    )


def note_double(x: float, y: float, s: float, fill: str, cls: str = "", style: str = "") -> str:
    """A beamed pair of eighth notes."""
    return (
        f'<g transform="translate({x} {y}) scale({s})"><g class="{cls}" style="{style}">'
        f'<ellipse cx="0" cy="0" rx="7.2" ry="5.2" transform="rotate(-20)" fill="{fill}"/>'
        f'<ellipse cx="24" cy="-4" rx="7.2" ry="5.2" transform="rotate(-20 24 -4)" fill="{fill}"/>'
        f'<rect x="5.2" y="-29" width="2.8" height="29" rx="1.4" fill="{fill}"/>'
        f'<rect x="29.2" y="-33" width="2.8" height="29" rx="1.4" fill="{fill}"/>'
        f'<path d="M 5 -29 L 32 -33 L 32 -25 L 5 -21 Z" fill="{fill}"/>'
        f"</g></g>"
    )


def hairpins(x: float, y: float, s: float = 1.0, rotate: float = -18, yellow: str = "#F5C84C",
             stroke: str = "#C99A3D") -> str:
    """Yui's signature pair of yellow hair clips."""
    return (
        f'<g transform="translate({x} {y}) rotate({rotate}) scale({s})">'
        f'<rect x="-16" y="-7" width="32" height="6" rx="3" fill="{yellow}" stroke="{stroke}" stroke-width="1.4"/>'
        f'<rect x="-12" y="2" width="28" height="6" rx="3" fill="{yellow}" stroke="{stroke}" stroke-width="1.4"/>'
        f"</g>"
    )


def heart(x: float, y: float, s: float, fill: str, opacity: float = 1.0) -> str:
    return (
        f'<path transform="translate({x} {y}) scale({s})" '
        f'd="M 0 6 C -8 -1 -8 -8 -3.4 -8 C -1 -8 0 -6 0 -4.4 C 0 -6 1 -8 3.4 -8 C 8 -8 8 -1 0 6 Z" '
        f'fill="{fill}" opacity="{opacity}"/>'
    )


def cupcake(x: float, y: float, s: float, c: dict[str, str]) -> str:
    """A tiny strawberry cupcake on a plate, origin at plate centre."""
    return (
        f'<g transform="translate({x} {y}) scale({s})">'
        f'<ellipse cx="0" cy="24" rx="30" ry="6" fill="{c["cream"]}" stroke="{c["line"]}" stroke-width="1.6"/>'
        # wrapper
        f'<path d="M -18 2 L -13 22 Q 0 27 13 22 L 18 2 Z" fill="#F4CD82" stroke="{c["brown2"]}" stroke-width="1.8" stroke-linejoin="round"/>'
        + "".join(
            f'<line x1="{x0}" y1="6" x2="{x0 * 0.78:.1f}" y2="21" stroke="#D9A94E" stroke-width="1.3" opacity=".75"/>'
            for x0 in (-11, -5.5, 0, 5.5, 11)
        )
        # frosting swirl
        + f'<path d="M -21 3 C -24 -9 -12 -10 -10 -17 C -8 -25 8 -25 10 -17 C 12 -10 24 -9 21 3 Q 0 10 -21 3 Z" fill="#FFF7E8" stroke="{c["brown2"]}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M -13 -1 C -5 -8 5 2 13 -4" fill="none" stroke="{c["pink"]}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M -8 -12 C -2 -17 4 -11 8 -14" fill="none" stroke="{c["pink"]}" stroke-width="2.2" stroke-linecap="round"/>'
        # cherry
        f'<path d="M 0 -27 Q 2 -33 7 -33" fill="none" stroke="{c["matcha_dark"]}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-24" r="4.6" fill="#E86A6A"/>'
        f'<circle cx="-1.4" cy="-25.4" r="1.2" fill="#FFD9DC" opacity=".8"/>'
        f"</g>"
    )


def guitar(c: dict[str, str], uid: str) -> str:
    """Stylised cherry-sunburst Les Paul, upright in local coords.

    Local origin = body centre, neck extends towards -y. Caller places/rotates.
    """
    return f"""
  <g id="guitar-{uid}">
    <!-- neck -->
    <rect x="-9.5" y="-152" width="19" height="112" rx="3" fill="#6B4226"/>
    <rect x="-7" y="-152" width="14" height="112" rx="2" fill="#4E2E1B"/>
    {''.join(f'<rect x="-7" y="{-142 + i * 10}" width="14" height="1.6" fill="#D9B98C" opacity=".55"/>' for i in range(10))}
    <!-- headstock -->
    <path d="M -13 -186 Q -14 -193 -7 -193 L 7 -193 Q 14 -193 13 -186 L 11 -150 L -11 -150 Z" fill="#3E2617"/>
    <rect x="-11" y="-154" width="22" height="5" rx="2" fill="#FFF3DC"/>
    {''.join(f'<circle cx="-18" cy="{-182 + i * 12}" r="4" fill="{c["yellow"]}" stroke="#8B6A2E" stroke-width="1.2"/>' for i in range(3))}
    {''.join(f'<circle cx="18" cy="{-182 + i * 12}" r="4" fill="{c["yellow"]}" stroke="#8B6A2E" stroke-width="1.2"/>' for i in range(3))}
    <!-- body: two rounded bouts + cutaway horn -->
    <ellipse cx="0" cy="-22" rx="38" ry="34" fill="url(#gbody-{uid})"/>
    <ellipse cx="0" cy="32" rx="48" ry="43" fill="url(#gbody-{uid})"/>
    <path d="M 24 -46 C 42 -62 58 -50 50 -28 C 45 -16 38 -12 34 -20 Z" fill="url(#gbody-{uid})"/>
    <!-- binding -->
    <ellipse cx="0" cy="-22" rx="33" ry="29" fill="none" stroke="#FFE9B8" stroke-width="1.6" opacity=".75"/>
    <ellipse cx="0" cy="32" rx="43" ry="38" fill="none" stroke="#FFE9B8" stroke-width="1.6" opacity=".75"/>
    <!-- pickguard -->
    <path d="M 6 4 C 24 -2 40 10 38 28 C 34 42 18 47 6 40 Z" fill="#FFF3DC" opacity=".95"/>
    <!-- pickups -->
    <rect x="-17" y="-12" width="34" height="13" rx="4.5" fill="#2E211B"/>
    <rect x="-17" y="16" width="34" height="13" rx="4.5" fill="#2E211B"/>
    <circle cx="-9" cy="-5.5" r="1.7" fill="#F5C84C"/><circle cx="9" cy="-5.5" r="1.7" fill="#F5C84C"/>
    <circle cx="-9" cy="22.5" r="1.7" fill="#F5C84C"/><circle cx="9" cy="22.5" r="1.7" fill="#F5C84C"/>
    <!-- bridge + tailpiece -->
    <rect x="-19" y="42" width="38" height="7" rx="2.5" fill="#D9B98C" stroke="#8B6A2E" stroke-width="1.2"/>
    <rect x="-14" y="53" width="28" height="6" rx="2.5" fill="#D9B98C" stroke="#8B6A2E" stroke-width="1.2"/>
    <!-- knobs -->
    <circle cx="27" cy="48" r="4.2" fill="{c["yellow"]}" stroke="#8B6A2E" stroke-width="1.2"/>
    <circle cx="36" cy="38" r="4.2" fill="{c["yellow"]}" stroke="#8B6A2E" stroke-width="1.2"/>
    <circle cx="24" cy="59" r="4.2" fill="{c["yellow"]}" stroke="#8B6A2E" stroke-width="1.2"/>
    <!-- strings -->
    {''.join(f'<line x1="{-7 + i * 2.8:.1f}" y1="54" x2="{-7 + i * 2.8:.1f}" y2="-152" stroke="#FFF7E6" stroke-width="0.9" opacity=".7"/>' for i in range(6))}
  </g>
"""


def guitar_defs(c: dict[str, str], uid: str) -> str:
    return f"""
    <linearGradient id="gbody-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c["guitar2"]}"/>
      <stop offset=".45" stop-color="{c["guitar1"]}"/>
      <stop offset="1" stop-color="{c["guitar3"]}"/>
    </linearGradient>
  """


def drop_shadow(uid: str, c: dict[str, str], dy: int = 6, blur: int = 10) -> str:
    return (
        f'<filter id="shadow-{uid}" x="-10%" y="-20%" width="120%" height="150%">'
        f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{blur}" flood-color="{c["shadow"]}" '
        f'flood-opacity="{c["shadow_opacity"]}"/></filter>'
    )
