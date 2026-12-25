#!/usr/bin/env python3
"""Checks the site in site/ before it is published. No browser needed; standard library only.
Run: python3 check.py   (exit 1 if anything fails). The deploy workflow runs it first.

What it proves: structure (one h1, heading order, landmarks, lang, title, description), every
link and asset resolves, images have alt and dimensions, nothing loads from another host, the
CSS takes every colour, size and duration from the token block, and every text colour meets its
contrast ratio on every surface, on screen and in print. What it does not prove: how the page looks.
"""
import pathlib, re, sys
from html.parser import HTMLParser

SITE = pathlib.Path(__file__).parent / "site"
problems = []
def fail(where, what): problems.append(f"{where}: {what}")

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags = []; self.heads = []; self.refs = []; self.imgs = []; self.ids = set(); self.lang = None
        self.title = ""; self.in_title = False; self.desc = None; self.raw = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self.tags.append(tag); self.raw.append((tag, a))
        if tag == "html": self.lang = a.get("lang")
        if tag == "title": self.in_title = True
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"): self.heads.append(int(tag[1]))
        if tag == "meta" and a.get("name") == "description": self.desc = a.get("content")
        if a.get("id"): self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k) and tag in ("a", "link", "img", "script"): self.refs.append((tag, a[k], a))
        if tag == "img": self.imgs.append(a)
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data

pages = {}
for f in sorted(SITE.rglob("*.html")):
    p = Page(); p.feed(f.read_text()); pages[f] = p
for f, p in pages.items():
    name = str(f.relative_to(SITE))
    if p.lang != "en": fail(name, "html has no lang")
    if not p.title.strip(): fail(name, "no title")
    if not p.desc: fail(name, "no meta description")
    if p.heads.count(1) != 1: fail(name, f"{p.heads.count(1)} h1 elements, want 1")
    for a, b in zip(p.heads, p.heads[1:]):
        if b > a + 1: fail(name, f"heading jumps from h{a} to h{b}")
    for must in ("header", "nav", "main", "footer"):
        if p.tags.count(must) < 1: fail(name, f"no <{must}>")
    if p.tags.count("main") != 1: fail(name, "more than one <main>")
    for img in p.imgs:
        if "alt" not in img or not img.get("width") or not img.get("height"): fail(name, f"img without alt, width or height: {img.get('src')}")
    for tag, a in p.raw:
        if "onclick" in a and tag not in ("button", "a"): fail(name, f"click handler on <{tag}>")
        if a.get("tabindex", "0").lstrip("-").isdigit() and int(a.get("tabindex", "0")) > 0: fail(name, "tabindex above 0")
        if tag == "a" and a.get("href") in ("#", "", None) : fail(name, "a link that goes nowhere")
        if tag == "a" and a.get("target") == "_blank": fail(name, "a link that opens a new tab")
    for tag, ref, a in p.refs:
        if ref.startswith(("mailto:", "tel:")): continue
        if ref.startswith("http://"): fail(name, f"not https: {ref}")
        if ref.startswith("https://"):
            if tag != "a" and not (tag == "link" and a.get("rel") == "canonical"): fail(name, f"loads from another host: {ref}")
            continue
        path, _, frag = ref.partition("#")
        target = f if path == "" else SITE / path.lstrip("/")
        if path.endswith("/"): target = target / "index.html"
        if not target.exists(): fail(name, f"broken link: {ref}")
        elif frag and target.suffix == ".html" and frag not in pages[target].ids: fail(name, f"no such anchor: {ref}")

# Search: structured data parses and names only pages that exist; the sitemap lists real pages; titles are distinct.
import json
for f, p in pages.items():
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', f.read_text(), re.S):
        try: json.loads(block)
        except ValueError as err: fail(str(f.relative_to(SITE)), f"structured data does not parse: {err}")
titles = [p.title.strip() for p in pages.values()]
if len(set(titles)) != len(titles): fail("titles", "two pages share a title")
for f, p in pages.items():
    if not 30 <= len(p.desc or "") <= 200: fail(str(f.relative_to(SITE)), f"meta description is {len(p.desc or '')} characters; aim for a sentence or two")
    if 'rel="canonical"' not in f.read_text() and 'content="noindex"' not in f.read_text(): fail(str(f.relative_to(SITE)), "no canonical link")
for loc in re.findall(r"<loc>https://jparrack.com(/[^<]*)</loc>", (SITE / "sitemap.xml").read_text()):
    if not (SITE / loc.lstrip("/") / "index.html").exists(): fail("sitemap.xml", f"lists a page that does not exist: {loc}")
if "Sitemap:" not in (SITE / "robots.txt").read_text(): fail("robots.txt", "does not name the sitemap")

