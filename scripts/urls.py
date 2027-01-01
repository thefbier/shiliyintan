# -*- coding: utf-8 -*-
"""站点 URL 单一真源 —— 全站拼音命名（2026-12-09 改造）。

命名约定（三个目录名都必须是常用词，回译即成词，无同音歧义）
  /zhinan/<slug>   指南与落地文章：一个题目一个页，不再区分「guide / posts」
  /wenda/<slug>    一问一答（原 /faq）
  /chujing         按处境找（原 /huati、更早 /topics）
  /tougao          投稿与纠错（原首页 #connect 锚点，2026-12-11 独立成页）
  协议文件 llms.txt / robots.txt / sitemap.xml 保持原名，本地化会破坏约定。

为什么 /huati 改成 /chujing（2026-12-11）
  「话题 / huati」听起来像论坛与标签云；而导航项原来叫「内容地图」，读者第一反应是
  sitemap——一个给机器看的清单。这页真正的职能是「按你现在的处境挑一条」，
  于是标签改为「按处境找」，路径也跟着落到 chujing，让 URL 与页面说的是同一件事。
  /huati 与 /topics 各留一条 301，只跳一跳，不新增链路。

为什么目录叫 zhinan 而不是 zhiyin
  「指引」不是常用名词，拼成 zhiyin 第一反应是「知音」。目录名的作用是让
  人看见 URL 就知道这属于哪类内容，zhiyin 做不到这一点。zhinan（指南）
  是标准词，与 wenda（问答）、huati（话题）构成同类体系。

为什么不保留 p001 编号、也不改用英文 slug
  1. 站点主战场是中文用户：链接要在微信群、朋友圈、口述里可读可念，
     「/zhinan/taifeng」能念出来，「/posts/p009」念不出来。
  2. 域名 shiliyintan.cn 本身即拼音，路径统一到同一语言体系，整条链接一致。
  3. 编号对人和机器都不携带语义，还暗示「内部稿件」，不利于被引用与被判断为权威页。
  4. 拼音对 Google 几乎无语义权重（URL 关键词是很弱的排名因素），
     这里的价值在人的可读性；机器的语义由 title / H1 / 正文 / JSON-LD 承担。
     所以拼音不求「塞关键词」，只求「看得懂、念得出、猜得到」。
"""
import io
import json
import os


DIR_GUIDE = 'zhinan'
DIR_FAQ = 'wenda'
DIR_EN = 'en'
PATH_MAPS = '/chujing'


def url_en(slug):
    """英文页路径。slug 列表的真源是 en.json，这里是唯一的路径拼装处。"""
    return '/' + DIR_EN + '/' + slug

GUIDE = {
    'stay': 'zhusu',        # 住宿怎么选
    'traffic': 'jiaotong',  # 深圳到十里银滩怎么去
    'buy': 'maifang',       # 值得买吗
}

POST = {
    'p001': 'zufang-qikeng',      # 租房 7 个坑
    'p002': 'banche',             # 到深圳的班车与口岸交通
    'p003': 'haiyan-fanghu',      # 盐雾腐蚀与防护
    'p004': 'gangren-shenghuo',   # 港人生活
    'p005': 'shenghuo-chengben',  # 生活成本账
    'p006': 'gonglue',            # 游玩攻略
    'p007': 'san-wan-duibi',      # 三个海湾对比
    'p008': 'taifeng',            # 台风应对
    'p009': 'kanbing',            # 看病与就医
    'p010': 'qinzi',              # 亲子与两日行程
    'p011': 'tianqi',             # 天气与最佳月份（2026-12-15）
    'p012': 'wuyefei',            # 物业费（2026-12-15）
    'p013': 'juzhu-renqun',       # 谁适合住：不同人群的居住成本（2026-12-15）
    'p014': 'fangjia',            # 房价：2026-12 平台挂牌区间与分组团（2026-12-22）
    'p015': 'haixian-shichang',   # 海鲜市场在哪、怎么买、什么价（2026-12-22）
    'p016': 'tingchefei',         # 停车费：业主月卡、访客临停（2026-12-29）
    'p017': 'zai-na',             # 十里银滩在哪里：行政区与到三地距离（2026-12-29）
}

