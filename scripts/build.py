"""Build the static site into docs/ (served by GitHub Pages)."""
import datetime
import json
import shutil
from html import escape
from pathlib import Path
from string import Template

from bibtex import bib_keys, bibtex_entry
from render import publications_html
from slider import slider_data

ROOT = Path(__file__).resolve().parent.parent
CONTENT, ASSETS, OUT = ROOT / "content", ROOT / "assets", ROOT / "docs"
SITE_URL = "https://lekonard.github.io/"
LEGAL_PAGES = ["impressum.html", "datenschutz.html"]

PERSON = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "Leonard Konle",
    "jobTitle": "Postdoctoral Researcher in Computational Literary Studies",
    "url": SITE_URL,
    "image": SITE_URL + "konle.jpg",
    "alumniOf": "University of Würzburg",
    "knowsAbout": ["Computational Literary Studies", "Digital Humanities", "Natural Language Processing",
                   "German literature", "Large language models"],
    "sameAs": ["https://scholar.google.com/citations?user=JbLlt5IAAAAJ",
               "https://orcid.org/0000-0001-5833-0414", "https://github.com/LeKonArD"],
}


def load_publications():
    return json.loads((CONTENT / "publications.json").read_text())


def script_json(data):
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def render_index(pubs, keys, statement):
    template = Template((ROOT / "templates" / "index.html").read_text())
    return template.substitute(
        site_url=SITE_URL,
        json_ld=script_json(PERSON),
        statement=escape(statement),
        publications=publications_html(pubs, keys),
        slider_data=script_json(slider_data(statement, CONTENT / "idf_cache.json")),
        year=datetime.date.today().year,
    )


def render_legal_pages():
    year = datetime.date.today().year
    for name in LEGAL_PAGES:
        page = Template((ROOT / "templates" / name).read_text()).substitute(year=year)
        (OUT / name).write_text(page)


def write_bibliography(pubs, keys):
    entries = sorted(zip(pubs, keys), key=lambda pk: -pk[0]["year"])
    (OUT / "publications.bib").write_text("\n\n".join(bibtex_entry(p, k) for p, k in entries) + "\n")


def copy_assets():
    for item in ASSETS.iterdir():
        target = OUT / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)
    (OUT / ".nojekyll").touch()


def main():
    OUT.mkdir(exist_ok=True)
    pubs = load_publications()
    keys = bib_keys(pubs)
    statement = (CONTENT / "statement.txt").read_text().strip()
    copy_assets()
    (OUT / "index.html").write_text(render_index(pubs, keys, statement))
    write_bibliography(pubs, keys)
    render_legal_pages()
    print(f"built {OUT / 'index.html'}: {len(pubs)} publications")


if __name__ == "__main__":
    main()
