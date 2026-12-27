"""Weekly publications update for the aiMH Lab website.

Finds new papers by Joseph Hayes and adds them to data/publications.yml.

Sources
  1. ORCID record 0000-0003-2286-3862 (the main source: everything on it is his).
  2. PubMed search for Hayes JF at UCL (a backstop for papers not yet on ORCID).
  3. Crossref, to fill in details for DOIs that are not in PubMed.

Rules
  - A paper is matched to the list by DOI, PubMed ID or title, so nothing is added twice.
  - When a journal article matches a preprint already on the list, the preprint entry is
    upgraded in place (same web address, so links keep working).
  - Conference abstracts, corrections, errata, peer reviews and datasets are left out.
  - PubMed results only count if a Hayes author with a J initial has a UCL or North London
    affiliation, which keeps out other people called J Hayes.

Usage
  python3 scripts/update_publications.py            # look for new papers
  python3 scripts/update_publications.py --enrich   # also fill in missing abstracts and IDs
  python3 scripts/update_publications.py --dry-run  # report only, change nothing

It writes a short report to update-report.md (used as the pull request description).
"""
import argparse
import datetime as dt
import difflib
import html
import pathlib
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET

import requests
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "publications.yml"
REPORT = ROOT / "update-report.md"
ORCID = "0000-0003-2286-3862"
ME = "Joseph Hayes"
PUBMED_QUERY = (
    '(Hayes JF[Author] OR "Hayes, Joseph F"[Author] OR "Hayes, Joseph"[Author]) AND '
    '("University College London"[Affiliation] OR UCL[Affiliation] OR "North London NHS"[Affiliation])'
)
PUBMED_DAYS = 365          # how far back the PubMed backstop looks
UA = {"User-Agent": "aimh-lab-website/1.0 (https://www.aimh-lab.com)"}
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
SKIP_TITLE = re.compile(r"^(correction|erratum|corrigendum|retraction|reply|response to|author response|peer review)|corrigendum|erratum|^[A-Z]{0,3}\d{1,4}\.\s", re.I)
ORCID_TYPES = {"journal-article": "article", "preprint": "preprint", "book-chapter": "chapter",
               "conference-abstract": "abstract", "conference-paper": "abstract", "letter": "letter",
               "review": "article", "editorial": "article", "other": None, "report": None,
               "data-set": None, "dissertation-thesis": None, "book": None, "working-paper": "preprint"}
PREPRINT_SERVERS = re.compile(r"medrxiv|biorxiv|psyarxiv|research square|ssrn|arxiv|osf preprints|preprints\.org", re.I)


# ---------------------------------------------------------------- helpers
def get(url, **kw):
    for attempt in range(4):
        try:
            headers = {**UA, **kw.pop("headers", {})}
            r = requests.get(url, headers=headers, timeout=30, **kw)
            if r.status_code == 429:
                time.sleep(3 * (attempt + 1))
                continue
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            if attempt == 3:
                print(f"  ! {url[:90]}: {e}", file=sys.stderr)
                return None
            time.sleep(2 * (attempt + 1))
    return None


def norm_title(t):
    t = unicodedata.normalize("NFKD", html.unescape(t or "")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def norm_doi(d):
    if not d:
        return None
    d = d.strip().lower()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)
    return d or None


def slugify(s, n=8):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "-".join(re.findall(r"[a-z0-9]+", s)[:n])


def is_me(name):
    n = norm_title(name)
    return bool(re.fullmatch(r"(j|jf|j f|joseph|joseph f|joseph francis) hayes|hayes (j|jf|j f|joseph|joseph f)", n))


def clean_authors(names):
    return [ME if is_me(a) else re.sub(r"\s+", " ", a).strip() for a in names if a and a.strip()]


def similar(a, b):
    return difflib.SequenceMatcher(None, norm_title(a), norm_title(b)).ratio()


def is_preprint_venue(v):
    return bool(PREPRINT_SERVERS.search(v or ""))


