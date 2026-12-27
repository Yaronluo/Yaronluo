#!/usr/bin/env python3
"""Fetch tiny per-glyph WOFF2 subsets from Google Fonts for the profile SVGs.

Run locally once. The resulting files in scripts/fonts/ are committed and
embedded (base64) into every generated SVG, so the README never depends on
external font hosting at view time.
"""
from __future__ import annotations

import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "fonts"
OUT.mkdir(exist_ok=True)

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

ALL_TEXT = "".join(
    [
        # banner
        "放課後ティータイム轻音部员档案Yaron Luo放学后茶会，开始泡茶了♪",
        "Guitar & Code · 平泽唯推し · Android / Swift / JavaScript",
        # profile card
        "MEMBER CARD No. 001 茶 @Yaronluo 所属 担当 喜欢 常用乐器 口头禅 最近在练",
        "樱丘女子高中 · 轻音部（GitHub 分校）吉他手 & 主唱 · 全栈开发甜点、红茶、吉他与新项目",
        "Kotlin · Swift · JavaScript · Python “先吃块蛋糕再 debug 吧～” Bgmori · Doki · Luma-TV",
        # typing
        "放学后茶会，来一杯茶吗？Guitar & Vocal · 吉他手兼主唱私、軽音部に入ります！",
        "Don't say \"lazy\"! 今天也要元气满满！▌",
        # stats
        "演出数据 LIVE DATA 更新于 2026-12-28 公开仓库 累计 Star 关注者 年度贡献 个 次",
        "愿每一次提交，都像一段认真练习的旋律。",
        # rhythm
        "练习记录 最近一年 · 每周贡献 当前连续 天 最长连续 Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec 峰值",
        "把日子过成一首歌，把提交弹成一段旋律 ♪",
        # projects
        "演奏曲目 把喜欢的事，一首一首认真弹好。 TRACK 客厅里的演唱会 后台的调音台 幕间休息",
        "BILI-For-Android-TV dsh-plugin-git-workbench Bgmori",
        "非官方哔哩哔哩 Android TV 客户端 · 公开 APK 发布",
        "DSH 社区 Git 工作台 · 分支 / Diff / 提交 / 工作树",
        "原生 Bangumi 客户端 · SwiftUI · Liquid Glass",
        "Android TV JavaScript Swift 查看仓库",
        # footer / tech identity
        "放学后茶会，明天见！ Have a nice tea time ♪",
        "理念 Agent 开发 · Java 全栈 所有项目都是兴趣开发，一首一首认真弹好。",
        "Java · Spring Boot · LLM Agent · Python",
        # full latin + digits + punctuation for dynamic values
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
        ".,:;!?+-/()[]'\"“”～·★♪♫▌—…&%#@_=<>",
    ]
)
# unique, stable order, no whitespace/control chars
CHARS = "".join(dict.fromkeys(c for c in ALL_TEXT if c.strip()))

FONTS = {
    "zcool-kuaile.woff2": ("ZCOOL KuaiLe", "400"),
    "mplus-700.woff2": ("M PLUS Rounded 1c", "700"),
    "mplus-800.woff2": ("M PLUS Rounded 1c", "800"),
    "noto-400.woff2": ("Noto Sans SC", "400"),
    "noto-500.woff2": ("Noto Sans SC", "500"),
    "noto-700.woff2": ("Noto Sans SC", "700"),
}


def fetch_css(family: str, weight: str, text: str) -> str:
    params = urllib.parse.urlencode({"family": f"{family}:wght@{weight}", "text": text})
    url = f"https://fonts.googleapis.com/css2?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8")


def main() -> None:
    print(f"{len(CHARS)} unique characters requested")
    for filename, (family, weight) in FONTS.items():
        css = fetch_css(family, weight, CHARS)
        urls = re.findall(r"url\((https://[^)]+)\)", css)
        if len(urls) != 1:
            print(f"!! {family} {weight}: expected 1 font url, got {len(urls)}")
            print(css[:400])
            sys.exit(1)
        req = urllib.request.Request(urls[0], headers={"User-Agent": UA})
        data = urllib.request.urlopen(req, timeout=40).read()
        (OUT / filename).write_bytes(data)
        print(f"{filename:24s} {len(data):6d} bytes  {family} {weight}")


if __name__ == "__main__":
    main()
