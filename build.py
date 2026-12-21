"""NAS Lab homepage builder.

data/*.yml (content) + templates/*.html (layout) -> _site/ (static website)
Usage: python build.py
"""
import json
import re
import datetime
import shutil
from collections import OrderedDict
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
PAGES = ["index", "people", "research", "facilities", "funding", "publications", "news", "gallery", "contact"]

PI_NAMES = re.compile(
    r"(J\. ?K\. Park\*?|Jong Kyung Park\*?|Jongkyung Park\*?|J\. k\. Park\*?|박종경)"
)


def load(name):
    with open(ROOT / "data" / f"{name}.yml", encoding="utf-8") as f:
        return yaml.safe_load(f) or []


def highlight_pi(text):
    """Bold the PI's name in author lists."""
    return Markup(PI_NAMES.sub(lambda m: f"<strong>{m.group(0)}</strong>", str(escape(text or ""))))


def by_year(items):
    groups = OrderedDict()
    for it in sorted(items, key=lambda x: -int(x.get("year", 0))):
        groups.setdefault(it.get("year"), []).append(it)
    return groups


def structured_data(lab):
    """schema.org JSON-LD for search engines (lab, university, professor, website)."""
    base = lab.get("site_url", "")
    prof = lab.get("professor", {})
    university = {
        "@type": "CollegeOrUniversity",
        "name": lab["university"],
        "alternateName": ["SeoulTech", "서울과학기술대학교"],
        "url": "https://www.seoultech.ac.kr/",
    }
    address = {
        "@type": "PostalAddress",
        "streetAddress": "232 Gongneung-ro, Nowon-gu",
        "addressLocality": "Seoul",
        "postalCode": "01811",
        "addressCountry": "KR",
    }
    person = {
        "@type": "Person",
        "@id": base + "people.html#pi",
        "name": prof.get("name"),
        "alternateName": prof.get("name_ko"),
        "jobTitle": prof.get("title"),
        "email": "mailto:" + prof.get("email", ""),
        "image": base + prof.get("photo", ""),
        "url": base + "people.html",
        "worksFor": university,
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "Korea Advanced Institute of Science and Technology (KAIST)"},
            {"@type": "CollegeOrUniversity", "name": "Yonsei University"},
        ],
    }
    if lab.get("same_as"):
        person["sameAs"] = [x["url"] for x in lab["same_as"]]
    org = {
        "@type": "ResearchOrganization",
        "@id": base + "#lab",
        "name": lab["name"],
        "alternateName": [lab.get("short_name"), lab.get("name_ko")],
        "description": lab.get("intro"),
        "url": base,
        "logo": base + "assets/img/logo.svg",
        "email": "mailto:" + prof.get("email", ""),
        "address": address,
        "parentOrganization": university,
        "founder": {"@id": person["@id"]},
        "employee": {"@id": person["@id"]},
        "knowsAbout": sorted({k for r in lab.get("research", []) for k in r.get("keywords", [])}),
    }
    website = {
        "@type": "WebSite",
        "@id": base + "#website",
        "name": lab.get("short_name"),
        "alternateName": [lab["name"], lab.get("name_ko")],
        "url": base,
        "inLanguage": ["en", "ko"],
        "publisher": {"@id": org["@id"]},
    }
    data = {"@context": "https://schema.org", "@graph": [website, org, person]}
    # "</" must not appear inside a <script> block
    return Markup(json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/"))


def main():
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    env.filters["pi"] = highlight_pi
    env.filters["by_year"] = by_year

    lab = load("lab")
    people = load("people")
    ctx = dict(
        lab=lab,
        jsonld=structured_data(lab) if lab.get("site_url") else "",
        today_ym=datetime.date.today().strftime("%Y.%m"),
        members=people.get("members", []),
        teams=people.get("teams", []),
        alumni=people.get("alumni", []),
        news=sorted(load("news"), key=lambda n: str(n["date"]), reverse=True),
        papers=load("papers"),
        presentations=load("presentations"),
        patents=load("patents"),
        books=load("books"),
        funding_current=[f for f in [f for f in load("funding") if not f.get("hidden")] if f.get("type") != "education" and f["end"] >= datetime.date.today()],
        funding_past=[f for f in [f for f in load("funding") if not f.get("hidden")] if f.get("type") != "education" and f["end"] < datetime.date.today()],
        education=[f for f in [f for f in load("funding") if not f.get("hidden")] if f.get("type") == "education"],
        topics=load("topics_ko"),
        fac=load("facilities"),
        gallery=sorted(load("gallery"), key=lambda a: str(a["date"]), reverse=True),
    )

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copy(ROOT / "templates" / "art" / "logo.svg", OUT / "assets" / "img" / "logo.svg")
    for extra in ["CNAME"]:
        if (ROOT / extra).exists():
            shutil.copy(ROOT / extra, OUT / extra)

    for page in PAGES:
        html = env.get_template(f"{page}.html").render(page=page, **ctx)
        (OUT / f"{page}.html").write_text(html, encoding="utf-8")
    # Korean research topic pages (search entry points for Korean students)
    research = {r["id"]: r for r in lab.get("research", [])}
    published = [p for p in ctx["papers"] if p.get("status") != "submitted" and p.get("venue")]
    for t in ctx["topics"]:
        pat = re.compile(t.get("paper_match", "^$"), re.I)
        t["papers"] = sorted([p for p in published if pat.search(p["title"])], key=lambda p: -int(p["year"]))[:10]
        html = env.get_template("topic.html").render(page=t["slug"], page_lang="ko", t=t, r=research[t["research_id"]], **ctx)
        (OUT / f"{t['slug']}.html").write_text(html, encoding="utf-8")
    # Korean recruitment page (join.html): alumni careers collected from people.yml
    careers = []
    for a in ctx["alumni"]:
        now = (a.get("now") or "").strip()
        if now and now not in careers:
            careers.append(now)
    join = load("join_ko")
    if join:
        html = env.get_template("join.html").render(page="join", page_lang="ko", j=join, careers=careers, **ctx)
        (OUT / "join.html").write_text(html, encoding="utf-8")
    # 404 page (GitHub Pages serves it for unknown paths, e.g. old /subList/... links)
    (OUT / "404.html").write_text(env.get_template("404.html").render(page="404", **ctx), encoding="utf-8")

    # Search engine files
    base = lab.get("site_url", "").rstrip("/")
    if base:
        today = datetime.date.today().isoformat()
        urls = "".join(
            f"  <url><loc>{base}/{'' if p == 'index' else p + '.html'}</loc><lastmod>{today}</lastmod></url>\n"
            for p in PAGES + (["join"] if (OUT / "join.html").exists() else []) + [t["slug"] for t in ctx["topics"]]
        )
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
            encoding="utf-8",
        )
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(PAGES)} pages -> {OUT}")


if __name__ == "__main__":
    main()
