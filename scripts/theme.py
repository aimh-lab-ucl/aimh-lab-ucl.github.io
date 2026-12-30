"""Puts the aiMH Lab design around every page that Quarto renders (called by post_render.py).

Quarto turns the .qmd files into HTML, lists and the news feed. This module then takes each page's
content and sets it in the site's own header, banner, tiles and footer. Nothing here needs editing
to add a paper, person, project or news item. A project page picks its picture with two lines of
front matter: `art:` (a name from scripts/art.py) and `colour:` (aubergine, plum, teal, lilac, mint, pale).
"""
import hashlib
import html
import pathlib
import re

import yaml

from art import A, G, L, M, P, T, draw, logo, strip

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLOUR = {"aubergine": A, "plum": P, "teal": T, "lilac": G, "mint": M, "pale": L}
DARK = {A, P, T}
FIT = {"heart", "glp", "talk", "trans"}
NAV = [("Home", "/"), ("Publications", "/publications/"), ("Projects", "/projects/"), ("People", "/people/"),
       ("News", "/news/"), ("Tools", "/tools/"), ("Work with us", "/work-with-us/")]
LINKS = [("ORCID", "https://orcid.org/0000-0003-2286-3862"),
         ("Google Scholar", "https://scholar.google.com/citations?user=ua2WQj8AAAAJ&amp;hl=en"),
         ("LinkedIn", "https://www.linkedin.com/in/joseph-hayes-0327a51b1/"),
         ("GitHub", "https://github.com/ucl-dop-mhds")]
MAIL = "".join(f"&#{ord(c)};" for c in "joseph.hayes" + chr(64) + "ucl.ac.uk")
# the banner and logo pictures play once as the page opens, and again when pointed at or tapped
REPLAY = ("<script>document.querySelectorAll('.hero .logo,.bn .pa').forEach(s=>{const f=()=>{const a=s.getAnimations({subtree:true});"
          "if(a.every(x=>x.playState=='finished'))a.forEach(x=>{x.cancel();x.play()})};s.addEventListener('pointerenter',f);s.addEventListener('click',f)})</script>")
esc = html.escape


def meta_of(qmd):
    m = re.match(r"---\n(.*?)\n---", qmd.read_text(), re.S) if qmd.exists() else None
    return (yaml.safe_load(m.group(1)) if m else {}) or {}


def projects():
    out = []
    for f in (ROOT / "projects").glob("*/index.qmd"):
        m = meta_of(f)
        out.append({"title": m["title"], "text": m.get("description", ""), "url": f"/projects/{f.parent.name}/",
                    "art": m.get("art", "hub"), "bg": COLOUR.get(m.get("colour"), G), "order": m.get("order", 99)})
    return sorted(out, key=lambda p: p["order"])


def art(name, bg):
    cls = "pa fit" if name in FIT else "pa hub" if name == "hub" else "pa"
    return draw(name, bg).replace('class="pa"', f'class="{cls}"', 1)


def paint(bg):
    return f'style="background:{bg};color:{"#fff" if bg in DARK else "#1F1A24"}"'


def dk(bg):
    return "dk" if bg in DARK else ""


def tile(p, tag="h3", wide=False):
    return (f'<a class="bl {"w2" if wide else ""} {dk(p["bg"])}" href="{p["url"]}" {paint(p["bg"])}>'
            f'<{tag} class="h3">{esc(p["title"], False)}</{tag}><p>{esc(p["text"], False)}</p>{art(p["art"], p["bg"])}</a>')


def heading_tile(name, title, bg, url, more, extra=""):
    return (f'<a class="bl hd {extra} {dk(bg)}" href="{url}" {paint(bg)}><h2>{title}</h2>'
            f'<p style="font-weight:600">{more}</p>{art(name, bg)}</a>')


def banner(name, title, bg, text):
    return (f'<section class="in" style="padding-top:28px"><div class="bl bn {dk(bg)}" {paint(bg)}><div>'
            f'<h1 class="big">{title}</h1><p style="margin-top:12px;font-size:18px;max-width:34em">{text}</p></div>{art(name, bg)}</div></section>')