# ---------------------------------------------------------------- sources
def orcid_works():
    r = get(f"https://pub.orcid.org/v3.0/{ORCID}/works", headers={**UA, "Accept": "application/json"})
    if not r:
        return []
    out = []
    for g in r.json().get("group", []):
        s = g["work-summary"][0]
        ids = {e["external-id-type"]: e["external-id-value"] for e in (g.get("external-ids", {}) or {}).get("external-id", [])}
        year = ((s.get("publication-date") or {}).get("year") or {}).get("value")
        out.append({
            "title": re.sub(r"<[^>]+>", "", ((s.get("title") or {}).get("title") or {}).get("value", "")).strip(),
            "doi": norm_doi(ids.get("doi")),
            "pmid": ids.get("pmid"),
            "year": int(year) if year else None,
            "orcid_type": s.get("type"),
            "venue": (s.get("journal-title") or {}).get("value") if s.get("journal-title") else None,
        })
    return out


def pubmed_search(days):
    r = get(f"{EUTILS}/esearch.fcgi", params={"db": "pubmed", "term": PUBMED_QUERY, "retmax": 400,
                                               "datetype": "edat", "reldate": days, "retmode": "json"})
    return r.json()["esearchresult"]["idlist"] if r else []


def pubmed_fetch(pmids):
    """Return {pmid: record} with title, authors, venue, year, doi, pmcid, abstract and a UCL check."""
    out = {}
    pmids = list(dict.fromkeys(pmids))
    for i in range(0, len(pmids), 150):
        r = get(f"{EUTILS}/efetch.fcgi", params={"db": "pubmed", "id": ",".join(pmids[i:i + 150]), "retmode": "xml"})
        if not r:
            continue
        root = ET.fromstring(r.content)
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID")
            a = art.find(".//Article")
            title = "".join(a.find("ArticleTitle").itertext()).strip() if a.find("ArticleTitle") is not None else ""
            authors, ucl_me = [], False
            for au in a.findall(".//Author"):
                last, fore = au.findtext("LastName"), au.findtext("ForeName") or au.findtext("Initials") or ""
                if not last:
                    coll = au.findtext("CollectiveName")
                    if coll:
                        authors.append(coll)
                    continue
                name = f"{fore} {last}".strip()
                affs = " ".join(x.text or "" for x in au.findall(".//Affiliation"))
                if last.lower() == "hayes" and (fore or "").upper().startswith("J"):
                    if re.search(r"University College London|\bUCL\b|North London NHS|Camden and Islington", affs, re.I):
                        ucl_me = True
                authors.append(name)
            abstract = "\n\n".join("".join(t.itertext()).strip() for t in a.findall(".//Abstract/AbstractText")) or None
            year = art.findtext(".//JournalIssue/PubDate/Year") or (art.findtext(".//JournalIssue/PubDate/MedlineDate") or "")[:4] \
                or art.findtext(".//ArticleDate/Year")
            ids = {x.get("IdType"): x.text for x in art.findall(".//PubmedData/ArticleIdList/ArticleId")}
            ptypes = [x.text or "" for x in a.findall(".//PublicationType")]
            out[pmid] = {
                "title": title.rstrip("."),
                "authors": authors,
                "venue": a.findtext(".//Journal/Title"),
                "volume": a.findtext(".//JournalIssue/Volume"),
                "pages": a.findtext(".//Pagination/MedlinePgn"),
                "year": int(year) if year and year.isdigit() else None,
                "doi": norm_doi(ids.get("doi")),
                "pmid": pmid,
                "pmcid": ids.get("pmc"),
                "abstract": abstract,
                "ucl_me": ucl_me,
                "pubtypes": ptypes,
            }
        time.sleep(0.4)
    return out


