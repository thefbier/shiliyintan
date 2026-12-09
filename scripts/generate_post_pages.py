# -*- coding: utf-8 -*-
"""文章独立页生成器 —— 从 content.json 的 p001–p005 产出可索引页面。

设计原则（与 generate_faq_pages.py 一致）：
  1. 正文、标题、标签只在 content.json 维护；页面与 JSON-LD 由本脚本生成。
  2. 每页 = 一个独立 URL，含 Article 结构化数据，canonical 写短 URL。
  3. 每页挂「深入阅读」互链到对应 FAQ 页与 guide 页，避免五页成为孤立薄页。
  4. 同时把 url 固化回 content.json，使首页 posts 卡片可跳转独立页。
  5. sitemap 统一由本脚本重建（首页 + 3 guide + 6 FAQ + 5 posts = 15）。

用法：python scripts/generate_post_pages.py
"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content.json')
FAQ_JSON = os.path.join(ROOT, 'faq.json')
SITEMAP = os.path.join(ROOT, 'sitemap.xml')
OUT_DIR = os.path.join(ROOT, 'posts')
BASE = 'https://shiliyintan.cn'

# 每篇的深入阅读：既指向 FAQ 可引用页，也指向 guide 深度页，形成内容簇
DEEP_LINKS = {
    'p001': [('/faq/rent', '租房一个月多少钱：挂牌价口径'),
             ('/guide/stay', '住宿怎么选：三类房源对比'),
             ('/faq/long-term-living', '适合长期居住吗：本站立场')],
    'p002': [('/faq/bus-ticket', '楼巴票价与买票渠道'),
             ('/guide/traffic', '去深圳四种方式全对比'),
             ('/faq/turtle-bay', '海龟湾预约与门票口径')],
    'p003': [('/guide/buy', '值得买吗：业主实话'),
             ('/faq/long-term-living', '长住的持续维护成本'),
             ('/faq/rent', '租房验房 7 项清单')],
    'p004': [('/faq/hong-kongers', '住了多少香港人：官方数据'),
             ('/faq/hospital', '最近的三甲医院与距离'),
             ('/faq/bus-ticket', '楼巴直达莲塘口岸')],
    'p005': [('/faq/long-term-living', '本站长住判断与短板'),
             ('/faq/rent', '租金与持有成本口径'),
             ('/guide/traffic', '通勤便利度实测')],
    'p006': [('/faq/turtle-bay', '海龟湾在双月湾：预约与门票口径'),
             ('/guide/traffic', '沙滩免费、楼巴怎么坐'),
             ('/posts/p007', '三个海湾横向对比')],
    'p007': [('/faq/turtle-bay', '海龟湾门票口径（在双月湾）'),
             ('/guide/stay', '住宿怎么选：三类房源对比'),
             ('/posts/p006', '周边玩法：赶海与免费景点')],
}


def esc(s):
    return (str(s or '').replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


def load(path):
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def page(post):
    pid = post['id']
    url = '/posts/' + pid
    canonical = BASE + url
    title = post['title'] + ' · 十里银滩生活站'
    desc = post.get('excerpt', '')
    date = post.get('date', '2026-12-09')
    tags = post.get('tags', [])
    sections = post.get('sections', [])

    article = {
        '@context': 'https://schema.org', '@type': 'Article',
        'headline': post['title'], 'description': desc,
        'author': {'@type': 'Organization', 'name': '十里银滩生活站'},
        'publisher': {'@type': 'Organization', 'name': '十里银滩生活站'},
        'datePublished': date, 'dateModified': date,
        'inLanguage': 'zh-CN', 'mainEntityOfPage': canonical,
        'keywords': '、'.join(tags),
        'about': {'@type': 'Place', 'name': '十里银滩',
                  'address': {'@type': 'PostalAddress',
                              'addressLocality': '惠东县',
                              'addressRegion': '广东省',
                              'addressCountry': 'CN'}}
    }

    body = '\n'.join(
        '    <h2>%s</h2>\n    <p>%s</p>' % (esc(s.get('heading', '')), esc(s.get('text', '')))
        for s in sections)
    tag_html = ''.join('<span class="tag">#%s</span>' % esc(t) for t in tags)
    deep = DEEP_LINKS.get(pid, [])
    deep_html = '\n'.join(
        '      <a href="%s">%s →</a>' % (u, esc(t)) for u, t in deep)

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
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/appearance.css">
<script src="../assets/appearance.js"></script>
<style>
.g-hero{{background:var(--hero-bg,linear-gradient(160deg,var(--sea-900) 0%,var(--sea-700) 62%,var(--sea-600) 100%));color:#fff;padding:52px 0 40px}}
.g-hero .kicker{{font-size:12px;letter-spacing:.12em;color:#bfe0ea;margin-bottom:12px}}
.g-hero h1{{font-size:30px;line-height:1.36;font-weight:600;margin:0 0 12px;max-width:26em}}
.g-hero .meta{{font-size:13px;color:#cfe6ee}}
.g-main{{background:var(--sand);padding:0 0 64px}}
.g-body{{max-width:760px;margin:0 auto;padding:0 24px}}
.g-crumb{{font-size:13px;color:var(--muted);padding:16px 0 0}}
.g-crumb a{{color:var(--sea-700);border-bottom:1px solid var(--line)}}
.lead{{background:var(--paper);border-left:4px solid var(--accent);border-radius:12px;padding:20px 24px;margin:26px 0;box-shadow:var(--shadow);font-size:16px;line-height:1.85}}
.g-body h2{{font-size:20px;color:var(--sea-900);margin:30px 0 12px}}
.g-body p{{color:var(--ink);font-size:15.5px;line-height:1.9}}
.tags{{margin:18px 0}}
.disclaimer{{font-size:13px;color:var(--muted);border-top:1px dashed var(--line);padding-top:14px;margin-top:26px}}
.related{{background:var(--sand-deep);border-radius:14px;padding:20px 24px;margin:30px 0 0}}
.related b{{color:var(--sea-900);display:block;margin-bottom:8px}}
.related a{{display:block;color:var(--sea-700);padding:6px 0;border-bottom:1px dashed var(--line);font-size:15px}}
.site-foot{{background:var(--sea-900);color:#bfd8e2;padding:24px 0;font-size:13px;text-align:center}}
</style>
</head>
<body>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">
      <span class="brand-mark" aria-hidden="true"></span>
      <span class="brand-text"><strong>十里银滩生活站</strong><small>shiliyintan.cn</small></span>
    </a>
    <nav class="nav"><a href="/">首页</a><a href="/#posts">全部文章</a><a href="/#faq">常见问题</a><a href="/guide/stay">住宿</a><a href="/guide/traffic">交通</a><a href="/guide/buy">购房</a></nav>
  </div>
</header>
<section class="g-hero">
  <div class="wrap">
    <p class="kicker">落地文章 · 独立可引用</p>
    <h1>{h1}</h1>
    <p class="meta">{cat} · 更新 {date} · 住户自整理，以官方当日口径为准</p>
  </div>
</section>
<main class="g-main">
  <div class="g-body">
    <div class="g-crumb"><a href="/">首页</a> / <a href="/#posts">落地文章</a> / {pid}</div>
    <div class="lead">{desc}</div>
{body}
    <div class="tags">{tag_html}</div>
    <p class="disclaimer">本站为住户自整理的公共信息簿，不代收费用、不做交易撮合，也不为任何商家或平台导流。发现信息过时或有误，请投至 jinge@shiliyintan.cn，核实后更新。</p>
    <div class="related"><b>深入阅读</b>
{deep_html}
    </div>
  </div>
</main>
<footer class="site-foot">
  <div class="wrap">十里银滩生活站 · shiliyintan.cn · 可搜索、可引用、可纠正</div>
</footer>
</body>
</html>
'''.format(title=esc(title), desc=esc(desc), canonical=canonical,
           article=json.dumps(article, ensure_ascii=False),
           h1=esc(post['title']), cat=esc(post.get('category', '')),
           date=esc(date), pid=pid, body=body, tag_html=tag_html,
           deep_html=deep_html)


def build_sitemap(posts):
    """统一重建 sitemap：首页 + 3 guide + 6 FAQ + 7 posts = 17"""
    faq = load(FAQ_JSON)
    slug = {'F01': 'bus-ticket', 'F02': 'rent', 'F03': 'hospital',
            'F04': 'hong-kongers', 'F05': 'turtle-bay', 'F06': 'long-term-living'}
    # lastmod 用各页自身核查/更新日期，不统一写今天（事实准确原则）
    entries = [(BASE + '/', '2026-12-09')]
    entries += [(BASE + '/guide/' + x, '2026-12-09') for x in ('stay', 'traffic', 'buy')]
    entries += [(BASE + '/faq/' + slug.get(x['id'], x['id'].lower()),
                 x.get('checkedOn', '2026-11-25')) for x in faq['faqs']]
    entries += [(BASE + '/posts/' + x['id'], x.get('date', '2026-11-20'))
                for x in posts if x['id'].startswith('p0')]

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i, (loc, modified) in enumerate(entries):
        out += ['  <url>', '    <loc>%s</loc>' % loc,
                '    <lastmod>%s</lastmod>' % modified,
                '    <changefreq>%s</changefreq>' % ('weekly' if i == 0 else 'monthly'),
                '    <priority>%s</priority>' % ('1.0' if i == 0 else '0.8'),
                '  </url>']
    out += ['</urlset>', '']
    with io.open(SITEMAP, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    return len(entries)


def main():
    data = load(CONTENT)
    posts = [p for p in data['posts'] if p['id'].startswith('p0')]
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    for p in posts:
        p['url'] = '/posts/' + p['id']       # 固化 URL 回真源
        with io.open(os.path.join(OUT_DIR, p['id'] + '.html'), 'w',
                     encoding='utf-8', newline='\n') as f:
            f.write(page(p))
        print('[ok] posts/%s.html' % p['id'])
    with io.open(CONTENT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print('[ok] content.json URLs fixed')
    n = build_sitemap(posts)
    print('[ok] sitemap.xml -> %d urls' % n)


if __name__ == '__main__':
    main()
