"""Builds the publication pages and lists from data/publications.yml.

Runs automatically before every `quarto render` (see _quarto.yml). It writes:
  publications/<id>/index.qmd   one page per publication (not committed)
  _generated/publications.md     the full list on the Publications page
  _generated/projects/<id>.md    the publication list on each project page
  _generated/recent.md           the five newest papers, for the home page
  _redirects                     old Owlstown addresses -> new pages (Cloudflare/Netlify)
"""
import html
import json
import pathlib
import re
import shutil

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "publications.yml"
SITE = "https://www.aimh-lab.com"
ME = "Joseph Hayes"
TYPE_LABEL = {"preprint": "Preprint", "abstract": "Conference abstract", "chapter": "Book chapter", "letter": "Letter"}


def load():
    pubs = yaml.safe_load(DATA.read_text()) or []
    pubs = [p for p in pubs if not p.get("hidden")]
    pubs.sort(key=lambda p: (-int(p["year"]), p["title"].lower()))
    return pubs


def project_titles():
    out = {}
    for f in (ROOT / "projects").glob("*/index.qmd"):
        m = re.search(r"^---\n(.*?)\n---", f.read_text(), re.S)
        meta = yaml.safe_load(m.group(1)) if m else {}
        out[meta.get("project-id", f.parent.name)] = (meta.get("title", f.parent.name), f"/projects/{f.parent.name}/")
    return out


def esc(s):
    return html.escape(str(s), quote=True)


def authors_html(authors, limit=None):
    names = list(authors)
    if limit and len(names) > limit:
        shown = names[: limit - 1] + ["…"]
        if ME in names[limit - 1 :]:
            shown.append(ME)
        if names[-1] != ME:
            shown.append(names[-1])
    else:
        shown = names
    return ", ".join(f'<span class="me">{esc(a)}</span>' if a == ME else esc(a) for a in shown)


def venue_html(p):
    bits = [f"<em>{esc(p['venue'])}</em>"] if p.get("venue") else []
    if p.get("volume"):
        bits.append(f"vol. {esc(p['volume'])}")
    if p.get("pages"):
        bits.append(f"pp. {esc(p['pages'])}")
    bits.append(str(p["year"]))
    return ", ".join(bits)


def list_item(p):
    tag = f'<span class="tag">{TYPE_LABEL[p["type"]]}</span>' if p.get("type") in TYPE_LABEL else ""
    search = " ".join([p["title"], " ".join(p.get("authors", [])), p.get("venue") or "", str(p["year"])]).lower()
    return (
        f'<li class="pub" data-search="{esc(search)}">'
        f'<a class="pub-title" href="/publications/{p["id"]}/">{esc(p["title"])}</a>{tag}'
        f'<span class="pub-authors">{authors_html(p.get("authors", []), 12)}</span>'
        f'<span class="pub-venue">{venue_html(p)}</span></li>'
    )


def bibtex(p):
    first = (p.get("authors") or ["anon"])[0].split()[-1]
    key = re.sub(r"[^A-Za-z]", "", first).lower() + str(p["year"]) + re.sub(r"[^a-z]", "", p["title"].lower().split()[0])
    def bib_name(a):
        parts = a.replace(".", ". ").split()
        return f"{parts[-1]}, {' '.join(parts[:-1])}".strip(", ") if len(parts) > 1 else a
    kind = "article" if p.get("type") in (None, "article", "letter") else "misc"
    fields = [("title", p["title"]), ("author", " and ".join(bib_name(a) for a in p.get("authors", []))),
              ("journal" if kind == "article" else "howpublished", p.get("venue") or ""), ("year", p["year"])]
    for k in ("volume", "pages", "doi"):
        if p.get(k):
            fields.append((k, p[k]))
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields if v)
    return f"@{kind}{{{key},\n{body}\n}}"