def crossref(doi):
    r = get(f"https://api.crossref.org/works/{requests.utils.quote(doi)}")
    if not r:
        return None
    m = r.json()["message"]
    year = None
    for k in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(k) or {}).get("date-parts") or [[None]]
        if parts[0][0]:
            year = parts[0][0]
            break
    authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() or a.get("name", "") for a in m.get("author", [])]
    abstract = re.sub(r"<[^>]+>", "", m.get("abstract") or "").strip() or None
    abstract = re.sub(r"^\s*Abstract\s*", "", abstract) if abstract else None
    venue = (m.get("container-title") or [None])[0] or (m.get("institution") or [{}])[0].get("name") or m.get("publisher")
    return {"title": (m.get("title") or [""])[0].rstrip("."), "authors": authors, "venue": venue, "year": year,
            "volume": m.get("volume"), "pages": m.get("page"), "doi": norm_doi(doi), "abstract": abstract,
            "crossref_type": m.get("type"), "subtype": m.get("subtype")}


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--enrich", action="store_true", help="fill in missing abstracts, PubMed and PMC IDs")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--days", type=int, default=PUBMED_DAYS)
    args = ap.parse_args()

    raw = DATA.read_text()
    header = "".join(l + "\n" for l in raw.splitlines() if l.startswith("#"))
    pubs = yaml.safe_load(raw) or []
    by_doi = {norm_doi(p.get("doi")): p for p in pubs if p.get("doi")}
    by_pmid = {str(p["pmid"]): p for p in pubs if p.get("pmid")}
    by_title = {norm_title(p["title"]): p for p in pubs}
    ignored = {norm_doi(d) for d in yaml.safe_load((ROOT / "data" / "ignore.yml").read_text() or "[]") or []} \
        if (ROOT / "data" / "ignore.yml").exists() else set()
    projects = load_project_keywords()

    def find(rec):
        if rec.get("doi") and rec["doi"] in by_doi:
            return by_doi[rec["doi"]]
        if rec.get("pmid") and str(rec["pmid"]) in by_pmid:
            return by_pmid[str(rec["pmid"])]
        t = norm_title(rec.get("title"))
        if t in by_title:
            return by_title[t]
        best = max(pubs, key=lambda p: similar(p["title"], rec.get("title", "")), default=None)
        if best and similar(best["title"], rec.get("title", "")) > 0.93:
            return best
        return None

    added, upgraded, enriched, skipped = [], [], [], []

    # 1. candidates from ORCID and PubMed
    print("Reading ORCID...")
    candidates = []
    for w in orcid_works():
        kind = ORCID_TYPES.get(w["orcid_type"], None)
        if kind in (None, "abstract") or SKIP_TITLE.search(w["title"] or ""):
            continue
        candidates.append({**w, "type": kind, "source": "ORCID"})
    print(f"  {len(candidates)} works on ORCID")
    print("Searching PubMed...")
    pm_ids = pubmed_search(args.days)
    pm = pubmed_fetch(pm_ids) if pm_ids else {}
    for pid, rec in pm.items():
        if not rec["ucl_me"] or SKIP_TITLE.search(rec["title"]) or any(t in ("Published Erratum", "Comment") for t in rec["pubtypes"]):
            continue
        candidates.append({**rec, "type": "article", "source": "PubMed"})
    print(f"  {len(pm)} PubMed records checked")

    seen = set()
    for c in candidates:
        key = c.get("doi") or norm_title(c.get("title"))
        if not key or key in seen or (c.get("doi") and c["doi"] in ignored):
            continue
        seen.add(key)
        existing = find(c)
        if existing:
            # A published version of something listed as a preprint: upgrade in place.
            if existing.get("type") == "preprint" and c["type"] == "article" and c.get("doi") and \
                    norm_doi(existing.get("doi")) != c["doi"] and not is_preprint_venue(c.get("venue")):
                full = complete(c, pm)
                if full and not is_preprint_venue(full.get("venue")):
                    old = dict(existing)
                    existing.update({k: v for k, v in full.items() if v and k in
                                     ("title", "authors", "venue", "year", "volume", "pages", "doi", "pmid", "pmcid", "abstract")})
                    existing["authors"] = clean_authors(existing["authors"])
                    existing["type"] = "article"
                    upgraded.append((old, existing))
            continue
        # A preprint of something whose published version is already listed: skip.
        if (c["type"] == "preprint" or is_preprint_venue(c.get("venue"))) and \
                any(similar(p["title"], c.get("title", "")) > 0.8 for p in pubs):
            continue
        # Also catch a published paper whose preprint is listed under a different title.
        full = complete(c, pm)
        if full and is_preprint_venue(full.get("venue")) and any(similar(p["title"], full["title"]) > 0.8 for p in pubs):
            continue
        if not full or not full.get("title") or not full.get("year"):
            skipped.append((c, "missing details"))
            continue
        full["title"] = re.sub(r"<[^>]+>", "", html.unescape(full["title"])).strip()
        if SKIP_TITLE.search(full["title"]):
            continue
        if not any(is_me(a) for a in full.get("authors", [])) and c["source"] != "ORCID":
            skipped.append((c, "Joseph Hayes not in author list"))
            continue
        pre = [p for p in pubs if p.get("type") == "preprint" and similar(p["title"], full["title"]) > 0.8]
        if pre and c["type"] == "article" and not is_preprint_venue(full.get("venue")):
            old = dict(pre[0])
            pre[0].update({k: v for k, v in full.items() if v and k in
                           ("title", "authors", "venue", "year", "volume", "pages", "doi", "pmid", "pmcid", "abstract")})
            pre[0]["authors"] = clean_authors(pre[0]["authors"])
            pre[0]["type"] = "article"
            upgraded.append((old, pre[0]))
            continue
        entry = make_entry(full, c["type"] if not is_preprint_venue(full.get("venue")) else "preprint", pubs, projects)
        pubs.append(entry)
        by_title[norm_title(entry["title"])] = entry
        if entry.get("doi"):
            by_doi[entry["doi"]] = entry
        added.append((entry, c["source"]))

    # 2. optional enrichment of existing entries
    if args.enrich:
        need = [p for p in pubs if p.get("doi") and (not p.get("pmid") or not p.get("abstract") or not p.get("pmcid"))]
        print(f"Enriching {len(need)} entries...")
        conv = idconv([p["doi"] for p in need if not p.get("pmid") or not p.get("pmcid")])
        for p in need:
            info = conv.get(norm_doi(p["doi"]), {})
            for k in ("pmid", "pmcid"):
                if not p.get(k) and info.get(k):
                    p[k] = info[k]
                    enriched.append((p, k))
        recs = pubmed_fetch([str(p["pmid"]) for p in pubs if p.get("pmid") and not p.get("abstract")])
        for p in pubs:
            r = recs.get(str(p.get("pmid")))
            if r and r.get("abstract") and not p.get("abstract"):
                p["abstract"] = r["abstract"]
                enriched.append((p, "abstract"))

    pubs.sort(key=lambda p: (-int(p["year"]), p["title"].lower()))
    write_report(added, upgraded, enriched, skipped)
    if args.dry_run:
        print("Dry run: nothing written.")
        return
    if added or upgraded or enriched:
        DATA.write_text(header + yaml.safe_dump(pubs, sort_keys=False, allow_unicode=True, width=1000))
    print(f"Done: {len(added)} added, {len(upgraded)} upgraded, {len(enriched)} fields filled.")


