# AGENTS.md — Xianpeng Shen's Blog

Instructions for AI coding agents working on this repository. This is a personal technical blog built with Hugo + Blowfish theme, deployed to GitHub Pages. The blog covers AI, DevOps, CI/CD, and Open Source.

## Project Overview

- **Framework:** Hugo static site generator with Blowfish theme
- **Toolchain:** Hugo **extended** 0.162–0.165 (CI pins 0.165.0 in
  `.github/workflows/pages.yaml`; Netlify previews take theirs from a
  `HUGO_VERSION` variable in the Netlify UI) and Blowfish **v3.6.0** as a git
  submodule in `themes/blowfish/`. Blowfish 3 does not build on older Hugo.
  The one build warning left, `module.mounts.lang` being deprecated, is
  expected: that mount is what makes `index.md` Chinese (see [URL
  layout](#url-layout)); moving to `sites.matrix` is a separate job.
- **Deployment:** GitHub Pages (`shenxianpeng.dev`)
- **Languages:** Bilingual — Chinese (zh-cn, written first) + English (en, the
  site's default language)
- **Content:** technical articles, personal essays, annual summaries
- **Default language:** `en`. English is served from `/` (`/posts/…`), Chinese from
  `/zh-cn/` (`/zh-cn/posts/…`). See [URL layout](#url-layout) before touching
  language config, mounts, or links between posts.
- **Main sections:** `posts/` (technical articles), `misc/` (personal essays, annual
  summaries), plus `about/`, `portfolio/` (labelled Projects in the menu; open
  source and the three products side by side), `tags/`, `authors/`. There
  is no résumé page since 2026-11 (see below). The top menu is Posts · Essays (`misc/`) · Projects · About;
  Tags and RSS live in the footer. There is no Archive page since 2026-11:
  Posts and Essays list everything, and `/archive/` redirects to Posts.
- **Deployment:** GitHub Pages via `.github/workflows/pages.yaml`. Netlify runs
  deploy previews on pull requests only — it is not the production host.
  Both builds minify the HTML (`--minify` in the workflow,
  `HUGO_MINIFY_MINIFYOUTPUT` in `netlify.toml`), which collapses runs of
  spaces outside `<pre>`: markup that depends on its whitespace, such as the
  code in the home page's demos, has to be a `<pre>`.

## Design System

**`DESIGN.md` describes the site as built** — the "Evergreen" look adopted in
2026-09: grey-green paper, green-black ink, one forest-green accent; Geist for
headings and UI, Newsreader for reading, Geist Mono for code and dates, Noto
Serif SC for Chinese; a short home page with the author, the delivery stages
and the proof on the first screen. Its layout, sizes and spacing follow a
proposal the owner signed off in 2026-11; `DESIGN.md` records the numbers,
so change them there and in the CSS together. A mismatch between the live site and `DESIGN.md` is a bug in
one of them; fix whichever is wrong, and keep the two in step.

Where it lives:

- **Colours:** `assets/css/schemes/evergreen.css`, selected by `colorScheme` in
  `config/_default/params.toml`. Change a colour there, never in component CSS.
- **Fonts:** Google Fonts `<link>` in `layouts/partials/extend-head.html`,
  font stacks at the top of `assets/css/custom.css`.
- **Site components:** plain CSS in `assets/css/custom.css`. The theme ships
  pre-compiled Tailwind containing only the utilities the theme itself uses, so
  a Tailwind class that appears nowhere in `themes/blowfish/` does nothing.
- **Width:** `custom.css` narrows Blowfish's `lg` body padding to 4rem a side
  (72rem of content); the home page's full-bleed bands align to that.

The home page overrides Blowfish's `landing` layout
(`layouts/partials/home/landing.html`) plus `layouts/index.html` and
`layouts/partials/recent-articles/main.html`. All of its copy is front matter
in `content/_index.en.md` and `content/_index.md`: `heroRole` (one line
under the author's name; the photo and name come from `params.author`),
`title` (and optional `heroTitle` with a manual line break), `heroLead`,
`heroButtons`, `heroAlso` (with `stages` it is the card beside the headline:
commit → review → build → release, each stage with its projects and a
one-phrase `note`), `proof` (`stats`: a number or short phrase and a
label each; `usersLabel` and `users`), `flagship` (the dark cpp-linter
band), `features` (open-source projects with a section of their own; now
commit-check and jenkins-lint), `products` (`items`, and `also` for a product that only gets
a line), `writing` and `sponsor` (a tinted band that also carries the footer menu and
is followed by the copyright line; the theme's footer is hidden on the home page). The header
is the theme's, the same on every page. The numbers in
`proof` go stale: when you touch them, check them against the About page and
pypistats.org. The Chinese page's body holds the WeChat QR section.

The products are cards (`style: card`, with `tone` and `preview: <name>`, a
small static picture in `layouts/partials/home/preview-<name>.html`):
keelinfra and Keelhaven. keelapps is one line under them, because its buyers
are on the Atlassian Marketplace, not on this blog.
`demo: <name>` on the flagship, a feature, or a product with `style: wide`
renders `layouts/partials/home/demo-<name>.html`, a CSS mock-up of the tool
at work. On the home page now, all static: `cpp-linter-review` (a pull
request with one clang-format suggestion), `commit-check` (a terminal
with the README's JSON example) and `jenkins-lint` (a terminal with one
script-injection finding, the tool's real output cut short). The flagship and each feature also take
`chips`, a row of small pills, and `chipActive`, the one to accent. The
animations of cpp-linter (thread comment, PR review, step summary,
auto-fix), Keelhaven, AccessLens (keelapps) and Agent8 (keelinfra) are kept
in the repo but not shown.
Wide product tiles also take `tone` (mint, dark) and `flip: true`. The
cpp-linter, AccessLens and Agent8 demo CSS is generated
by `.github/scripts/gen_demo_css.py` into a marked block of `custom.css`:
change the timelines in the script and rerun it, do not edit the block. Keep that page saying the same thing as the GitHub profile README
(github.com/shenxianpeng): one positioning line, cpp-linter as the flagship,
commit-check and jenkins-lint next, and keelinfra (Agent8) and Keelhaven as
the products. The stages card names only the main projects (commit-check,
Conventional Branch, cpp-linter, jenkins-lint, explain-error and the
clang-tools static binaries); Agent8, release-ledger and Extended Security
for Jenkins are not main projects and stay off it.
The stages are for this site only: the profile README lists the projects
plainly, without stage labels.

There is no résumé page since 2026-11: the author does not want his
employer or work history on the site, and LinkedIn is not linked anywhere
for the same reason. Do not add either back, and do not name employers in
posts or essays. The About template still handles a page without `facts`
(one column, links as plain text) if a résumé ever returns.

The About page (`content/about/`) has its own template,
`layouts/about/single.html`: a header with the author's photo and name
(`params.author`), `role` and `links`, then the text with `facts` beside it
("At a glance"; above the text on a narrow screen). All three are front
matter in `index.en.md` and `index.md`; the facts repeat numbers from the
text and the home page's `proof`, so change them together. Styles `.about-*`
in `custom.css`. The text opens with the positioning line, then draws
the same pipeline as a diagram with the `{{</* pipeline */>}}` shortcode
(`layouts/shortcodes/pipeline.html`, data in `data/pipeline.yaml`, styles
`.pipeline-*` in `custom.css`): one dot per stage on a line, five columns on a
wide screen and a vertical line on a phone. Its first four stages are the
home page's; the home card leaves out the fifth, support, and names only
the main projects of each stage, while the diagram lists them all. Change
the shared ones together.

Two more sections of the About page are drawn from data files, so both
language files only hold the shortcode:

- **Still going**, `{{</* progress */>}}` (`layouts/shortcodes/progress.html`,
  `data/progress.yaml`, styles `.progress-*`): things the author has kept
  doing for years, one row each with one square per year. Rows with `count`
  (posts and essays, year-end reviews, the posts of a series) are counted
  from `content/` at build time; a counted row with nothing to count is not
  drawn, so a row can be added before its first post. The other rows carry a
  number checked by hand with a `source`; when you check them, update
  `checked` too. Do not add a target or an end year that the author has not
  stated himself.
- **Ask me**, `{{</* faq */>}}` (`layouts/shortcodes/faq.html`,
  `data/faq.yaml`, styles `.faq-*`): questions with short answers, each
  followed by links to where the answer can be checked. Every answer needs
  a source, and the answer is plain text. `schema.html` repeats them as a
  FAQPage.

The numbers in both repeat the home page's `proof` and the About page's
`facts` and text: change them together. The MkDocs build draws the two
shortcodes in `mkdocs/convert.py`; change both when the markup changes.

Every post and essay ends with a **post footer**
(`layouts/partials/post-footer.html`, rendered from the
`sharing-links.html` override): "From the author", up to two project cards
picked by the post's tags, and "Follow" (RSS, GitHub, X; on Chinese
pages the WeChat QR code instead of X). The tag-to-project map
and all its copy are in `data/postfooter.yaml`; add a tag there rather than in
the template.

For other visual work: prefer a theme config option in
`config/_default/params.toml` over new CSS, and prefer a `layouts/` override
over touching `themes/blowfish/`.

## Analytics

Google Analytics 4 (`googleAnalytics` in `hugo.toml`), production builds only.
`layouts/partials/analytics/ga.html` overrides the theme's snippet:

- **Owner visits.** Opening any page with `?internal=1` stores `sxp-internal`
  in that browser's localStorage, and every hit from it then carries
  `traffic_type: internal`, which GA's Internal Traffic filter drops;
  `?internal=0` clears it. Do this once per browser you read the site in.
- **Bots.** Every hit carries `webdriver: "true" | "false"` from
  `navigator.webdriver`. It is reported, not used to block anything.

`layouts/partials/extend-footer.html` reports two events from link clicks:
`project_click` (`project`, `placement`, `link_url`) for links to the
author's projects, matched by domain, and `follow_click` (`method`,
`placement`, `link_url`) for RSS, the GitHub profile, X and email.
When a new project gets a site, add its domain to the list in that script and
to `data/postfooter.yaml`.

## Writing Style & Tone

### Voice
- **Conversational but disciplined.** Write like an experienced engineer explaining to a peer — direct, no fluff, but with genuine warmth.
- **First-person is encouraged.** Use "我" freely. This is a personal blog, not corporate documentation.
- **Opening style:** Open with a concrete hook — the problem, the surprising
  number, the thing that actually happened ("今天打开 Gmail，看到一封来自
  thanks.dev 的邮件"). Roughly 4% of posts open with "大家好，我是沈工"; it is an
  occasional flourish, **not** the house style, so do not reach for it by default.
- **Closing style:** A personal sign-off is welcome (e.g., "老司机们，我们下期见～").
  About a third of posts also carry this footer — follow the convention of
  neighbouring posts rather than adding it reflexively:
  ```
  转载本站文章请注明作者和出处，请勿用于任何商业用途。欢迎关注公众号「沈显鹏」
  ```

### Language Rules
- **Primary content is Chinese (zh-cn).** English is a translation, not the original.
- Use simplified Chinese characters, not traditional.
- Write in natural, conversational Chinese — avoid stiff/translated phrasing.
- Technical terms: keep common English acronyms (CI/CD, PR, API, AI, LLM) untranslated. Less common terms should have a Chinese explanation on first use.
- **No emojis** in article body text. Emojis are acceptable in social media promotion but not in the article itself.
- Keep paragraphs short — 3-5 sentences max. Mobile readers are a significant audience.

### Avoiding AI slop

The author maintains a Chinese-language skill for exactly this problem:
**https://github.com/shenxianpeng/no-ai-slop**. Install and run it over any draft
before proposing it. It has an edit mode (minimal fixes, preserves voice) and a
detect mode (names the patterns it found and quotes them, no fake percentage
scores).

If you cannot install it, these are the rules it enforces. A draft that trips
them is not ready:

**Banned vocabulary** — Chinese business/tech filler, worn out from overuse:

> 赋能、抓手、底层逻辑、顶层设计、闭环、打法、拉通、对齐、颗粒度、赛道、护城河、降维打击

**Banned patterns:**

| Pattern | Looks like |
|---|---|
| 废话开头 | "不得不说"、"有一说一"、"不可否认的是"、"说到底"、"毫无疑问" |
| 伪洞察 | "很多人不知道的是"、"真正的关键在于" — casts the author as sole holder of the truth |
| 二元对立 | "不是 X，而是 Y" as a reflex |
| 否定列举 | "不是 A。不是 B。而是 C。" |
| 冒号揭示 | "最关键的一点：它……" |
| 模板化结构 | "首先……其次……最后……"; every paragraph summarising itself before expanding |
| 表面分析 | "彰显了"、"体现了" standing in for actual analysis |
| 重要性吹捧 | "标志着一个里程碑式的时刻"、"具有深远的意义"、"扮演着至关重要的角色" |
| 模糊引用 | "专家表示"、"研究表明" with no named source |
| 同义词轮换 | Cycling synonyms for the same thing within a paragraph to seem varied |
| 伪深刻的结尾 | Forcing an aphorism at the end to elevate the piece |

The underlying failure these describe: prose where every sentence is correct and
nothing is memorable. Too smooth, too balanced, too complete. Concrete beats
polished — a real number, a real error message, a real thing that went wrong is
worth more than a paragraph of well-formed generalities.

### Units & Currency
- **Use RMB (¥) for all monetary amounts**, not USD. Chinese readers are the primary audience.
- Examples: "¥0.07" not "$0.01", "几毛钱" not "a few cents".
- For technical metrics: use metric units (KB/MB/GB, km, kg).
- For dates in article body: use Chinese format when natural ("2026年5月"), ISO format in front matter (`2026-05-10`).

### Content Principles
- **Show, don't just tell.** Include code snippets, configuration examples, comparison tables, and concrete numbers.
- **Be specific.** "提交了一百多次" is better than "提交了很多次".
- **Link generously.** Link to GitHub repos, documentation, reference articles — give readers paths to dive deeper.
- **Respect the reader's time.** If a concept can be explained in 200 words, don't use 500.
- **No clickbait.** Titles should accurately describe the content. The writing quality should sell itself.

## Writing a New Post — End to End

When asked to write a post, work in this order. Do not skip to drafting.

1. **Establish the facts first.** Verify every version number, star count, repo
   URL, and API detail against the actual source before writing a sentence about
   it. Do not describe a tool's behaviour from memory. If a claim cannot be
   checked, either cut it or attribute it explicitly.
2. **Agree the angle before drafting.** State in one sentence what the post
   argues and what the reader can do afterwards. A post that merely surveys a
   topic is not worth publishing here.
3. **Create the bundle:** `content/posts/YYYY/slug/index.md`, year matching the
   post date. See the naming rules below.
4. **Write the Chinese version.** This is the canonical text — never draft in
   English and translate inward.
5. **Run the draft through no-ai-slop** (see "Avoiding AI slop" above).
6. **Generate the cover:** `python3 .github/scripts/gen_cover.py <post-dir>`.
   Do this after the tags are final — the palette is keyed to the primary tag.
   See "Images".
7. **Translate to `index.en.md`** via `make translate`, then read the result.
   Machine translation of technical Chinese needs a human-quality pass.
8. **Run `make build`.** It catches broken refs, bad shortcodes, and missing
   images. A post that does not build is not finished.
9. **Work through the checklist** in "Before Committing".

### What makes a post good here

- **It comes from something that actually happened.** The strongest posts on this
  blog start from a specific event — an email that arrived, a PR that got merged,
  a bug that took three days. Lead with that, not with background.
- **The numbers are real and specific.** "583 MB across 270 covers, median
  2.5 MB" persuades; "the images were large" does not.
- **It shows the work.** Commands, config, actual output, the failed attempt
  before the one that worked.
- **It admits limits.** What was not tried, what remains unsolved, where the
  author was wrong. This is the single biggest differentiator from AI-written
  technical content, which is relentlessly confident.
- **It ends when the point is made.** No summary of what was just read, no
  elevated closing aphorism.

## Content Organization

### Directory Structure
```
content/
├── posts/YYYY/slug/
│   ├── index.md        # Chinese version (REQUIRED)
│   └── index.en.md     # English version (optional but recommended)
├── misc/               # Personal essays, annual summaries
│   └── slug/
│       ├── index.md
│       └── index.en.md
├── portfolio/          # Projects: one bundle per project, externalUrl + featured.jpg
├── about/
```

### Year-end reviews

One essay a year in `content/misc/YYYY-summary/`, published in the last days
of December (2019, 2020, 2022 onwards; 2021 was skipped and the About page
says so). The text is the author's own: take it from what he writes or
dictates, and only check facts, names and typos.

Since the 2026 review, each one ends with the same section, 每年回答的四个问题
(Four questions I answer every year): the main AI tool of the year and what it
cost; how many repositories depend on cpp-linter-action and cite Conventional
Branch; how far the 1000-day goal set in the 2025 review has come (it ends on
2028-09-26); and which of last year's calls turned out right or wrong, plus
one call to check next year. Keep the wording of the four questions unchanged
from year to year, because the point is to read the answers side by side.
Question 2 has to be looked up on the day of writing: GitHub keeps no history
of either number. `archetypes/summary.md` has the section and where to find
the numbers (`hugo new content --kind summary misc/YYYY-summary/index.md`).

### Naming Conventions
- **Slug:** lowercase, English, hyphens for spaces. Keep it concise and descriptive.
  - Good: `agentic-devops`, `why-open-source`, `devops-trends-2025`
  - Bad: `post-about-devops`, `artical1`, `my_blog_post`
- **Directory:** `content/posts/YYYY/slug/` — year must match the post date.

### Slug Rules
- Use the same concept/meaning as the Chinese title, but in concise English
- No dates in slugs (the directory year handles that)
- No sequential numbering (slugs are permanent URLs)
- Max 4-5 words, hyphen-separated

## Front Matter

Every post MUST have front matter. Here's the template:

```yaml
---
title: 中文标题
summary: |
  中文摘要，2-3 句话，描述文章核心内容。用于列表页和 SEO description。
tags:
  - Tag1
  - Tag2
  - Tag3
authors:
  - shenxianpeng
date: YYYY-MM-DD
---
```

### Rules
- `title`: Full Chinese title. No English in Chinese titles unless it's a proper name/acronym (e.g., "CI/CD", "RepoKeeper").
- `summary`: 2-3 sentences in Chinese. Use `|` for multi-line summaries. The summary appears on list pages and as SEO description.
- `tags`: 2-5 relevant tags, shared across languages. **Reuse an existing tag —
  do not invent one.** `content/tags/` holds only the section index, not the tag
  list; tags come from front matter, so list what is actually in use with:
  ```bash
  grep -rhA20 '^tags:' content --include=index.md | grep -E '^  - ' | sort | uniq -c | sort -rn
  ```
  There are already 158 distinct tags across 270 posts and 90 of them are used
  exactly once, which is tag sprawl, not taxonomy. A new tag needs to be one you
  expect to use again.
- `authors`: Always `shenxianpeng` for the main author.
- `date`: ISO format `YYYY-MM-DD`. This is the publication date.
- `lastmod`: optional, `YYYY-MM-DD`. Set it, in both language files, on the day
  a published page changes in substance: new facts, a rewritten section, an
  article brought up to date. It becomes the "Updated" date on the page,
  `dateModified` in the structured data and `<lastmod>` in the sitemap, which
  is how search engines and AI crawlers tell a maintained page from a stale
  one. Leave it alone for typos, formatting, link fixes and site-wide edits;
  without it the page's `date` is used. It is not taken from git, because
  moves and bulk edits would mark every post as updated.
- `translate`: optional. Set `translate: false` to opt the post out of the
  automatic English translation in `.github/auto_translate.py` — the script skips
  any post whose front matter carries it. Used by 81 posts so far: pieces aimed
  squarely at Chinese readers (公众号-oriented essays, Chinese-language tooling)
  where an English version adds nothing. If you leave it off, the post is
  expected to get an `index.en.md`.
- **Never** include `draft: true` in published posts. Drafts should remain local only.

### English Front Matter
The `index.en.md` version should have:
- `title`: Translated English title
- `summary`: Translated English summary
- Same `tags`, `authors`, `date` as the Chinese version

## Images

### Cover image (`featured.jpg`)

Every post has one, in the post's own directory. It is **not** decoration: Hugo
publishes it as the `og:image` and `twitter:image` for the post. Get it wrong
and the social preview suffers. (Since 2026-11 the list pages are ruled rows
without pictures; the cover no longer appears on the site itself.)

| | |
|---|---|
| **Filename** | `featured.jpg` — exactly this, in the post bundle next to `index.md` |
| **Dimensions** | **1200 × 800** (3:2), no exceptions |
| **Format** | JPEG, quality 85, progressive |
| **File size** | Target under 200 KB. Over 300 KB means something is wrong |

Why 3:2 specifically: X, LinkedIn and Telegram crop link previews to a wide
box, and a 3:2 cover survives that crop. Keep every cover 3:2 so previews look
alike.

Why the size cap: this file is the `og:image`. Social crawlers fetch it with
tight size and timeout limits, so a multi-megabyte cover risks the preview card
simply not rendering. It is also the single easiest way to bloat the repo — the
covers once totalled 583 MB at a 2.5 MB median.

**Generate it, do not hunt for one:**

```bash
python3 .github/scripts/gen_cover.py content/posts/2026/your-slug
```

Covers across the site are generated by that script and share one visual
language: an abstract geometric composition — pipeline, orbit, bars or contours
— on a dark ground. Output is deterministic, so the same post always produces
the same cover and re-running it never churns the repo. The palette is keyed to
the post's **primary tag**, which groups a topic into one colour family; the
composition is keyed to the post path, so two posts sharing a tag
still look different. Set the tags before generating.

This replaced a set where 259 posts shared just 73 images — one illustration was
doing duty on 54 posts at once.

If you supply a cover by hand instead:

- **No text baked into the image.** It renders at 600px wide in a card and gets
  cropped again by social platforms. Any text is illegible in both places, and
  it cannot be translated for the English version.
- **One clear subject**, readable as a thumbnail. Detailed diagrams and
  screenshots do not survive the downscale — put those in the article body.
- Never reuse another post's cover as filler. Generate one instead; it costs a
  second.
- If you must adapt a non-3:2 source, letterbox it onto a blurred, darkened copy
  of itself rather than cropping — cropping decapitates people and cuts off the
  subject.

### In-article images

- Put them in the post directory and reference them relatively:
  `![描述](screenshot.png)`
- **Screenshots:** PNG is fine when text must stay crisp, but resize to **at most
  1600px wide** and keep each file **under 500 KB**.
- **Photos and illustrations:** JPEG quality 85. AI image generators emit PNG by
  default — that is the wrong container for photographic content and costs
  5–10x the bytes. Save as JPEG.
- Never commit an image straight from a phone, a screen-capture tool, or an image
  generator without resizing first. Those routinely run 3–5 MB each.
- To normalize images already in a post, run
  `python3 .github/scripts/shrink_article_images.py <post-dir>` — it downscales,
  optimizes in place, and only rewrites a file when that saves at least 10%.
- Every image needs alt text.

## URL layout

English became the default content language in 2026-09. Before that Chinese was
at `/` and English under `/en/`.

- **File names still decide the language.** `index.md` is Chinese, `index.en.md`
  is English. `config/_default/module.toml` mounts `content/` with
  `lang = "zh-cn"`, which makes Chinese the language of un-suffixed files even
  though the default language is English. Do not rename files to
  `index.zh-cn.md`; the WeChat, dev.to and Medium sync workflows and
  `make translate` all rely on the current names.
- **Keep it a single mount.** Mounting `content/` once per language puts bundle
  images in both mounts, and Hugo 0.154.5 panics
  (`contentNodeShifter.Delete`) as soon as such a bundle is a draft.
- **Old URLs redirect.** `layouts/partials/legacy-redirects.html` writes a
  meta-refresh page for every old address at build time: `/en/<path>/` to
  `/<path>/`, and `/<path>/` to `/zh-cn/<path>/` for Chinese pages that have no
  English page at that path. Nothing goes in front matter. A Chinese post's old
  URL serves its English version once one exists.
- **Posts without a year.** Until 2025-10 a post's address had no year:
  `/posts/<slug>/` (Chinese, the default language then) and
  `/en/posts/<slug>/`. The same partial redirects both for every post dated
  before the move, to the English post when there is one and to the Chinese
  one otherwise. `/contributions/`, the Hexo site's list of open-source work,
  redirects to Projects there too.
- **Hexo URLs.** Before 2025-08 posts lived at `/YYYY/MM/slug/`. Those
  addresses are front-matter `aliases`, on `index.md` when the Hexo post was
  Chinese and on `index.en.md` when it was English. A Hexo address that is not
  an alias falls through to `layouts/404.html`, which tries the post with the
  same year and slug in the browser; that helps readers, not search engines,
  so give a surviving post its alias.
- **The résumé is gone** since 2026-11. `/resume/`, `/hireme/` and
  `/resume-cn` now return the 404 page.
- **The Archive page is gone** since 2026-11. `/archive/`, `/en/archive/`
  and `/zh-cn/archive/` are static redirects in `static/` to the Posts page.
- **List pages are not paginated** since 2026-11. The old page URLs
  `/posts/page/2/`, `/zh-cn/posts/page/2/` and `/zh-cn/posts/page/3/` are
  static redirects in `static/` back to the first page.
- **Feeds.** English is `/index.xml`, Chinese is `/zh-cn/index.xml`. The Pages
  workflow copies the English feed to `/en/index.xml`, its old address.
  Both list every post with its summary, and carry the newest 30 in full
  (`<content:encoded>`, `$fullText` in `layouts/_default/rss.xml`) with links
  and image addresses made absolute. Section, tag and series feeds are
  summary-only.
- **Structured data.** `layouts/partials/schema.html` writes each page's
  JSON-LD: the author as one Person (`<site root>#person`, profiles from
  `params.author.links`), an Article per post with its summary, cover and
  dates, a ProfilePage on About that also lists the projects of
  `data/pipeline.yaml` and the questions of `data/faq.yaml` as a FAQPage,
  and a CollectionPage on lists.
- **Comments.** Giscus threads are keyed by the pre-2026-09 path
  (`posts/x/` for Chinese, `en/posts/x/` for English) in
  `layouts/partials/comments.html`, so the two languages never share a thread.
- **Linking between posts.** In a Chinese post link to `/zh-cn/posts/…`; in an
  English post link to `/posts/…`. A Chinese post that links to `/posts/…` sends
  its reader to the English version.
- **404.** GitHub Pages serves only the root `404.html` (the English one), so
  `layouts/404.html` is bilingual and links to both home pages.

## Bilingual Content Management

### Translation Workflow
1. Write the Chinese version (`index.md`) first. This is the canonical content.
2. Translate to English (`index.en.md`). Use `make translate` for AI-assisted translation (Gemini).
3. Both files must coexist in the same directory.
4. Translations should be natural English, not literal word-for-word. Adjust idioms and cultural references.

### Translation Quality
- English version should read as if originally written in English
- Preserve all technical accuracy — code blocks, commands, configs are identical
- Formatting (bold, italic, code spans, links, images) must be preserved exactly
- The structure (headings, sections) should mirror the Chinese version
- Tone in English: same conversational but technically precise style

## Hugo & Build Rules

### Local Development
```bash
make dev     # hugo serve --buildFuture (includes future-dated posts)
make build   # hugo build (production build, excludes future dates)
```

### Content Rules for Hugo
- All content files go under `content/` with the required directory structure
- Static assets (images, downloads) go under `static/`
- Images in posts: use relative paths or absolute `/img/` paths
- Never modify theme files directly in `themes/blowfish/` — use `layouts/` overrides
- Do not create posts with future dates unless actively drafting for scheduled publishing

## Before Committing

### Content Checklist
- [ ] Chinese version (`index.md`) written and reviewed
- [ ] English version (`index.en.md`) exists (or explicitly decided not to translate)
- [ ] Front matter complete: title, summary, tags, authors, date
- [ ] Date is correct and matches directory year
- [ ] All links are valid (no broken GitHub links, no 404s)
- [ ] All internal links use relative paths or `{{</* ref */>}}` shortcodes
- [ ] Code blocks have language specifiers
- [ ] Images have alt text
- [ ] No emojis in body text
- [ ] No dollar amounts — all currency in RMB (¥)

### Technical Checks
```bash
# Build check (catches Hugo errors, shortcode issues, broken refs)
make build

# If build errors exist, fix them before committing
# Common issues: broken shortcodes, invalid refs, missing templates
```

### Git Rules

#### Committing
- **ONLY commit files YOU changed in THIS session**
- NEVER use `git add -A` or `git add .` — these sweep up changes from other agents
- ALWAYS use `git add <specific-file-paths>` listing only files you modified
- Before committing, run `git status` and verify you are only staging YOUR files
- Track which files you created/modified/deleted during the session

#### Forbidden Git Operations
These commands can destroy other agents' work:

- `git reset --hard` — destroys uncommitted changes
- `git checkout .` — destroys uncommitted changes
- `git clean -fd` — deletes untracked files
- `git stash` — stashes ALL changes including other agents' work
- `git add -A` / `git add .` — stages other agents' uncommitted work

#### Safe Workflow
```bash
# 1. Check status first
git status

# 2. Add ONLY your specific files
git add content/posts/2026/some-post/index.md content/posts/2026/some-post/index.en.md

# 3. Commit
git commit -m "description"

# 4. Push (pull --rebase if needed)
git pull --rebase && git push
```

### Commit Messages
- Use English for commit messages
- Format: `<type>: <brief description>`
- Types: `post:`, `fix:`, `chore:`, `design:`, `config:`
- Examples:
  - `post: add RepoKeeper v1.2.0 article`
  - `fix: correct typos in aiops article`
  - `chore: update copyright year to 2026`

## Content Quality Rules

- **Read the full file** before making any changes. Never edit based on grep/snippet context.
- **Always ask** before removing content that appears intentional (existing paragraphs, links, structures).
- **Check consistency:** If a post uses "RepoKeeper" (camel case), don't introduce "repo-keeper" or "Repo Keeper" elsewhere.
- **Cross-reference:** When mentioning a tool/technology, verify the project name, URL, and current status.
- **Preserve existing formatting:** Bold (`**text**`), inline code (`` `code` ``), and link syntax must remain consistent.

## External References

- RepoKeeper: https://github.com/shenxianpeng/repokeeper
- Blog repo: https://github.com/shenxianpeng/blog
- Live site: https://shenxianpeng.dev