def header(current):
    links = "".join(f'<a href="{u}"{" aria-current=page" if t == current else ""}>{t}</a>' for t, u in NAV)
    return ('<a class="skip" href="#main">Skip to main content</a><header class="top"><div class="in">'
            '<a class="hm" href="/" style="line-height:1.25"><span><strong style="font-size:22px;display:block">aiMH Lab</strong>'
            '<span style="font-size:15px">applied informatics for Mental Health at UCL</span></span></a>'
            f'<nav class="nv" aria-label="Main">{links}</nav></div></header><main id="main">')


def footer(full=True):
    small = ('<div class="in ftb"><span>© 2026 aiMH Lab, UCL Division of Psychiatry</span><span class="fl">'
             '<a href="/news/index.xml">News feed</a><a href="/privacy/">Privacy</a></span></div>')
    big = ('<div class="in fc"><div><strong style="font-size:22px;display:block;margin-bottom:6px">aiMH Lab</strong>'
           'Division of Psychiatry, University College London<br>4th Floor, Maple House, 149 Tottenham Court Road, London W1T&nbsp;7BN</div>'
           f'<div><a href="mailto:{MAIL}" style="font-weight:600">{MAIL}</a><br><span style="display:flex;flex-wrap:wrap;gap:0 20px">'
           + "".join(f'<a href="{u}">{t}</a>' for t, u in LINKS)
           + '</span></div><a href="https://www.ucl.ac.uk/psychiatry/"><img src="/assets/img/ucl-logo-white.svg" alt="UCL Division of Psychiatry" width="128" height="37" style="height:auto"></a></div>')
    return f'</main>{strip()}<footer class="ft dk">{big if full else ""}{small}</footer>'


def work_with_us():
    return ('<section class="in" style="padding-bottom:56px"><div class="cta2"><div><h2 style="font-size:30px;letter-spacing:-.02em">Work with us</h2>'
            '<p style="margin:8px 0 0;max-width:34em">We welcome enquiries from prospective PhD students, postdoctoral researchers and collaborators.</p>'
            f'<a class="btn" href="/work-with-us/">How to get in touch</a></div>{draw("work", G)}</div></section>')


def first_paragraph(body):
    m = re.search(r"<p>(.*?)</p>", body, re.S)
    return (m.group(1).strip(), body[: m.start()] + body[m.end():]) if m else ("", body)


def news_items(body):
    return [dict(zip(("date", "url", "title", "text"), (x.strip() for x in m))) for m in re.findall(
        r'<time[^>]*>(.*?)</time>.*?<h3><a href="([^"]+)">(.*?)</a></h3>\s*<p>(.*?)</p>', body, re.S)]


def home(body):
    lede = re.search(r'<div class="lede">(.*?)</div>', body, re.S).group(1)
    news = "".join(f'<a class="it" href="{n["url"]}"><span class="dt">{n["date"]}</span><h3>{n["title"]}</h3><span>{n["text"]}</span></a>' for n in news_items(body)[:3])
    papers = re.search(r'<ul class="pub-list">.*?</ul>', body, re.S).group(0)
    fund = re.search(r'funders"?>.*?<p>(.*?)</p>', body, re.S).group(1)
    tiles = "".join(tile(p) for p in projects())
    links = "".join(f'<a href="{u}">{t}</a>' for t, u in LINKS)
    return f"""<section class="in" style="padding-top:14px"><div class="hero"><h1 style="line-height:0">{logo((ROOT / "assets/img/logo-wordmark.svg").read_text())}</h1><div class="tx lede">{lede}</div></div></section>
<section class="in" style="padding-top:14px"><div class="rw">{heading_tile('news', 'Latest news', T, '/news/', 'All news', 'nwt')}<div class="nw">{news}</div></div></section>
<section class="in" style="padding-top:14px"><div class="gr">{heading_tile('hub', 'aiMH Lab projects', A, '/projects/', 'About our projects')}{tiles}</div></section>
<section class="in" style="padding-top:14px"><div class="rw">{heading_tile('pubs', 'Recent publications', P, '/publications/', 'All publications', 'tall')}<div class="pl2 side">{papers}</div></div></section>
<section class="in" style="padding-top:14px;padding-bottom:56px"><div class="rw"><div class="bl cta" style="background:{L}"><h2>Contact</h2>{art('mail', L)}<p class="lg"><a href="https://www.ucl.ac.uk/psychiatry/"><img src="/assets/img/ucl-logo.svg" alt="UCL Division of Psychiatry" width="128" height="37" style="height:auto;display:block"></a></p></div>
<div class="pl2 side two"><div class="ct"><img src="/assets/img/people/joseph-hayes.png" alt="Prof Joseph Hayes" width="132" height="132"><div class="tx"><h3>Prof Joseph Hayes</h3><span style="font-size:15px;color:#5E5668">MB ChB, MRCPsych, MSc, PhD</span><br><a href="mailto:{MAIL}">{MAIL}</a></div><p>Division of Psychiatry, 4th Floor, Maple House, 149 Tottenham Court Road, London W1T&nbsp;7BN</p><div class="tx lks">{links}</div></div><div><h3>Funders and partners</h3><p style="margin:0;font-size:16px">{fund}</p></div></div></div></section>"""


