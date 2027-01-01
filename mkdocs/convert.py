"""Turn the Hugo site in content/ into an MkDocs NG docs directory.

`mkdocs build` and `mkdocs serve` run this first (mkdocs/hooks.py,
on_config), so there is no separate step. It can also be run by hand:

    python mkdocs/convert.py            # writes .mkdocs/docs/

Why it exists: while Hugo still builds the live site, both builds read the
same content/, and the two disagree on file names. In Hugo `index.md` is
the Chinese page (a content mount says so); in MkDocs NG an unsuffixed file
belongs to the default language, English. This script only renames and
rewrites copies, so content/ and the Hugo build stay untouched:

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
shortcodes are rewritten to HTML, the About page's {{< progress >}} and
{{< faq >}} from the same data files as in Hugo (data/progress.yaml,
data/faq.yaml).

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
KEEP = OUT / '.keep'  # committed, so that docs_dir exists before this runs
LANGS = {'en': '', 'zh-cn': '.zh-cn'}  # language -> suffix in the output
TODAY = dt.date.today()
SITE = 'https://shenxianpeng.dev/'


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

def pipeline_html(lang: str) -> str:
    PIPELINE = yaml.safe_load((ROOT / 'data' / 'pipeline.yaml').read_text(encoding='utf-8'))
    label = PIPELINE['label'].get(lang) or PIPELINE['label']['en']
    steps = []
    for s in PIPELINE['stages']:
        links = ''.join(f'<a href="{p["url"]}">{p["name"]}</a>' for p in s['projects'])
        steps.append(f'<div class="pipeline-step" role="listitem"><span class="pipeline-stage">{s["stage"]}</span>'
                     f'<span class="pipeline-projects">{links}</span></div>')
    return f'<div class="pipeline" role="list" aria-label="{label}">{"".join(steps)}</div>'


def _data(name: str) -> dict:
    return yaml.safe_load((ROOT / 'data' / f'{name}.yaml').read_text(encoding='utf-8'))


def _pick(value, lang: str) -> str:
    """A `{en: ..., zh-cn: ...}` entry of a data file in the page's language."""
    return (value.get(lang) or value['en']) if isinstance(value, dict) else value


def _page_url(path: str, lang: str) -> str | None:
    """Hugo's site.GetPage + RelPermalink: the page at content/<path> in this
    language, or None when it has no version in it."""
    base = CONTENT / path
    names = ('index.en.md', '_index.en.md') if lang == 'en' else ('index.md', '_index.md')
    if not any((base / n).exists() for n in names):
        return None
    return f"{'/zh-cn' if lang == 'zh-cn' else ''}/{path.strip('/')}/"


def _chinese_pages(section: str):
    """Front matter, directory and year of each published Chinese page of a
    section: what Hugo's RegularPages holds for it."""
    for src in sorted((CONTENT / section).rglob('index.md')):
        meta, _ = split_front_matter(src.read_text(encoding='utf-8'))
        date = as_date(meta.get('date'))
        if meta.get('draft') or not date or date > TODAY:
            continue
        yield meta, src.parent, date.year


def progress_html(lang: str) -> str:
    """{{< progress >}}: layouts/shortcodes/progress.html."""
    d = _data('progress')
    this_year = TODAY.year
    years = range(min(int(i['since']) for i in d['items']), this_year + 1)
    rows = []
    for item in d['items']:
        since, kind, counts = int(item['since']), item.get('count'), {}
        if kind == 'writing':
            for section in ('posts', 'misc'):
                for _, _, year in _chinese_pages(section):
                    counts[year] = counts.get(year, 0) + 1
        elif kind == 'summaries':
            for _, folder, _ in _chinese_pages('misc'):
                m = re.fullmatch(r'(\d{4})-summary', folder.name)
                if m:
                    counts[int(m.group(1))] = counts.get(int(m.group(1)), 0) + 1
        elif kind == 'series':
            for section in ('posts', 'misc'):
                for meta, _, year in _chinese_pages(section):
                    if item['series']['zh-cn'] in (meta.get('series') or []):
                        counts[year] = counts.get(year, 0) + 1
        total = sum(counts.get(y, 0) for y in years)
        if kind and not total:
            continue  # a counted row with nothing to count yet is not drawn
        gaps = [str(y) for y in years if kind and since <= y < this_year and not counts.get(y)]
        cells = []
        for y in years:
            n = counts.get(y, 0)
            if y < since:
                cells.append('<i class="progress-cell"></i>')
            elif y == this_year:
                cells.append(f'<i class="progress-cell is-now" title="{y}"></i>')
            elif not kind:
                cells.append(f'<i class="progress-cell is-done" title="{y}"></i>')
            elif n:
                cells.append(f'<i class="progress-cell is-done" title="{y}: {n}"></i>')
            else:
                cells.append(f'<i class="progress-cell is-empty" title="{y}: 0"></i>')
        name = _pick(item['name'], lang)
        href = item.get('url') or (_page_url(item['page'], lang) if item.get('page') else None)
        if href:
            name = f'<a href="{href}">{name}</a>'
        value = _pick(item['value'], lang).replace('{n}', str(total))
        if item.get('source'):
            value = f'<a href="{item["source"]}">{value}</a>'
        if gaps:
            sep = '、' if lang == 'zh-cn' else ', '
            value += f'<span class="progress-gap">{_pick(item["gap"], lang).replace("{years}", sep.join(gaps))}</span>'
        rows.append(f'<div class="progress-row" role="listitem"><div class="progress-what">'
                    f'<span class="progress-name">{name}</span> '
                    f'<span class="progress-since">{_pick(item["since_text"], lang)}</span></div>'
                    f'<div class="progress-cells" aria-hidden="true">{"".join(cells)}</div>'
                    f'<div class="progress-value">{value}</div></div>')
    checked = as_date(d['checked'])
    date = (f'{checked.year} 年 {checked.month} 月 {checked.day} 日' if lang == 'zh-cn'
            else f'{checked.day} {checked.strftime("%B")} {checked.year}')
    return (f'<div class="progress" role="list" aria-label="{_pick(d["label"], lang)}" style="--progress-years: {len(years)}">'
            f'{"".join(rows)}<div class="progress-axis" aria-hidden="true"><span class="progress-axis-years">'
            f'<span>{years[0]}</span><span>{this_year}</span></span></div></div>\n'
            f'<p class="progress-note">{_pick(d["note"], lang).replace("{date}", date)}</p>')


