# -*- coding: utf-8 -*-
"""页脚唯一真源。

为什么要有这个模块（2026-12-11）
  原页脚就一行「十里银滩生活站 · shiliyintan.cn · 可搜索、可引用、可纠正」，
  加一句免责声明。问题有三：
    1. 到了页面底部没有下一步可点——读者看完一条问答，只能滚回顶部。
    2. 核查/复核日期不出现，站点的生命周期机制在页尾不可见。
    3. 中文 22 页与英文 7 页各写一份，改一次要改 29 处。

现在的结构（四栏 + 底条）
    一、这个站是什么（定位 + 开发主体与建站主体的分开声明）
    二、先查这几条（五个高意图入口）
    三、关于这个站（关于 / 更新日志 / 英文版 / 投稿纠错）
    四、核对与更新（最近核查、下次复核、口径提示——从 updates.json 读，不手写）

调用
    import footer
    footer.zh()    # 中文页
    footer.en()    # 英文页
"""

import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAIL = 'jinge@shiliyintan.cn'

# 建站时间取工程首次提交（2026-11-25，北京时间），不是估计值。
# 域名正式解析在 12 月初，页脚只写「建站」，避免把上线日写成建站日。
ESTABLISHED = '2026-11-25'


def _post_count():
    """落地文章篇数从 content.json 真源读，避免页脚写死数字后过期。"""
    try:
        d = json.load(io.open(os.path.join(ROOT, 'content.json'), encoding='utf-8'))
        return len([p for p in (d.get('posts') or []) if str(p.get('id', '')).startswith('p0')])
    except Exception:
        return 0


def _meta():
    """核查日期与条目数一律从 updates.json 读，避免页脚写死日期后过期。"""
    try:
        d = json.load(io.open(os.path.join(ROOT, 'updates.json'), encoding='utf-8'))
        m = d.get('meta') or {}
        return {
            'checked': m.get('lastChecked') or '',
            'next': m.get('nextReview') or '',
            'count': len(d.get('entries') or []),
        }
    except Exception:
        return {'checked': '', 'next': '', 'count': 0}


# 定位声明只在 foot-note 出现一次；底条不再重复同一组边界词（2026-12-17）。
# 一处说全：把原来底条才有的「不卖房、不导流」并进来，避免同一区块说两遍。
NOTE_ZH = ('项目名碧桂园十里银滩（惠东县稔山镇亚婆角，Country Garden 开发）。'
           '本站由住户自发搭建，非官方、非经营性；与开发商及物业无隶属或合作关系，'
           '不卖房、不代收费用、不做交易撮合或导流。')

NOTE_EN = ('Shiliyintan (Country Garden Shiliyintan) is a coastal development at Yapojiao, '
           'Renshan, Huidong, Huizhou, built by Country Garden. Run by residents, unofficial, '
           'non-commercial; no affiliation with the developer or property management — '
           'no property sales, no payments collected, no deal brokering or referral fees.')


def _links(pairs):
    return ''.join('<a href="%s">%s</a>' % (href, label) for href, label in pairs)


def _shell(cols, bar):
    return ('<footer class="site-foot">\n'
            '  <div class="wrap foot-grid">\n%s  </div>\n'
            '  <div class="wrap foot-bar">%s</div>\n'
            '</footer>\n' % (cols, bar))


def zh():
    m = _meta()
    look = _links([
        ('/wenda/banche-piao', '楼巴票价与买票'),
        ('/yuding', '订票、订房与找店入口'),
        ('/wenda/zufang-jia', '房租行情'),
        ('/wenda/zui-jin-yiyuan', '最近的三甲医院'),
        ('/zhinan/taifeng', '台风来了怎么办'),
        ('/zhinan', '落地指南 · 全部 %d 篇' % _post_count()),
    ])
    about = _links([
        ('/guanyu', '关于本站 · 七条纪律'),
        ('/gengxin', '更新日志（%d 条）' % m['count']),
        ('/tougao', '投稿 · 纠错'),
        ('/en/', 'English'),
    ])
    cols = (
        '    <div class="foot-col foot-brand">\n'
        '      <p class="foot-name">十里银滩生活站</p>\n'
        '      <p class="foot-tag">楼巴票价、房租行情、就医路径、台风与盐雾——'
        '每条标来源和核查日期，查不到的写「未取得」。</p>\n'
        '      <p class="foot-note">%s</p>\n'
        '    </div>\n'
        '    <div class="foot-col"><p class="foot-h">先查这几条</p>%s</div>\n'
        '    <div class="foot-col"><p class="foot-h">关于这个站</p>%s</div>\n'
        '    <div class="foot-col"><p class="foot-h">核对与更新</p>'
        '<p class="foot-line">建站 %s</p>'
        '<p class="foot-line">最近核查 %s</p>'
        '<p class="foot-line">下次复核 %s</p>'
        '<p class="foot-line">价格、班次、门票以官方当日口径为准</p></div>\n'
        % (NOTE_ZH, look, about, ESTABLISHED, m['checked'], m['next']))
    bar = ('<span>© 2026 十里银滩生活站 · 住户自建</span>'
           '<span>纠错：<a href="/tougao">投稿页</a> · <a href="mailto:%s">%s</a></span>'
           % (MAIL, MAIL))
    return _shell(cols, bar)


def en():
    m = _meta()
    look = _links([
        ('/en/getting-here', 'Getting here'),
        ('/en/monthly-stay', 'Monthly stay'),
        ('/en/cash-pay', 'Paying in cash'),
        ('/en/clinic', 'Seeing a doctor'),
        ('/en/visa-free', 'Visa-free days'),
        ('/en/supermarket', 'Supermarket'),
        ('/en/booking', 'Booking & tickets'),
    ])
    about = _links([
        ('/en/', 'English index · what changed'),
        ('/gengxin', 'Update log (Chinese)'),
        ('/guanyu', 'About this site (Chinese)'),
        ('/', 'Chinese site — much larger'),
    ])
    cols = (
        '    <div class="foot-col foot-brand">\n'
        '      <p class="foot-name">Shiliyintan Life Station</p>\n'
        '      <p class="foot-tag">Coach fares, monthly rent, the nearest hospital, typhoons and '
        'salt-air corrosion — checked, dated, and written for people who actually stay here.</p>\n'
        '      <p class="foot-note">%s</p>\n'
        '    </div>\n'
        '    <div class="foot-col"><p class="foot-h">Look it up</p>%s</div>\n'
        '    <div class="foot-col"><p class="foot-h">About</p>%s</div>\n'
        '    <div class="foot-col"><p class="foot-h">Checked and updated</p>'
        '<p class="foot-line">Founded November 2026</p>'
        '<p class="foot-line">Last checked %s</p>'
        '<p class="foot-line">Next review %s</p>'
        '<p class="foot-line">Fares, timetables and ticket prices: confirm with the operator on the day.</p></div>\n'
        % (NOTE_EN, look, about, m['checked'], m['next']))
    bar = ('<span>© 2026 Shiliyintan Life Station · run by residents</span>'
           '<span>Corrections: <a href="mailto:%s">%s</a></span>' % (MAIL, MAIL))
    return _shell(cols, bar)


if __name__ == '__main__':
    import sys
    print(zh() if '--en' not in sys.argv else en())


def inject(html, lang='zh'):
    """把模板里的 <!--FOOT--> 占位换成真页脚。生成器只管留占位，不抄内容。"""
    return html.replace('<!--FOOT-->', en() if lang == 'en' else zh())
