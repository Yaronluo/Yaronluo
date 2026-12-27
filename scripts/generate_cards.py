#!/usr/bin/env python3
"""Generate the live GitHub cards for Yaronluo's profile README.

Outputs (light + dark for each):
  assets/stats-{light,dark}.svg    演出数据
  assets/rhythm-{light,dark}.svg   练习记录（streak + 每周贡献均衡器）
  assets/project-01..03-{light,dark}.svg  演奏曲目（点击卡片进入仓库）

Uses only the Python standard library. Requires GITHUB_TOKEN (or GH_TOKEN)
for the GraphQL contribution calendar. GitHub Actions provides it.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))

from svg_common import (  # noqa: E402
    font_css,
    heart,
    note_single,
    star4,
    theme_colors,
)

LOGIN = "Yaronluo"
API = "https://api.github.com"
TZ = dt.timezone(dt.timedelta(hours=8))  # Asia/Shanghai (no DST)

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Static presentation data for the three "tracks" (live star counts are fetched).
PROJECTS = [
    {
        "num": "01",
        "title": "客厅里的演唱会",
        "repo": "BILI-For-Android-TV",
        "desc": "非官方哔哩哔哩 Android TV 客户端 · 公开 APK 发布",
        "tag": "Android TV",
        "tag_w": 92,
        "color": "yellow",
    },
    {
        "num": "02",
        "title": "后台的调音台",
        "repo": "dsh-plugin-git-workbench",
        "desc": "DSH 社区 Git 工作台 · 分支 / Diff / 提交 / 工作树",
        "tag": "JavaScript",
        "tag_w": 88,
        "color": "pink",
    },
    {
        "num": "03",
        "title": "幕间休息",
        "repo": "Bgmori",
        "desc": "原生 Bangumi 客户端 · SwiftUI · Liquid Glass",
        "tag": "Swift",
        "tag_w": 62,
        "color": "matcha",
    },
]


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------

def http_json(url: str, *, data: dict | None = None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Yaronluo-profile-cards",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_contributions() -> dict:
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN (or GH_TOKEN) is required to query the contribution calendar")
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays { date contributionCount }
            }
          }
        }
      }
    }
    """
    res = http_json(f"{API}/graphql", data={"query": query, "variables": {"login": LOGIN}})
    if res.get("errors"):
        raise SystemExit("GraphQL error: " + json.dumps(res["errors"], ensure_ascii=False))
    return res["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def fetch_data() -> dict:
    user = http_json(f"{API}/users/{LOGIN}")
    repos = http_json(f"{API}/users/{LOGIN}/repos?per_page=100&type=owner&sort=updated")
    calendar = fetch_contributions()

    today = dt.datetime.now(TZ).date()
    days: dict[dt.date, int] = {}
    weeks: list[list[dt.date]] = []
    for week in calendar["weeks"]:
        w = []
        for d in week["contributionDays"]:
            day = dt.date.fromisoformat(d["date"])
            if day <= today:
                days[day] = int(d["contributionCount"])
                w.append(day)
        if w:
            weeks.append(w)

    # current streak (today, or yesterday if today has no contribution yet)
    last_day = max(days) if days else today
    cursor = today if today in days else last_day
    if days.get(cursor, 0) == 0:
        cursor -= dt.timedelta(days=1)
    current = 0
    while days.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)

    # longest streak
    longest = 0
    run = 0
    prev = None
    for day in sorted(days):
        if days[day] > 0 and (prev is None or day == prev + dt.timedelta(days=1)):
            run += 1
        elif days[day] > 0:
            run = 1
        else:
            run = 0
        longest = max(longest, run)
        prev = day

    weekly = [sum(days.get(day, 0) for day in w) for w in weeks]

    stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
    repo_map = {r["name"]: r for r in repos}
    for p in PROJECTS:
        r = repo_map.get(p["repo"])
        if r is None:
            try:
                r = http_json(f"{API}/repos/{LOGIN}/{p['repo']}")
            except Exception:
                r = {}
        p["stars"] = int(r.get("stargazers_count", 0)) if r else 0

    return {
        "public_repos": int(user.get("public_repos", 0)),
        "followers": int(user.get("followers", 0)),
        "stars": stars,
        "total_contributions": int(calendar.get("totalContributions", sum(days.values()))),
        "current_streak": current,
        "longest_streak": longest,
        "weekly": weekly,
        "week_starts": [w[0] for w in weeks],
        "peak_week": max(weekly) if weekly else 0,
        "updated": dt.datetime.now(TZ).strftime("%Y-%m-%d"),
        "projects": PROJECTS,
    }