def faq_html(lang: str) -> str:
    """{{< faq >}}: layouts/shortcodes/faq.html."""
    d = _data('faq')
    items = []
    for item in d['items']:
        links = []
        for source in item.get('sources') or []:
            href = source.get('url') or _page_url(source['page'], lang)
            if href:
                links.append(f'<a href="{href}">{_pick(source["label"], lang)}</a>')
        sources = (f'<p class="faq-sources"><span class="faq-sources-label">{_pick(d["label"], lang)}</span> '
                   f'{" ".join(links)}</p>') if links else ''
        items.append(f'<section class="faq-item" id="faq-{item["id"]}"><h3>{_pick(item["q"], lang)}</h3>'
                     f'<p>{_pick(item["a"], lang)}</p>{sources}</section>')
    return f'<div class="faq">{"".join(items)}</div>'


def shortcodes(body: str, lang: str) -> str:
    body = re.sub(r'\{\{<\s*pipeline\s*>\}\}', lambda m: pipeline_html(lang), body)
    body = re.sub(r'\{\{<\s*progress\s*>\}\}', lambda m: progress_html(lang), body)
    body = re.sub(r'\{\{<\s*faq\s*>\}\}', lambda m: faq_html(lang), body)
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



# --- lists ------------------------------------------------------------------------

LIST_RE = re.compile(r'^( *)(\d{1,9}[.)]|[-*+])( +|$)(.*)$')
FENCE_RE = re.compile(r'^ *(```|~~~)')


def reindent_lists(body: str) -> str:
    """Hugo (CommonMark) nests by the width of the list marker: text under
    `1. ` sits 3 columns in, a list under `- ` 2 columns in. Python-Markdown
    wants 4 columns a level, so it closed such lists early (numbering
    restarted at 1, nested lists came out flat). Re-indent list content to
    4 columns a level and leave everything else as written."""
    out = []
    stack: list[int] = []   # the source column where each open item's content starts
    fence = None            # the fence while inside a code block
    prev_blank = True
    for line in body.split('\n'):
        if not line.strip():
            out.append(line)
            prev_blank = True
            continue
        n = len(line) - len(line.lstrip(' '))
        m = None if fence else LIST_RE.match(line)
        if m and (stack or n < 4):
            # CommonMark lets a list start right under a paragraph (an ordered
            # one only from 1); Python-Markdown needs a blank line first.
            if not stack and not prev_blank and m.group(4) and (not m.group(2)[0].isdigit() or m.group(2)[:-1] == '1'):
                out.append('')
            while stack and n < stack[-1]:
                stack.pop()
            depth = len(stack)
            spaces = len(m.group(3)) if m.group(4) else 1
            stack.append(n + len(m.group(2)) + (spaces if spaces <= 4 else 1))
            out.append(' ' * (4 * depth) + m.group(2) + ' ' + m.group(4))
        elif stack and n >= stack[-1]:
            out.append(' ' * (4 * len(stack) + n - stack[-1]) + line.lstrip(' '))
        elif stack and not prev_blank and not fence and not m:
            out.append(' ' * (4 * len(stack)) + line.lstrip(' '))   # a lazy continuation line
        else:
            while stack and n < stack[-1]:
                stack.pop()
            out.append(' ' * (4 * len(stack) + n - stack[-1]) + line.lstrip(' ') if stack else line)
        f = FENCE_RE.match(line)
        if f:
            fence = None if fence and line.strip().startswith(fence) else (fence or f.group(1))
        prev_blank = False
    return '\n'.join(out)


# --- pages ----------------------------------------------------------------------

