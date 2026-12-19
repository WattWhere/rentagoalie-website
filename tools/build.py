#!/usr/bin/env python3
"""Builds the Rent-A-Goalie static website.

Usage: python3 build.py <content_dir> <site_dir>

content_dir holds home.html, support.html, delete-account.html and the two
legal drafts exported from Claude Docs as Markdown (terms-draft.md,
privacy-draft.md). Only the part from "## Terms of Use" / "## Privacy Policy"
onwards is published; the draft notes above it are left out.
"""
import hashlib
import re
import sys
from pathlib import Path

import markdown

SITE = "https://rentagoalie.co.uk"
# While the legal text is still a draft, show a banner on those pages.
LEGAL_DRAFT = False
# Placeholders still open in the legal text. Put the real value here once known.
PENDING = {
    r"\[REGISTERED OFFICE ADDRESS\]": "(address to be added before launch)",
    r"\[ICO NUMBER\]": "(registration in progress)",
}

HEAD = """<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{site}{path}">
<meta property="og:image" content="{site}/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A1220">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/chakra-petch-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={cssv}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="wrap">
<a class="brand" href="/"><img src="/assets/shield.jpg" alt="" width="64" height="43"><span>Rent-A-<b>Goalie</b></span></a>
<nav class="nav" aria-label="Main">
<a class="hide-sm" href="/#how">How it works</a>
<a class="hide-sm" href="/#teams">Teams</a>
<a class="hide-sm" href="/#goalies">Goalies</a>
<a class="hide-sm" href="/#locker">Locker room</a>
<a class="hide-sm" href="/#partners">Partners</a>
<a class="btn btn-primary" href="/launch/">Launch news</a>
</nav>
</div>
</header>
<main id="main">
"""

FOOT = """</main>
<footer class="site-footer">
<div class="wrap">
<div>
<strong>RENTAGOALIE LTD</strong>
<p>Registered in England and Wales, company no. 17643083</p>
<p>&copy; 2026 Rent-A-Goalie. When the net is empty, light the lamp!</p>
</div>
<nav aria-label="Footer">
<a href="/privacy/">Privacy</a>
<a href="/terms/">Terms</a>
<a href="/support/">Support</a>
<a href="/delete-account/">Delete your account</a>
<a href="https://www.instagram.com/app.rentagoalie/">Instagram</a>
</nav>
</div>
</footer>
</body>
</html>
"""

DRAFT_BANNER = """<div class="notice"><p><strong>Draft.</strong> This document is being finalised before the app launches and may change.</p></div>
"""


def page(title, desc, path, body):
    return HEAD.format(title=title, desc=desc, site=SITE, path=path, cssv=CSSV) + body + FOOT


def legal(md_text, start_heading, title):
    """Publish only the policy itself, with headings lifted one level."""
    idx = md_text.find(start_heading)
    if idx < 0:
        sys.exit(f"'{start_heading}' not found")
    text = md_text[idx + len(start_heading):]
    # ### n. Heading -> ## n. Heading
    text = re.sub(r"^### ", "## ", text, flags=re.M)
    # absolute links to our own site -> relative
    text = text.replace("https://rentagoalie.co.uk/privacy", "/privacy/")
    text = text.replace("https://rentagoalie.co.uk/terms", "/terms/")
    for k, v in PENDING.items():
        text = text.replace(k, v)
    html = markdown.markdown(text, extensions=["tables", "sane_lists"])
    # email addresses -> mailto links
    html = re.sub(r'(?<![\w@/:"])(support@rentagoalie\.co\.uk)', r'<a href="mailto:\1">\1</a>', html)
    body = '<section class="doc"><div class="wrap">\n'
    body += f"<p class=\"eyebrow\">Rent-A-Goalie</p>\n<h1>{title}</h1>\n"
    if LEGAL_DRAFT:
        body += DRAFT_BANNER
    body += html + "\n</div></section>\n"
    return body


# Launch list: Google Form that stores answers in a Sheet in the project Google account.
# Fill these in from the form's "Get pre-filled link" (entry ids) and its formResponse URL.
LAUNCH_FORM = {
    "{{FORM_ACTION}}": "https://docs.google.com/forms/d/e/1FAIpQLSc4dy46e5m-FHZ1Vzw5SZMPZWJSQCy9vh9b-hz18klA6T8lrQ/formResponse",
    "{{FORM_EMAIL}}": "entry.2057317053",
    "{{FORM_ROLE}}": "entry.1988163946",
    "{{FORM_CONSENT}}": "entry.1841849369",
    "{{FORM_NEWS}}": "entry.191280479",
}


def launch_page(text):
    for k, v in LAUNCH_FORM.items():
        text = text.replace(k, v)
    return text


def main():
    global CSSV
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    CSSV = hashlib.sha1((out / "assets/styles.css").read_bytes()).hexdigest()[:8]
    pages = {
        "index.html": ("Rent-A-Goalie | Find a stand-in hockey goalie, fast",
                       "Rent-A-Goalie connects UK recreational ice and inline hockey teams with available goalies. Free for teams and goalies. Coming soon to iPhone and Android.",
                       "/", (src / "home.html").read_text()),
        "support/index.html": ("Support | Rent-A-Goalie",
                               "Get help with the Rent-A-Goalie app: contact, common questions, reporting and safety.",
                               "/support/", (src / "support.html").read_text()),
        "launch/index.html": ("Join the launch list | Rent-A-Goalie",
                              "Leave your email and we'll tell you once when the Rent-A-Goalie app launches.",
                              "/launch/", launch_page((src / "launch.html").read_text())),
        "delete-account/index.html": ("Delete your account | Rent-A-Goalie",
                                      "How to delete your Rent-A-Goalie account and what happens to your data.",
                                      "/delete-account/", (src / "delete-account.html").read_text()),
        "terms/index.html": ("Terms of Use | Rent-A-Goalie",
                             "The terms for using the Rent-A-Goalie app and website.",
                             "/terms/", legal((src / "terms-draft.md").read_text(), "## Terms of Use", "Terms of Use")),
        "privacy/index.html": ("Privacy Policy | Rent-A-Goalie",
                               "How Rent-A-Goalie collects, uses and protects your personal data.",
                               "/privacy/", legal((src / "privacy-draft.md").read_text(), "## Privacy Policy", "Privacy Policy")),
        "404.html": ("Page not found | Rent-A-Goalie", "Page not found.", "/404.html",
                     '<section class="doc"><div class="wrap"><p class="eyebrow">404</p><h1>Empty net</h1>'
                     '<p>We couldn\'t find that page.</p><p><a class="btn btn-primary" href="/">Back to home</a></p></div></section>\n'),
    }
    for rel, (title, desc, path, body) in pages.items():
        f = out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(page(title, desc, path, body))
        print("wrote", f)
    (out / "CNAME").write_text("rentagoalie.co.uk\n")
    (out / ".nojekyll").write_text("")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    urls = ["/", "/launch/", "/support/", "/delete-account/", "/terms/", "/privacy/"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (out / "sitemap.xml").write_text(sm)


if __name__ == "__main__":
    main()