# ---------------------------------------------------------------------------
# svg helpers
# ---------------------------------------------------------------------------

def svg_doc(width: int, height: int, defs: str, body: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{label}">\n'
        f"<defs>\n{defs}\n</defs>\n{body}\n</svg>\n"
    )


def card_bg(theme: str, c: dict, height: int, radius: int = 26) -> str:
    return (
        f'<rect x="0" y="0" width="1000" height="{height}" rx="{radius}" fill="url(#bg-{theme})"/>\n'
        f'<rect x="1" y="1" width="998" height="{height - 2}" rx="{radius - 1}" fill="none" stroke="{c["border"]}" stroke-width="2"/>'
    )


def bg_def(theme: str, c: dict) -> str:
    return (
        f'<linearGradient id="bg-{theme}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{c["bg1"]}"/><stop offset="1" stop-color="{c["bg2"]}"/>'
        f"</linearGradient>"
    )


def star5_path(cx: float, cy: float, r_out: float, r_in: float) -> str:
    import math

    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.2f} {cy + r * math.sin(ang):.2f}")
    return "M " + " L ".join(pts) + " Z"


def fmt(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------------------
# stats card
# ---------------------------------------------------------------------------

def build_stats(theme: str, d: dict) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 400),
        ("Noto Sans SC", 500),
        ("Noto Sans SC", 700),
    ]
    css = (
        font_css(fonts)
        + """
.title-cn{font-family:'ZCOOL KuaiLe','M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.round{font-family:'M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.body{font-family:'Noto Sans SC','M PLUS Rounded 1c',sans-serif;}
"""
    )
    defs = f"<style>{css}</style>\n{bg_def(theme, c)}"
    metrics = [
        ("公开仓库", d["public_repos"], "repo", "yellow"),
        ("累计 Star", d["stars"], "star", "pink"),
        ("关注者", d["followers"], "heart", "matcha"),
        ("年度贡献", d["total_contributions"], "note", "yellow"),
    ]
    centers = [155, 385, 615, 845]
    seps = [270, 500, 730]
    parts = []
    for (label, value, icon, ck), cx in zip(metrics, centers):
        accent = c[ck + "_text"]
        if icon == "repo":
            glyph = (
                f'<rect x="-9" y="-8" width="18" height="16" rx="3" fill="none" stroke="{accent}" stroke-width="2.2"/>'
                f'<path d="M -4 -8 V 8" fill="none" stroke="{accent}" stroke-width="2.2"/>'
                f'<line x1="-4" y1="-3" x2="5" y2="-3" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>'
                f'<line x1="-4" y1="2" x2="5" y2="2" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>'
            )
        elif icon == "star":
            glyph = f'<path d="{star5_path(0, 0.5, 9.5, 4.2)}" fill="{accent}"/>'
        elif icon == "heart":
            glyph = heart(0, 2, 1.35, accent)
        else:
            glyph = note_single(0, 6, 0.62, accent)
        parts.append(
            f'  <circle cx="{cx}" cy="106" r="17" fill="{c[ck + "_bg"]}" stroke="{c[ck + "_border"]}" stroke-width="1.6"/>'
            f'<g transform="translate({cx} 106)">{glyph}</g>'
            f'<text x="{cx}" y="155" text-anchor="middle" class="round" font-weight="800" font-size="38" fill="{accent}">{fmt(value)}</text>'
            f'<text x="{cx}" y="179" text-anchor="middle" class="body" font-weight="500" font-size="13.5" fill="{c["muted"]}">{label}</text>'
        )
    sep_svg = "".join(
        f'<line x1="{x}" y1="96" x2="{x}" y2="178" stroke="{c["line"]}" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round" opacity=".8"/>'
        for x in seps
    )
    # bottom band: languages
    langs = [
        ("Kotlin", 64, "yellow"),
        ("Swift", 58, "pink"),
        ("JavaScript", 88, "matcha"),
        ("Python", 64, "yellow"),
    ]
    px = 128
    lang_svg = []
    for name, w, ck in langs:
        lang_svg.append(
            f'<rect x="{px}" y="200" width="{w}" height="24" rx="12" fill="{c[ck + "_bg"]}" stroke="{c[ck + "_border"]}" stroke-width="1.2"/>'
            f'<text x="{px + w / 2:.1f}" y="216.5" text-anchor="middle" class="body" font-weight="700" font-size="11.5" fill="{c[ck + "_text"]}">{name}</text>'
        )
        px += w + 8
    body = f"""
  {card_bg(theme, c, 236)}
  <circle cx="60" cy="45" r="15" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.6"/>
  {note_single(57, 50, 0.62, c['yellow_dark'])}
  <text x="88" y="54" class="title-cn" font-size="26" fill="{c['brown']}">演出数据</text>
  <text x="940" y="52" text-anchor="end" class="body" font-weight="500" font-size="11.5" letter-spacing="1.2" fill="{c['muted']}">LIVE DATA · 更新于 {d['updated']}</text>
  <line x1="40" y1="76" x2="960" y2="76" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".9"/>
  {chr(10).join(parts)}
  {sep_svg}
  <text x="64" y="216.5" class="body" font-weight="700" font-size="12" fill="{c['muted']}">常用乐器</text>
  {chr(10).join(lang_svg)}
  <text x="940" y="216.5" text-anchor="end" class="body" font-weight="400" font-size="12" fill="{c['muted2']}">愿每一次提交，都像一段认真练习的旋律。</text>
"""
    return svg_doc(1000, 236, defs, body, "演出数据：公开仓库、累计 Star、关注者、年度贡献")