def people(body):
    out = ""
    for title, key, block in re.findall(r"<h2[^>]*>(Team|PhD students|Alumni)</h2>.*?<ul class=\"people-(grid)\">(.*?)</ul>", body, re.S):
        cards = ""
        for url, img, name, role in re.findall(r'<a href="([^"]+)">.*?(<img[^>]+>|<span class="no-photo"></span>).*?class="name">(.*?)</span>.*?class="role">(.*?)</span>', block, re.S):
            cards += f'<a href="{url}">{img}<span><h3>{name}</h3><span class="role">{role.replace("- )", "\u2011\u00a0)")}</span></span></a>'
        rule = {"Team": "a", "PhD students": "t", "Alumni": "g"}[title]
        out += f'<h2 class="rule {rule}" style="font-size:25px;margin:40px 0 22px">{title}</h2><div class="ppl">{cards}</div>'
    return f'<section class="in" style="padding-bottom:56px">{out}</section>'


def flatten(body):
    body = body.replace('class="visually-hidden"', 'class="vh"')
    return re.sub(r"<(/?)h3\b", r"<\1h2", body)


def page(path, body, title):
    """path: site address without index.html, e.g. 'projects/transform/'. Returns (nav item, html)."""
    meta = meta_of(ROOT / (path + "index.qmd" if path.endswith("/") or not path else path.replace(".html", ".qmd")))
    bg = COLOUR.get(meta.get("colour"), P)
    section = path.split("/")[0]
    current = {u.strip("/"): t for t, u in NAV}.get(section)
    if not path:
        return "Home", home(body), False
    if path == "projects/":
        text, _ = first_paragraph(body)
        tiles = "".join(tile(p, "h2", wide=i == 0) for i, p in enumerate(projects()))
        return current, banner(meta["art"], title, bg, text) + f'<section class="in" style="padding-top:14px;padding-bottom:14px"><div class="gr">{tiles}</div></section>' + work_with_us(), True
    if path == "people/":
        text, _ = first_paragraph(body)
        return current, banner(meta["art"], title, bg, text) + people(body) + work_with_us(), True
    if path == "news/":
        text, _ = first_paragraph(body)
        rows = "".join(f'<a class="nl" href="{n["url"]}"><span class="dt">{n["date"]}</span><h2 class="h3">{n["title"]}</h2><span>{n["text"]}</span></a>' for n in news_items(body))
        return current, banner(meta["art"], title, bg, text) + f'<section class="in" style="padding-top:28px;padding-bottom:56px">{rows}</section>', True
    if section == "projects":
        body = re.sub(r'<h2([^>]*)>Publications</h2>', r'<h2\1 class="rule">Publications</h2>', body)
        body = re.sub(r"<h3\b", '<h2', body).replace("</h3>", "</h2>")
        every = projects(); here = next(i for i, p in enumerate(every) if p["url"] == f"/{path}")
        others = "".join(tile(every[(here + k) % len(every)]) for k in (1, 2, 3))
        return current, (banner(meta.get("art", "hub"), title, bg, esc(meta.get("description", ""), False)) + f'<section class="in tx body">{body}</section>'
                         f'<section class="in" style="padding-bottom:56px"><h2 style="font-size:25px;margin-bottom:16px">More projects</h2><div class="gr">{others}</div></section>'), True
    if section == "people":
        m = re.search(r'<div class="person-header">(.*?)</div></div>', body, re.S)
        head = m.group(1) if m else ""
        img = re.search(r"<img[^>]+>", head); role = re.search(r'class="role">(.*?)</p>', head, re.S); link = re.search(r'class="person-links">(.*?)</p>', head, re.S)
        rest = body[m.end():] if m else body
        photo = re.sub(r'width="\d+" height="\d+"', 'width="172" height="172"', img.group(0)) if img else ""
        return current, (f'<section class="in" style="padding-top:28px"><div class="ph2 dk" {paint(P)}>{photo}<div style="flex:1 1 260px"><h1 class="big">{title}</h1>'
                         f'<p>{role.group(1).replace("- )", "\u2011\u00a0)") if role else ""}</p>{f"<p class=pl3>{link.group(1)}</p>" if link else ""}</div></div></section><section class="in tx body">{flatten(rest)}</section>'), True
    if meta.get("art"):   # publications, tools, work with us
        text, rest = first_paragraph(body)
        return current, banner(meta["art"], title, bg, text) + f'<section class="in tx body">{flatten(rest)}</section>', True
    # single papers, news posts, privacy, page not found
    lead = ""
    for pat in (r'<p class="pub-meta">.*?</p>', r'<p class="pub-buttons">.*?</p>'):
        m = re.search(pat, body, re.S)
        if m:
            lead += m.group(0); body = body.replace(m.group(0), "", 1)
    return current, f'<section class="in" style="padding-top:28px"><div class="plain tx"><h1>{title}</h1>{lead}</div></section><section class="in tx body">{flatten(body)}</section>', True


