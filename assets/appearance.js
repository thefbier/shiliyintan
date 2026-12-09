/* 十里银滩 · 外观控制（2026-12-09）
   夜间 / 字号 / TOP。 choice 存 localStorage，跨页面、跨刷新生效。
   KEY 用 v2：旧版本若存过值不会误伤本站。
   默认策略：无历史选择时跟随系统；点一次后按用户选择，不再跟随。
*/
(function () {
  'use strict';
  var KEY_T = 'sylt_theme_v2', KEY_F = 'sylt_fs_v1';
  var root = document.documentElement;

  function read(k) { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function write(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function sysDark() {
    try { return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches; }
    catch (e) { return false; }
  }

  var theme = read(KEY_T);
  if (theme !== 'dark' && theme !== 'light') theme = sysDark() ? 'dark' : 'light';
  var fs = read(KEY_F);
  if (['s', 'm', 'l', 'xl'].indexOf(fs) < 0) fs = 'm';

  // 必须在首屏绘制前打标，避免白天/夜间闪一下
  root.setAttribute('data-theme', theme);
  root.setAttribute('data-fs', fs);

  var FS_ORDER = ['s', 'm', 'l', 'xl'];
  var FS_NAME = { s: '小', m: '标准', l: '大', xl: '特大' };

  function paint() {
    var t = document.getElementById('sac-theme');
    var f = document.getElementById('sac-fs');
    // 按钮文案写「点它会变成什么」，不写「现在是什么」——后者像状态灯，会让人犹豫
    if (t) t.textContent = root.getAttribute('data-theme') === 'dark' ? '☀️ 日间' : '🌙 夜间';
    if (f) f.textContent = '字 ' + (FS_NAME[root.getAttribute('data-fs')] || '标准');
  }

  function mount() {
    if (document.getElementById('sac')) return;
    var box = document.createElement('div');
    box.id = 'sac';
    box.innerHTML = '<button id="sac-theme" type="button" title="切换昼夜配色">🌙 夜间</button>' +
      '<button id="sac-fs" type="button" title="调整字号">字 标准</button>';
    root.appendChild(box);

    var top = document.createElement('button');
    top.id = 'sac-top';
    top.type = 'button';
    top.title = '回到顶部';
    top.textContent = '↑ TOP';
    root.appendChild(top);

    box.addEventListener('click', function (ev) {
      var id = ev.target && ev.target.id;
      if (id === 'sac-theme') {
        var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-theme', next);
        write(KEY_T, next);
        paint();
      } else if (id === 'sac-fs') {
        var cur = root.getAttribute('data-fs') || 'm';
        var nextFs = FS_ORDER[(FS_ORDER.indexOf(cur) + 1) % FS_ORDER.length];
        root.setAttribute('data-fs', nextFs);
        write(KEY_F, nextFs);
        paint();
      }
    });

    top.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    paint();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mount);
  } else {
    mount();
  }
})();
