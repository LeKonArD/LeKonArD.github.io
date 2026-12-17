"""HTML for the publication list, rendered at build time so search engines can index it."""
from html import escape
from itertools import groupby

from bibtex import bibtex_entry, short_name

ME = "L. Konle"


def authors_html(authors):
    return escape(", ".join(map(short_name, authors))).replace(ME, f"<b>{ME}</b>")


def link_label(url):
    return "pdf" if url.endswith(".pdf") else "link"


def meta_html(pub):
    parts = [f'<span class="v">{escape(pub["venue"])}</span>']
    if pub.get("note"):
        parts.append(f'<span class="nt">{escape(pub["note"])}</span>')
    if pub.get("doi"):
        parts.append(f'<a href="https://doi.org/{escape(pub["doi"])}">doi</a>')
    if pub.get("url"):
        parts.append(f'<a href="{escape(pub["url"])}">{link_label(pub["url"])}</a>')
    parts.append('<button class="bt" aria-expanded="false">bibtex</button>')
    return "".join(parts)


def pub_html(pub, key):
    return (f'<div class="pub" id="{key}">'
            f'<div class="t" lang="{pub["lang"]}">{escape(pub["title"])}</div>'
            f'<div class="a">{authors_html(pub["authors"])}</div>'
            f'<div class="meta">{meta_html(pub)}</div>'
            f'<div class="bib" hidden><pre>{escape(bibtex_entry(pub, key))}</pre><button class="cp">copy</button></div>'
            f'</div>')


def publications_html(pubs, keys):
    pairs = sorted(zip(pubs, keys), key=lambda pk: -pk[0]["year"])
    blocks = []
    for year, group in groupby(pairs, key=lambda pk: pk[0]["year"]):
        entries = "\n".join(pub_html(p, k) for p, k in group)
        blocks.append(f'<div class="year"><div class="y">{year}</div><div>\n{entries}\n</div></div>')
    return "\n".join(blocks)
