# -*- coding: utf-8 -*-
"""主导航唯一真源。

修的问题（2026-12-10）
  1. 语言切换项（English / 中文）此前混在内容导航里，与「住宿／交通／购房」同排，
     读者分不清哪个是栏目、哪个是换语言。
  2. 英文版导航只暴露 2 个内容页，另外 4 页从主导航不可达。
  3. 无当前页标记：进入子页后导航与首页完全一致。
  4. 中文内页没有英文入口，从英文页切到中文后成单向门。

再修（2026-12-11）：导航项会「变名字、丢高亮」
  根因不是样式，是导航项本身有两种类型混排：
    · 「落地指南」指向 /#posts、「常见问题」指向 /#faq —— 这是首页锚点，
      在子页点它必然跳回首页；落地后当前栏目变成「首页」，读者看到的就是
      「同一个栏目，点进去名字变了」。
    · 「住宿／交通／购房」指向三篇文章，与落地指南里同主题文章是两个入口
      指向同一个页面，导航项与目录项分不清。
  现在的规则：一个导航项 = 一个独立栏目页，一个栏目页 = 一个职能。

再修（2026-12-30）：栏目平铺、职能看不出来
  五个导航项此前全部同权排成一条，且「关于本站 / 投稿纠错」只能在页脚找到；
  与内容页的「深蓝 hero + 白卡片」一起造成全站雷同。
  现在按读者的动作分三组：
    查信息  按处境找 / 落地指南 / 常见问题
    看依据  更新日志 / 关于本站
    参与    纠错投稿
  首页独立在前，语言切换固定在末尾。分组只在视觉与语义层加层级，
  所有旧 URL 原样保留、不新增路径，SEO 契约不变。

规则
  - 内容导航只放栏目，语言切换固定在末尾，用 .switch 做视觉分隔。
  - 当前栏目用 .on + aria-current="page" 标记；栏目内文章标记所属栏目。
"""

ZH_GROUPS = [
    (None, [('/', '首页')]),
    ('查信息', [('/chujing', '按处境找'),
                ('/zhinan', '落地指南'),
                ('/wenda', '常见问题')]),
    ('看依据', [('/gengxin', '更新日志'),
                ('/guanyu', '关于本站')]),
    ('参与', [('/tougao', '纠错投稿')]),
]

EN_GROUPS = [
    (None, [('/en/', 'Home')]),
    ('Arrival & stays', [('/en/location', 'Where it is'),
                         ('/en/getting-here', 'Getting here'),
                         ('/en/coach', 'Coach'),
                         ('/en/booking', 'Booking'),
                         ('/en/monthly-stay', 'Monthly stay'),
                         ('/en/short-stay', 'Short stays')]),
    ('Costs & rules', [('/en/property-prices', 'Prices'),
                       ('/en/property-fees', 'Fees'),
                       ('/en/parking', 'Parking'),
                       ('/en/cost-of-living', 'Living costs')]),
    ('Coast & climate', [('/en/weather', 'Weather'),
                         ('/en/typhoon', 'Typhoons'),
                         ('/en/things-to-do', 'Things to do'),
                         ('/en/three-bays', 'Three bays')]),
    ('Living here', [('/en/cash-pay', 'Paying'),
                     ('/en/clinic', 'Doctor'),
                     ('/en/visa-free', 'Visa-free'),
                     ('/en/supermarket', 'Supplies'),
                     ('/en/hong-kong', 'Hong Kong'),
                     ('/en/faq', 'FAQ')]),
]

ZH_SWITCH = '<a href="/en/" lang="en" hreflang="en" class="switch">English</a>'
EN_SWITCH = '<a href="/" lang="zh-CN" hreflang="zh-CN" class="switch">中文</a>'


def zh_on(path):
    """按页面路径判定应高亮的栏目。

    只认「栏目归属」，不认具体文章：/zhinan/zhusu 高亮「落地指南」，
    /wenda/banche-piao 高亮「常见问题」。这样任何子页都不会出现「没有
    任何一项高亮」或「高亮跑到首页」的错觉。
    """
    p = (path or '/').rstrip('/') or '/'
    if p == '/chujing':
        return '/chujing'
    if p == '/gengxin':
        return '/gengxin'
    if p == '/guanyu':
        return '/guanyu'
    if p == '/tougao':
        return '/tougao'
    if p.startswith('/wenda'):
        return '/wenda'
    if p == '/zhinan' or p.startswith('/zhinan/'):
        return '/zhinan'
    if p in ('/', ''):
        return '/'
    return None


def en_on(path):
    p = (path or '/en/').rstrip('/') or '/en/'
    return p if p.startswith('/en/') else None


TOGGLE = ('<button class="nav-toggle" id="navToggle" aria-label="%s" '
          'aria-expanded="false" aria-controls="nav">'
          '<span></span><span></span><span></span></button>')

# 子页不加载 app.js，折叠菜单的开关逻辑直接内联，
# 避免「CSS 在 820px 下隐藏导航、页面又没有按钮」导致手机上无导航可点。
JS = ('<script>(function(){var t=document.getElementById("navToggle"),'
      'n=document.getElementById("nav");if(!t||!n)return;'
      'function set(o){n.classList.toggle("open",o);'
      't.setAttribute("aria-expanded",o?"true":"false");}'
      't.addEventListener("click",function(e){e.stopPropagation();'
      'set(!n.classList.contains("open"));});'
      'n.addEventListener("click",function(e){'
      'if(e.target.tagName==="A")set(false);});'
      'document.addEventListener("click",function(e){'
      'if(n.classList.contains("open")&&!n.contains(e.target)&&!t.contains(e.target))'
      'set(false);});'
      'document.addEventListener("keydown",function(e){'
      'if(e.key==="Escape")set(false);});'
      'window.addEventListener("resize",function(){'
      'if(window.innerWidth>820)set(false);});})();</script>')


def _groups(groups, on, switch):
    parts = []
    for label, items in groups:
        links = ''.join(
            '<a href="%s"%s>%s</a>'
            % (href, ' class="on" aria-current="page"' if href == on else '', text)
            for href, text in items)
        if label:
            parts.append('<span class="nav-seg" role="group" aria-label="%s" data-label="%s">%s</span>'
                         % (label, label, links))
        else:
            parts.append('<span class="nav-seg">%s</span>' % links)
    return ('<nav class="nav nav-grouped" id="nav">%s%s</nav>'
            % (''.join(parts), switch))


def zh_nav(path=None):
    """只返回 <nav> 这一段，不带折叠按钮与内联脚本。

    给 unify_nav / refresh_nav 这类「替换已有页面导航」的脚本用：
    页面里的按钮与脚本本来就在，返回整份会重复插入。
    """
    return _groups(ZH_GROUPS, zh_on(path) if path else None, ZH_SWITCH)


def en_nav(path=None):
    """英文版分组导航，给 generate_en_pages.py 与 unify_nav.py 共用。"""
    return _groups(EN_GROUPS, en_on(path), EN_SWITCH)


def zh(path=None, with_js=True):
    """with_js=False 用于加载了 app.js 的页面（首页）：那里按钮与开关逻辑已存在，
    再输出一份会绑两次、点一次开一次关。"""
    nav = zh_nav(path)
    if not with_js:
        return nav
    return '%s\n    %s\n    %s' % (nav, TOGGLE % '展开菜单', JS)


def en(slug=''):
    cur = '/en/' + slug if slug else '/en/'
    return ('%s\n    %s\n    %s'
            % (en_nav(cur), TOGGLE % 'Open menu', JS))
