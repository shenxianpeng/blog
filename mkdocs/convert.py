"""Turn the Hugo site in content/ into an MkDocs NG docs directory.

    python mkdocs/convert.py            # writes .mkdocs/docs/

The Hugo content stays the source of truth while both builds exist. This
script only renames and rewrites copies:

  index.md / _index.md        (Chinese)  ->  index.zh-cn.md
  index.en.md / _index.en.md  (English)  ->  index.md

English is the default language of the site (built at /), Chinese is built
into /zh-cn/, as with Hugo. With MkDocs NG's suffix naming, an English page
is the unsuffixed file and a Chinese one carries `.zh-cn`. A post that has
only a Chinese version therefore exists only on the Chinese site, which is
what Hugo did.

Front matter: `summary` becomes `description`, `author` becomes `authors`;
the rest is kept (tags, series, aliases, date). Portfolio entries, which are
not pages in Hugo, are folded into the Projects page's front matter. The few
shortcodes are rewritten to HTML.

Files that Hugo takes from assets/ and static/ are copied to where the
templates expect them.
"""

from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
OUT = ROOT / '.mkdocs' / 'docs'
LANGS = {'en': '', 'zh-cn': '.zh-cn'}  # language -> suffix in the output
TODAY = dt.date.today()

# `fig.en.png` would be read by MkDocs NG as the English version of `fig.png`.
IMG_EN_RE = re.compile(r'\.en\.(png|jpe?g|gif|svg|webp|avif)\b', re.I)

FM_RE = re.compile(r'\A---\s*\n(.*?)\n---\s*\n?', re.S)


def split_front_matter(text: str) -> tuple[dict, str]:
    m = FM_RE.match(text)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, text[m.end():]


def dump(meta: dict, body: str) -> str:
    fm = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
    return f'---\n{fm}---\n\n{body.lstrip()}'


def lang_of(name: str) -> tuple[str, str]:
    """`index.en.md` -> ('index', 'en'); `index.md` -> ('index', 'zh-cn')."""
    stem = name[:-3]
    if stem.endswith('.en'):
        return stem[:-3], 'en'
    return stem, 'zh-cn'


def as_date(value) -> dt.date | None:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


# --- shortcodes ---------------------------------------------------------------

PIPELINE = yaml.safe_load((ROOT / 'data' / 'pipeline.yaml').read_text(encoding='utf-8'))


def pipeline_html(lang: str) -> str:
    label = PIPELINE['label'].get(lang) or PIPELINE['label']['en']
    steps = []
    for s in PIPELINE['stages']:
        links = ''.join(f'<a href="{p["url"]}">{p["name"]}</a>' for p in s['projects'])
        steps.append(f'<div class="pipeline-step" role="listitem"><span class="pipeline-stage">{s["stage"]}</span>'
                     f'<span class="pipeline-projects">{links}</span></div>')
    return f'<div class="pipeline" role="list" aria-label="{label}">{"".join(steps)}</div>'


def shortcodes(body: str, lang: str) -> str:
    body = re.sub(r'\{\{<\s*pipeline\s*>\}\}', lambda m: pipeline_html(lang), body)
    body = re.sub(r'\{\{<\s*gallery\s*>\}\}', '<div class="gallery" markdown="0">', body)
    body = re.sub(r'\{\{<\s*/gallery\s*>\}\}', '</div>', body)

    def figure(m: re.Match) -> str:
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        src = attrs.get('src', '')
        if src.startswith('img/'):
            src = '/' + src
        return (f'<figure class="{attrs.get("class", "")}"><img src="{src}" alt="{attrs.get("alt", "")}">'
                + (f'<figcaption>{attrs["caption"]}</figcaption>' if attrs.get('caption') else '') + '</figure>')

    body = re.sub(r'\{\{<\s*figure\s+(.*?)>\}\}', figure, body)
    return body


# --- pages ----------------------------------------------------------------------