# ---------------------------------------------------------------------------
# rhythm card (streaks + weekly equalizer)
# ---------------------------------------------------------------------------

def build_rhythm(theme: str, d: dict) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 500),
    ]
    css = (
        font_css(fonts)
        + """
.title-cn{font-family:'ZCOOL KuaiLe','M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.round{font-family:'M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.body{font-family:'Noto Sans SC','M PLUS Rounded 1c',sans-serif;}
@media (prefers-reduced-motion: reduce){*{animation:none !important}}
"""
    )
    defs = f"<style>{css}</style>\n{bg_def(theme, c)}"

    weekly = d["weekly"]
    week_starts = d["week_starts"]
    n = max(len(weekly), 1)
    x0, x1 = 334, 938
    step = (x1 - x0) / n
    baseline = 248
    chart_h = 128
    max_v = max(weekly) if weekly else 1
    bars = []
    for i, v in enumerate(weekly):
        bw = min(8.2, step * 0.68)
        bx = x0 + i * step + (step - bw) / 2
        cx = bx + bw / 2
        if v <= 0:
            h, y = 4.0, baseline - 4.0
            bars.append(
                f'<rect x="{bx:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{h:.2f}" rx="{bw / 2:.2f}" fill="{c["dot0"]}"/>'
            )
            continue
        ratio = v / max_v if max_v else 0
        if ratio <= 0.25:
            color = c["yellow_soft"]
        elif ratio <= 0.5:
            color = c["yellow"]
        elif ratio <= 0.75:
            color = c["pink"]
        else:
            color = c["rose"]
        h = max(6.0, ratio * chart_h)
        y = baseline - h
        delay = 0.03 * i
        bars.append(
            f'<rect x="{bx:.2f}" y="{baseline}" width="{bw:.2f}" height="0" rx="{bw / 2:.2f}" fill="{color}">'
            f'<animate attributeName="height" from="0" to="{h:.2f}" dur="0.7s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
            f'<animate attributeName="y" from="{baseline}" to="{y:.2f}" dur="0.7s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
            f"</rect>"
        )

    # month labels at the first week of each month
    labels = []
    last_month = None
    month_marks = []
    for i, ws in enumerate(week_starts):
        if ws.month != last_month:
            month_marks.append((i, ws.month))
            last_month = ws.month
    # drop the leading partial month when it repeats at the end (e.g. Dec ... Dec)
    if len(month_marks) > 1 and month_marks[0][1] == month_marks[-1][1]:
        month_marks = month_marks[1:]
    for i, month in month_marks:
        cx = x0 + i * step + step / 2
        labels.append(
            f'<text x="{cx:.1f}" y="272" text-anchor="middle" class="round" font-weight="700" font-size="10.5" fill="{c["muted2"]}">{MONTHS[month - 1]}</text>'
        )

    grid = (
        f'<line x1="330" y1="248" x2="942" y2="248" stroke="{c["line"]}" stroke-width="2" opacity=".85"/>'
        f'<line x1="330" y1="184" x2="942" y2="184" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="2 7" stroke-linecap="round" opacity=".55"/>'
        f'<line x1="330" y1="120" x2="942" y2="120" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="2 7" stroke-linecap="round" opacity=".55"/>'
    )

    body = f"""
  {card_bg(theme, c, 332)}
  <circle cx="60" cy="45" r="15" fill="{c['pink_bg']}" stroke="{c['pink_border']}" stroke-width="1.6"/>
  {note_single(57, 50, 0.62, c['pink_dark'])}
  <text x="88" y="54" class="title-cn" font-size="26" fill="{c['brown']}">练习记录</text>
  <text x="940" y="52" text-anchor="end" class="body" font-weight="500" font-size="12.5" fill="{c['muted']}">最近一年 · 每周贡献</text>
  <line x1="40" y1="76" x2="960" y2="76" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".9"/>

  <!-- left: streaks -->
  <text x="64" y="112" class="body" font-weight="500" font-size="13" fill="{c['muted']}">当前连续</text>
  <text x="64" y="158" class="round" font-weight="800" font-size="42" fill="{c['brown']}">{d['current_streak']}<tspan dx="6" class="body" font-weight="500" font-size="14" fill="{c['muted']}">天</tspan></text>
  <line x1="64" y1="176" x2="286" y2="176" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round" opacity=".8"/>
  <text x="64" y="202" class="body" font-weight="500" font-size="13" fill="{c['muted']}">最长连续</text>
  <text x="286" y="202" text-anchor="end" class="round" font-weight="800" font-size="17" fill="{c['brown']}">{d['longest_streak']}<tspan dx="4" class="body" font-weight="500" font-size="12" fill="{c['muted']}">天</tspan></text>
  <text x="64" y="232" class="body" font-weight="500" font-size="13" fill="{c['muted']}">年度贡献</text>
  <text x="286" y="232" text-anchor="end" class="round" font-weight="800" font-size="17" fill="{c['brown']}">{fmt(d['total_contributions'])}<tspan dx="4" class="body" font-weight="500" font-size="12" fill="{c['muted']}">次</tspan></text>
  <text x="64" y="262" class="body" font-weight="500" font-size="13" fill="{c['muted']}">峰值一周</text>
  <text x="286" y="262" text-anchor="end" class="round" font-weight="800" font-size="17" fill="{c['brown']}">{d['peak_week']}<tspan dx="4" class="body" font-weight="500" font-size="12" fill="{c['muted']}">次</tspan></text>

  <!-- right: weekly equalizer -->
  {grid}
  {chr(10).join(bars)}
  {chr(10).join(labels)}

  <text x="500" y="310" text-anchor="middle" class="title-cn" font-size="15" fill="{c['muted2']}">把日子过成一首歌，把提交弹成一段旋律 ♪</text>
"""
    return svg_doc(1000, 332, defs, body, "练习记录：连续贡献天数与最近一年每周贡献")


