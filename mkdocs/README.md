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
make sumi          # python3 mkdocs/convert.py && mkdocs build  -> site/
make sumi-serve    # the same, then mkdocs serve
```

| File | What it does |
| --- | --- |
| `mkdocs.yml` | Site, languages (English at `/`, Chinese at `/zh-cn/`), theme, plugins. |
| `mkdocs/convert.py` | Writes `.mkdocs/docs/` from `content/`: `index.md` (Chinese) becomes `index.zh-cn.md`, `index.en.md` becomes `index.md`; `summary` becomes `description`; the shortcodes become HTML; portfolio entries go into the Projects page's front matter. |
| `mkdocs/hooks.py` | Page-bundle posts in `posts/` and `misc/`; tag, series, category and author pages; RSS at `/index.xml` and per section, tag and series; `aliases` and the `/en/…` redirects; related posts, the post footer and the giscus term; Hugo's reading time. |
| `mkdocs/overrides/` | The home, list, tags, projects, about and post templates, ported from `layouts/`. |
| `mkdocs/assets/css/sumi-evergreen.css` | Blowfish's body box, Sumi's variables on Evergreen, and Sumi's header, article, table of contents and footer drawn as Blowfish drew them. |

`content/` stays the source while both builds exist: `.mkdocs/` and `site/` are
generated and ignored by Git. `mkdocs serve` does not re-run the converter, so
after editing a post run `make sumi-serve` again.

Not carried over yet: Google Analytics and its click events
(`layouts/partials/analytics/ga.html`, `extend-footer.html`), and the Blowfish
search (Sumi's own search replaces it).
