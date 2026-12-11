"""Builds /news/ and the news article pages.

Usage: python scripts/build_news.py . ["<path to the approved meetups article .docx>"]
The meetups article is read from the Word file, between the "The article" heading and the "Sources" heading;
leave the path out to keep its page as it is. Later articles are HTML fragments in scripts/news/<slug>.html,
listed in FRAGMENT_POSTS, approved by David in Word first.
Add new stories to POSTS (newest first, each with a photo); the newest shows as the large featured card.
Cruise line cards show logos from assets/cruise-lines/logos/<slug>.svg or .png when present (sources in SOURCES.md there).
"""
import html, json, os, re, sys
import docx

site = sys.argv[1]
article_docx = sys.argv[2] if len(sys.argv) > 2 else None
SLUG = 'lgbtq-meetups-at-sea'
DATE_ISO, DATE_TXT = '2026-11-30', '30 November 2026'
TITLE = 'LGBTQ+ meetups at sea: what they are, where to find them, and which cruise lines hold them'
SEO_TITLE = 'LGBTQ+ cruise ship meetups: Royal Caribbean, NCL, P&O and more'
DESC = 'Which cruise lines hold an LGBTQ+ meetup, where to find it on board and what to expect. Royal Caribbean, Norwegian, P&O, Cunard, Virgin Voyages and more.'
SUMMARY = 'What the LGBTQ+ meetup on a cruise ship is, how to find it in the daily programme, what to expect, and what we know about each cruise line.'
IOS = 'https://apps.apple.com/app/id6816005221'
ANDROID = 'https://play.google.com/store/apps/details?id=com.blockbeam.outthere'
LINES = {
    'Virgin Voyages': 'virgin-voyages', 'P&O Cruises': 'p-and-o-cruises', 'Cunard': 'cunard',
    'Norwegian Cruise Line': 'norwegian-cruise-line', 'MSC Cruises': 'msc-cruises', 'Celebrity Cruises': 'celebrity-cruises',
}
GROUP = {'Princess Cruises, Carnival and Royal Caribbean':
         '<a href="/cruise-lines/princess-cruises/">Princess Cruises</a>, <a href="/cruise-lines/carnival-cruise-line/">Carnival</a> and <a href="/cruise-lines/royal-caribbean/">Royal Caribbean</a>'}

src = open(f'{site}/affiliate-disclosure/index.html', encoding='utf-8').read()
head_tpl, rest = src.split('<main>', 1)
footer = rest[rest.index('<footer'):]
footer = footer.replace('<a href="/affiliate-disclosure/">Affiliate disclosure</a> &middot; ',
                        '<a href="/affiliate-disclosure/">Affiliate disclosure</a> &middot; <a href="/news/">News</a> &middot; <a href="/press/">Press</a> &middot; ', 1)

