"""NAS Lab homepage builder.

data/*.yml (content) + templates/*.html (layout) -> _site/ (static website)
Usage: python build.py
"""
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
PAGES = ["index", "people", "research", "funding", "publications", "news", "gallery", "contact"]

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


def main():
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    env.filters["pi"] = highlight_pi
    env.filters["by_year"] = by_year

    lab = load("lab")
    people = load("people")
    ctx = dict(
        lab=lab,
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
    # 404 page (GitHub Pages serves it for unknown paths, e.g. old /subList/... links)
    (OUT / "404.html").write_text(env.get_template("404.html").render(page="404", **ctx), encoding="utf-8")

    # Search engine files
    base = lab.get("site_url", "").rstrip("/")
    if base:
        today = datetime.date.today().isoformat()
        urls = "".join(
            f"  <url><loc>{base}/{'' if p == 'index' else p + '.html'}</loc><lastmod>{today}</lastmod></url>\n"
            for p in PAGES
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
