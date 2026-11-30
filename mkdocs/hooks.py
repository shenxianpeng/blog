"""MkDocs hooks that keep the Sumi build of the blog in step with the Hugo one.

What Sumi does not do (yet), and what this file adds:

* Posts are page bundles: posts/2026/agent8/index.md, with their images next
  to them. Sumi's blog only treats files *not* named index.* as posts.
* Two kinds of writing: posts/ and essays in misc/. Both are posts for the
  feed and the tag pages; the Posts and Essays pages each list their own.
* Hugo's URLs: /tags/<tag>/, /series/<name>/, /authors/<id>/, the RSS feed at
  /index.xml, every `aliases:` entry, and the redirects for the addresses the
  site had before English became the default language (/en/... and Chinese
  posts that never had an English version).
* Data for the templates in mkdocs/overrides/: the posts grouped by year, the
  tag counts, a post's series, the projects for the post footer.
"""

from __future__ import annotations

import datetime as dt
import html
import os
import posixpath
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from mkdocs import languages as ng_languages
from mkdocs.structure.files import File, InclusionLevel
from mkdocs_sumi import plugin as sumi_plugin

ROOT = Path(__file__).resolve().parent.parent
DATA = {name: yaml.safe_load((ROOT / 'data' / f'{name}.yaml').read_text(encoding='utf-8'))
        for name in ('postfooter', 'pipeline')}

_POST_RE = re.compile(r'^(posts|misc)/.+/index\.md$')


def _is_post(self, file: File) -> bool:
    return bool(self.config.blog.enabled and file.is_documentation_page() and _POST_RE.match(file.src_uri))


sumi_plugin.SumiPlugin._is_post = _is_post

_CJK_RE = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]')


