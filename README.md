# aiMH Lab website

Source for **www.aimh-lab.com**, the website of the aiMH Lab (Applied Informatics for Mental Health) in the UCL Division of Psychiatry.

The site is built with [Quarto](https://quarto.org). Every page is a plain text file in this repository. When a change is merged into `main`, GitHub rebuilds the site and publishes it within about two minutes.

## Common jobs

### Add a news item

Add a file to `news/posts/`, named with the date and a few words, for example `news/posts/2027-02-14-new-paper-in-bjpsych.qmd`:

```markdown
---
title: "New paper in the British Journal of Psychiatry"
date: "2027-02-14"
description: "One or two sentences. This is what appears on the News page, the home page and in the news feed."
link: https://doi.org/10.xxxx/xxxxx
---

The same sentences, and any more detail you want on the item's own page.

[Read the paper](https://doi.org/10.xxxx/xxxxx)
```

The newest three items appear on the home page automatically. Every item also goes into the news feed at `/news/index.xml`, which can feed LinkedIn.

### Add or update a person

Each person has a folder in `people/` with an `index.qmd` file. Copy an existing one and change it. The fields at the top control the People page:

- `group`: `team`, `phd` or `alumni`
- `order`: position within the group (lower comes first)
- `role`: the line shown under the name
- `image`: a square photo in `assets/img/people/` (at least 300 × 300 pixels)

To move someone to alumni, change `group` to `alumni` and update `role`, for example `(2022-2026) Wellcome-funded PhD student`.

### Publications

Publications are listed in `data/publications.yml`. **You do not normally need to edit it.**

Every Monday a GitHub Action (`.github/workflows/update-publications.yml`) checks Joseph Hayes's ORCID record and PubMed. If it finds new papers, or a published version of a listed preprint, it opens a pull request called *New publications for the website* that lists what it found. Read the list, then:

- **Merge** the pull request to publish them, or
- delete any wrong entry from `data/publications.yml` in the pull request first. To stop a paper coming back, add its DOI to `data/ignore.yml`.

To add a paper by hand, copy an existing entry in `data/publications.yml`. The `projects` field puts a paper on project pages, using each project's `project-id`.

To run the check yourself: *Actions* tab → *Weekly publications update* → *Run workflow*.

### Project pages

Each project is a folder in `projects/`. The fields at the top set the tile on the home and Projects pages (`description`, `order`), its picture (`art`, a name from `scripts/art.py`), its colour (`colour`: aubergine, plum, teal, lilac, mint or pale), the preview picture for shared links (`image`) and the `match-terms` the weekly update uses to suggest which project a new paper belongs to.

## Preview on your own computer

You need [Quarto](https://quarto.org/docs/get-started/) and Python 3 with `pyyaml` and `requests`.

```bash
python3 scripts/build.py   # makes the publication pages and lists
quarto preview             # opens the site in your browser and refreshes as you edit
```

## How it fits together

| Path | What it is |
|---|---|
| `_quarto.yml` | Site settings |
| `scripts/theme.py` | The design: menu, banners, tiles, contact details and footer around every page |
| `scripts/art.py` | The pictures |
| `assets/site.css` | Colours, fonts and layout |
| `assets/page.lua` | Adds person headers and news dates from each page's front matter |
| `_listings/` | Templates for the news list, project tiles and people grid |
| `scripts/build.py` | Makes a page for every publication and the lists on the Publications, project and home pages |
| `scripts/update_publications.py` | The weekly ORCID and PubMed check |
| `data/` | Publications list and the ignore list |
| `CNAME` | Tells GitHub Pages the site lives at www.aimh-lab.com |

Old Owlstown addresses (such as `/projects/1641` or `/pages/2900-work`) redirect to the new pages, so existing links and search results keep working.
