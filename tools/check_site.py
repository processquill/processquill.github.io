"""Dependency-free checks for the ProcessQuill static portfolio.
Run from the repository root: python3 tools/check_site.py
Checks local files and anchor IDs, PDF/preview pairs, XML and SVG integrity.
External URLs and browser layout require separate verification.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.refs = path, [], []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id" and value:
                self.ids.append(value)
            if key in ("href", "src") and value:
                self.refs.append(value)
    handle_startendtag = handle_starttag

pages = {p: Page(p) for p in ROOT.glob("*.html") if not p.name.startswith("google")}
errors, external = [], set()
refs = 0
for path, page in pages.items():
    for key, n in Counter(page.ids).items():
        if n > 1:
            errors.append(f"{path.name}: duplicate id {key}")
    for value in page.refs:
        u = urlsplit(value)
        if u.scheme or u.netloc:
            external.add(value)
            continue
        if not u.path and not u.fragment:
            continue
        refs += 1
        name = unquote(u.path)
        dest = ((ROOT / name.lstrip("/")) if name.startswith("/") else (path.parent / name)).resolve() if name else path
        if dest.is_dir():
            dest = dest / "index.html"
        if not dest.is_relative_to(ROOT) or not dest.is_file():
            errors.append(f"{path.name}: missing {value}")
        elif u.fragment and dest in pages and unquote(u.fragment) not in pages[dest].ids:
            errors.append(f"{path.name}: missing anchor {value}")
pdfs = sorted((ROOT / "samples").glob("ProcessQuill_Sample_*.pdf"))
if len(pdfs) != 12:
    errors.append(f"Expected 12 PDFs, found {len(pdfs)}")
for pdf in pdfs:
    data = pdf.read_bytes()
    if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        errors.append(f"Invalid PDF envelope: {pdf.name}")
    match = re.search(rb"startxref\s+(\d+)\s+%%EOF", data)
    if not match or not data[int(match.group(1)):].startswith(b"xref"):
        errors.append(f"Invalid PDF xref: {pdf.name}")
    preview = ROOT / "assets" / "previews" / (pdf.stem.removeprefix("ProcessQuill_Sample_") + ".svg")
    if not preview.is_file():
        errors.append(f"Missing preview for {pdf.name}")
    else:
        try:
            root = ET.parse(preview).getroot()
            if root.tag != "{http://www.w3.org/2000/svg}svg":
                errors.append(f"Invalid SVG root: {preview.name}")
        except ET.ParseError as exc:
            errors.append(f"Invalid SVG {preview.name}: {exc}")
css = (ROOT / "styles.css").read_text(encoding="utf-8")
for match in re.finditer(r"url\(\s*['\"]?([^'\")]+)", css):
    value = match.group(1).strip()
    if not urlsplit(value).scheme and not (ROOT / value.lstrip("/")).is_file():
        errors.append(f"CSS: missing {value}")
for name in ("sitemap.xml", "assets/favicon.svg"):
    try:
        ET.parse(ROOT / name)
    except (OSError, ET.ParseError) as exc:
        errors.append(f"{name}: {exc}")
portfolio = (ROOT / "portfolio.html").read_text(encoding="utf-8")
if portfolio.count('data-category="') != 12:
    errors.append("Portfolio category count differs from 12")
for path in pages:
    content=path.read_text(encoding="utf-8")
    if "€60" in content:
        errors.append(f"{path.name}: public rate unexpectedly present")
    if "gcdn.picsart.com" in content:
        errors.append(f"{path.name}: obsolete external image host")
    if path.name != "404.html":
        for tag in ("mainNav", "Footer"):
            nav = re.search(r'<nav\b[^>]*(?:id|aria-label)="' + tag + r'"[^>]*>(.*?)</nav>', content, re.S)
            if not nav or nav.group(1).count('href="training.html"') != 1:
                errors.append(f"{path.name}: missing or duplicate static Training link in {tag}")
training = (ROOT / "training.html").read_text(encoding="utf-8")
codes = re.findall(r'<article class="training-course" id="([a-f]\d\d)"', training)
expected = [letter+f"{i:02d}" for letter, total in zip("abcdef", (6,7,7,8,5,5)) for i in range(1,total+1)]
if codes != expected:
    errors.append("Unexpected training code list or order")
if training.count('class="featured-training-card"') + training.count('class="plain-card featured-training-card"') != 6:
    errors.append("Expected six featured modules")
sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
locations = [e.text for e in sitemap.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
if locations.count("https://processquill.github.io/training.html") != 1:
    errors.append("Training sitemap entry missing or duplicated")
print("Checked all static Training navigation links and 38 course codes.")
originals = list((ROOT / "assets" / "media").glob("*.png"))
thumbs = list((ROOT / "assets" / "media" / "thumbs").glob("*.webp"))
if len(originals) != 9 or len(thumbs) != 9:
    errors.append("Expected nine original certificates and nine local thumbnails")
if not (ROOT / "assets" / "media" / "portrait.jpg").is_file():
    errors.append("Local portrait missing")
print(f"Gallery image payload: {sum(p.stat().st_size for p in thumbs):,} bytes; full-size original images retained.")
print(f"Checked {len(pages)} HTML pages, {refs} local references and {len(pdfs)} PDF/preview pairs.")
print(f"{len(external)} external URLs identified (availability not tested).")
for error in errors:
    print("ERROR:", error)
sys.exit(bool(errors))
