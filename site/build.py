#!/usr/bin/env python3
"""Static multilingual site generator for the YouTube Home Blocker landing page.

Reads one JSON of strings per locale from site/i18n/<code>.json and renders a
themed static page to docs/ (English at root, others under docs/<slug>/).
Also writes docs/sitemap.xml with all locale URLs.

Run:  python3 site/build.py
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "site", "i18n")
DOCS = os.path.join(ROOT, "docs")

SITE = "https://rogulia.github.io/block-youtube-home-chrome-extension/"
BASE = "/block-youtube-home-chrome-extension/"
STORE_URL = "https://chromewebstore.google.com/detail/youtube-home-blocker-%E2%80%94-re/iicjmmpbljanedonobppjkndnhjdflgp"
GITHUB_URL = "https://github.com/rogulia/block-youtube-home-chrome-extension"
AUTHOR_URL = "https://iurii.rogulia.fi/projects/block-youtube-home"

# Brand name shown in the header — identical across all locales.
BRAND = "YouTube Home Blocker"

# Localized SEO guide pages live in site/seo/<code>.json. Loaded at build time
# into SEO_DATA (code -> list of page dicts) for the locales that have a file.
SEO_DIR = os.path.join(ROOT, "site", "seo")
SEO_DATA = {}


def seo_url(code, page_slug):
    if code == "en":
        return f"{SITE}{page_slug}/"
    return f"{SITE}{slug(code)}/{page_slug}/"


def build_guide_links(code):
    """Footer links to the localized guides, shown on every locale that has them."""
    pages = SEO_DATA.get(code)
    if not pages:
        return ""
    inner = "&nbsp;·&nbsp;".join(
        f'<a href="{seo_url(code, pg["slug"])}">{et(pg["crumb"])}</a>' for pg in pages
    )
    return f'        <span class="guides">{inner}</span>'

# (chrome_code, native_name, dir).  Order = display order in the switcher.
LOCALES = [
    ("en", "English", "ltr"),
    ("am", "አማርኛ", "ltr"),
    ("ar", "العربية", "rtl"),
    ("bg", "Български", "ltr"),
    ("bn", "বাংলা", "ltr"),
    ("ca", "Català", "ltr"),
    ("cs", "Čeština", "ltr"),
    ("da", "Dansk", "ltr"),
    ("de", "Deutsch", "ltr"),
    ("el", "Ελληνικά", "ltr"),
    ("en_AU", "English (AU)", "ltr"),
    ("en_GB", "English (UK)", "ltr"),
    ("en_US", "English (US)", "ltr"),
    ("es", "Español", "ltr"),
    ("es_419", "Español (LatAm)", "ltr"),
    ("et", "Eesti", "ltr"),
    ("fa", "فارسی", "rtl"),
    ("fi", "Suomi", "ltr"),
    ("fil", "Filipino", "ltr"),
    ("fr", "Français", "ltr"),
    ("gu", "ગુજરાતી", "ltr"),
    ("he", "עברית", "rtl"),
    ("hi", "हिन्दी", "ltr"),
    ("hr", "Hrvatski", "ltr"),
    ("hu", "Magyar", "ltr"),
    ("id", "Bahasa Indonesia", "ltr"),
    ("it", "Italiano", "ltr"),
    ("ja", "日本語", "ltr"),
    ("kn", "ಕನ್ನಡ", "ltr"),
    ("ko", "한국어", "ltr"),
    ("lt", "Lietuvių", "ltr"),
    ("lv", "Latviešu", "ltr"),
    ("ml", "മലയാളം", "ltr"),
    ("mr", "मराठी", "ltr"),
    ("ms", "Bahasa Melayu", "ltr"),
    ("nl", "Nederlands", "ltr"),
    ("no", "Norsk", "ltr"),
    ("pl", "Polski", "ltr"),
    ("pt_BR", "Português (BR)", "ltr"),
    ("pt_PT", "Português (PT)", "ltr"),
    ("ro", "Română", "ltr"),
    ("ru", "Русский", "ltr"),
    ("sk", "Slovenčina", "ltr"),
    ("sl", "Slovenščina", "ltr"),
    ("sr", "Српски", "ltr"),
    ("sv", "Svenska", "ltr"),
    ("sw", "Kiswahili", "ltr"),
    ("ta", "தமிழ்", "ltr"),
    ("te", "తెలుగు", "ltr"),
    ("th", "ไทย", "ltr"),
    ("tr", "Türkçe", "ltr"),
    ("uk", "Українська", "ltr"),
    ("vi", "Tiếng Việt", "ltr"),
    ("zh_CN", "简体中文", "ltr"),
    ("zh_TW", "繁體中文", "ltr"),
]


def hreflang(code):
    parts = code.split("_")
    if len(parts) == 1:
        return parts[0]
    return f"{parts[0]}-{parts[1]}"


def slug(code):
    return hreflang(code).lower()


def et(s):
    """Escape for text nodes."""
    return html.escape(str(s), quote=False)


def ea(s):
    """Escape for attribute values."""
    return html.escape(str(s), quote=True)


def lang_attr(code):
    return hreflang(code)


def page_url(code):
    return SITE if code == "en" else f"{SITE}{slug(code)}/"


CSS = """
    :root {
      --bg: #eaf3ec;
      --paper: #ffffff;
      --ink: #213029;
      --muted: #617468;
      --line: #dbeadf;
      --green: #54a468;
      --green-deep: #3a8250;
      --green-soft: #e2f1e6;
      --mint: #d3ebd9;
      --sun: #f0bd58;
      --disp: "Bricolage Grotesque", system-ui, sans-serif;
      --sans: "Hanken Grotesk", system-ui, sans-serif;
      --wrap: 1140px;
      --r: 22px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }
    body {
      font-family: var(--sans);
      background: var(--bg);
      color: var(--ink);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }
    .wrap { max-width: var(--wrap); margin: 0 auto; padding: 0 28px; }
    a { color: inherit; text-decoration: none; }
    ::selection { background: var(--mint); }
    h1, h2, h3 { font-family: var(--disp); letter-spacing: -0.02em; line-height: 1.05; }
    code {
      font-family: var(--disp);
      font-weight: 600;
      color: var(--green-deep);
      background: var(--green-soft);
      padding: 1px 7px;
      border-radius: 6px;
      font-size: 0.92em;
    }
    .sr-only {
      position: absolute;
      width: 1px; height: 1px;
      padding: 0; margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      border: 0;
    }

    body::before {
      content: "";
      position: fixed;
      inset: 0;
      z-index: -1;
      pointer-events: none;
      background:
        radial-gradient(700px 500px at 90% -5%, #d6ecdb 0, transparent 60%),
        radial-gradient(600px 480px at 5% 90%, #e0f0e4 0, transparent 60%);
    }

    /* ---- nav ---- */
    nav { position: sticky; top: 16px; z-index: 50; margin-top: 16px; }
    nav .bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      background: rgba(255, 255, 255, 0.8);
      backdrop-filter: blur(12px);
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 9px 9px 9px 22px;
      box-shadow: 0 10px 30px -18px rgba(33, 48, 41, 0.4);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-family: var(--disp);
      font-weight: 700;
      font-size: 18px;
      color: var(--ink);
    }
    .brand img { width: 26px; height: 26px; display: block; }
    .nav-r { display: flex; align-items: center; gap: 12px; }
    .lang-switch { position: relative; font-size: 13.5px; font-weight: 600; }
    .lang-switch select {
      appearance: none;
      -webkit-appearance: none;
      font: inherit;
      color: var(--muted);
      background: #fff;
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 9px 30px 9px 15px;
      cursor: pointer;
      transition: border-color 0.2s;
    }
    .lang-switch select:hover { border-color: var(--green); }
    .lang-switch::after {
      content: "▾";
      position: absolute;
      right: 13px;
      top: 50%;
      transform: translateY(-50%);
      pointer-events: none;
      color: var(--muted);
      font-size: 11px;
    }
    .lang-code { display: none; }
    [dir="rtl"] .lang-switch select { padding: 9px 15px 9px 30px; }
    [dir="rtl"] .lang-switch::after { right: auto; left: 13px; }

    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-weight: 700;
      font-size: 14.5px;
      padding: 12px 22px;
      border-radius: 999px;
      background: var(--green);
      color: #fff;
      transition: 0.22s;
      box-shadow: 0 10px 24px -12px rgba(58, 130, 80, 0.8);
    }
    .btn:hover { background: var(--green-deep); transform: translateY(-2px); }
    .btn.big { padding: 16px 30px; font-size: 16px; }
    .btn.ghost { background: #fff; color: var(--ink); border: 1px solid var(--line); box-shadow: none; font-weight: 600; }
    .btn.ghost:hover { border-color: var(--green); color: var(--green-deep); transform: translateY(-2px); }

    /* ---- hero ---- */
    .hero { padding: 70px 0 40px; }
    .hero-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 50px; align-items: center; }
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #fff;
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 7px 15px;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--green-deep);
    }
    .pill .d { width: 7px; height: 7px; border-radius: 50%; background: var(--green); box-shadow: 0 0 0 4px var(--green-soft); }
    .hero h1 { font-size: clamp(38px, 5.6vw, 62px); font-weight: 700; margin: 22px 0 0; max-width: 15ch; }
    .hero h1 span { color: var(--green-deep); }
    .hero .lede { font-size: 18.5px; color: var(--muted); max-width: 48ch; margin: 22px 0 0; }
    .hero-cta { display: flex; gap: 12px; margin-top: 30px; flex-wrap: wrap; }
    .trust { display: flex; gap: 14px; margin-top: 36px; flex-wrap: wrap; }
    .trust .chip { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 14px 18px; flex: 1; min-width: 120px; }
    .trust .num { font-family: var(--disp); font-size: 26px; font-weight: 700; line-height: 1; }
    .trust .lab { font-size: 12.5px; color: var(--muted); margin-top: 5px; }

    /* ---- hero visual: floating cards ---- */
    .stage { position: relative; height: 440px; }
    .card {
      position: absolute;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: var(--r);
      box-shadow: 0 30px 60px -30px rgba(33, 48, 41, 0.5);
    }
    .card.feed { inset: 20px 90px 60px 0; padding: 16px; transform: rotate(-4deg); }
    .card.feed .cap { font-size: 11.5px; color: var(--muted); margin-bottom: 12px; display: flex; align-items: center; gap: 6px; }
    .card.feed .cap b { width: 8px; height: 8px; border-radius: 50%; background: #e2e8e4; box-shadow: 14px 0 0 #e2e8e4, 28px 0 0 #e2e8e4; }
    .thumb { display: grid; grid-template-columns: 56px 1fr; gap: 10px; margin-bottom: 12px; filter: grayscale(1); opacity: 0.6; }
    .thumb .t { height: 38px; border-radius: 8px; background: #e8eeea; }
    .thumb .l { display: flex; flex-direction: column; gap: 7px; justify-content: center; }
    .thumb .l i { height: 9px; border-radius: 5px; background: #eef3ef; display: block; }
    .card.today { right: 0; top: 70px; width: 290px; padding: 22px; transform: rotate(5deg); z-index: 3; animation: float 6s ease-in-out infinite; }
    @keyframes float { 0%, 100% { transform: rotate(5deg) translateY(0); } 50% { transform: rotate(5deg) translateY(-12px); } }
    .card.today .badge {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      background: var(--green-soft);
      color: var(--green-deep);
      font-weight: 700;
      font-size: 12px;
      padding: 5px 12px;
      border-radius: 999px;
      margin-bottom: 16px;
    }
    .card.today h4 { font-family: var(--disp); font-size: 20px; font-weight: 700; margin-bottom: 14px; }
    .task { display: flex; align-items: center; gap: 12px; padding: 10px 0; font-size: 14.5px; border-bottom: 1px solid var(--line); }
    .task:last-child { border-bottom: 0; }
    .check { width: 22px; height: 22px; border-radius: 8px; background: var(--green); display: grid; place-items: center; flex: none; }
    .check::after { content: ""; width: 9px; height: 5px; border-left: 2px solid #fff; border-bottom: 2px solid #fff; transform: rotate(-45deg); margin-top: -2px; }
    .sun {
      position: absolute;
      top: -6px;
      right: 14px;
      width: 56px;
      height: 56px;
      border-radius: 50%;
      background: radial-gradient(circle at 40% 35%, #f7d789, var(--sun));
      box-shadow: 0 0 40px 6px rgba(240, 189, 88, 0.4);
      z-index: 4;
    }
    .arrow { position: absolute; left: 150px; top: 150px; z-index: 2; color: var(--green); opacity: 0.55; }
    [dir="rtl"] .arrow { transform: scaleX(-1); }

    /* ---- reveal ---- */
    .reveal { opacity: 0; transform: translateY(24px); transition: 0.7s cubic-bezier(0.2, 0.7, 0.2, 1); }
    .reveal.in { opacity: 1; transform: none; }

    /* ---- sections ---- */
    section { padding: 66px 0; position: relative; }
    .head { text-align: center; max-width: 620px; margin: 0 auto; }
    .kicker { font-size: 12.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--green-deep); font-weight: 700; }
    .h2 { font-size: clamp(30px, 4.2vw, 44px); font-weight: 700; margin: 12px 0 0; }
    .sec-lede { font-size: 17px; color: var(--muted); margin: 14px auto 0; max-width: 56ch; }

    /* ---- demo: bare browser-window video; rounding + halo added at embed time ---- */
    .demo-wrap { max-width: 900px; margin: 40px auto 0; position: relative; }
    .demo-wrap::before {
      content: "";
      position: absolute;
      inset: -34px -22px;
      z-index: -1;
      border-radius: 44px;
      background: radial-gradient(58% 56% at 50% 46%, rgba(84, 164, 104, 0.22), transparent 72%);
      filter: blur(10px);
    }
    .demo-frame { border: 1px solid var(--line); border-radius: 18px; overflow: hidden; box-shadow: 0 44px 84px -44px rgba(33, 48, 41, 0.5); }
    .demo-frame iframe { width: 100%; aspect-ratio: 16 / 9; height: auto; display: block; border: 0; }

    /* ---- features ---- */
    .feat { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 44px; }
    .fc { background: var(--paper); border: 1px solid var(--line); border-radius: var(--r); padding: 26px; transition: 0.3s; }
    .fc:hover { transform: translateY(-4px); box-shadow: 0 24px 44px -28px rgba(33, 48, 41, 0.45); border-color: var(--mint); }
    .fc .ic {
      width: 50px;
      height: 50px;
      border-radius: 15px;
      background: linear-gradient(145deg, var(--green-soft), var(--mint));
      display: grid;
      place-items: center;
      font-size: 22px;
      color: var(--green-deep);
      margin-bottom: 16px;
    }
    .fc h3 { font-size: 19px; font-weight: 700; }
    .fc p { font-size: 14.5px; color: var(--muted); margin-top: 8px; }

    /* ---- how ---- */
    .steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 44px; }
    .st { background: linear-gradient(160deg, #fff, var(--green-soft)); border: 1px solid var(--line); border-radius: var(--r); padding: 28px; }
    .st .n {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      background: var(--green);
      color: #fff;
      font-family: var(--disp);
      font-weight: 700;
      display: grid;
      place-items: center;
      margin-bottom: 16px;
    }
    .st h3 { font-size: 20px; font-weight: 700; margin-bottom: 6px; }
    .st p { font-size: 15px; color: var(--muted); }
    .st .st-btn { margin-top: 18px; }

    /* ---- faq ---- */
    .faq { max-width: 760px; margin: 36px auto 0; }
    .q { background: #fff; border: 1px solid var(--line); border-radius: 16px; margin-bottom: 12px; padding: 4px 22px; transition: 0.25s; }
    .q[open] { border-color: var(--mint); box-shadow: 0 16px 34px -26px rgba(33, 48, 41, 0.45); }
    .q summary {
      list-style: none;
      display: flex;
      justify-content: space-between;
      gap: 18px;
      font-family: var(--disp);
      font-weight: 600;
      font-size: 18px;
      padding: 16px 0;
      cursor: pointer;
    }
    .q summary::-webkit-details-marker { display: none; }
    .q .pl { color: var(--green); flex: none; transition: 0.3s; font-family: var(--sans); }
    .q[open] .pl { transform: rotate(45deg); }
    .q p { font-size: 15.5px; color: var(--muted); padding: 0 0 18px; max-width: 66ch; }

    /* ---- final ---- */
    .final {
      background: linear-gradient(150deg, var(--green), var(--green-deep));
      border-radius: 30px;
      text-align: center;
      padding: 66px 30px;
      color: #fff;
      position: relative;
      overflow: hidden;
    }
    .final::before { content: ""; position: absolute; top: -40px; right: -20px; width: 180px; height: 180px; border-radius: 50%; background: rgba(255, 255, 255, 0.12); }
    .final::after { content: ""; position: absolute; bottom: -60px; left: -30px; width: 220px; height: 220px; border-radius: 50%; background: rgba(255, 255, 255, 0.08); }
    .final .in-c { position: relative; }
    .final .kicker { color: #c9ecd2; }
    .final h2 { color: #fff; margin: 12px 0 24px; font-size: clamp(30px, 4.4vw, 48px); }
    .final .btn { background: #fff; color: var(--green-deep); }
    .final .btn:hover { background: #f2fbf4; }

    /* ---- footer ---- */
    footer { padding: 40px 0; }
    footer .wrap { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px; font-size: 14px; color: var(--muted); }
    footer a { color: var(--green-deep); font-weight: 600; }

    @media (max-width: 900px) {
      .hero-grid, .feat, .steps { grid-template-columns: 1fr; }
      .stage { height: 400px; margin-top: 20px; }
      .card.today { right: auto; left: 40%; }
    }
    @media (max-width: 600px) {
      .hero { overflow-x: clip; }
      .hero-grid { grid-template-columns: minmax(0, 1fr); }
      .hero h1 { font-size: clamp(30px, 8.4vw, 38px); overflow-wrap: anywhere; }
      .card.today { left: auto; right: 0; width: min(290px, 78%); }
      nav .bar { flex-wrap: wrap; padding: 8px 8px 8px 16px; gap: 8px 10px; border-radius: 28px; }
      nav .wrap { padding: 0 16px; }
      .brand { font-size: 16px; white-space: nowrap; min-width: 0; margin-inline-end: auto; }
      .nav-r { display: contents; }
      .lang-switch { order: 2; }
      .lang-switch select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; padding: 0; }
      .lang-code { display: block; background: #fff; border: 1px solid var(--line); border-radius: 999px; padding: 8px 26px 8px 14px; color: var(--muted); font-size: 13px; letter-spacing: 0.02em; }
      [dir="rtl"] .lang-code { padding: 8px 14px 8px 26px; }
      nav .btn { order: 3; flex: 1 0 100%; justify-content: center; padding: 11px 14px; font-size: 14.5px; }
    }
    @media (max-width: 360px) {
      nav .bar { padding-left: 12px; }
      .brand { font-size: 14px; gap: 8px; }
      .lang-code { padding: 8px 22px 8px 10px; }
      [dir="rtl"] .lang-code { padding: 8px 10px 8px 22px; }
    }
    @media (prefers-reduced-motion: reduce) {
      * { animation: none !important; transition: none !important; }
      .reveal { opacity: 1; transform: none; }
    }

    /* ---- SEO article pages ---- */
    .article { max-width: 760px; margin: 0 auto; padding: 56px 0 8px; }
    .crumb { font-size: 13px; color: var(--muted); margin-bottom: 22px; }
    .crumb a { color: var(--green-deep); font-weight: 600; }
    .article h1 { font-size: clamp(32px, 5vw, 50px); font-weight: 700; margin: 10px 0 0; }
    .article .standfirst { font-size: 19px; color: var(--muted); margin-top: 18px; max-width: 62ch; }
    .article h2 { font-size: clamp(24px, 3.4vw, 32px); font-weight: 700; margin: 46px 0 0; }
    .article h3 { font-family: var(--disp); font-size: 20px; font-weight: 700; margin: 30px 0 0; }
    .article p { margin-top: 16px; max-width: 68ch; }
    .article ul { margin: 16px 0 0; padding-left: 4px; list-style: none; max-width: 68ch; }
    .article li { position: relative; padding-left: 30px; margin-top: 12px; }
    .article li::before {
      content: ""; position: absolute; left: 4px; top: 9px;
      width: 8px; height: 8px; border-radius: 50%; background: var(--green);
      box-shadow: 0 0 0 4px var(--green-soft);
    }
    .article a.inline { color: var(--green-deep); font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
    .cta-inline { margin: 34px 0 0; }
    .cmp { width: 100%; border-collapse: separate; border-spacing: 0; margin-top: 24px;
      background: #fff; border: 1px solid var(--line); border-radius: 16px; overflow: hidden; font-size: 15px; }
    .cmp th, .cmp td { text-align: left; padding: 15px 18px; border-bottom: 1px solid var(--line); vertical-align: top; }
    .cmp thead th { font-family: var(--disp); font-size: 14px; background: var(--green-soft); color: var(--green-deep); }
    .cmp tbody tr:last-child td { border-bottom: 0; }
    .cmp td:first-child { font-weight: 600; color: var(--ink); }
    .cmp-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    @media (max-width: 600px) { .article { padding-top: 36px; } }
"""


def build_faq_schema(items):
    entries = []
    for it in items:
        entries.append({
            "@type": "Question",
            "name": it["q"],
            "acceptedAnswer": {"@type": "Answer", "text": it["a"]},
        })
    obj = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entries}
    return json.dumps(obj, ensure_ascii=False, indent=2)


def build_app_schema(d, name):
    obj = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "YouTube Home Blocker — Redirect & Focus",
        "operatingSystem": "Chrome",
        "applicationCategory": "BrowserApplication",
        "description": d["meta"]["schemaDescription"],
        "url": SITE,
        "downloadUrl": STORE_URL,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": {"@type": "Person", "name": "Iurii Rogulia", "url": "https://iurii.rogulia.fi"},
    }
    return json.dumps(obj, ensure_ascii=False, indent=2)


def build_hreflang():
    tags = []
    for code, _, _ in LOCALES:
        tags.append(f'    <link rel="alternate" hreflang="{hreflang(code)}" href="{page_url(code)}" />')
    tags.append(f'    <link rel="alternate" hreflang="x-default" href="{SITE}" />')
    return "\n".join(tags)


def build_switcher(current):
    opts = []
    for code, native, _ in LOCALES:
        target = BASE if code == "en" else f"{BASE}{slug(code)}/"
        sel = " selected" if code == current else ""
        opts.append(f'<option value="{ea(target)}"{sel}>{et(native)}</option>')
    return "".join(opts)


def build_trust(items):
    return "\n        ".join(
        f'<div class="chip"><div class="num">{et(t["num"])}</div>'
        f'<div class="lab">{et(t["label"])}</div></div>'
        for t in items
    )


def build_tasks(tasks):
    return "\n        ".join(
        f'<div class="task"><span class="check"></span>{et(t)}</div>' for t in tasks
    )


def build_features(items):
    out = []
    for it in items:
        out.append(
            '<div class="fc">'
            f'<div class="ic">{et(it["icon"])}</div>'
            f'<h3>{et(it["title"])}</h3>'
            f'<p>{et(it["desc"])}</p>'
            "</div>"
        )
    return "\n        ".join(out)


def build_steps(steps, cta_label):
    out = []
    for i, s in enumerate(steps, 1):
        cta = ""
        if i == 1:
            cta = (
                f'<a class="btn st-btn" href="{STORE_URL}" '
                'data-umami-event="add-to-chrome" data-umami-event-placement="how">'
                f'{et(cta_label)}</a>'
            )
        out.append(
            '<div class="st">'
            f'<div class="n">{i}</div>'
            f'<h3>{et(s["title"])}</h3>'
            f'<p>{et(s["desc"])}</p>'
            f'{cta}'
            "</div>"
        )
    return "\n        ".join(out)


def build_faq_items(items):
    out = []
    for i, it in enumerate(items):
        open_attr = " open" if i == 0 else ""
        out.append(
            f'<details class="q"{open_attr}>'
            f'<summary>{et(it["q"])}<span class="pl">+</span></summary>'
            f'<p>{et(it["a"])}</p>'
            "</details>"
        )
    return "\n        ".join(out)


def demo_lede_html(text):
    # wrap the literal token document_start in <code>
    token = "document_start"
    safe = et(text)
    return safe.replace(token, f"<code>{token}</code>")


REDIRECT_SCRIPT = """    <script>
      // Auto-detect browser language on first visit and redirect to the matching
      // locale. English stays at the root. A stored choice always wins.
      (function () {
        try {
          var base = "%BASE%";
          var slugs = %SLUGS%;
          var baseDefault = { pt: "pt-pt", zh: "zh-cn" };
          var stored = localStorage.getItem("yhb_lang");
          if (stored !== null) {
            if (stored && stored !== "en" && slugs[stored]) location.replace(base + stored + "/");
            return;
          }
          var langs = navigator.languages || [navigator.language || "en"];
          var pick = null;
          for (var i = 0; i < langs.length && !pick; i++) {
            var l = (langs[i] || "").toLowerCase();
            if (l === "en" || l.indexOf("en-") === 0) { pick = "en"; break; }
            if (slugs[l]) { pick = l; break; }
            var b = l.split("-")[0];
            if (b === "en") { pick = "en"; break; }
            if (slugs[b]) { pick = b; break; }
            if (baseDefault[b]) { pick = baseDefault[b]; break; }
          }
          if (pick && pick !== "en") location.replace(base + pick + "/");
        } catch (e) {}
      })();
    </script>
"""


def redirect_script():
    slugs = {}
    for code, _, _ in LOCALES:
        if code == "en":
            continue
        slugs[slug(code)] = 1
    return (
        REDIRECT_SCRIPT
        .replace("%BASE%", BASE)
        .replace("%SLUGS%", json.dumps(slugs, ensure_ascii=False))
    )


SWITCHER_SCRIPT = """    <script>
      (function () {
        var sel = document.getElementById("langSwitch");
        if (sel) {
          sel.addEventListener("change", function () {
            var v = this.value;
            var code = v.replace("%BASE%", "").replace(/\\/$/, "") || "en";
            try { localStorage.setItem("yhb_lang", code); } catch (e) {}
            location.href = v;
          });
        }
        var io = new IntersectionObserver(
          function (entries) {
            entries.forEach(function (e) {
              if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
            });
          },
          { threshold: 0.12 }
        );
        document.querySelectorAll(".reveal").forEach(function (el) { io.observe(el); });
      })();
    </script>
"""


def render(code, native, direction, d):
    is_root = code == "en"
    asset = BASE + "assets/"
    h1_plain = d["hero"]["h1_before"] + d["hero"]["h1_em"] + d["hero"]["h1_after"]
    tokens = {
        "__LANG__": lang_attr(code),
        "__DIR__": direction,
        "__TITLE__": et(h1_plain),
        "__DESC__": ea(d["meta"]["description"]),
        "__KEYWORDS__": ea(d["meta"]["keywords"]),
        "__CANONICAL__": page_url(code),
        "__OG_TITLE__": ea(d["meta"]["ogTitle"]),
        "__OG_DESC__": ea(d["meta"]["ogDescription"]),
        "__OG_URL__": page_url(code),
        "__OG_IMAGE__": SITE + "assets/og.png",
        "__TW_TITLE__": ea(d["meta"]["twitterTitle"]),
        "__TW_DESC__": ea(d["meta"]["twitterDescription"]),
        "__TW_IMAGE__": SITE + "assets/og.png",
        "__APP_SCHEMA__": build_app_schema(d, native),
        "__FAQ_SCHEMA__": build_faq_schema(d["faq"]["items"]),
        "__HREFLANG__": build_hreflang(),
        "__ASSET__": asset,
        "__BRAND__": et(BRAND),
        "__STORE_URL__": STORE_URL,
        "__GITHUB_URL__": GITHUB_URL,
        "__AUTHOR_URL__": AUTHOR_URL,
        "__REDIRECT__": redirect_script() if is_root else "",
        "__SWITCHER_LABEL__": ea(d["switcherLabel"]),
        "__SWITCHER__": build_switcher(code),
        "__LANG_CODE__": hreflang(code).upper(),
        "__NAV_CTA__": et(d["nav"]["cta"]),
        "__EYEBROW__": et(d["hero"]["eyebrow"]),
        "__H1__": et(d["hero"]["h1_before"]) + f'<span>{et(d["hero"]["h1_em"])}</span>' + et(d["hero"]["h1_after"]),
        "__LEDE__": et(d["hero"]["lede"]),
        "__CTA_PRIMARY__": et(d["hero"]["ctaPrimary"]),
        "__CTA_GHOST__": et(d["hero"]["ctaGhost"]),
        "__TRUST__": build_trust(d["hero"]["trust"]),
        "__BA_BEFORE__": et(d["ba"]["tagBefore"]),
        "__BA_CARD_TITLE__": et(d["ba"]["cardTitle"]),
        "__BA_TASKS__": build_tasks(d["ba"]["tasks"]),
        "__DEMO_KICKER__": et(d["demo"]["kicker"]),
        "__DEMO_H2__": et(d["demo"]["h2"]),
        "__DEMO_LEDE__": demo_lede_html(d["demo"]["lede"]),
        "__FEAT_KICKER__": et(d["features"]["kicker"]),
        "__FEAT_H2__": et(d["features"]["h2"]),
        "__FEATURES__": build_features(d["features"]["items"]),
        "__HOW_KICKER__": et(d["how"]["kicker"]),
        "__HOW_H2__": et(d["how"]["h2"]),
        "__STEPS__": build_steps(d["how"]["steps"], d["nav"]["cta"]),
        "__FAQ_KICKER__": et(d["faq"]["kicker"]),
        "__FAQ_H2__": et(d["faq"]["h2"]),
        "__FAQ_ITEMS__": build_faq_items(d["faq"]["items"]),
        "__FINAL_KICKER__": et(d["final"]["kicker"]),
        "__FINAL_H2__": et(d["final"]["h2"]),
        "__GUIDE_LINKS__": build_guide_links(code),
        "__FOOTER_TEXT__": et(d["footer"]["text"]),
        "__FOOTER_GH__": et(d["footer"]["github"]),
        "__FOOTER_AUTHOR__": et(d["footer"]["author"]),
        "__SWITCHER_SCRIPT__": SWITCHER_SCRIPT.replace("%BASE%", BASE),
    }
    out = TEMPLATE
    for k, v in tokens.items():
        out = out.replace(k, v)
    return out


TEMPLATE = """<!doctype html>
<html lang="__LANG__" dir="__DIR__">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="google-site-verification" content="yhsMbhcbZ4_gyhgKbppuz61jPkIS6gMPSIA2XnCSKiE" />
    <title>__TITLE__</title>
    <meta name="description" content="__DESC__" />
    <meta name="keywords" content="__KEYWORDS__" />
    <link rel="canonical" href="__CANONICAL__" />
    <meta name="theme-color" content="#eaf3ec" />
    <link rel="icon" type="image/png" href="__ASSET__icon-128.png" />

    <meta property="og:type" content="website" />
    <meta property="og:title" content="__OG_TITLE__" />
    <meta property="og:description" content="__OG_DESC__" />
    <meta property="og:url" content="__OG_URL__" />
    <meta property="og:image" content="__OG_IMAGE__" />

    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="__TW_TITLE__" />
    <meta name="twitter:description" content="__TW_DESC__" />
    <meta name="twitter:image" content="__TW_IMAGE__" />

__HREFLANG__

    <script type="application/ld+json">
__APP_SCHEMA__
    </script>
    <script type="application/ld+json">
__FAQ_SCHEMA__
    </script>

    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=Hanken+Grotesk:wght@400;500;600;700&display=swap"
      rel="stylesheet"
    />

    <style>__CSS__</style>

__REDIRECT__
    <script
      defer
      src="https://u.rogulia.fi/script.js"
      data-website-id="c847002d-fbd1-467f-a1e3-1a7f7a1476e3"
    ></script>
  </head>

  <body>
    <nav>
      <div class="wrap">
        <div class="bar">
          <a class="brand" href="__CANONICAL__">
            <img src="__ASSET__icon-128.png" alt="__BRAND__ icon" />__BRAND__
          </a>
          <div class="nav-r">
            <label class="lang-switch">
              <span class="sr-only">__SWITCHER_LABEL__</span>
              <span class="lang-code" aria-hidden="true">__LANG_CODE__</span>
              <select id="langSwitch" aria-label="__SWITCHER_LABEL__">__SWITCHER__</select>
            </label>
            <a class="btn" href="__STORE_URL__" data-umami-event="add-to-chrome" data-umami-event-placement="nav">__NAV_CTA__</a>
          </div>
        </div>
      </div>
    </nav>

    <header class="hero">
      <div class="wrap">
        <div class="hero-grid">
          <div class="reveal">
            <span class="pill"><span class="d"></span>__EYEBROW__</span>
            <h1>__H1__</h1>
            <p class="lede">__LEDE__</p>
            <div class="hero-cta">
              <a class="btn big" href="__STORE_URL__" data-umami-event="add-to-chrome" data-umami-event-placement="hero">__CTA_PRIMARY__</a>
              <a class="btn ghost big" href="__GITHUB_URL__" data-umami-event="view-source-github">__CTA_GHOST__</a>
            </div>
            <div class="trust">
              __TRUST__
            </div>
          </div>
          <div class="stage reveal" aria-hidden="true">
            <div class="card feed">
              <div class="cap"><b></b>__BA_BEFORE__</div>
              <div class="thumb"><div class="t"></div><div class="l"><i style="width: 85%"></i><i style="width: 55%"></i></div></div>
              <div class="thumb"><div class="t"></div><div class="l"><i style="width: 70%"></i><i style="width: 45%"></i></div></div>
              <div class="thumb" style="margin: 0"><div class="t"></div><div class="l"><i style="width: 80%"></i><i style="width: 50%"></i></div></div>
            </div>
            <svg class="arrow" width="120" height="90" viewBox="0 0 120 90" fill="none">
              <path d="M5 15C55 5 110 25 108 78" stroke="currentColor" stroke-width="3" stroke-dasharray="6 7" stroke-linecap="round" />
              <path d="M96 66l14 14 14-16" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" transform="rotate(30 108 78)" />
            </svg>
            <div class="card today">
              <div class="sun"></div>
              <span class="badge">✓ __BA_CARD_TITLE__</span>
              <h4>__BA_CARD_TITLE__</h4>
              __BA_TASKS__
            </div>
          </div>
        </div>
      </div>
    </header>

    <section id="demo">
      <div class="wrap">
        <div class="head reveal">
          <span class="kicker">__DEMO_KICKER__</span>
          <h2 class="h2">__DEMO_H2__</h2>
          <p class="sec-lede">__DEMO_LEDE__</p>
        </div>
        <div class="demo-wrap reveal">
          <div class="demo-frame">
            <iframe
              src="https://www.youtube-nocookie.com/embed/5tejN22QhXw?rel=0"
              title="__DEMO_H2__"
              loading="lazy"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
              referrerpolicy="strict-origin-when-cross-origin"
              allowfullscreen
            ></iframe>
          </div>
        </div>
      </div>
    </section>

    <section id="features">
      <div class="wrap">
        <div class="head reveal">
          <span class="kicker">__FEAT_KICKER__</span>
          <h2 class="h2">__FEAT_H2__</h2>
        </div>
        <div class="feat reveal">
          __FEATURES__
        </div>
      </div>
    </section>

    <section id="how">
      <div class="wrap">
        <div class="head reveal">
          <span class="kicker">__HOW_KICKER__</span>
          <h2 class="h2">__HOW_H2__</h2>
        </div>
        <div class="steps reveal">
          __STEPS__
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="wrap">
        <div class="head reveal">
          <span class="kicker">__FAQ_KICKER__</span>
          <h2 class="h2">__FAQ_H2__</h2>
        </div>
        <div class="faq reveal">
          __FAQ_ITEMS__
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="final reveal">
          <div class="in-c">
            <span class="kicker">__FINAL_KICKER__</span>
            <h2>__FINAL_H2__</h2>
            <a class="btn big" href="__STORE_URL__" data-umami-event="add-to-chrome" data-umami-event-placement="final-cta">__CTA_PRIMARY__</a>
          </div>
        </div>
      </div>
    </section>

    <footer>
      <div class="wrap">
        <span>__FOOTER_TEXT__</span>
__GUIDE_LINKS__
        <span>
          <a href="__GITHUB_URL__">__FOOTER_GH__</a>
          &nbsp;·&nbsp;
          <a href="__AUTHOR_URL__">__FOOTER_AUTHOR__</a>
        </span>
      </div>
    </footer>

__SWITCHER_SCRIPT__
  </body>
</html>
"""


SEO_TEMPLATE = """<!doctype html>
<html lang="__LANG__" dir="__DIR__">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>__TITLE__</title>
    <meta name="description" content="__DESC__" />
    <meta name="keywords" content="__KEYWORDS__" />
    <link rel="canonical" href="__CANONICAL__" />
    <meta name="robots" content="index, follow, max-image-preview:large" />
    <meta name="theme-color" content="#eaf3ec" />
    <link rel="icon" type="image/png" href="__ASSET__icon-128.png" />

    <meta property="og:type" content="article" />
    <meta property="og:title" content="__OG_TITLE__" />
    <meta property="og:description" content="__DESC__" />
    <meta property="og:url" content="__CANONICAL__" />
    <meta property="og:image" content="__OG_IMAGE__" />

    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="__OG_TITLE__" />
    <meta name="twitter:description" content="__DESC__" />
    <meta name="twitter:image" content="__OG_IMAGE__" />

__HREFLANG__

    <script type="application/ld+json">
__ARTICLE_SCHEMA__
    </script>
    <script type="application/ld+json">
__BREADCRUMB_SCHEMA__
    </script>
    <script type="application/ld+json">
__FAQ_SCHEMA__
    </script>

    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=Hanken+Grotesk:wght@400;500;600;700&display=swap"
      rel="stylesheet"
    />

    <style>__CSS__</style>

    <script
      defer
      src="https://u.rogulia.fi/script.js"
      data-website-id="c847002d-fbd1-467f-a1e3-1a7f7a1476e3"
    ></script>
  </head>

  <body>
    <nav>
      <div class="wrap">
        <div class="bar">
          <a class="brand" href="__HOME_URL__">
            <img src="__ASSET__icon-128.png" alt="__BRAND__ icon" />__BRAND__
          </a>
          <div class="nav-r">
            <a class="btn" href="__STORE_URL__" data-umami-event="add-to-chrome" data-umami-event-placement="nav">__NAV_CTA__</a>
          </div>
        </div>
      </div>
    </nav>

    <main>
      <div class="wrap">
        <article class="article">
          <p class="crumb"><a href="__HOME_URL__">__BRAND__</a> &nbsp;/&nbsp; __CRUMB__</p>
          <h1>__H1__</h1>
          <p class="standfirst">__STANDFIRST__</p>
__BODY__
        </article>
      </div>
    </main>

    <section id="faq">
      <div class="wrap">
        <div class="head">
          <span class="kicker">__FAQ_KICKER__</span>
          <h2 class="h2">__FAQ_H2__</h2>
        </div>
        <div class="faq">
          __FAQ_ITEMS__
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="final">
          <div class="in-c">
            <span class="kicker">__FINAL_KICKER__</span>
            <h2>__FINAL_H2__</h2>
            <a class="btn big" href="__STORE_URL__" data-umami-event="add-to-chrome" data-umami-event-placement="seo-final">__CTA_PRIMARY__</a>
          </div>
        </div>
      </div>
    </section>

    <footer>
      <div class="wrap">
        <span>__FOOTER_TEXT__</span>
__GUIDE_LINKS__
        <span>
          <a href="__GITHUB_URL__">__FOOTER_GH__</a>
          &nbsp;·&nbsp;
          <a href="__AUTHOR_URL__">__FOOTER_AUTHOR__</a>
        </span>
      </div>
    </footer>
  </body>
</html>
"""


def _seo_links(code):
    return {
        "{{HOME}}": page_url(code),
        "{{STORE}}": STORE_URL,
        "{{GUIDE_HOWTO}}": seo_url(code, "how-to-block-youtube-homepage"),
        "{{GUIDE_UNHOOK}}": seo_url(code, "unhook-alternative"),
    }


def _render_blocks(blocks, cta_label):
    out = []
    for b in blocks:
        t = b["t"]
        if t == "h2":
            out.append(f"          <h2>{et(b['text'])}</h2>")
        elif t == "h3":
            out.append(f"          <h3>{et(b['text'])}</h3>")
        elif t == "p":
            out.append(f"          <p>{b['html']}</p>")
        elif t == "ul":
            items = "".join(f"<li>{x}</li>" for x in b["items"])
            out.append(f"          <ul>{items}</ul>")
        elif t == "cta":
            out.append(
                '          <div class="cta-inline">'
                '<a class="btn big" href="{{STORE}}" '
                'data-umami-event="add-to-chrome" data-umami-event-placement="seo-inline">'
                f"{et(cta_label)}</a></div>"
            )
        elif t == "table":
            head = "".join(f"<th>{h}</th>" for h in b["head"])
            rows = ""
            for row in b["rows"]:
                rows += "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>"
            out.append(
                '          <div class="cmp-scroll"><table class="cmp">'
                f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody>"
                "</table></div>"
            )
    return "\n".join(out)


def build_article_schema(page, code):
    obj = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": page["h1"],
        "description": page["desc"],
        "image": SITE + "assets/og.png",
        "inLanguage": hreflang(code),
        "mainEntityOfPage": {"@type": "WebPage", "@id": seo_url(code, page["slug"])},
        "author": {"@type": "Person", "name": "Iurii Rogulia", "url": AUTHOR_URL},
        "publisher": {"@type": "Person", "name": "Iurii Rogulia", "url": AUTHOR_URL},
        "datePublished": "2026-07-03",
        "dateModified": "2026-07-03",
    }
    return json.dumps(obj, ensure_ascii=False, indent=2)


def build_breadcrumb_schema(page, code):
    obj = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "YouTube Home Blocker", "item": page_url(code)},
            {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": seo_url(code, page["slug"])},
        ],
    }
    return json.dumps(obj, ensure_ascii=False, indent=2)


def build_seo_hreflang(page_slug):
    tags = []
    for code, _, _ in LOCALES:
        pages = SEO_DATA.get(code)
        if pages and any(pg["slug"] == page_slug for pg in pages):
            tags.append(
                f'    <link rel="alternate" hreflang="{hreflang(code)}" href="{seo_url(code, page_slug)}" />'
            )
    tags.append(f'    <link rel="alternate" hreflang="x-default" href="{seo_url("en", page_slug)}" />')
    return "\n".join(tags)


def render_seo(code, direction, page, landing):
    cta_primary = landing["hero"]["ctaPrimary"]
    tokens = {
        "__LANG__": lang_attr(code),
        "__DIR__": direction,
        "__TITLE__": ea(page["title"]),
        "__DESC__": ea(page["desc"]),
        "__KEYWORDS__": ea(page["keywords"]),
        "__CANONICAL__": seo_url(code, page["slug"]),
        "__OG_TITLE__": ea(page["title"]),
        "__OG_IMAGE__": SITE + "assets/og.png",
        "__HREFLANG__": build_seo_hreflang(page["slug"]),
        "__ARTICLE_SCHEMA__": build_article_schema(page, code),
        "__BREADCRUMB_SCHEMA__": build_breadcrumb_schema(page, code),
        "__FAQ_SCHEMA__": build_faq_schema(page["faq"]),
        "__ASSET__": BASE + "assets/",
        "__BRAND__": et(BRAND),
        "__HOME_URL__": page_url(code),
        "__STORE_URL__": STORE_URL,
        "__GITHUB_URL__": GITHUB_URL,
        "__AUTHOR_URL__": AUTHOR_URL,
        "__NAV_CTA__": et(landing["nav"]["cta"]),
        "__GUIDE_LINKS__": build_guide_links(code),
        "__CRUMB__": et(page["crumb"]),
        "__H1__": et(page["h1"]),
        "__STANDFIRST__": et(page["standfirst"]),
        "__BODY__": _render_blocks(page["body"], cta_primary),
        "__FAQ_KICKER__": et(landing["faq"]["kicker"]),
        "__FAQ_H2__": et(page["faqH2"]),
        "__FAQ_ITEMS__": build_faq_items(page["faq"]),
        "__FINAL_KICKER__": et(page["finalKicker"]),
        "__FINAL_H2__": et(page["finalH2"]),
        "__CTA_PRIMARY__": et(cta_primary),
        "__FOOTER_TEXT__": et(landing["footer"]["text"]),
        "__FOOTER_GH__": et(landing["footer"]["github"]),
        "__FOOTER_AUTHOR__": et(landing["footer"]["author"]),
    }
    out = SEO_TEMPLATE
    for k, v in tokens.items():
        out = out.replace(k, v)
    for k, v in _seo_links(code).items():
        out = out.replace(k, v)
    return out.replace("__CSS__", CSS)


def load_seo():
    data = {}
    for code, _, _ in LOCALES:
        p = os.path.join(SEO_DIR, f"{code}.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                data[code] = json.load(fh)["pages"]
    return data


def build_sitemap():
    urls = []
    for code, _, _ in LOCALES:
        urls.append(
            "  <url>\n"
            f"    <loc>{page_url(code)}</loc>\n"
            "    <lastmod>2026-07-02</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n"
            f"    <priority>{'1.0' if code == 'en' else '0.8'}</priority>\n"
            "  </url>"
        )
    for code, _, _ in LOCALES:
        for page in SEO_DATA.get(code, []):
            urls.append(
                "  <url>\n"
                f"    <loc>{seo_url(code, page['slug'])}</loc>\n"
                "    <lastmod>2026-07-03</lastmod>\n"
                "    <changefreq>monthly</changefreq>\n"
                f"    <priority>{'0.7' if code == 'en' else '0.6'}</priority>\n"
                "  </url>"
            )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main():
    global SEO_DATA
    SEO_DATA = load_seo()

    built = 0
    seo = 0
    missing = []
    for code, native, direction in LOCALES:
        path = os.path.join(I18N, f"{code}.json")
        if not os.path.exists(path):
            missing.append(code)
            continue
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        page = render(code, native, direction, d).replace("__CSS__", CSS)
        if code == "en":
            out_path = os.path.join(DOCS, "index.html")
        else:
            out_dir = os.path.join(DOCS, slug(code))
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, "index.html")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(page)
        built += 1

        for spage in SEO_DATA.get(code, []):
            if code == "en":
                sdir = os.path.join(DOCS, spage["slug"])
            else:
                sdir = os.path.join(DOCS, slug(code), spage["slug"])
            os.makedirs(sdir, exist_ok=True)
            with open(os.path.join(sdir, "index.html"), "w", encoding="utf-8") as fh:
                fh.write(render_seo(code, direction, spage, d))
            seo += 1

    with open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(build_sitemap())

    print(f"Built {built} localized page(s) + {seo} SEO page(s).")
    if missing:
        print(f"Missing translations ({len(missing)}): {', '.join(missing)}")


if __name__ == "__main__":
    main()