EXTRA_CSS = """.byline{font-family:var(--mono);font-size:.82rem;color:var(--muted);margin-bottom:2rem}
.crumbs{font-size:.9rem;margin-bottom:.6rem}
main > .wrap.news-index{max-width:72rem}
main > .wrap.news-article{max-width:64rem}
.posts{list-style:none;padding:0;margin:1.8rem 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(19rem,1fr));gap:1.4rem}
.posts li{margin:0;border:1px solid rgb(127 127 127 / .35);background:rgb(127 127 127 / .08);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.posts .thumb{display:block;aspect-ratio:16/9;overflow:hidden}
.posts .thumb img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}
.posts li:hover .thumb img{transform:scale(1.03)}
.posts .text{padding:1rem 1.2rem 1.2rem}
.posts h2{margin:.3rem 0 .5rem;font-size:1.35rem;line-height:1.15}
.posts h2 a{text-decoration:none}
.posts p{margin:0}
.posts li.featured{grid-column:1/-1;flex-direction:row}
.posts li.featured .thumb{flex:0 0 55%;aspect-ratio:auto;min-height:20rem}
.posts li.featured .text{padding:1.6rem 1.8rem;align-self:center}
.posts li.featured h2{font-size:clamp(1.5rem,2.6vw,2.1rem)}
.line-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(20rem,1fr));gap:1.2rem;margin:1.4rem 0 1.8rem}
.line-card{border:1px solid rgb(127 127 127 / .35);background:rgb(127 127 127 / .08);border-radius:16px;padding:1.1rem 1.2rem}
.line-card .logos{display:flex;flex-wrap:wrap;align-items:center;gap:.9rem 1.2rem;background:#fff;border-radius:10px;padding:.7rem 1rem;margin-bottom:.9rem;min-height:5rem}
.line-card .logos img{max-height:3.4rem;max-width:13rem;width:auto;height:auto;display:block}
.line-card.group{grid-column:1/-1}
.line-card.group .logos{justify-content:space-evenly;flex-wrap:nowrap}
@media (max-width:40rem){.line-card.group .logos{gap:.6rem;padding:.6rem}.line-card.group .logos img{max-width:30%;max-height:2.2rem;min-width:0}}
.line-card h3{margin:0 0 .5rem}
.line-card h3 a{text-decoration:none}
.line-card p:last-child{margin-bottom:0}
@media (max-width:48rem){.posts li.featured{flex-direction:column}.posts li.featured .thumb{flex:none;aspect-ratio:16/9;min-height:0}}
.tag{font-family:var(--mono);font-size:.78rem;text-transform:uppercase;letter-spacing:.05em}
.hero.portrait{max-width:22rem}
.posts .thumb img{object-position:50% 25%}
.hero{margin:0 0 1.8rem}.hero img{width:100%;height:auto;border-radius:6px;display:block}.hero figcaption{font-size:.85rem;color:var(--muted);margin-top:.4rem}
.table-scroll{overflow-x:auto;margin:1.2rem 0 1.8rem}
.compare{border-collapse:collapse;width:100%;min-width:34rem;font-size:.95rem}
.compare th,.compare td{border:1px solid rgb(127 127 127 / .35);padding:.6rem .75rem;text-align:left;vertical-align:top}
.compare thead th{background:rgb(127 127 127 / .12)}
.compare tbody th{font-weight:600;width:28%}
@media (max-width:40rem){.compare{min-width:0;font-size:.82rem}.compare th,.compare td{padding:.45rem .4rem}.compare tbody th{width:24%}}
.cta{border:1px solid rgb(127 127 127 / .35);border-left:3px solid var(--coral);border-radius:4px;padding:1rem 1.1rem;margin:1.6rem 0}
</style>"""

def head(title, desc, canonical, jsonld=None):
    h = head_tpl
    h = h.replace('<title>Affiliate disclosure | Out There Together</title>', f'<title>{html.escape(title)}</title>', 1)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', h, count=1)
    h = h.replace('href="https://outtheretogether.com/affiliate-disclosure/"', f'href="{canonical}"', 1)
    h = h.replace('</style>', EXTRA_CSS, 1)
    if jsonld:
        h = h.replace('</head>', '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>\n</head>', 1)
    return h

