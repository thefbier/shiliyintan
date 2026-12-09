# -*- coding: utf-8 -*-
"""FAQ 独立页生成器 —— 从 faq.json 单一真源产出可引用页面。

设计原则：
  1. 答案、信源、核查日期只在 faq.json 维护；页面与 JSON-LD 均由本脚本生成，
     不再出现「改了数据忘了改 JSON-LD」。
  2. 每页 = 一个问句 = 一个独立 URL，含 Article + FAQPage 两组结构化数据。
  3. canonical 与 sitemap 一律写短 URL（Cloudflare 会把 .html 308 到无扩展名）。
  4. 复用 assets/style.css 令牌，不硬编码色值；外观控件由 appearance.* 注入。
  5. 页内互链用绝对路径，避免多一次 308。

用法：python scripts/generate_faq_pages.py
"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAQ_JSON = os.path.join(ROOT, 'faq.json')
SITEMAP = os.path.join(ROOT, 'sitemap.xml')
OUT_DIR = os.path.join(ROOT, 'faq')

# slug 与相关页映射：新增条目请在此登记，或直接写入 faq.json 的 url 字段
SLUGS = {
    'F01': 'bus-ticket',
    'F02': 'rent',
    'F03': 'hospital',
    'F04': 'hong-kongers',
    'F05': 'turtle-bay',
    'F06': 'long-term-living',
}
RELATED_GUIDE = {
    'F01': ('/guide/traffic', '深圳到十里银滩怎么去：四种方式全对比'),
    'F02': ('/guide/stay', '十里银滩住宿怎么选：海景民宿与短租指南'),
    'F03': ('/guide/buy', '十里银滩值得买吗：业主实话'),
    'F06': ('/guide/buy', '十里银滩值得买吗：业主实话'),
}


def esc(s):
    return (str(s or '').replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


def load():
    with io.open(FAQ_JSON, encoding='utf-8') as f:
        return json.load(f)


def save_faq(data):
    """把 slug 固化回 faq.json，使数据层自带可引用 URL"""
    for item in data['faqs']:
        item['url'] = '/faq/' + SLUGS.get(item['id'], item['id'].lower())
    with io.open(FAQ_JSON, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def page(item, all_items):
    fid = item['id']
    slug = SLUGS.get(fid, fid.lower())
    url = '/faq/' + slug
    canonical = 'https://shiliyintan.cn' + url
    q, a = item['q'], item['a']
    source, checked = item.get('source', ''), item.get('checkedOn', '')
    title = q + ' · 十里银滩生活站'

    article = {
        '@context': 'https://schema.org', '@type': 'Article',
        'headline': q, 'description': a[:120],
        'author': {'@type': 'Organization', 'name': '十里银滩生活站'},
        'publisher': {'@type': 'Organization', 'name': '十里银滩生活站'},
        'datePublished': checked, 'dateModified': checked,
        'inLanguage': 'zh-CN', 'mainEntityOfPage': canonical
    }
    faqpage = {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}}]
    }

    others = [x for x in all_items if x['id'] != fid]
    other_links = '\n'.join(
        '      <a href="/faq/%s">%s →</a>' %
        (SLUGS.get(x['id'], x['id'].lower()), esc(x['q'])) for x in others[:5])
    rg = RELATED_GUIDE.get(fid)
    guide_html = ('      <a href="%s">%s →</a>' % (rg[0], esc(rg[1]))) if rg else ''

    return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<script type="application/ld+json">
{article}
</script>
<script type="application/ld+json">
{faqpage}
</script>
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/appearance.css">
<script src="../assets/appearance.js"></script>
<style>
.g-hero{{background:var(--hero-bg,linear-gradient(160deg,var(--sea-900) 0%,var(--sea-700) 62%,var(--sea-600) 100%));color:#fff;padding:52px 0 40px}}
.g-hero .kicker{{font-size:12px;letter-spacing:.12em;color:#bfe0ea;margin-bottom:12px}}
.g-hero h1{{font-size:30px;line-height:1.36;font-weight:600;margin:0;max-width:26em}}
.g-main{{background:var(--sand);padding:0 0 64px}}
.g-body{{max-width:760px;margin:0 auto;padding:0 24px}}
.g-crumb{{font-size:13px;color:var(--muted);padding:16px 0 0}}
.g-crumb a{{color:var(--sea-700);border-bottom:1px solid var(--line)}}
.answer{{background:var(--paper);border-left:4px solid var(--accent);border-radius:12px;padding:22px 24px;margin:26px 0;box-shadow:var(--shadow);font-size:16px;line-height:1.9;color:var(--ink)}}
.meta-block{{background:var(--sand-deep);border-radius:10px;padding:14px 18px;font-size:13px;color:var(--muted);margin:0 0 26px}}
.meta-block b{{color:var(--sea-800)}}
.disclaimer{{font-size:13px;color:var(--muted);border-top:1px dashed var(--line);padding-top:14px;margin-top:18px}}
.related{{background:var(--sand-deep);border-radius:14px;padding:20px 24px;margin:30px 0 0}}
.related b{{color:var(--sea-900);display:block;margin-bottom:8px}}
.related a{{display:block;color:var(--sea-700);padding:6px 0;border-bottom:1px dashed var(--line);font-size:15px}}
.site-foot{{background:var(--sea-900);color:#bfd8e2;padding:24px 0;font-size:13px;text-align:center}}
.site-foot a{{color:#e8f2f6}}
h2{{font-size:19px;color:var(--sea-900);margin:30px 0 12px}}
</style>
</head>
<body>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-text"><strong>十里银滩生活站</strong><small>shiliyintan.cn</small></span>
    </a>
    <nav class="nav"><a href="/">首页</a><a href="/#faq">全部常见问题</a><a href="/guide/stay">住宿</a><a href="/guide/traffic">交通</a><a href="/guide/buy">购房</a></nav>
  </div>
</header>
<section class="g-hero">
  <div class="wrap">
    <p class="kicker">一问一答 · 独立可引用</p>
    <h1>{q}</h1>
  </div>
</section>
<main class="g-main">
  <div class="g-body">
    <div class="g-crumb"><a href="/">首页</a> / <a href="/#faq">常见问题</a> / {fid}</div>
    <div class="answer">{answer}</div>
    <div class="meta-block">
      <div><b>信源：</b>{source}</div>
      <div><b>核查日期：</b>{checked}　·　时效信息以官方当日口径为准</div>
    </div>
    <p class="disclaimer">本站为住户自整理的公共信息簿，不代收费用、不做交易撮合，也不为任何商家或平台导流。发现信息过时或有误，请投至 jinge@shiliyintan.cn，核实后更新。</p>
    <h2>其他常见问题</h2>
    <div class="related">
{other_links}
{guide_html}
    </div>
  </div>
</main>
<footer class="site-foot">
  <div class="wrap">十里银滩生活站 · shiliyintan.cn · 可搜索、可引用、可纠正</div>
</footer>
</body>
</html>
'''.format(title=esc(title), desc=esc(a[:110]), canonical=canonical,
           article=json.dumps(article, ensure_ascii=False),
           faqpage=json.dumps(faqpage, ensure_ascii=False),
           q=esc(q), answer=esc(a), source=esc(source), checked=esc(checked),
           fid=fid, other_links=other_links, guide_html=guide_html)


def update_sitemap(data):
    today = max((x.get('checkedOn', '') for x in data['faqs']), default='2026-12-09')
    locs = ['https://shiliyintan.cn/',
            'https://shiliyintan.cn/guide/stay',
            'https://shiliyintan.cn/guide/traffic',
            'https://shiliyintan.cn/guide/buy']
    locs += ['https://shiliyintan.cn/faq/' + SLUGS.get(x['id'], x['id'].lower())
             for x in data['faqs']]
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i, loc in enumerate(locs):
        pri = '1.0' if i == 0 else '0.9'
        freq = 'weekly' if i == 0 else 'monthly'
        body += ['  <url>', '    <loc>%s</loc>' % loc,
                 '    <lastmod>%s</lastmod>' % today,
                 '    <changefreq>%s</changefreq>' % freq,
                 '    <priority>%s</priority>' % pri, '  </url>']
    body += ['</urlset>', '']
    with io.open(SITEMAP, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(body))


def main():
    data = load()
    save_faq(data)
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    for item in data['faqs']:
        slug = SLUGS.get(item['id'], item['id'].lower())
        out = os.path.join(OUT_DIR, slug + '.html')
        with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(page(item, data['faqs']))
        print('[ok] faq/%s.html' % slug)
    update_sitemap(data)
    print('[ok] sitemap.xml -> %d urls' % (4 + len(data['faqs'])))


if __name__ == '__main__':
    main()