def versioned(m):
    """Give a link-preview picture a new address when it changes, so LinkedIn and others fetch it again."""
    f = ROOT / m[1].lstrip("/")
    return f"{m[1]}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}" if f.exists() else m[1]


def apply(out):
    css = ROOT / "assets" / "site.css"
    stamp = hashlib.sha1(css.read_bytes()).hexdigest()[:8]
    (out / "assets").mkdir(exist_ok=True)
    (out / "assets" / "site.css").write_bytes(css.read_bytes())
    n = 0
    for f in out.rglob("*.html"):
        text = f.read_text()
        if 'name="generator" content="quarto' not in text:
            continue
        head, rest = text.split("</head>", 1)
        keep = re.findall(r"<meta (?!charset|name=\"(?:generator|viewport))[^>]*>", head)
        keep += re.findall(r'<link [^>]*rel="(?:icon|preload|apple-touch-icon|canonical|alternate)"[^>]*>', head)
        keep += re.findall(r'<script type="application/ld\+json">.*?</script>', head, re.S)
        keep = [re.sub(r"(/assets/img/share/[\w-]+\.png)", versioned, k) if k.startswith("<meta") else k for k in keep]
        name = re.search(r"<title>(.*?)</title>", head, re.S).group(1)
        body = re.search(r"<body[^>]*>(.*)</body>", rest, re.S).group(1)
        body = re.sub(r'<script id="quarto-html-after-body".*?</script>', "", body, flags=re.S)
        body = re.sub(r'<div class="listing-no-matching[^>]*>.*?</div>', "", body, flags=re.S)
        t = re.search(r'<h1 class="title">(.*?)</h1>', body, re.S)
        title = t.group(1).strip() if t else "aiMH Lab"
        body = re.sub(r'<header id="title-block-header".*?</header>', "", body, flags=re.S)
        path = str(f.relative_to(out)).replace("\\", "/").removesuffix("index.html")
        current, inner, full = page(path, body, title)
        f.write_text('<!DOCTYPE html>\n<html lang="en-GB"><head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                     f"<title>{name}</title>\n" + "\n".join(keep) + f'\n<link rel="stylesheet" href="/assets/site.css?v={stamp}">\n</head>\n<body class="pg">'
                     + header(current) + inner + footer(full) + (REPLAY if 'class="an' in inner else "") + "</body></html>\n")
        n += 1
    import shutil
    shutil.rmtree(out / "site_libs", ignore_errors=True)
    print(f"theme.py: {n} pages")