def reading_minutes(markdown: str) -> int:
    """Hugo's ReadingTime with hasCJKLanguage: a field of text with CJK in it
    counts one word per character; 213 words a minute, or 501 for CJK pages."""
    text = re.sub(r'<[^>]+>|!?\[([^\]]*)\]\([^)]*\)', r'\1', markdown)
    words, cjk = 0, False
    for field in text.split():
        if _CJK_RE.search(field):
            words += len(field)
            cjk = True
        else:
            words += 1
    per_minute = 501 if cjk else 213
    return max(1, (words + per_minute - 1) // per_minute)


sumi_plugin.reading_minutes = reading_minutes


def urlize(text: str) -> str:
    """Hugo's urlize as it applies to tags: lower case, spaces to hyphens."""
    text = unicodedata.normalize('NFC', str(text)).strip().lower()
    text = re.sub(r'\s+', '-', text)
    return re.sub(r'[^\w\-.~\u0080-￿+#]', '', text)


def _lang(config) -> str:
    lang = ng_languages.current(config)
    return lang.code if lang else 'en'


def _front_matter(path: str) -> dict:
    with open(path, encoding='utf-8') as fh:
        text = fh.read(8192)
    m = re.match(r'\A---\s*\n(.*?)\n---', text, re.S)
    try:
        return (yaml.safe_load(m.group(1)) if m else {}) or {}
    except yaml.YAMLError:
        return {}


STRINGS = {
    'en': {'tags': 'Tags', 'series': 'Series', 'authors': 'Authors', 'posts': 'Posts', 'essays': 'Essays'},
    'zh-cn': {'tags': '标签', 'series': '系列', 'authors': '作者', 'posts': '文章', 'essays': '随笔'},
}


# --- files ------------------------------------------------------------------------

def on_files(files, config):
    lang = _lang(config)
    s = STRINGS[lang]
    tags: dict[str, str] = {}
    series: dict[str, str] = {}
    categories: dict[str, str] = {}
    for f in files:
        if f.is_documentation_page() and _POST_RE.match(f.src_uri) and f.abs_src_path:
            meta = _front_matter(f.abs_src_path)
            for t in meta.get('tags') or []:
                tags.setdefault(urlize(t), str(t))
            for name in meta.get('series') or []:
                series.setdefault(urlize(name), str(name))
            for name in meta.get('categories') or []:
                categories.setdefault(urlize(name), str(name))
            f.inclusion = InclusionLevel.NOT_IN_NAV

    def add(uri: str, meta: dict, body: str = '') -> None:
        fm = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
        files.append(File.generated(config, uri, content=f'---\n{fm}---\n\n{body}'))

    if files.get_file_from_path('tags/index.md') is None:
        add('tags/index.md', {'title': s['tags'], 'template': 'tags.html'})
    for slug, name in tags.items():
        add(f'tags/{slug}/index.md', {'title': name, 'template': 'list.html', 'filter_tag': name})
    add('series/index.md', {'title': s['series'], 'template': 'list.html'})
    for slug, name in series.items():
        add(f'series/{slug}/index.md', {'title': name, 'template': 'list.html', 'filter_series': name})
    if categories:
        add('categories/index.md', {'title': 'Categories', 'template': 'list.html'})
    for slug, name in categories.items():
        add(f'categories/{slug}/index.md', {'title': name, 'template': 'list.html', 'filter_category': name})
    add('authors/index.md', {'title': s['authors'], 'template': 'list.html'})
    add('authors/shenxianpeng/index.md', {'title': config.site_author or 'Xianpeng Shen', 'template': 'list.html'})
    for f in files:
        if f.src_uri.startswith(('tags/', 'series/', 'authors/', 'categories/')):
            f.inclusion = InclusionLevel.NOT_IN_NAV
    return files


def on_env(env, config, files):
    import markdown
    from markupsafe import Markup

    def markdownify(text):
        out = markdown.markdown(str(text or ''))
        return Markup(re.sub(r'\A<p>(.*)</p>\Z', r'\1', out, flags=re.S))

    env.filters['markdownify'] = markdownify
    return env


# --- template data -------------------------------------------------------------------

def _posts(config):
    return sorted(config.plugins['sumi'].posts, key=lambda p: p.date, reverse=True)


def _row(p):
    return {'title': p.title, 'url': p.url, 'date': p.date, 'tag': (p.tags or [''])[0],
            'section': p.page.meta.get('section', 'posts')}


def _by_year(posts):
    groups: dict[int, list] = defaultdict(list)
    for p in posts:
        groups[p.date.year].append(_row(p))
    years = sorted(groups, reverse=True)
    most = max((len(groups[y]) for y in years), default=1)
    return [{'year': y, 'posts': groups[y], 'share': round(len(groups[y]) * 100 / most)} for y in years]


def on_page_context(context, page, config, nav):
    lang = _lang(config)
    posts = _posts(config)
    meta = page.meta
    blog = {'lang': lang, 'strings': STRINGS[lang]}

    template = meta.get('template')
    if template == 'home.html':
        blog['recent'] = [_row(p) for p in posts if p.page.meta.get('section') == 'posts'][:4]
    elif template == 'list.html':
        if page.file.src_uri in ('posts/index.md', 'misc/index.md'):
            section = page.file.src_uri.split('/')[0]
            other = 'misc' if section == 'posts' else 'posts'
            chosen = [p for p in posts if p.page.meta.get('section') == section]
            blog['also'] = {'title': STRINGS[lang]['essays' if other == 'misc' else 'posts'],
                            'url': other + '/',
                            'count': sum(1 for p in posts if p.page.meta.get('section') == other)}
        elif meta.get('filter_tag'):
            chosen = [p for p in posts if meta['filter_tag'] in p.tags]
        elif meta.get('filter_category'):
            chosen = [p for p in posts if meta['filter_category'] in (p.page.meta.get('categories') or [])]
        elif meta.get('filter_series'):
            chosen = [p for p in posts if meta['filter_series'] in (p.page.meta.get('series') or [])]
        else:
            chosen = posts
        blog['total'] = len(chosen)
        blog['years'] = _by_year(chosen)
    elif template == 'tags.html':
        counts = Counter(t for p in posts for t in p.tags)
        ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
        most = ranked[0][1] if ranked else 1
        blog['top'] = [{'name': n, 'url': f'tags/{urlize(n)}/', 'count': c, 'share': round(c * 100 / most)}
                       for n, c in ranked if c >= 5]
        blog['rest'] = sorted(({'name': n, 'url': f'tags/{urlize(n)}/', 'count': c} for n, c in ranked if c < 5),
                              key=lambda t: t['name'].lower())
        blog['total'] = len(ranked)

    post = next((p for p in posts if p.page is page), None)
    if post is not None:
        blog['post'] = post
        blog['tag_links'] = [{'name': t, 'url': f'tags/{urlize(t)}/'} for t in post.tags]
        names = meta.get('series') or []
        if names:
            name = names[0]
            parts = sorted((p for p in posts if name in (p.page.meta.get('series') or [])),
                           key=lambda p: (p.page.meta.get('series_order') or 0, p.date))
            blog['series'] = {'name': name, 'parts': [
                {'title': p.title, 'url': p.url, 'order': p.page.meta.get('series_order'), 'current': p is post}
                for p in parts]}
        blog['footer'] = _post_footer(post, lang, page)
        blog['related'] = _related(post, posts)
        blog['comments_term'] = _giscus_term(page, lang)
    elif template == 'about.html':
        blog['comments_term'] = _giscus_term(page, lang)
    context['blog'] = blog
    return context


def _related(post, posts):
    """Hugo's Related with the site's indices (tags 100, series 50, authors 20),
    as layouts/partials/related.html uses it: the six best, newest three."""
    def score(other):
        s = 100 * len(set(post.tags) & set(other.tags))
        s += 50 * len(set(post.page.meta.get('series') or []) & set(other.page.meta.get('series') or []))
        return s
    ranked = sorted((p for p in posts if p is not post and score(p) > 0), key=lambda p: (-score(p), -p.date.toordinal()))
    return [_row(p) for p in sorted(ranked[:6], key=lambda p: p.date, reverse=True)[:3]]


def _post_footer(post, lang, page):
    d = DATA['postfooter']
    picked: list[str] = []
    for tag in post.tags:
        for proj in d['projects']:
            if tag.lower() in proj['tags'] and proj['id'] not in picked and len(picked) < 2:
                picked.append(proj['id'])
    if not picked:
        picked = [d['fallback']]
    campaign = posixpath.basename(page.url.rstrip('/'))
    projects = []
    for pid in picked:
        proj = next(p for p in d['projects'] if p['id'] == pid)
        projects.append({'id': pid, 'name': proj['name'], 'text': proj['text'].get(lang) or proj['text']['en'],
                         'url': f"{proj['url']}?utm_source=blog&utm_medium=post-footer&utm_campaign={campaign}"})
    return {'labels': d['labels'].get(lang) or d['labels']['en'], 'projects': projects,
            'follow': d['follow'].get(lang) or d['follow']['en']}


def _giscus_term(page, lang):
    # Threads are keyed by the address the page had before English became the
    # default language: "posts/x/" for Chinese, "en/posts/x/" for English.
    return page.url if lang == 'zh-cn' else f'en/{page.url}'


# --- after the build: feeds and redirects --------------------------------------------

def _redirect(site_dir: str, path: str, target: str) -> None:
    path = path.strip('/')
    dest = os.path.join(site_dir, path, 'index.html') if not path.endswith('.html') else os.path.join(site_dir, path)
    if os.path.exists(dest):
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    t = html.escape(target, quote=True)
    with open(dest, 'w', encoding='utf-8') as fh:
        fh.write(f'<!doctype html><html lang="en"><head><title>{t}</title><link rel="canonical" href="{t}">'
                 f'<meta name="robots" content="noindex"><meta charset="utf-8">'
                 f'<meta http-equiv="refresh" content="0; url={t}"></head></html>')


def _rss(config, posts, path: str = '') -> str:
    site = config.site_url.rstrip('/') + '/'
    items = []
    for p in posts:
        link = site + p.url
        desc = p.page.meta.get('description') or ''
        items.append(
            f'<item><title>{html.escape(p.title)}</title><link>{link}</link>'
            f'<pubDate>{p.date.strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate>'
            f'<guid>{link}</guid><description>{html.escape(str(desc))}</description></item>')
    lang = _lang(config)
    return ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            f'<title>{html.escape(config.site_name)}</title><link>{site}</link>'
            f'<description>{html.escape(config.site_description or "")}</description>'
            f'<language>{lang}</language>'
            f'<atom:link href="{site}{path}index.xml" rel="self" type="application/rss+xml"/>'
            + ''.join(items) + '</channel></rss>')