# ---------------------------------------------------------------------------
# project track cards
# ---------------------------------------------------------------------------

def build_project(theme: str, p: dict) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 700),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 400),
        ("Noto Sans SC", 700),
    ]
    css = (
        font_css(fonts)
        + """
.title-cn{font-family:'ZCOOL KuaiLe','M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.round{font-family:'M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.body{font-family:'Noto Sans SC','M PLUS Rounded 1c',sans-serif;}
"""
    )
    defs = f"<style>{css}</style>\n{bg_def(theme, c)}"
    ck = p["color"]
    accent = c[ck + "_text"]
    tag = html.escape(p["tag"])
    desc = html.escape(p["desc"])
    repo = html.escape(p["repo"])
    title = html.escape(p["title"])
    tag_w = p["tag_w"]
    tag_x = 832 - tag_w
    body = f"""
  {card_bg(theme, c, 108, 24)}
  <circle cx="72" cy="54" r="35" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="2"/>
  <circle cx="72" cy="54" r="27" fill="none" stroke="{accent}" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round" opacity=".55"/>
  <text x="72" y="61" text-anchor="middle" class="round" font-weight="800" font-size="20" fill="{accent}">{p['num']}</text>
  <text x="126" y="47" class="title-cn" font-size="25" fill="{c['brown']}">{title}</text>
  <text x="126" y="73" class="round" font-weight="700" font-size="12.5" fill="{accent}">{repo}<tspan dx="8" class="body" font-weight="400" fill="{c['muted']}">· {desc}</tspan></text>
  <rect x="{tag_x}" y="42" width="{tag_w}" height="24" rx="12" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="1.2"/>
  <text x="{tag_x + tag_w / 2:.1f}" y="58.5" text-anchor="middle" class="body" font-weight="700" font-size="11.5" fill="{accent}">{tag}</text>
  <path d="{star5_path(857, 54, 8.5, 3.8)}" fill="{c['yellow_dark']}"/>
  <text x="871" y="60.5" class="round" font-weight="800" font-size="18" fill="{c['brown']}">{fmt(p['stars'])}</text>
  <circle cx="934" cy="54" r="19" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="1.8"/>
  <path d="M 926 54 H 941 M 935.5 48.5 L 941 54 L 935.5 59.5" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
"""
    return svg_doc(1000, 108, defs, body, f"{p['num']} {p['title']} · {p['repo']}")


def main() -> None:
    d = fetch_data()
    print(
        f"data: repos={d['public_repos']} stars={d['stars']} followers={d['followers']} "
        f"contrib={d['total_contributions']} current={d['current_streak']} longest={d['longest_streak']} "
        f"weeks={len(d['weekly'])} peak={d['peak_week']} updated={d['updated']}"
    )
    for theme in ("light", "dark"):
        (ASSETS / f"stats-{theme}.svg").write_text(build_stats(theme, d), encoding="utf-8")
        (ASSETS / f"rhythm-{theme}.svg").write_text(build_rhythm(theme, d), encoding="utf-8")
        for p in d["projects"]:
            (ASSETS / f"project-{p['num']}-{theme}.svg").write_text(build_project(theme, p), encoding="utf-8")
    for f in sorted(ASSETS.glob("*.svg")):
        print(f"wrote {f.relative_to(ROOT)} ({f.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