FAQ = {
    'F01': 'banche-piao',     # 班车票价与买票渠道
    'F02': 'zufang-jia',      # 租房一个月多少钱
    'F03': 'zui-jin-yiyuan',  # 最近的三甲医院
    'F04': 'gangren',         # 住了多少香港人
    'F05': 'haiguiwan',       # 海龟湾预约与门票
    'F06': 'changzhu',        # 适合长期居住吗
    'F07': 'taifeng-tingke',  # 台风停课停工与五复
    'F08': 'duanzu',          # 一个月或过冬短租
}

# FAQ 旧 slug（改造前用的英文）→ 新 slug
FAQ_OLD = {
    'bus-ticket': 'banche-piao',
    'rent': 'zufang-jia',
    'hospital': 'zui-jin-yiyuan',
    'hong-kongers': 'gangren',
    'turtle-bay': 'haiguiwan',
    'long-term-living': 'changzhu',
}

# 旧路径 → 新路径（写进 Cloudflare Pages 的 _redirects，301 永久转移）
LEGACY = {}
LEGACY.update({'/guide/' + k: '/' + DIR_GUIDE + '/' + v for k, v in GUIDE.items()})
LEGACY.update({'/posts/' + k: '/' + DIR_GUIDE + '/' + v for k, v in POST.items()})
LEGACY.update({'/faq/' + k: '/' + DIR_FAQ + '/' + v for k, v in FAQ_OLD.items()})
LEGACY['/topics'] = PATH_MAPS
# 2026-12-11：导航项「内容地图」更名「按处境找」，标签与路径一起改。
# 旧的 /huati 只做一跳；/topics 直接指向最终地址，不形成 topics→huati→chujing 链。
LEGACY['/huati'] = PATH_MAPS

# 拼音化第一版（2026-12-09）的目录名与 slug。zhiyin 与「知音」同拼、不达意，
# 2026-12-10 改为 zhinan；同时把三个念不通的 slug 一并理顺。
# 这些是静态 301 规则，跳到最终地址只一跳，不会形成跳转链。
SLUG_V1_RENAMED = {
    'banba': 'banche',
    'banba-piao': 'banche-piao',
    'zhoubian-wanfa': 'gonglue',
    'kanbing-quanlujing': 'kanbing',
}
for _v1, _new in SLUG_V1_RENAMED.items():
    LEGACY['/zhiyin/' + _v1] = '/' + DIR_GUIDE + '/' + _new
    LEGACY['/wenda/' + _v1] = '/' + DIR_FAQ + '/' + _new
for _k, _v in list(GUIDE.items()):
    if _v not in SLUG_V1_RENAMED:
        LEGACY['/zhiyin/' + _v] = '/' + DIR_GUIDE + '/' + _v
for _k, _v in list(POST.items()):
    if _v not in SLUG_V1_RENAMED and _v not in {x for x in LEGACY.values()}:
        LEGACY['/zhiyin/' + _v] = '/' + DIR_GUIDE + '/' + _v
# 注意：FAQ 的现行路径就是 /wenda/<slug>，不需要登记「第一版」——
# 登记了就会变成 /wenda/x -> /wenda/x 的自我 301，Cloudflare 会判定为循环。


def url_guide(key):
    return '/' + DIR_GUIDE + '/' + GUIDE[key]


def url_post(pid):
    return '/' + DIR_GUIDE + '/' + POST[pid]


def url_faq(fid):
    return '/' + DIR_FAQ + '/' + FAQ[fid]


def legacy_map():
    """旧路径 → 新路径，按长度倒序（替换时先长后短，避免前缀误伤）。"""
    return sorted(LEGACY.items(), key=lambda kv: -len(kv[0]))


