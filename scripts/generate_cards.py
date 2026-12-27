#!/usr/bin/env python3
"""Generate the compact live cards for Yaronluo's profile README.

Outputs (light + dark):
  assets/dashboard-{light,dark}.svg  member card + all stats + weekly equalizer
  assets/projects-{light,dark}.svg   one compact card listing the three tracks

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
    avatar_data_uri,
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

PROJECTS = [
    {
        "num": "01",
        "title": "客厅里的演唱会",
        "repo": "BILI-For-Android-TV",
        "desc": "非官方哔哩哔哩 Android TV 客户端 · 公开 APK 发布",
        "tag": "Android TV",
        "tag_w": 80,
        "color": "yellow",
    },
    {
        "num": "02",
        "title": "后台的调音台",
        "repo": "dsh-plugin-git-workbench",
        "desc": "DSH 社区 Git 工作台 · 分支 / Diff / 提交 / 工作树",
        "tag": "JavaScript",
        "tag_w": 78,
        "color": "pink",
    },
    {
        "num": "03",
        "title": "幕间休息",
        "repo": "Bgmori",
        "desc": "原生 Bangumi 客户端 · SwiftUI · Liquid Glass",
        "tag": "Swift",
        "tag_w": 50,
        "color": "matcha",
    },
]

MEMBER_FIELDS = [
    ("所属", 45, "樱丘女子高中 · 轻音部（GitHub 分校）", "yellow"),
    ("担当", 45, "吉他手 &amp; 主唱 · Agent 开发 / Java 全栈", "pink"),
    ("理念", 45, "所有项目都是兴趣开发", "matcha"),
    ("口头禅", 57, "“先吃块蛋糕再 debug 吧～”", "yellow"),
    ("常用乐器", 68, "Java · Spring Boot · LLM Agent · Python", "pink"),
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

    last_day = max(days) if days else today
    cursor = today if today in days else last_day
    if days.get(cursor, 0) == 0:
        cursor -= dt.timedelta(days=1)
    current = 0
    while days.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)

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


BASE_CSS = """
.title-cn{font-family:'ZCOOL KuaiLe','M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.round{font-family:'M PLUS Rounded 1c','Noto Sans SC',sans-serif;}
.body{font-family:'Noto Sans SC','M PLUS Rounded 1c',sans-serif;}
@media (prefers-reduced-motion: reduce){*{animation:none !important}}
"""


# ---------------------------------------------------------------------------
# dashboard: member card + all stats + weekly equalizer in ONE card
# ---------------------------------------------------------------------------

def build_dashboard(theme: str, d: dict) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 700),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 500),
        ("Noto Sans SC", 700),
    ]
    defs = f"<style>{font_css(fonts)}{BASE_CSS}</style>\n{bg_def(theme, c)}"

    # member fields (middle column)
    field_svg = []
    label_ys = [116, 168, 220, 272, 324]
    for (label, lw, value, ck), ly in zip(MEMBER_FIELDS, label_ys):
        x = 280
        field_svg.append(
            f'  <rect x="{x}" y="{ly - 15}" width="{lw}" height="21" rx="10.5" fill="{c[ck + "_bg"]}" stroke="{c[ck + "_border"]}" stroke-width="1.2"/>'
            f'<text x="{x + lw / 2:.1f}" y="{ly}" text-anchor="middle" class="body" font-weight="700" font-size="11.5" fill="{c[ck + "_text"]}">{label}</text>'
            f'<text x="{x}" y="{ly + 24}" class="body" font-weight="500" font-size="14.5" fill="{c["brown2"]}">{value}</text>'
        )

    # data panel metrics
    metrics = [
        (722, 174, "公开仓库", d["public_repos"], "yellow"),
        (872, 174, "累计 Star", d["stars"], "pink"),
        (722, 230, "年度贡献", d["total_contributions"], "yellow"),
        (872, 230, "关注者", d["followers"], "matcha"),
    ]
    metric_svg = []
    for cx, ny, label, value, ck in metrics:
        accent = c[ck + "_text"]
        metric_svg.append(
            f'  <text x="{cx}" y="{ny}" text-anchor="middle" class="round" font-weight="800" font-size="30" fill="{accent}">{fmt(value)}</text>'
            f'<text x="{cx}" y="{ny + 18}" text-anchor="middle" class="body" font-weight="500" font-size="11.5" fill="{c["muted"]}">{label}</text>'
        )

    # mini weekly equalizer
    weekly = d["weekly"]
    n = max(len(weekly), 1)
    x0, x1 = 650, 942
    step = (x1 - x0) / n
    baseline = 330
    chart_h = 42
    max_v = max(weekly) if weekly else 1
    bars = []
    for i, v in enumerate(weekly):
        bw = min(4.0, step * 0.72)
        bx = x0 + i * step + (step - bw) / 2
        if v <= 0:
            bars.append(
                f'<rect x="{bx:.2f}" y="{baseline - 2.5:.2f}" width="{bw:.2f}" height="2.5" rx="{bw / 2:.2f}" fill="{c["dot0"]}"/>'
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
        h = max(3.5, ratio * chart_h)
        y = baseline - h
        delay = 0.015 * i
        bars.append(
            f'<rect x="{bx:.2f}" y="{baseline}" width="{bw:.2f}" height="0" rx="{bw / 2:.2f}" fill="{color}">'
            f'<animate attributeName="height" from="0" to="{h:.2f}" dur="0.45s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
            f'<animate attributeName="y" from="{baseline}" to="{y:.2f}" dur="0.45s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
            f"</rect>"
        )

    body = f"""
  {card_bg(theme, c, 380, 28)}
  <circle cx="934" cy="372" r="104" fill="{c['pink_soft']}" opacity=".24"/>

  <!-- title bar -->
  <circle cx="56" cy="46" r="17" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.6"/>
  {note_single(53, 51, 0.7, c['yellow_dark'])}
  <text x="86" y="55" class="title-cn" font-size="25" fill="{c['brown']}">轻音部员档案</text>
  <text x="898" y="54" text-anchor="end" class="round" font-weight="700" font-size="12.5" letter-spacing="1.8" fill="{c['muted']}">MEMBER CARD · No. 001</text>
  <rect x="916" y="27" width="40" height="40" rx="11" fill="{c['pink_bg']}" stroke="{c['pink_border']}" stroke-width="1.8"/>
  <text x="936" y="54" text-anchor="middle" class="title-cn" font-size="21" fill="{c['pink_text']}">茶</text>
  <line x1="40" y1="80" x2="960" y2="80" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".9"/>

  <!-- left: avatar + name -->
  <circle cx="142" cy="190" r="87" fill="none" stroke="{c['pink']}" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round" opacity=".6"/>
  <circle cx="142" cy="190" r="80" fill="{c['cream']}" stroke="{c['yellow']}" stroke-width="3"/>
  <image href="{avatar_data_uri()}" x="70" y="118" width="144" height="144" preserveAspectRatio="xMidYMid slice" clip-path="url(#dash-avatar-{theme})"/>
  <circle cx="212" cy="120" r="20" fill="{c['card']}" stroke="{c['yellow_border']}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>
  <text x="142" y="312" text-anchor="middle" class="round" font-weight="800" font-size="28" fill="{c['brown']}">Yaron Luo</text>
  <text x="142" y="336" text-anchor="middle" class="body" font-weight="500" font-size="13" fill="{c['muted']}">@Yaronluo · 平泽唯推し</text>
  {heart(228, 331, 0.85, c['pink'], .9)}

  <!-- middle: member fields -->
{chr(10).join(field_svg)}

  <!-- right: all live data -->
  <rect x="630" y="98" width="332" height="248" rx="20" fill="{c['card']}" stroke="{c['border']}" stroke-width="1.8"/>
  <text x="650" y="130" class="title-cn" font-size="19" fill="{c['brown']}">演出数据</text>
  <text x="942" y="128" text-anchor="end" class="body" font-weight="500" font-size="10" letter-spacing=".4" fill="{c['muted']}">LIVE DATA · 更新于 {d['updated']}</text>
  {chr(10).join(metric_svg)}
  <text x="796" y="267" text-anchor="middle" class="body" font-weight="500" font-size="10.5" fill="{c['muted']}">当前连续 <tspan class="round" font-weight="800" font-size="12.5" fill="{c['brown']}">{d['current_streak']}</tspan> 天 · 最长 <tspan class="round" font-weight="800" font-size="12.5" fill="{c['brown']}">{d['longest_streak']}</tspan> 天 · 峰值一周 <tspan class="round" font-weight="800" font-size="12.5" fill="{c['brown']}">{d['peak_week']}</tspan> 次</text>
  <text x="650" y="283" class="body" font-weight="500" font-size="9.5" fill="{c['muted2']}">最近一年 · 每周贡献</text>
  <line x1="648" y1="330" x2="944" y2="330" stroke="{c['line']}" stroke-width="1.5" opacity=".7"/>
  {chr(10).join(bars)}
"""
    # avatar clip path
    defs = f"{defs}\n  <clipPath id=\"dash-avatar-{theme}\"><circle cx=\"142\" cy=\"190\" r=\"72\"/></clipPath>"
    return svg_doc(1000, 380, defs, body, "轻音部员档案与演出数据：Yaron Luo")


# ---------------------------------------------------------------------------
# projects: one compact card with three tracks
# ---------------------------------------------------------------------------

def build_projects(theme: str, d: dict) -> str:
    c = theme_colors(theme)
    fonts = [
        ("ZCOOL KuaiLe", 400),
        ("M PLUS Rounded 1c", 700),
        ("M PLUS Rounded 1c", 800),
        ("Noto Sans SC", 400),
        ("Noto Sans SC", 700),
    ]
    defs = f"<style>{font_css(fonts)}{BASE_CSS}</style>\n{bg_def(theme, c)}"
    rows = []
    for p, cy in zip(d["projects"], [98, 140, 182]):
        ck = p["color"]
        accent = c[ck + "_text"]
        tag_w = p["tag_w"]
        tag_x = 836 - tag_w
        title = html.escape(p["title"])
        repo = html.escape(p["repo"])
        desc = html.escape(p["desc"])
        tag = html.escape(p["tag"])
        rows.append(
            f"""
  <circle cx="68" cy="{cy}" r="16" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="1.6"/>
  <text x="68" y="{cy + 4.5}" text-anchor="middle" class="round" font-weight="800" font-size="13" fill="{accent}">{p['num']}</text>
  <text x="96" y="{cy - 2}" class="title-cn" font-size="18.5" fill="{c['brown']}">{title}<tspan dx="10" class="round" font-weight="700" font-size="11.5" fill="{accent}">{repo}</tspan></text>
  <text x="96" y="{cy + 14}" class="body" font-weight="400" font-size="11.5" fill="{c['muted']}">{desc}</text>
  <rect x="{tag_x}" y="{cy - 11}" width="{tag_w}" height="22" rx="11" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="1.2"/>
  <text x="{tag_x + tag_w / 2:.1f}" y="{cy + 3.8}" text-anchor="middle" class="body" font-weight="700" font-size="10.5" fill="{accent}">{tag}</text>
  <path d="{star5_path(858, cy, 7.5, 3.3)}" fill="{c['yellow_dark']}"/>
  <text x="870" y="{cy + 5}" class="round" font-weight="800" font-size="15" fill="{c['brown']}">{fmt(p['stars'])}</text>
  <circle cx="936" cy="{cy}" r="16" fill="{c[ck + '_bg']}" stroke="{c[ck + '_border']}" stroke-width="1.6"/>
  <path d="M 929 {cy} H 942 M 936.5 {cy - 5.5} L 942 {cy} L 936.5 {cy + 5.5}" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
"""
        )
    body = f"""
  {card_bg(theme, c, 212, 26)}
  <circle cx="56" cy="44" r="16" fill="{c['yellow_bg']}" stroke="{c['yellow_border']}" stroke-width="1.6"/>
  {note_single(53, 49, 0.65, c['yellow_dark'])}
  <text x="84" y="52" class="title-cn" font-size="24" fill="{c['brown']}">演奏曲目</text>
  <text x="940" y="50" text-anchor="end" class="title-cn" font-size="13.5" fill="{c['muted']}">所有项目都是兴趣开发，一首一首认真弹好。</text>
  <line x1="40" y1="68" x2="960" y2="68" stroke="{c['line']}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".9"/>
{''.join(rows)}
"""
    return svg_doc(1000, 212, defs, body, "演奏曲目：BILI-For-Android-TV、dsh-plugin-git-workbench、Bgmori")


def main() -> None:
    d = fetch_data()
    print(
        f"data: repos={d['public_repos']} stars={d['stars']} followers={d['followers']} "
        f"contrib={d['total_contributions']} current={d['current_streak']} longest={d['longest_streak']} "
        f"peak={d['peak_week']} updated={d['updated']}"
    )
    for theme in ("light", "dark"):
        (ASSETS / f"dashboard-{theme}.svg").write_text(build_dashboard(theme, d), encoding="utf-8")
        (ASSETS / f"projects-{theme}.svg").write_text(build_projects(theme, d), encoding="utf-8")
    for name in ("dashboard-light.svg", "dashboard-dark.svg", "projects-light.svg", "projects-dark.svg"):
        f = ASSETS / name
        print(f"wrote {f.relative_to(ROOT)} ({f.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
