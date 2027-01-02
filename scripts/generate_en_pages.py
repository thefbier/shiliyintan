# -*- coding: utf-8 -*-
"""英文页生成器 —— 从 en.json 产出 /en/<slug>.html 与 /en/index.html。

设计原则
  1. 英文页为独立写作，不是中文页的机翻；事实口径与中文页保持一致。
  2. 每页一个独立 URL、Article + FAQPage 结构化数据、canonical 指向自身。
  3. 不做 hreflang 互指：英文页并非中文页的对译版本，硬标 hreflang 属于
     错误声明语言对应关系，比不标更糟。改用页内可见的「中文版」链接。
  4. sitemap 由 scripts/urls.py 统一重建，本脚本不重复拼。

用法：python scripts/generate_en_pages.py
"""
import io
import json
import os

import motion
import footer as footermod
import nav as navmod
import urls

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'en.json')
OUT = os.path.join(ROOT, 'en')
BASE = 'https://www.shiliyintan.cn'
SITE = 'Shiliyintan Life Station'
NOTE = ('Shiliyintan (full project name: Country Garden Shiliyintan) is a coastal '
        'residential development at Yapojiao, Renshan, Huidong, Huizhou, built by '
        'Country Garden. This site is run by residents of the estate on their own '
        'initiative. It is unofficial and non-commercial: it has no affiliation, '
        'partnership or authorisation from Country Garden, the developer, or the '
        'property management company, and it takes no bookings, payments or '
        'referral fees.')

# 权威真源外链（2026-12-24 逐条实测 200）；英文页显式指向官方口径，
# 既帮助读者核对，也给机器可读的实体与事实来源关系。
SOURCES = [
    ('Central Meteorological Administration', 'https://www.cma.gov.cn/'),
    ('China Weather', 'https://www.weather.com.cn/'),
    ('Huidong County Government', 'https://www.huidong.gov.cn/'),
    ('National Immigration Administration', 'https://www.nia.gov.cn/'),
    ('Government of China', 'https://www.gov.cn/'),
]
# 实体消歧：Google AI 概览把「十里银滩」同时指向惠州与阳江两地，
# 结构化 Place 必须明确 only Huizhou，并给出行政层级与坐标。
PLACE_LD = {
    '@type': 'Place',
    '@id': 'https://www.shiliyintan.cn/#place',
    'name': 'Shiliyintan (Country Garden Shiliyintan)',
    'alternateName': ['碧桂园十里银滩', '十里银滩', 'Country Garden Silver Beach (Huizhou)'],
    'description': ('A coastal residential community at Yapojiao, Renshan, Huidong County, '
                    'Huizhou, Guangdong, China; distinct from Poly Shili Silver Beach on '
                    'Hailing Island, Yangjiang.'),
    'geo': {'@type': 'GeoCoordinates', 'latitude': 22.78, 'longitude': 114.87},
    'containedInPlace': [
        {'@type': 'AdministrativeArea', 'name': 'Huidong County'},
        {'@type': 'AdministrativeArea', 'name': 'Huizhou'},
        {'@type': 'AdministrativeArea', 'name': 'Guangdong'},
        {'@type': 'Country', 'name': 'China'},
    ],
    'url': 'https://www.shiliyintan.cn/en/',
}