def jsonld(p):
    d = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": p["title"][:110],
        "name": p["title"],
        "author": [{"@type": "Person", "name": a} for a in p.get("authors", [])],
        "datePublished": str(p["year"]),
        "url": f"{SITE}/publications/{p['id']}/",
    }
    if p.get("venue"):
        d["isPartOf"] = {"@type": "Periodical", "name": p["venue"]}
    if p.get("doi"):
        d["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]}
        d["sameAs"] = f"https://doi.org/{p['doi']}"
    if p.get("abstract"):
        d["abstract"] = p["abstract"][:5000]
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def write_pub_page(p, projects):
    folder = ROOT / "publications" / p["id"]
    folder.mkdir(parents=True, exist_ok=True)
    desc = (p.get("abstract") or f"{p['title']}. {', '.join(p.get('authors', [])[:6])}. {p.get('venue') or ''}, {p['year']}.")
    desc = re.sub(r"\s+", " ", desc)[:290]
    meta = {
        "title": p["title"],
        "description": desc,
        "aliases": p.get("aliases", []),
        "body-classes": "pub-page",
        "include-in-header": {"text": f'<script type="application/ld+json">{jsonld(p)}</script>'},
    }
    if p.get("doi"):
        meta["citation_doi"] = p["doi"]
    links = []
    if p.get("doi"):
        links.append(("DOI", f"https://doi.org/{p['doi']}"))
    if p.get("pmid"):
        links.append(("PubMed", f"https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/"))
    if p.get("pmcid"):
        links.append(("Free full text (PMC)", f"https://www.ncbi.nlm.nih.gov/pmc/articles/{p['pmcid']}/"))
    if p.get("url"):
        links.append(("Link", p["url"]))
    proj = [projects[x] for x in p.get("projects", []) if x in projects]
    body = [
        f'<p class="pub-meta"><span class="pub-authors">{authors_html(p.get("authors", []))}</span><br>{venue_html(p)}'
        + (f' <span class="tag">{TYPE_LABEL[p["type"]]}</span>' if p.get("type") in TYPE_LABEL else "") + "</p>",
    ]
    if links:
        body.append('<p class="pub-buttons">' + "".join(f'<a href="{esc(u)}">{esc(t)}</a>' for t, u in links) + "</p>")
    if p.get("abstract"):
        body.append("## Abstract\n\n" + p["abstract"].strip())
    if proj:
        body.append("## Part of\n\n" + "\n".join(f"- [{t}]({u})" for t, u in proj))
    body.append('## Cite\n\n<pre class="bibtex">' + esc(bibtex(p)) + "</pre>")
    body.append("[All publications](/publications/)")
    (folder / "index.qmd").write_text("---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=10000) + "---\n\n" + "\n\n".join(body) + "\n")


def main():
    pubs = load()
    projects = project_titles()
    pubdir = ROOT / "publications"
    for d in pubdir.iterdir():
        if d.is_dir():
            shutil.rmtree(d)
    for p in pubs:
        write_pub_page(p, projects)

    gen = ROOT / "_generated"
    (gen / "projects").mkdir(parents=True, exist_ok=True)
    out, year = [], None
    for p in pubs:
        if p["year"] != year:
            if year is not None:
                out.append("</ul>")
            year = p["year"]
            out.append(f'<h2 class="pub-year" id="y{year}">{year}</h2><ul class="pub-list">')
        out.append(list_item(p))
    out.append("</ul>")
    (gen / "publications.md").write_text("```{=html}\n" + "\n".join(out) + "\n```\n")

    for pid in projects:
        items = [list_item(p) for p in pubs if pid in p.get("projects", [])]
        text = '<ul class="pub-list">' + "".join(items) + "</ul>" if items else "<p>Publications from this project will appear here.</p>"
        (gen / "projects" / f"{pid}.md").write_text("```{=html}\n" + text + "\n```\n")

    recent = [p for p in pubs if p.get("type", "article") == "article"][:5]
    (gen / "recent.md").write_text("```{=html}\n<ul class=\"pub-list\">" + "".join(list_item(p) for p in recent) + "</ul>\n```\n")
    (gen / "count.md").write_text(str(len(pubs)))

    # Server-side redirects for hosts that support them (Cloudflare Pages, Netlify).
    lines = []
    for f in ROOT.rglob("index.qmd"):
        if "_site" in f.parts:
            continue
        m = re.search(r"^---\n(.*?)\n---", f.read_text(), re.S)
        meta = yaml.safe_load(m.group(1)) if m else {}
        target = "/" + str(f.parent.relative_to(ROOT)).replace("\\", "/") + "/"
        for a in meta.get("aliases", []) or []:
            lines.append(f"{a} {target} 301")
    (ROOT / "_redirects").write_text("\n".join(sorted(set(lines))) + "\n")
    print(f"build.py: {len(pubs)} publications, {len(lines)} redirects")


if __name__ == "__main__":
    main()