# ---------------------------------------------------------------- article body from the Word file
def build_meetups_article():
    global body, in_list, in_cards, in_card
    d = docx.Document(article_docx)
    paras, on = [], False
    for p in d.paragraphs:
        if p.text == 'The article':
            on = True; continue
        if p.text.startswith('Sources (not published'):
            break
        if on and p.text.strip():
            bold = all(r.bold for r in p.runs if r.text.strip())
            paras.append((p.style.name, bold, p.text.strip().replace('’', "'")))
    assert paras[0][2] == TITLE, paras[0]
    paras = paras[2:]  # drop title and byline; rebuilt below

    def fix(t):
        t = t.replace('the crowd onboard', 'the crowd on board')
        return html.escape(t, quote=False)

    LOGO_DIR = os.path.join(site, 'assets', 'cruise-lines', 'logos')
    GROUP_SLUGS = {'Princess Cruises, Carnival and Royal Caribbean': ['princess-cruises', 'carnival-cruise-line', 'royal-caribbean']}
    LINE_NAMES = {'princess-cruises': 'Princess Cruises', 'carnival-cruise-line': 'Carnival', 'royal-caribbean': 'Royal Caribbean'}
    LINE_NAMES.update({v: k for k, v in LINES.items()})

    def logo_html(slug):
        for ext in ('svg', 'png'):
            if os.path.exists(os.path.join(LOGO_DIR, f'{slug}.{ext}')):
                return (f'<img src="/assets/cruise-lines/logos/{slug}.{ext}" alt="{html.escape(LINE_NAMES[slug])} logo" '
                        f'loading="lazy" decoding="async">')
        return ''

    body, in_list, in_cards, in_card = [], False, False, False
    def close_card():
        global in_card
        if in_card:
            body.append('</div>'); in_card = False
    def close_cards():
        global in_cards
        close_card()
        if in_cards:
            body.append('</div>'); in_cards = False

    for style, bold, text in paras:
        if style == 'List Bullet':
            if not in_list:
                body.append('<ul>'); in_list = True
            body.append(f'<li>{fix(text)}</li>'); continue
        if in_list:
            body.append('</ul>'); in_list = False
        if style.startswith('Heading'):
            close_cards()
            body.append(f'<h2>{fix(text)}</h2>')
        elif bold:
            close_card()
            if not in_cards:
                body.append('<div class="line-cards">'); in_cards = True
            slugs = [LINES[text]] if text in LINES else GROUP_SLUGS[text]
            logos = ''.join(logo_html(s) for s in slugs)
            title = (f'<a href="/cruise-lines/{LINES[text]}/">{html.escape(text)}</a>' if text in LINES else GROUP[text])
            cls = 'line-card' if text in LINES else 'line-card group'
            body.append(f'<div class="{cls}">' + (f'<div class="logos">{logos}</div>' if logos else '') + f'<h3>{title}</h3>')
            in_card = True
        elif text.startswith('Out There Together is free on iPhone and Android'):
            t = text.replace('[Link: download the app]', '').strip()
            body.append(f'<div class="cta"><p>{fix(t)}</p><p><a href="{IOS}">Download on the App Store</a> &middot; '
                        f'<a href="{ANDROID}">Get it on Google Play</a> &middot; <a href="https://app.outtheretogether.com">Open in your browser</a></p></div>')
        else:
            body.append(f'<p>{fix(text)}</p>')
    if in_list:
        body.append('</ul>')
    close_cards()

    # The shared card (several lines in one) goes last and spans the full width, so single-line cards pair up.
    g = next((i for i, b in enumerate(body) if b.startswith('<div class="line-card group">')), None)
    if g is not None:
        end = next(i for i in range(g + 1, len(body)) if body[i] == '</div>')
        card = body[g:end + 1]
        del body[g:end + 1]
        last = max(i for i, b in enumerate(body) if b.startswith('<div class="line-card'))
        close_grid = next(i for i in range(last + 1, len(body)) if body[i] == '</div>')
        close_grid = next(i for i in range(close_grid + 1, len(body)) if body[i] == '</div>')  # after the last card's own close
        body[close_grid:close_grid] = card
    assert not any('[' in b and 'Link' in b for b in body)

    art_url = f'https://outtheretogether.com/news/{SLUG}/'
    jsonld = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Article', 'headline': TITLE, 'description': DESC, 'datePublished': DATE_ISO, 'dateModified': DATE_ISO,
             'author': {'@type': 'Person', 'name': 'David', 'jobTitle': 'Founder', 'url': 'https://outtheretogether.com/press/'},
             'publisher': {'@type': 'Organization', 'name': 'Out There Together', 'url': 'https://outtheretogether.com/'},
             'mainEntityOfPage': art_url, 'inLanguage': 'en-GB'},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://outtheretogether.com/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'News', 'item': 'https://outtheretogether.com/news/'},
                {'@type': 'ListItem', 'position': 3, 'name': 'LGBTQ+ meetups at sea', 'item': art_url}]},
        ]}
    article = (head(SEO_TITLE, DESC, art_url, jsonld) +
        '<main><div class="wrap news-article">\n<p class="crumbs"><a href="/news/">News</a></p>\n'
        f'<h1>{html.escape(TITLE)}</h1>\n'
        f'<p class="byline">By David, founder of Out There Together &middot; {DATE_TXT}</p>\n'
        '<figure class="hero"><img src="/assets/news/david-port-cruise.jpg" alt="David, founder of Out There Together, in port with a P&amp;O cruise ship behind him" width="1545" height="869"><figcaption>David in port, with his ship behind him.</figcaption></figure>\n' +
        '\n'.join(body) + '\n</div></main>\n' + footer)
    os.makedirs(f'{site}/news/{SLUG}', exist_ok=True)
    open(f'{site}/news/{SLUG}/index.html', 'w', encoding='utf-8', newline='').write(article)