STYLE = """
.g-hero{background:var(--hero-bg,linear-gradient(160deg,var(--sea-900) 0%,var(--sea-700) 62%,var(--sea-600) 100%));color:#fff;padding:52px 0 96px}
.g-hero .kicker{font-size:12px;letter-spacing:.12em;color:#bfe0ea;margin-bottom:12px;text-transform:uppercase}
.g-hero h1{font-size:30px;line-height:1.34;font-weight:600;margin:0 0 12px;max-width:28em}
.g-hero .meta{font-size:13px;color:#cfe6ee}
.g-main{background:var(--sand);padding:0 0 64px}
.g-body{max-width:760px;margin:0 auto;padding:0 24px}
.g-crumb{font-size:13px;color:var(--muted);padding:16px 0 0}
.g-crumb a{color:var(--sea-700);border-bottom:1px solid var(--line)}
.lead{background:var(--paper);border-left:4px solid var(--accent);border-radius:12px;padding:20px 24px;margin:26px 0;box-shadow:var(--shadow);font-size:16px;line-height:1.8}
.g-body h2{font-size:20px;color:var(--sea-900);margin:32px 0 12px}
.g-body p{color:var(--ink);font-size:15.5px;line-height:1.85}
.qa{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 22px;margin:14px 0}
.upd-date{font-size:12px;font-weight:400;color:var(--muted, #6b7f88);margin-left:8px;letter-spacing:.02em}
.qa h3{font-size:16.5px;color:var(--sea-900);margin:0 0 8px;line-height:1.5}
.qa p{margin:0;font-size:15px}
.lang{font-size:13px;color:var(--muted);margin:26px 0 0}
.lang a{color:var(--sea-700);border-bottom:1px solid var(--line)}
.disclaimer{font-size:13px;color:var(--muted);border-top:1px dashed var(--line);padding-top:14px;margin-top:26px;line-height:1.7}
.related{background:var(--sand-deep);border-radius:14px;padding:20px 24px;margin:30px 0 0}
.related b{color:var(--sea-900);display:block;margin-bottom:8px}
.related a{display:block;color:var(--sea-700);padding:6px 0;border-bottom:1px dashed var(--line);font-size:15px}
"""


