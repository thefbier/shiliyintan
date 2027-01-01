# -*- coding: utf-8 -*-
"""把全站页脚刷新成 scripts/footer.py 的最新版本（2026-12-11）。

为什么需要
  页脚只有 footer.py 一个真源，但调用点分散：
    · 生成器在模板里留 <!--FOOT-->，每次运行自动注入（新页正确）；
    · zhinan/zhusu.html、zhinan/jiaotong.html、zhinan/maifang.html 三篇深度
      指南是手写页，不经过生成器，页脚是写死在文件里的。
  改一次页脚（如新增「落地指南 / 常见问题」入口），手写页就会落后一版。
  本脚本按 <footer class="site-foot">…</footer> 整块替换，其它内容不动。

用法：python scripts/refresh_footer.py
"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import footer as footermod

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['index.html', 'gengxin.html', 'guanyu.html', 'chujing.html',
         'zhinan.html', 'wenda.html', 'tougao.html', 'yuding.html', '404.html']


def targets():
    yield from FILES
    for d in ('zhinan', 'wenda'):
        for name in sorted(os.listdir(os.path.join(ROOT, d))):
            if name.endswith('.html'):
                yield d + '/' + name
    for name in sorted(os.listdir(os.path.join(ROOT, 'en'))):
        if name.endswith('.html'):
            yield 'en/' + name


def main():
    changed = 0
    for rel in targets():
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        lang = 'en' if rel.startswith('en/') else 'zh'
        block = footermod.en() if lang == 'en' else footermod.zh()
        new, n = re.subn(r'<footer class="site-foot">.*?</footer>', block.rstrip('\n'),
                         s, count=1, flags=re.S)
        if n and new != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(new)
            changed += 1
    print('[foot] %d files' % changed)


if __name__ == '__main__':
    main()
