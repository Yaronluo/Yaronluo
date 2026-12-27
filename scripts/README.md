# Profile assets toolkit

Everything on the profile is self-contained: fonts are subsetted and embedded
into each SVG as base64, so the README never relies on external image/font
hosting (only raw.githubusercontent.com for the files in this repo).

- `generate_cards.py` — fetches live data from the GitHub API and regenerates
  `assets/stats-*.svg`, `assets/rhythm-*.svg` and `assets/project-0*.svg`.
  Runs daily via `.github/workflows/profile-cards.yml`. Standard library only;
  needs `GITHUB_TOKEN` for the contribution calendar.
- `build_static.py` — builds the hand-designed pieces (`banner`, `typing`,
  `profile-card`, `divider`, `section-projects`, `footer`). Needs `fonttools`
  for text-width measurements:
  `python -m venv .venv && .venv/bin/pip install fonttools brotli && .venv/bin/python scripts/build_static.py`
- `fetch_fonts.py` — re-downloads the per-glyph Google Fonts subsets when new
  characters are added to the SVGs.
- `fonts/` — WOFF2 subsets of ZCOOL KuaiLe, M PLUS Rounded 1c and Noto Sans SC
  (all SIL Open Font License 1.1). See `fonts/OFL-NOTICE.md`.
- `avatar-240.png` — resized copy of the GitHub avatar, embedded in the member
  card.

Theme: 放学后茶会 · 平泽唯 (K-On!) — cream / caramel / Yui yellow / blush pink.