if article_docx:
    build_meetups_article()

# ---------------------------------------------------------------- articles kept as HTML fragments
FRAGMENT_POSTS = [
    {'slug': 'out-there-together-featured-in-qx-magazine', 'date_iso': '2026-12-09', 'date_txt': '9 December 2026', 'crumb': 'Featured in QX Magazine',
     'kind': 'In the press',
     'title': 'Out There Together featured in QX Magazine',
     'seo_title': 'Out There Together featured in QX Magazine | Out There Together',
     'desc': 'QX Magazine has featured Out There Together, the cruise holiday app for LGBTQ+ people. What the article covers, with a link to the full story.',
     'summary': 'QX Magazine tells the story behind the app and how it helps LGBTQ+ cruisers see who else is sailing. Read what it covers and find the full story.',
     'img': '/assets/news/david-and-husband-venice.jpg', 'img_w': 1600, 'img_h': 900, 'figure_cls': 'hero',
     'alt': 'David, founder of Out There Together, and his husband on the Grand Canal in Venice',
     'caption': 'David (left) and his husband in Venice, on an excursion from their cruise ship.'},
    {'slug': 'gay-cruise-charter-or-ordinary-sailing', 'date_iso': '2026-12-09', 'date_txt': '9 December 2026', 'crumb': 'Charter or ordinary sailing?',
     'title': 'Gay cruise charter or ordinary sailing? How to choose your first LGBTQ+ cruise',
     'seo_title': 'Gay charter cruise or ordinary sailing? Your first LGBTQ+ cruise | Out There Together',
     'desc': 'Full-ship gay charter or an ordinary cruise? Atlantis, VACAYA, Olivia and Brand g compared on crowd, price and booking, for UK first-timers.',
     'summary': 'What a full-ship charter is, how Atlantis, VACAYA, Olivia and Brand g differ, what you really pay, and when an ordinary sailing is the better first cruise.',
     'img': '/assets/news/atlantis-deck-party-oasis-2019.jpg', 'img_w': 1600, 'img_h': 900, 'figure_cls': 'hero',
     'alt': 'A crowded deck party on an Atlantis Events charter, with a rainbow video screen and decorations',
     # Third-party photo: CC BY-SA 4.0 needs the credit, licence link and source link (see assets/news/SOURCES.md).
     'caption_html': 'An Atlantis Events deck party on Oasis of the Seas, 2019. Photo: RL0919, '
                     '<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener" target="_blank">CC BY-SA 4.0</a>, via '
                     '<a href="https://commons.wikimedia.org/wiki/File:Party_on_Atlantis_Mediterranean_cruise.png" rel="noopener" target="_blank">Wikimedia Commons</a>, cropped.'},
    {'slug': 'gay-cruises-uk-europe-2027', 'date_iso': '2026-12-04', 'date_txt': '4 December 2026', 'crumb': 'LGBTQ+ cruises from the UK and Europe in 2027',
     'title': 'LGBTQ+ cruises from the UK and Europe in 2027: charters, ship sailings and getting there',
     'seo_title': 'LGBTQ+ and gay cruises from the UK and Europe in 2027 | Out There Together',
     'desc': 'Gay and LGBTQ+ cruises in Europe in 2027: charters from Barcelona, Athens and Split, plus sailings from UK ports. Dates checked on 4 December 2026.',
     'summary': 'The charters that start in Europe in 2027, the ordinary sailings from Athens and UK ports, and how to get to the ship from the UK.',
     'img': '/assets/news/david-beach.jpg', 'img_w': 651, 'img_h': 869,
     'alt': 'David, founder of Out There Together, on a beach', 'caption': 'David, founder of Out There Together.'},
]