def convert_page(src: Path, dest: Path, lang: str, section: str) -> dict | None:
    meta, body = split_front_matter(src.read_text(encoding='utf-8'))
    if meta.get('draft'):
        return None
    date = as_date(meta.get('date'))
    if date and date > TODAY:
        return None  # buildFuture = false
    build = meta.get('build') or {}
    if isinstance(build, dict) and str(build.get('render')).lower() in ('false', 'never'):
        return meta  # portfolio entries: data, not pages

    out = dict(meta)
    if 'summary' in out:
        out['description'] = str(out.pop('summary')).strip()
    if 'author' in out and 'authors' not in out:
        a = out.pop('author')
        out['authors'] = a if isinstance(a, list) else [a]
    authors = [a for a in (out.get('authors') or []) if a]
    if authors:
        out['authors'] = authors
    else:
        out.pop('authors', None)
    if date:
        out['date'] = date
    lastmod = as_date(meta.get('lastmod'))
    if lastmod and date and lastmod > date:
        out['updated'] = lastmod
    if section in ('posts', 'misc'):
        out['section'] = section
    # Hugo display switches with no meaning here.
    for k in list(out):
        if k.startswith('show') or k in ('sharingLinks', 'translate', 'build', 'lastmod'):
            out.pop(k, None)
    dest.parent.mkdir(parents=True, exist_ok=True)
    body = IMG_EN_RE.sub(r'_en.\1', shortcodes(body, lang))
    dest.write_text(dump(out, body), encoding='utf-8')
    return out


def link_or_copy(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.unlink()
    try:
        os.link(src, dest)
    except OSError:
        shutil.copy2(src, dest)


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    portfolio: dict[str, list[dict]] = {lang: [] for lang in LANGS}

    for src in sorted(CONTENT.rglob('*')):
        if src.is_dir():
            continue
        rel = src.relative_to(CONTENT)
        parts = rel.parts
        section = parts[0] if len(parts) > 1 else ''
        if section == 'authors' or (section == 'tags' and not src.name.startswith('_index')):
            continue  # generated by the hooks
        if src.suffix != '.md':
            link_or_copy(src, OUT / rel.parent / IMG_EN_RE.sub(r'_en.\1', src.name))
            continue
        stem, lang = lang_of(src.name)
        if stem == '_index':
            stem = 'index'
        dest = OUT / rel.parent / f'{stem}{LANGS[lang]}.md'
        meta = convert_page(src, dest, lang, section)
        if meta is not None and section == 'portfolio' and len(parts) == 3 and not dest.exists():
            entry = {k: meta.get(k) for k in ('title', 'stage', 'weight', 'externalUrl', 'label', 'summary')}
            entry['summary'] = str(entry.get('summary') or '').strip()
            portfolio[lang].append(entry)

    # Pages with a template of their own (mkdocs/overrides/).
    templates = {'index': 'home.html', 'posts/index': 'list.html', 'misc/index': 'list.html',
                 'about/index': 'about.html', 'tags/index': 'tags.html'}
    for stem, template in templates.items():
        for suffix in LANGS.values():
            page = OUT / f'{stem}{suffix}.md'
            if page.exists():
                meta, body = split_front_matter(page.read_text(encoding='utf-8'))
                meta['template'] = template
                page.write_text(dump(meta, body), encoding='utf-8')

    # The Projects page gets its entries as front matter.
    for lang, items in portfolio.items():
        page = OUT / 'portfolio' / f'index{LANGS[lang]}.md'
        meta, body = split_front_matter(page.read_text(encoding='utf-8'))
        meta['template'] = 'projects.html'
        meta['projects'] = sorted(items, key=lambda e: (e.get('weight') or 0, e.get('title') or ''))
        page.write_text(dump(meta, body), encoding='utf-8')

    # Hugo's assets/ and static/.
    for src in (ROOT / 'assets' / 'img').rglob('*'):
        if src.is_file():
            link_or_copy(src, OUT / 'img' / src.relative_to(ROOT / 'assets' / 'img'))
    for name in ('custom.css', 'schemes/evergreen.css'):
        link_or_copy(ROOT / 'assets' / 'css' / name, OUT / 'assets' / 'css' / name)
    for src in (ROOT / 'static').rglob('*'):
        if src.is_file():
            link_or_copy(src, OUT / src.relative_to(ROOT / 'static'))
    for src in (ROOT / 'mkdocs' / 'assets').rglob('*'):
        if src.is_file():
            link_or_copy(src, OUT / 'assets' / src.relative_to(ROOT / 'mkdocs' / 'assets'))
    print(f'Wrote {OUT.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
