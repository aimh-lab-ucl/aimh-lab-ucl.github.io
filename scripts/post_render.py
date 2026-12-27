"""Runs after `quarto render`: turns Quarto's alias pages into proper redirects, then applies the design (theme.py).

Quarto writes a small JavaScript redirect for every old Owlstown address listed under
`aliases`. This adds an instant meta refresh and a canonical link (which search engines
treat as a permanent move), and keeps those addresses out of the sitemap.
"""
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import theme

SITE = "https://www.aimh-lab.com"
OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
moved = set()
for f in OUT.rglob("index.html"):
    text = f.read_text(errors="ignore")
    if "<title>Redirect</title>" not in text:
        continue
    m = re.search(r'var redirects = \{"":"([^"]+)"\}', text)
    if not m:
        continue
    target = (f.parent / m.group(1)).resolve().relative_to(OUT.resolve())
    url = "/" + str(target).replace("\\", "/").removesuffix("index.html")
    page = "/" + str(f.parent.relative_to(OUT)).replace("\\", "/") + "/"
    moved.add(page)
    f.write_text(f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8">
<title>Moved to {url}</title>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{SITE}{url}">
<meta name="robots" content="noindex">
</head><body><p>This page has moved to <a href="{url}">{SITE}{url}</a>.</p></body></html>
""")
sm = OUT / "sitemap.xml"
if sm.exists():
    xml = sm.read_text()
    xml = re.sub(r"\s*<url>\s*<loc>([^<]+)</loc>.*?</url>",
                 lambda m: "" if m.group(1).replace(SITE, "").replace("index.html", "") in moved else m.group(0), xml, flags=re.S)
    xml = xml.replace("/index.html</loc>", "/</loc>")
    sm.write_text(xml)
print(f"post_render.py: {len(moved)} redirects")
theme.apply(OUT)
