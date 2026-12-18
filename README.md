# Rent-A-Goalie website (rentagoalie.co.uk)

- The repo root is the published site (GitHub Pages, main branch, root).
- `tools/build.py` regenerates the pages from `tools/content/` (home, support, delete-account HTML and the Terms / Privacy drafts exported from Claude Docs as Markdown):
  `pip install markdown && cd tools && python3 build.py content ..`
- Fonts are self-hosted (no Google requests), no cookies, no analytics.
- Legal pages show a "Draft" banner until LEGAL_DRAFT is set to False in build.py.