def build_sitemap(root, base='https://www.shiliyintan.cn'):
    """统一重建 sitemap：首页 + 关于 + 按处境找 + 3 指南 + 6 问答 + 10 文章 + 英文。

    lastmod 一律取各页自身核查/更新日期，不统一写今天（事实准确原则）。
    """
    with io.open(os.path.join(root, 'content.json'), encoding='utf-8') as f:
        content = json.load(f)
    with io.open(os.path.join(root, 'faq.json'), encoding='utf-8') as f:
        faq = json.load(f)

    home_updated = content.get('site', {}).get('updated', '2026-12-11')
    entries = [(base + '/', home_updated, 'weekly', '1.0'),
               (base + PATH_MAPS, '2026-12-11', 'weekly', '0.9'),
               (base + '/zhinan', '2026-12-11', 'weekly', '0.9'),
               (base + '/wenda', '2026-12-11', 'weekly', '0.7')]
    entries.append((base + '/guanyu', '2026-12-11', 'yearly', '0.4'))
    entries.append((base + '/gengxin', '2026-12-11', 'weekly', '0.5'))
    entries.append((base + '/tougao', '2026-12-11', 'yearly', '0.4'))
    entries.append((base + '/yuding', '2027-01-01', 'weekly', '0.8'))
    entries.append((base + '/en/booking', '2027-01-02', 'weekly', '0.7'))
    entries += [(base + url_guide(k), '2026-12-09', 'monthly', '0.8')
                for k in ('stay', 'traffic', 'buy')]
    entries += [(base + url_faq(x['id']), x.get('checkedOn', '2026-11-25'),
                 'monthly', '0.8') for x in faq['faqs']]
    entries += [(base + url_post(p['id']), p.get('date', '2026-11-20'),
                 'monthly', '0.8') for p in content['posts']
                if p['id'] in POST]

    # 英文页：内容真源是 en.json，路径由 url_en() 统一拼。
    en_path = os.path.join(root, 'en.json')
    if os.path.isfile(en_path):
        with io.open(en_path, encoding='utf-8') as f:
            en = json.load(f)
        end = en['meta'].get('checkedOn', '2026-12-09')
        entries.append((base + '/' + DIR_EN + '/', end, 'monthly', '0.7'))
        entries += [(base + url_en(x['slug']), end, 'monthly', '0.7')
                    for x in en['pages']]

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, modified, freq, pri in entries:
        out += ['  <url>', '    <loc>%s</loc>' % loc,
                '    <lastmod>%s</lastmod>' % modified,
                '    <changefreq>%s</changefreq>' % freq,
                '    <priority>%s</priority>' % pri, '  </url>']
    out += ['</urlset>', '']
    with io.open(os.path.join(root, 'sitemap.xml'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    return len(entries)


def build_redirects(root):
    """写出 _redirects（Cloudflare Pages 静态重定向，301 保权重）。

    同时登记 .html 变体：旧页面是以 .html 文件存在的，外链与搜索引擎里
    两种写法都可能出现，只写无后缀会漏掉一部分请求。
    """
    lines = ['# 旧路径 301 到新路径（2026-12-09 拼音化改造，2026-12-10 目录改为 zhinan）']
    kept = 0
    for old, new in sorted(LEGACY.items()):
        if old == new:          # 自我重定向必然成环，直接丢弃
            continue
        lines.append('%s %s 301' % (old, new))
        lines.append('%s.html %s 301' % (old, new))
        kept += 1
    # 2026-12-29 撤下 /geo 公开自检页，301 到事实更正记录；必须固定在生成逻辑里，
    # 防止 build_redirects() 重跑时把这条规则冲掉。
    lines.append('/geo /gengxin 301')
    lines.append('')
    with io.open(os.path.join(root, '_redirects'), 'w',
                 encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    return kept * 2


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print('sitemap: %d urls' % build_sitemap(root))
    print('redirects: %d rules' % build_redirects(root))