def complete(c, pm):
    """Full record for a candidate: PubMed first, then Crossref, then ORCID's own fields."""
    rec = None
    if c.get("pmid") and str(c["pmid"]) in pm:
        rec = pm[str(c["pmid"])]
    elif c.get("authors"):
        rec = c
    if not rec and c.get("doi"):
        found = [r for r in pm.values() if r.get("doi") == c["doi"]]
        rec = found[0] if found else None
    if not rec and c.get("doi"):
        rec = crossref(c["doi"])
        if rec and rec.get("crossref_type") == "posted-content":
            c["type"] = "preprint"
        time.sleep(0.3)
    if not rec:
        return None
    out = dict(rec)
    out.setdefault("year", c.get("year"))
    out["year"] = out.get("year") or c.get("year")
    out["doi"] = out.get("doi") or c.get("doi")
    out["pmid"] = out.get("pmid") or c.get("pmid")
    return out


def idconv(dois):
    out = {}
    for i in range(0, len(dois), 150):
        chunk = dois[i:i + 150]
        r = get("https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/",
                params={"ids": ",".join(chunk), "format": "json", "tool": "aimh-lab-website", "idtype": "doi"})
        if not r:
            continue
        for rec in r.json().get("records", []):
            out[norm_doi(rec.get("doi"))] = {"pmid": rec.get("pmid"), "pmcid": rec.get("pmcid")}
        time.sleep(0.4)
    return out


