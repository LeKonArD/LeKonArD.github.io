import re
import unicodedata

STOPWORDS = {"a", "an", "the", "on", "of", "is", "der", "die", "das", "zum", "zur", "im", "am", "und", "vs"}
FIELD_ORDER = ["booktitle", "journal", "school", "institution", "series_type", "editor",
               "series", "volume", "number", "pages", "publisher", "address", "year", "doi", "url"]
BIB_NAMES = {"series_type": "type"}


def ascii_slug(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", plain.lower())


def first_title_word(title):
    return next(w for w in re.findall(r"[\w-]+", title) if w.lower() not in STOPWORDS)


def bib_keys(pubs):
    seen, keys = set(), []
    for p in pubs:
        key = f"{ascii_slug(p['authors'][0].split(',')[0])}{p['year']}{ascii_slug(first_title_word(p['title']))}"
        while key in seen:
            key += "x"
        seen.add(key)
        keys.append(key)
    return keys


def short_name(full_name):
    family, given = [part.strip() for part in full_name.split(",", 1)]
    initials = " ".join(f"{name[0]}." for name in given.split())
    return f"{initials} {family}"


def field_value(pub, name):
    value = pub[name]
    if isinstance(value, list):
        value = " and ".join(value)
    return str(value).replace("–", "--")


def bibtex_entry(pub, key):
    fields = [("author", " and ".join(pub["authors"])), ("title", "{" + pub["title"].replace("–", "--") + "}")]
    fields += [(BIB_NAMES.get(n, n), field_value(pub, n)) for n in FIELD_ORDER if n in pub and n != "url"]
    if "url" in pub:
        fields.append(("url", absolute_url(pub["url"])))
    body = ",\n".join(f"  {name:<9} = {{{value}}}" for name, value in fields)
    return f"@{pub['type']}{{{key},\n{body}\n}}"


def absolute_url(url, site_url="https://lekonard.github.io/"):
    return url if re.match(r"https?://", url) else site_url + url