def build_fragment(post):
    url = f"https://outtheretogether.com/news/{post['slug']}/"
    fragment = open(f"{site}/scripts/news/{post['slug']}.html", encoding='utf-8').read().strip()
    data = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Article', 'headline': post['title'], 'description': post['desc'], 'datePublished': post['date_iso'], 'dateModified': post['date_iso'],
             'author': {'@type': 'Person', 'name': 'David', 'jobTitle': 'Founder', 'url': 'https://outtheretogether.com/press/'},
             'publisher': {'@type': 'Organization', 'name': 'Out There Together', 'url': 'https://outtheretogether.com/'},
             'mainEntityOfPage': url, 'inLanguage': 'en-GB'},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://outtheretogether.com/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'News', 'item': 'https://outtheretogether.com/news/'},
                {'@type': 'ListItem', 'position': 3, 'name': post['crumb'], 'item': url}]},
        ]}
    figure = ('<figure class="' + post.get('figure_cls', 'hero portrait') + '"><img src="' + post['img'] + '" alt="' + html.escape(post['alt']) + '" width="' + str(post['img_w']) +
              '" height="' + str(post['img_h']) + '"><figcaption>' + post.get('caption_html', html.escape(post.get('caption', ''))) + '</figcaption></figure>')
    page = (head(post['seo_title'], post['desc'], url, data) +
        '<main><div class="wrap news-article">\n<p class="crumbs"><a href="/news/">News</a></p>\n'
        '<h1>' + html.escape(post['title']) + '</h1>\n'
        '<p class="byline">By David, founder of Out There Together &middot; ' + post['date_txt'] + '</p>\n' +
        figure + '\n' + fragment + '\n</div></main>\n' + footer)
    os.makedirs(f"{site}/news/{post['slug']}", exist_ok=True)
    open(f"{site}/news/{post['slug']}/index.html", 'w', encoding='utf-8', newline='').write(page)

for post in FRAGMENT_POSTS:
    build_fragment(post)

# ---------------------------------------------------------------- news index
# Newest first. Every post needs a photo; the newest is shown as the large featured card.
POSTS = [{'url': f"/news/{p['slug']}/", 'kind': p.get('kind', 'Guide'), 'date': p['date_txt'], 'title': p['title'], 'summary': p['summary'],
          'img': p['img'], 'alt': p['alt']} for p in FRAGMENT_POSTS] + [
    {'url': f'/news/{SLUG}/', 'kind': 'Guide', 'date': DATE_TXT, 'title': TITLE, 'summary': SUMMARY,
     'img': '/assets/news/david-port-cruise.jpg', 'alt': 'David, founder of Out There Together, in port with a P&O cruise ship behind him'},
]

def post_cards():
    out = []
    for i, p in enumerate(POSTS):
        cls = ' class="featured"' if i == 0 else ''
        out.append(f'<li{cls}><a class="thumb" href="{p["url"]}" tabindex="-1" aria-hidden="true">'
                   f'<img src="{p["img"]}" alt="" loading="{"eager" if i == 0 else "lazy"}"></a>'
                   f'<div class="text"><span class="tag">{p["kind"]} &middot; {p["date"]}</span>'
                   f'<h2><a href="{p["url"]}">{html.escape(p["title"])}</a></h2><p>{html.escape(p["summary"])}</p></div></li>\n')
    return ''.join(out)

index = (head('News | Out There Together',
              'News, guides and announcements from Out There Together, the new cruise holiday app for LGBTQ+ people.',
              'https://outtheretogether.com/news/') +
    '<main><div class="wrap news-index">\n<h1>News</h1>\n'
    '<p class="lede">Guides, announcements and press releases from Out There Together, the new cruise holiday app for LGBTQ+ people.</p>\n'
    '<ul class="posts">\n' + post_cards() +
    '</ul>\n<p>Journalists: photos, facts and contact details are on our <a href="/press/">press page</a>.</p>\n'
    '</div></main>\n' + footer)
os.makedirs(f'{site}/news', exist_ok=True)
open(f'{site}/news/index.html', 'w', encoding='utf-8', newline='').write(index)
print('built')