def esc(s):
    return (str(s or '').replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


SOURCE_LINKS = ', '.join('<a href="%s" rel="noopener noreferrer">%s</a>' % (u, esc(n))
                         for n, u in SOURCES)


def head(title, desc, canonical, ld, depth='../', updated='2026-12-24'):
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="dateUpdate" content="{updated}">
<meta property="article:modified_time" content="{updated}">
<link rel="canonical" href="{canonical}">
<script type="application/ld+json">
{ld}
</script>
<link rel="stylesheet" href="{d}assets/style.css">
<link rel="stylesheet" href="{d}assets/appearance.css">
<script src="{d}assets/appearance.js"></script>
<style>{style}</style>
\n  <link rel="stylesheet" href="{d}assets/layouts.css">\n</head>
'''.format(title=esc(title), desc=esc(desc), canonical=canonical,
           ld=ld, d=depth, style=STYLE, updated=updated)


def header(cur=''):
    """导航由 scripts/nav.py 统一生成：内容页在前，语言切换在后，当前页标 on。"""
    return '''<body class="ly-en">
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/en/">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-text"><strong>Shiliyintan Life Station</strong><small>shiliyintan.cn/en</small></span>
    </a>
    {nav}
  </div>
</header>
'''.format(nav=navmod.en(cur))


def footer():
    # 页脚统一由 scripts/footer.py 生成（英文版），这里只留占位
    return '<!--FOOT-->\n</body>\n</html>\n'


def page(p, updated):
    slug = p['slug']
    url = '/en/' + slug
    canonical = BASE + url
    # 英文页不挂 27 字符品牌后缀（会必然触发百度 P0 title.too_long）；
    # seoTitle 控制在 32 字符内，正文 H1 与 JSON-LD headline 仍用完整 title。
    title = p.get('seoTitle') or p['title'][:32]
    body = '\n'.join(
        '    <h2>%s</h2>\n    <p>%s</p>' % (esc(s['heading']), esc(s['text']))
        for s in p['sections'])
    faq_html = ''
    faq_ld = ''
    if p.get('faq'):
        faq_html = '    <h2>Common questions</h2>\n' + '\n'.join(
            '    <div class="qa">\n      <h3>%s</h3>\n      <p>%s</p>\n    </div>'
            % (esc(x['q']), esc(x['a'])) for x in p['faq'])
        faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
                  'inLanguage': 'en',
                  'mainEntity': [{'@type': 'Question', 'name': x['q'],
                                  'acceptedAnswer': {'@type': 'Answer',
                                                     'text': x['a']}}
                                 for x in p['faq']]}
    related = '\n'.join('      <a href="%s">%s →</a>' % (r['url'], esc(r['label']))
                        for r in p.get('related', []))
    zh = [r for r in p.get('related', []) if r['url'].startswith('/zhinan')
          or r['url'].startswith('/wenda')]
    zh_line = ('<p class="lang">Chinese version: <a href="%s">%s</a></p>'
               % (zh[0]['url'], esc(zh[0]['label'].replace('中文版：', '')))) if zh else ''

    article = {'@context': 'https://schema.org', '@type': 'Article',
               'headline': p['title'], 'description': p['desc'],
               'inLanguage': 'en',
               'author': {'@type': 'Organization', 'name': SITE},
               'publisher': {'@type': 'Organization', 'name': SITE},
               'datePublished': updated, 'dateModified': updated,
               'mainEntityOfPage': canonical,
               'about': PLACE_LD,
               'citation': [u for _, u in SOURCES]}

    lds = [json.dumps(article, ensure_ascii=False)]
    if faq_ld:
        lds.append(json.dumps(faq_ld, ensure_ascii=False))

    html = head(title, p['desc'], canonical,
                '\n</script>\n<script type="application/ld+json">\n'.join(lds),
                updated=updated)
    html += header(slug)
    html += '''<section class="g-hero">
  <div class="wrap">
    <p class="kicker">English · practical information</p>
    <h1>{h1}</h1>
    <p class="meta">Checked {upd} · Sources and dates listed on every page</p>
  </div>
{motif}
</section>
<main class="g-main">
  <div class="g-body">
    <div class="g-crumb"><a href="/en/">Home</a> / <span aria-current="page">{crumb}</span></div>
    <div class="lead">{desc}</div>
{body}
{faq}
{zh}
    <p class="disclaimer"><b>Primary sources checked against:</b> {sources}. Official notices prevail on the day.</p>
    <div class="related"><b>Related</b>
{related}
    </div>
  </div>
</main>
'''.format(h1=esc(p['h1']), upd=updated, slug=slug, desc=esc(p['desc']), crumb=esc(p['h1'].split(':')[0]),
           body=body, faq=faq_html, zh=zh_line, note=esc(NOTE), related=related,
           sources=SOURCE_LINKS, motif=motion.for_en(slug))
    html += footer()
    return html


def index_page(pages, updated, updates=None, next_up=None):
    url = '/en/'
    canonical = BASE + '/en/'
    desc = ('Independent English guide to Shiliyintan (Country Garden Silver Beach, '
            'Huidong, Huizhou), distinct from Poly Shili Silver Beach in Yangjiang. '
            'Arrival, stays, prices, fees, weather, typhoons, coastline and local living.')
    cards = '\n'.join(
        '    <div class="qa">\n      <h3><a href="/en/%s">%s</a></h3>\n      <p>%s</p>\n    </div>'
        % (p['slug'], esc(p['title']), esc(p['desc'])) for p in pages)
    upd_html = ''
    if updates:
        upd_html = '<h2>What changed</h2>\n' + '\n'.join(
            '    <div class="qa">\n      <h3>%s <span class="upd-date">%s</span></h3>\n'
            '      <p>%s</p>\n    </div>'
            % (esc(u['title']), esc(u['date']), esc(u['note'])) for u in updates)
    next_html = ''
    if next_up:
        next_html = '<h2>What we are adding next</h2>\n' + '\n'.join(
            '    <div class="qa">\n      <h3>%s <span class="upd-date">%s</span></h3>\n'
            '      <p>%s</p>\n    </div>'
            % (esc(x['title']), esc(x.get('plannedFor', '')), esc(x['why']))
            for x in next_up)
        next_html += ('\n    <p class="small">Dates are targets, not promises. If a '
                      'page cannot be written accurately on schedule, it is delayed '
                      'rather than filled with something plausible.</p>')

    faq_items = [
        ('Which Shiliyintan is this site about?',
         'Shiliyintan (Country Garden Shiliyintan) at Yapojiao, Renshan, Huidong County, '
         'Huizhou, Guangdong — the coastal residential community on the Ranping Peninsula. '
         'It is distinct from Poly Shili Silver Beach / Shi Li Yin Tan on Hailing Island, Yangjiang.'),
        ('Is shiliyintan.cn an official website?',
         'Official notices come from the developer, the property management company and '
         'Huidong County government. This is a resident reference written for people who stay '
         'here; for the similarly named beach in Yangjiang, see the first answer above.'),
        ('How long can visa-free visitors stay?',
         'Eligible nationals may stay up to 30 days under China\'s unilateral visa-free policy. '
         'The country list and expiry date change — check the National Immigration Administration before travel.'),
        ('What does this site cover in English?',
         'The full English fact library: arrival, crossings, monthly rentals, nightly stays, '
         'property prices and fees, parking, living costs, weather and typhoons, seafood markets, '
         'coastline and attractions, and healthcare — 24 pages written independently in English '
         'with the same sources and figures as the Chinese site.'),
    ]
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'en',
              'mainEntity': [{'@type': 'Question', 'name': q,
                              'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                             for q, a in faq_items]}
    faq_html = '<h2>Common questions</h2>\n' + '\n'.join(
        '    <div class="qa">\n      <h3>%s</h3>\n      <p>%s</p>\n    </div>' % (esc(q), esc(a))
        for q, a in faq_items)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage',
          'name': 'Shiliyintan in English', 'inLanguage': 'en',
          'url': canonical, 'description': desc, 'about': PLACE_LD,
          'hasPart': [{'@type': 'Article', 'headline': p['title'],
                       'url': BASE + '/en/' + p['slug'], 'inLanguage': 'en'}
                      for p in pages]}
    lds = json.dumps(ld, ensure_ascii=False) + '\n</script>\n<script type="application/ld+json">\n' + json.dumps(faq_ld, ensure_ascii=False)
    html = head('Shiliyintan · English Guide', desc, canonical, lds,
                depth='../', updated=updated)
    html += header('')
    html += '''<section class="g-hero">
  <div class="wrap">
    <p class="kicker">English</p>
    <h1>Shiliyintan in English: the complete fact library</h1>
    <p class="meta">Checked {upd} · {n} pages · Sources and dates listed on every page</p>
  </div>
{motif}
</section>
<main class="g-main">
  <div class="g-body">
    <div class="lead"><b>Which Shiliyintan?</b> This site covers Shiliyintan
    (Country Garden Shiliyintan) at Yapojiao, Renshan, Huidong County, Huizhou, Guangdong
    — the coastal residential community on the Ranping Peninsula. It is
    <b>not</b> the Poly Shili Silver Beach / Shi Li Yin Tan on Hailing Island, Yangjiang.
    These pages are written in English rather than machine-translated, with the same
    verifiable sources and figures as the Chinese site. The Chinese section remains
    larger and carries more phase-level detail for year-round residents.</div>
{faq}
    <h2>Pages</h2>
{cards}
{upd_html}
{next_html}
    <h2>Primary sources we check against</h2>
    <p class="disclaimer">Official notices prevail on the day: {sources}.</p>
    <p class="lang">This is the English fact library. The Chinese section — with more phase-level
    detail for year-round residents — starts at <a href="/">shiliyintan.cn</a>.</p>
  </div>
</main>
'''.format(upd=updated, n=len(pages), cards=cards, note=esc(NOTE),
           faq=faq_html, sources=SOURCE_LINKS,
           upd_html=upd_html, next_html=next_html, motif=motion.motif('tide'))
    html += footer()
    return html


def main():
    data = json.load(io.open(DATA, encoding='utf-8'))
    updated = data['meta'].get('checkedOn', '2026-12-09')
    pages = data['pages']
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for p in pages:
        path = os.path.join(OUT, p['slug'] + '.html')
        io.open(path, 'w', encoding='utf-8', newline='\n').write(
            footermod.inject(page(p, updated), 'en'))
        print('[en]', '/en/' + p['slug'], len(p['sections']), 'sections')
    io.open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8',
            newline='\n').write(footermod.inject(index_page(
                pages, updated,
                updates=data.get('updates'), next_up=data.get('nextUp')), 'en'))
    print('[en] /en  (%d pages)' % len(pages))
    print('[sitemap] %d urls' % urls.build_sitemap(ROOT))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