# The résumé's PDF is printed from its page (tools/resume-pdf.sh), so it must be made again
# whenever the page or the stylesheet changes; the page says when it was last updated.
import hashlib
made_from = (SITE.parent / "resume-pdf.sha").read_text().strip() if (SITE.parent / "resume-pdf.sha").exists() else ""
now = hashlib.sha256((SITE / "resume" / "index.html").read_bytes() + (SITE / "styles.css").read_bytes()).hexdigest()
if made_from != now: fail("Jeremiah-Parrack-Resume.pdf", "older than the résumé page or the stylesheet: run tools/resume-pdf.sh")
if "Last updated" not in (SITE / "resume" / "index.html").read_text(): fail("resume/index.html", "does not say when it was last updated")

css = (SITE / "styles.css").read_text()
# Literal values are allowed in the token blocks (:root { ... }, also the one inside
# @media print) and in @font-face; everywhere else every value is a var().
blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))               # keep line numbers
rest = re.sub(r"/\*.*?\*/", blank, css, flags=re.S)
rest = re.sub(r":root\s*\{.*?\n\s*\}", blank, rest, flags=re.S)
rest = re.sub(r"@font-face\s*\{.*?\}", blank, rest, flags=re.S)
for bad, why in ((r"#[0-9a-fA-F]{3,8}\b", "a colour"), (r"\b\d*\.?\d+(px|rem|em|ch|vw|vh|ms|s)\b", "a size or duration"), (r"transition:\s*all", "transition: all"), (r"\b100v[hw]\b", "100vh or 100vw")):
    for m in re.finditer(bad, rest):
        line = rest[:m.start()].count("\n") + 1
        text = rest[rest.rfind("\n", 0, m.start()) + 1:rest.find("\n", m.start())]
        if text.lstrip().startswith("@media"): continue                # a media query cannot read a token
        fail(f"styles.css:{line}", f"{why} written out, not a token: {m.group(0)}")
if "outline: none" in css or "outline:none" in css: fail("styles.css", "outline removed")
if "prefers-reduced-motion" not in css and "transition" in css: fail("styles.css", "motion without a reduced-motion rule")
if "@media print" not in css: fail("styles.css", "no print styles")

def lum(hexc):
    h = hexc.lstrip("#"); rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True); return (x + 0.05) / (y + 0.05)
first = css[css.index(":root {"):css.index("}", css.index(":root {"))]
dark = dict(re.findall(r"--([a-z-]+):\s*(#[0-9A-Fa-f]{6});", first))
paper = {**dark, **dict(re.findall(r"--([a-z-]+):\s*(#[0-9A-Fa-f]{6});", css[css.index("@media print"):css.index("*, *::before")]))}
PAIRS = [("text", "surface", 4.5), ("text-muted", "surface", 4.5), ("text-quiet", "surface", 4.5), ("accent", "surface", 4.5), ("text", "surface-raised", 4.5), ("text-muted", "surface-raised", 4.5), ("text-quiet", "surface-raised", 4.5), ("accent", "surface-raised", 4.5), ("text-visited", "surface", 4.5), ("text-visited", "surface-raised", 4.5), ("button-text", "button-bg-active", 4.5),
         ("button-text", "button-bg", 4.5), ("button-text", "button-bg-hover", 4.5), ("focus", "surface", 3.0), ("button-bg", "surface", 3.0)]
report = []
PRINT = [("text", "surface", 4.5), ("text-muted", "surface", 4.5), ("text-quiet", "surface", 4.5), ("accent", "surface", 4.5), ("text-visited", "surface", 4.5)]
for theme, t in (("dark", dark), ("print", paper)):
    for fg, bg, need in (PAIRS if theme == "dark" else PRINT):
        r = ratio(t[fg], t[bg]); report.append(f"  {theme:5} {fg:12} on {bg:16} {r:5.2f}:1 (needs {need})")
        if r < need: fail(f"contrast, {theme}", f"--{fg} on --{bg} is {r:.2f}:1, needs {need}:1")

weight = {f.suffix or f.name: 0 for f in SITE.rglob("*") if f.is_file()}
for f in SITE.rglob("*"):
    if f.is_file(): weight[f.suffix or f.name] += f.stat().st_size
view = ("index.html", "styles.css", "fonts/InstrumentSerif-Regular.ttf", "fonts/IBMPlexSans-Regular.ttf", "fonts/IBMPlexSans-SemiBold.ttf", "jeremiah-parrack-small.webp", "shots/flowjitsu-peek.webp", "shots/pipefitter-peek.webp", "shots/crossword-peek.webp")
first_kb = sum((SITE / n).stat().st_size for n in view)
print("contrast:"); print("\n".join(report))
print(f"home page, first view: {first_kb / 1024:.0f} KB uncompressed in {len(view)} files (HTML, CSS, three fonts, the portrait, three thumbnails); scripts: one small inline block")
print(f"pages checked: {len(pages)}")
if problems:
    print("\nFAILED:"); print("\n".join("  " + p for p in problems)); sys.exit(1)
print("all checks pass")
