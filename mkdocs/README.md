# The blog on MkDocs NG + Sumi

A second build of this site with [MkDocs NG](https://github.com/mkdocs-ng/mkdocs)
and the [Sumi](https://github.com/mkdocs-ng/mkdocs-sumi) theme, from the same
`content/`. It keeps every URL of the Hugo site and draws the same pages with
the same CSS (`assets/css/custom.css` and `schemes/evergreen.css`, unchanged).
What it adds is Sumi's page menu: **复制排版 / Copy with formatting** pastes a
post into the WeChat Official Accounts editor with its layout, plus Copy as
Markdown, the bilingual view and Sumi's search.

```sh
pip install -r mkdocs/requirements.txt
mkdocs build       # -> site/   (or: make sumi)
mkdocs serve       # live preview (or: make sumi-serve)
```

Why there is a converter at all: while Hugo still builds the live site, both
builds read the same `content/`, and they disagree on one thing, the file
names. In Hugo `index.md` is the Chinese page and `index.en.md` the English
one. In MkDocs NG an unsuffixed `index.md` belongs to the default language,
English, and Chinese would be `index.zh-cn.md`. Renaming the files in
`content/` would break the Hugo build and the WeChat, dev.to and Medium sync
workflows, so `mkdocs/convert.py` writes renamed copies to `.mkdocs/docs/`
instead. `mkdocs build` runs it first (the `on_config` hook), so there is no
extra step. Once the site moves to MkDocs for good, the files can be renamed
once and the converter deleted.

| File | What it does |
| --- | --- |
| `mkdocs.yml` | Site, languages (English at `/`, Chinese at `/zh-cn/`), theme, plugins. |
| `mkdocs/convert.py` | Writes `.mkdocs/docs/` from `content/`: `index.md` (Chinese) becomes `index.zh-cn.md`, `index.en.md` becomes `index.md`; `summary` becomes `description`; the shortcodes become HTML; portfolio entries go into the Projects page's front matter. |
| `mkdocs/hooks.py` | Page-bundle posts in `posts/` and `misc/`; tag, series, category and author pages; RSS at `/index.xml` and per section, tag and series; `aliases` and the `/en/…` redirects; related posts, the post footer and the giscus term; Hugo's reading time. |
| `mkdocs/overrides/` | The home, list, tags, projects, about, now and post templates, ported from `layouts/`. |
| `mkdocs/assets/css/blowfish-prose.css` | Blowfish's article typography and Chroma's code colours, copied once from the Hugo build. |
| `mkdocs/assets/css/sumi-evergreen.css` | Blowfish's body box, Sumi's variables on Evergreen, and Sumi's header, article, table of contents and footer drawn as Blowfish drew them. |

`content/` stays the source while both builds exist: `.mkdocs/docs/` and
`site/` are generated and ignored by Git (only `.mkdocs/docs/.keep` is
committed, because MkDocs wants its docs directory to exist before the hooks
run). `mkdocs serve` watches `content/`, `data/`, `static/`, `assets/` and
`mkdocs/`, and the converter rewrites only the files that changed.

Google Analytics and its click events are in
`mkdocs/overrides/partials/analytics.html` and only send from
shenxianpeng.dev, never from a preview. The article typography is Blowfish's
own (`mkdocs/assets/css/blowfish-prose.css`, copied from the Hugo build's CSS
bundle, with Chroma's GitHub code colours). Different on purpose: Sumi's page
menu (复制排版 for WeChat, Copy as Markdown, the bilingual view) and Sumi's
search in place of Blowfish's.