def on_post_build(config):
    lang = _lang(config)
    posts = _posts(config)
    feeds = {'': posts}
    for section in ('posts', 'misc'):
        feeds[f'{section}/'] = [p for p in posts if p.page.meta.get('section') == section]
    for tag in {t for p in posts for t in p.tags}:
        feeds[f'tags/{urlize(tag)}/'] = [p for p in posts if tag in p.tags]
    for name in {s for p in posts for s in (p.page.meta.get('series') or [])}:
        feeds[f'series/{urlize(name)}/'] = [p for p in posts if name in (p.page.meta.get('series') or [])]
    for path, chosen in feeds.items():
        os.makedirs(os.path.join(config.site_dir, path), exist_ok=True)
        with open(os.path.join(config.site_dir, path, 'index.xml'), 'w', encoding='utf-8') as fh:
            fh.write(_rss(config, chosen, path))

    root = config.site_dir if lang == 'en' else os.path.dirname(config.site_dir.rstrip(os.sep))
    prefix = '' if lang == 'en' else 'zh-cn/'
    plugin = config.plugins['sumi']
    pages = [f for f in (plugin.files or []) if f.is_documentation_page()]
    for f in pages:
        meta = _front_matter(f.abs_src_path) if f.abs_src_path else {}
        for alias in meta.get('aliases') or []:
            # Hugo writes an alias at the site root and under the language's path.
            _redirect(root, alias, '/' + prefix + f.url)
            if prefix:
                _redirect(root, prefix + alias.lstrip('/'), '/' + prefix + f.url)
        if lang == 'en':
            _redirect(root, 'en/' + f.url, '/' + f.url)
    if lang == 'zh-cn':
        # Chinese pages with no English version kept their old address, "/<path>/".
        for f in pages:
            _redirect(root, f.url, '/zh-cn/' + f.url)