def convert_page(src: Path, lang: str, section: str) -> tuple[dict, str | None] | None:
    """The page's new front matter and body; body None for a portfolio entry."""
    meta, body = split_front_matter(src.read_text(encoding='utf-8'))
    if meta.get('draft'):
        return None
    date = as_date(meta.get('date'))
    if date and date > TODAY:
        return None  # buildFuture = false
    build = meta.get('build') or {}
    if isinstance(build, dict) and str(build.get('render')).lower() in ('false', 'never'):
        return meta, None  # portfolio entries: data, not pages

    out = dict(meta)
    # The real file in content/, for "Edit this page" (the copy is renamed).
    out['source'] = src.relative_to(CONTENT).as_posix()
    # Hugo's Related indexes `authors` only; `author: x` (some essays) does
    # not count there, though it is shown. Keep which one the page had.
    if meta.get('authors'):
        out['related_authors'] = [a for a in meta['authors'] if a]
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
    elif section == 'now' and (lastmod or date):
        out['updated'] = lastmod or date  # the Now page always shows it
    if section == 'now':
        out['hide'] = ['toc']  # as in Hugo: a short list needs no contents
    if section in ('posts', 'misc'):
        out['section'] = section
    # The cover is the picture on shared links (og:image), as with Hugo.
    cover = next((c for c in ('featured.jpg', 'featured.png', 'featured.webp') if (src.parent / c).exists()), None)
    if cover and 'image' not in out:
        rel = src.parent.relative_to(CONTENT).as_posix()
        out['image'] = f"{SITE}{'zh-cn/' if lang == 'zh-cn' else ''}{rel}/{cover}"
    # Hugo display switches with no meaning here.
    for k in list(out):
        if k.startswith('show') or k in ('sharingLinks', 'translate', 'build', 'lastmod'):
            out.pop(k, None)
    return out, IMG_EN_RE.sub(r'_en.\1', shortcodes(reindent_lists(body), lang))


def write_text(dest: Path, text: str) -> None:
    """Write only what changed, so that `mkdocs serve` does not see its own
    output as an edit and rebuild for ever."""
    if dest.exists() and dest.read_text(encoding='utf-8') == text:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8')


def link_or_copy(src: Path, dest: Path) -> None:
    if dest.exists():
        if os.path.samefile(src, dest):
            return
        dest.unlink()
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dest)
    except OSError:
        shutil.copy2(src, dest)


def main() -> int:
    pages: dict[Path, tuple[dict, str]] = {}  # output path -> front matter, body
    files: dict[Path, Path] = {}              # output path -> source file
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
            files[OUT / rel.parent / IMG_EN_RE.sub(r'_en.\1', src.name)] = src
            continue
        stem, lang = lang_of(src.name)
        if stem == '_index':
            stem = 'index'
        dest = OUT / rel.parent / f'{stem}{LANGS[lang]}.md'
        result = convert_page(src, lang, section)
        if result is None:
            continue
        meta, body = result
        if body is not None:
            pages[dest] = (meta, body)
        elif section == 'portfolio' and len(parts) == 3:
            entry = {k: meta.get(k) for k in ('title', 'stage', 'weight', 'externalUrl', 'label', 'summary')}
            entry['summary'] = str(entry.get('summary') or '').strip()
            portfolio[lang].append(entry)

    # Pages with a template of their own (mkdocs/overrides/).
    templates = {'index': 'home.html', 'posts/index': 'list.html', 'misc/index': 'list.html',
                 'about/index': 'about.html', 'now/index': 'now.html', 'tags/index': 'tags.html'}
    for stem, template in templates.items():
        for suffix in LANGS.values():
            page = OUT / f'{stem}{suffix}.md'
            if page in pages:
                pages[page][0]['template'] = template

    # The Projects page gets its entries as front matter.
    for lang, items in portfolio.items():
        meta = pages[OUT / 'portfolio' / f'index{LANGS[lang]}.md'][0]
        meta['template'] = 'projects.html'
        meta['projects'] = sorted(items, key=lambda e: (e.get('weight') or 0, e.get('title') or ''))

    # Hugo's assets/ and static/.
    for src in (ROOT / 'assets' / 'img').rglob('*'):
        if src.is_file():
            files[OUT / 'img' / src.relative_to(ROOT / 'assets' / 'img')] = src
    for name in ('custom.css', 'schemes/evergreen.css'):
        files[OUT / 'assets' / 'css' / name] = ROOT / 'assets' / 'css' / name
    for src in (ROOT / 'static').rglob('*'):
        if src.is_file():
            files[OUT / src.relative_to(ROOT / 'static')] = src
    for src in (ROOT / 'mkdocs' / 'assets').rglob('*'):
        if src.is_file():
            files[OUT / 'assets' / src.relative_to(ROOT / 'mkdocs' / 'assets')] = src

    for dest, (meta, body) in pages.items():
        write_text(dest, dump(meta, body))
    for dest, src in files.items():
        link_or_copy(src, dest)
    # Remove what no longer has a source (a deleted post, a renamed image).
    keep = set(pages) | set(files) | {KEEP}
    for path in sorted(OUT.rglob('*'), reverse=True):
        if path.is_file() and path not in keep:
            path.unlink()
        elif path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    return 0


if __name__ == '__main__':
    sys.exit(main())
