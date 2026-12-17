# lekonard.github.io

Academic homepage of Leonard Konle, served by GitHub Pages from `docs/`.

## Build

```bash
uv run python scripts/build.py
```

This writes `docs/index.html`, `docs/publications.bib` and copies everything in `assets/` to `docs/`.

## Editing content

| What | Where |
|---|---|
| Publications (also generates BibTeX) | `content/publications.json` |
| Text used by the complexity slider | `content/statement.txt` |
| Bio, teaching, reviewing, links | `templates/index.html` |
| Styles / interactivity | `assets/style.css`, `assets/main.js` |

Changing `statement.txt` recomputes the GPT-2 BPE tokens and, on the first build, the idf weights
(20 Newsgroups, cached in `content/idf_cache.json`).

## Publication fields

`type` (BibTeX entry type), `year`, `lang` (`en`/`de`), `authors` (`"Family, Given"`), `title`, `venue`
(short line shown on the page) and optionally `booktitle`, `journal`, `editor`, `series`, `volume`,
`number`, `pages`, `publisher`, `address`, `doi`, `url`, `note`.

## Deploy

Push to `main` of `LeKonArD/LeKonArD.github.io`, then in *Settings → Pages* choose
"Deploy from a branch", branch `main`, folder `/docs`.

Fonts (Literata, IBM Plex Mono) are self-hosted under the SIL Open Font License; see `assets/fonts/`.
Visitor counts: GoatCounter (cookie-free).