def load_project_keywords():
    out = {}
    for f in (ROOT / "projects").glob("*/index.qmd"):
        m = re.search(r"^---\n(.*?)\n---", f.read_text(), re.S)
        meta = yaml.safe_load(m.group(1)) if m else {}
        if meta.get("match-terms"):
            out[meta.get("project-id", f.parent.name)] = [k.lower() for k in meta["match-terms"]]
    return out


def make_entry(r, kind, pubs, projects):
    used = {p["id"] for p in pubs}
    base = f"{slugify(r['title'])}-{r['year']}"
    pid, i = base, 2
    while pid in used:
        pid, i = f"{base}-{i}", i + 1
    e = {"id": pid, "title": r["title"].strip(), "authors": clean_authors(r.get("authors", [])),
         "venue": r.get("venue"), "year": int(r["year"]), "type": kind}
    for k in ("volume", "pages", "doi", "pmid", "pmcid"):
        if r.get(k):
            e[k] = str(r[k])
    text = (e["title"] + " " + (r.get("abstract") or "")).lower()
    tags = sorted(pid_ for pid_, kws in projects.items() if any(k in text for k in kws))
    if tags:
        e["projects"] = tags
    if r.get("abstract"):
        e["abstract"] = r["abstract"]
    e["added"] = dt.date.today().isoformat()
    return e


def write_report(added, upgraded, enriched, skipped):
    lines = []
    n = len(added) + len(upgraded)
    lines.append(f"**{len(added)} new publication{'s' if len(added) != 1 else ''}**"
                 + (f" and **{len(upgraded)} preprint{'s' if len(upgraded) != 1 else ''} now published**" if upgraded else "")
                 + " found." if n else "No new publications found.")
    if added:
        lines.append("\n### New")
        for e, src in added:
            link = f"https://doi.org/{e['doi']}" if e.get("doi") else ""
            proj = f" — added to: {', '.join(e['projects'])}" if e.get("projects") else " — not matched to a project"
            lines.append(f"- [{e['title']}]({link}) ({e.get('venue')}, {e['year']}). Found via {src}.{proj}")
    if upgraded:
        lines.append("\n### Preprints replaced by the published version")
        for old, new in upgraded:
            lines.append(f"- {new['title']}: {old.get('venue')} → {new.get('venue')} ({new['year']}), https://doi.org/{new.get('doi')}")
    if enriched:
        lines.append(f"\n### Details filled in\n- {len(enriched)} missing abstracts or PubMed/PMC IDs added.")
    if skipped:
        lines.append("\n<details><summary>Checked but not added</summary>\n")
        for c, why in skipped[:30]:
            lines.append(f"- {c.get('title', '')[:120]} ({why})")
        lines.append("\n</details>")
    lines.append("\nTo leave a paper out for good, delete it from `data/publications.yml` in this pull request and "
                 "add its DOI to `data/ignore.yml`.")
    REPORT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
