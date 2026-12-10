(function () {
  'use strict';

  var state = { data: null, activeCategory: '全部', community: null, activeExchange: 'offers', host: null };

  function el(id) { return document.getElementById(id); }

  function escapeHtml(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  // 单个区块渲染失败只影响它自己：不再因为某个 id 被删掉就整页抛错、
  // 弹出「数据加载失败」——这是 HTML 与 app.js 版本错位时的典型症状。
  function safe(fn) {
    try { fn(); } catch (e) { console.warn('[render]', e); }
  }

  function renderSite(data) {
    var s = data.site || {};
    safe(function () {
      el('siteName').textContent = s.name || '十里银滩生活站';
      el('siteDomain').textContent = s.domain || '';
      el('heroTagline').textContent = s.tagline || '';
      el('siteDescription').textContent = s.description || '';
      el('siteUpdated').textContent = s.updated || '';
      if (el('aboutNotice')) el('aboutNotice').textContent = s.notice || '';
      if (el('footerName')) el('footerName').textContent = s.name || '';
      if (el('footerDomain')) el('footerDomain').textContent = s.domain || '';
      if (!document.querySelector('h1')) document.title = (s.name || '十里银滩生活站') + ' · ' + (s.domain || '');
    });

    safe(function () {
      el('quickLinks').innerHTML = (data.quickLinks || []).map(function (item) {
        return '<a href="' + escapeHtml(item.href || '#') + '"><span class="dot"></span>' +
          escapeHtml(item.label || '') + '</a>';
      }).join('');
    });

    safe(function () {
      el('stats').innerHTML = (data.stats || []).map(function (item) {
        return '<div class="stat"><span class="v">' + escapeHtml(item.value || '') +
          '</span><span class="l">' + escapeHtml(item.label || '') + '</span></div>';
      }).join('');
    });

    safe(function () { renderFilters(data.posts || []); });
    safe(renderPosts);
    safe(function () { renderBusinesses(data.businesses || []); });
    safe(function () { renderListings(data.listings || []); });
    safe(renderCommunity);
    safe(renderHost);
    safe(function () { renderConnect(data); });
  }

  function renderFilters(posts) {
    var cats = ['全部'];
    posts.forEach(function (p) { if (p.category && cats.indexOf(p.category) < 0) cats.push(p.category); });
    el('postFilters').innerHTML = cats.map(function (cat) {
      return '<button type="button" class="filter' + (cat === state.activeCategory ? ' active' : '') +
        '" data-cat="' + escapeHtml(cat) + '">' + escapeHtml(cat) + '</button>';
    }).join('');
    Array.prototype.forEach.call(el('postFilters').querySelectorAll('.filter'), function (btn) {
      btn.addEventListener('click', function () {
        state.activeCategory = btn.getAttribute('data-cat');
        renderFilters(state.data.posts || []);
        renderPosts();
      });
    });
  }

  function renderPosts() {
    var posts = (state.data.posts || []).filter(function (p) {
      return state.activeCategory === '全部' || p.category === state.activeCategory;
    });
    var shown = posts.slice(0, 6);
    el('postGrid').innerHTML = shown.map(function (p) {
      var body = (p.sections || []).map(function (sec) {
        return '<h4>' + escapeHtml(sec.heading || '') + '</h4><p>' +
          escapeHtml(sec.text || '') + '</p>';
      }).join('');
      var tags = (p.tags || []).map(function (t) {
        return '<span class="tag">#' + escapeHtml(t) + '</span>';
      }).join('');
      return '<article class="post" data-id="' + escapeHtml(p.id || '') + '"' +
        (p.url ? ' data-url="' + escapeHtml(p.url) + '"' : '') + '>' +
        '<div class="post-meta"><span class="chip">' + escapeHtml(p.category || '') + '</span>' +
        '<span>' + escapeHtml(p.date || '') + '</span></div>' +
        '<h3>' + escapeHtml(p.title || '') + '</h3>' +
        '<p class="excerpt">' + escapeHtml(p.excerpt || '') + '</p>' +
        '<div class="tags">' + tags + '</div>' +
        '<div class="post-body">' + body + '</div>' +
        '<p class="more">' + (p.url ? '阅读完整指南 →' : '展开全文 ↓') + '</p>' +
        '</article>';
    }).join('');

    if (posts.length > shown.length) {
      el('postGrid').insertAdjacentHTML('beforeend',
        '<p class="grid-more">首页只放最近的 6 篇，其余 ' +
        (posts.length - shown.length) + ' 篇按问题查：<a href="/huati">内容地图 →</a></p>');
    }
    Array.prototype.forEach.call(el('postGrid').querySelectorAll('.post'), function (card) {
      card.addEventListener('click', function () {
        var target = card.getAttribute('data-url');
        if (target) { window.location.href = target; return; }
        var open = card.classList.toggle('open');
        var more = card.querySelector('.more');
        if (more) more.textContent = open ? '收起 ↑' : '展开全文 ↓';
      });
    });
  }

  function renderBusinesses(items) {
    var meta = state.bizMeta || {};
    var intro = meta.meta ? '<div class="biz-intro"><strong>' + escapeHtml(meta.meta.title || '商家目录') +
      '</strong><span>核查 ' + escapeHtml(meta.meta.compiledOn || '') + ' · 全部条目待现场核验</span></div>' : '';
    var shown = items.slice(0, 8);
    var cards = shown.map(function (b) {
      var tags = (b.tags || []).map(function (t) {
        return '<span class="tag">' + escapeHtml(t) + '</span>';
      }).join('');
      var grade = b.grade ? '<span class="grade grade-' + escapeHtml(b.grade) + '" title="信源等级 ' +
        escapeHtml(b.grade) + '">信源 ' + escapeHtml(b.grade) + '</span>' : '';
      var hours = b.hours ? '<span>时间 ' + escapeHtml(b.hours) + '</span>' : '';
      var phone = b.phone ? '<span>联系 ' + escapeHtml(b.phone) + '</span>' : '';
      var source = b.source ? '<div class="biz-source">信源：' + escapeHtml(b.source) +
        (b.verifiedOn ? ' · 核于 ' + escapeHtml(b.verifiedOn) : '') + '</div>' : '';
      return '<article class="biz"><div class="biz-head"><h3>' + escapeHtml(b.name || '') +
        '</h3><span class="area">' + escapeHtml(b.area || '') + '</span></div>' +
        (grade ? '<div class="biz-flags">' + grade + '</div>' : '') +
        '<p>' + escapeHtml(b.desc || '') + '</p>' +
        '<div class="tags">' + tags + '</div>' +
        '<div class="biz-meta">' + hours + phone + '</div>' + source + '</article>';
    }).join('');
    var more = items.length > shown.length
      ? '<p class="grid-more">还有 ' + (items.length - shown.length) +
        ' 家在现场核验中，核完一家加一家，不先摆上去凑数。</p>'
      : '';
    el('bizGrid').innerHTML = intro + cards + more;
  }

  function renderListings(items) {
    if (!el('listGrid')) return;
    el('listGrid').innerHTML = items.map(function (l) {
      return '<article class="listing"><h3>' + escapeHtml(l.title || '') + '</h3>' +
        '<div class="price">' + escapeHtml(l.price || '价格面议') + '</div>' +
        '<div class="row"><span>' + escapeHtml(l.type || '') + '</span><span>' +
        escapeHtml(l.area || '') + '</span></div>' +
        '<div class="row"><span>更新 ' + escapeHtml(l.date || '') + '</span></div>' +
        '<div class="note">' + escapeHtml(l.note || '') + '</div></article>';
    }).join('');
  }

  // ============ 关系交换机 / 立场专栏 / 社区活动 ============
  function applyTemplate(tpl, name) {
    return String(tpl || '').replace(/\{项目名称\}/g, name || '');
  }

  function copyText(text, btn, doneLabel) {
    var original = btn ? btn.textContent : '';
    function done() { if (btn) { btn.textContent = doneLabel || '已复制 ✓'; setTimeout(function () { btn.textContent = original; }, 2200); } }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () { fallback(); });
    } else { fallback(); }
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (e) { if (btn) btn.textContent = '请长按复制'; }
      document.body.removeChild(ta);
    }
  }

  function renderExchange() {
    if (!el('exchangeGrid')) return;
    var c = state.community;
    if (!c || !el('exchangeGrid')) return;
    var items = state.activeExchange === 'offers' ? (c.offers || []) : (c.requests || []);
    el('offerCount').textContent = (c.offers || []).length;
    el('requestCount').textContent = (c.requests || []).length;
    el('exchangeGrid').innerHTML = items.map(function (o) {
      var isOffer = state.activeExchange === 'offers';
      var tags = (o.tags || []).map(function (t) { return '<span class="tag">' + escapeHtml(t) + '</span>'; }).join('');
      var mainLabel = isOffer ? '我能给' : '我需要';
      var mainVal = isOffer ? o.give : o.need;
      var secondLabel = isOffer ? '我想换' : '紧急度';
      var secondVal = isOffer ? o.want : o.urgency;
      return '<article class="ex-card"><div class="ex-head"><span class="ex-type">' +
        escapeHtml(isOffer ? '能力' : '需求') + '</span><h3>' + escapeHtml(o.name || '') + '</h3></div>' +
        '<div class="ex-field"><b>' + mainLabel + '</b><span>' + escapeHtml(mainVal || '') + '</span></div>' +
        '<div class="ex-field"><b>' + secondLabel + '</b><span>' + escapeHtml(secondVal || '') + '</span></div>' +
        '<div class="ex-field"><b>为什么</b><span>' + escapeHtml(o.why || '') + '</span></div>' +
        '<div class="tags">' + tags + '</div>' +
        '<div class="ex-foot"><span class="ex-status">' + escapeHtml(o.status || '') + '</span>' +
        '<button class="claim-btn" data-name="' + escapeHtml(o.name || '') + '">认领 / 发起 →</button></div></article>';
    }).join('');
    Array.prototype.forEach.call(el('exchangeGrid').querySelectorAll('.claim-btn'), function (btn) {
      btn.addEventListener('click', function () {
        var msg = applyTemplate(c.meta.contact.template, btn.getAttribute('data-name'));
        copyText(msg, btn, '文案已复制 ✓');
      });
    });
    el('exchangeStatus').textContent = c.meta.statusNote || '';
    el('exchangeRedline').textContent = '红线：' + (c.meta.redlines || []).join(' · ');
  }

  function renderColumns() {
    if (!el('columnGrid')) return;
    var c = state.community;
    if (!c || !el('columnGrid')) return;
    state.columns = c.columns || [];
    el('columnGrid').innerHTML = (c.columns || []).map(function (v, idx) {
      return '<article class="col-card"><div class="col-meta"><span>' + escapeHtml(v.kicker || '') +
        '</span><span>' + escapeHtml(v.date || '') + ' · ' + escapeHtml(v.read || '') + '</span></div>' +
        '<h3>' + escapeHtml(v.title || '') + '</h3>' +
        '<p class="col-stand">' + escapeHtml(v.stand || '') + '</p>' +
        '<button class="read-btn" data-idx="' + idx + '">展开全文 ↓</button>' +
        '<div class="col-body" id="colbody-' + idx + '">' +
        (v.sections || []).map(function (s) { return '<h4>' + escapeHtml(s.h || '') + '</h4><p>' + escapeHtml(s.p || '') + '</p>'; }).join('') +
        '<p class="col-cta">' + escapeHtml(v.cta || '') + '</p></div></article>';
    }).join('');
    Array.prototype.forEach.call(el('columnGrid').querySelectorAll('.read-btn'), function (btn) {
      btn.addEventListener('click', function () {
        var body = el('colbody-' + btn.getAttribute('data-idx'));
        var open = body.classList.toggle('open');
        btn.textContent = open ? '收起 ↑' : '展开全文 ↓';
      });
    });
  }

  function renderEvents() {
    if (!el('eventGrid')) return;
    var c = state.community;
    if (!c || !el('eventGrid')) return;
    el('eventGrid').innerHTML = (c.events || []).map(function (e) {
      var tags = (e.fee ? [e.fee] : []).concat([e.type || '']).map(function (t) {
        return '<span class="tag">' + escapeHtml(t) + '</span>';
      }).join('');
      return '<article class="ev-card"><div class="ev-head"><span class="ev-online">' +
        escapeHtml((e.type || '').indexOf('线上') >= 0 ? '线上' : '线下') + '</span>' +
        '<h3>' + escapeHtml(e.name || '') + '</h3></div>' +
        '<div class="ev-when">' + escapeHtml(e.when || '') + '</div>' +
        '<div class="ev-where">' + escapeHtml(e.where || '') + ' · 发起：' + escapeHtml(e.host || '') + '</div>' +
        '<p>' + escapeHtml(e.note || '') + '</p>' +
        '<div class="tags">' + tags + '</div>' +
        '<div class="ev-foot"><span class="ex-status">' + escapeHtml(e.status || '') + '</span>' +
        '<button class="claim-btn" data-name="' + escapeHtml((e.name || '') + '（' + (e.when || '') + '）') + '">我要参加 / 发起 →</button></div></article>';
    }).join('');
    Array.prototype.forEach.call(el('eventGrid').querySelectorAll('.claim-btn'), function (btn) {
      btn.addEventListener('click', function () {
        var msg = applyTemplate(c.meta.contact.template, btn.getAttribute('data-name'));
        copyText(msg, btn, '报名文案已复制 ✓');
      });
    });
  }

  function renderCommunity() {
    renderExchange();
    renderColumns();
    renderEvents();
    var c = state.community;
    if (c && el('exchangeCta')) {
      el('exchangeCta').addEventListener('click', function () {
        copyText(c.meta.contact.template, this, '发起文案已复制 ✓');
      });
    }
    var tabs = el('exchangeTabs');
    if (tabs) {
      Array.prototype.forEach.call(tabs.querySelectorAll('.etab'), function (btn) {
        btn.addEventListener('click', function () {
          state.activeExchange = btn.getAttribute('data-tab');
          Array.prototype.forEach.call(tabs.querySelectorAll('.etab'), function (b) { b.classList.remove('active'); });
          btn.classList.add('active');
          renderExchange();
        });
      });
    }
  }

  // ============ 开台人：立场 + 递话筒 ============
  function hostReply(topic) {
    var h = state.host;
    var tpl = h && h.meta && h.meta.replyTemplate;
    return applyTemplate(tpl, topic);
  }

  function renderHost() {
    var h = state.host;
    if (!h || !el('hostOpening')) return;
    var meta = h.meta || {};

    if (el('hostRoleNote')) el('hostRoleNote').textContent = meta.roleNote || '';
    if (el('hostPrinciple')) el('hostPrinciple').textContent = '立台原则：' + (meta.principle || '');

    // 开台白
    var o = h.opening || {};
    var oSections = (o.sections || []).map(function (s) {
      return '<div class="host-sec"><h4>' + escapeHtml(s.h || '') + '</h4><p>' + escapeHtml(s.p || '') + '</p></div>';
    }).join('');
    el('hostOpening').innerHTML =
      '<div class="host-card"><div class="host-kicker">' + escapeHtml(o.kicker || '') + '</div>' +
      '<h3>' + escapeHtml(o.title || '') + '</h3>' +
      '<p class="host-stand">' + escapeHtml(o.stand || '') + '</p>' +
      '<div class="host-body">' + oSections + '</div>' +
      '<div class="handoff"><span class="handoff-label">递话筒 ↓</span>' +
      '<p>' + escapeHtml(o.handoff || '') + '</p>' +
      '<button class="claim-btn host-reply" data-topic="' + escapeHtml(o.title || '开台白') + '">接这个话 →</button></div></div>';

    // 本周擂台
    el('roundGrid').innerHTML = (h.rounds || []).map(function (r) {
      return '<article class="round-card">' +
        '<div class="round-meta"><span>' + escapeHtml(r.kicker || '') + '</span><span>' + escapeHtml(r.week || '') + '</span></div>' +
        '<h3>' + escapeHtml(r.question || '') + '</h3>' +
        '<div class="round-block take"><b>我的倾向</b><p>' + escapeHtml(r.myTake || '') + '</p></div>' +
        '<div class="round-block other"><b>反方这么说</b><p>' + escapeHtml(r.otherSide || '') + '</p></div>' +
        '<div class="round-block why"><b>为什么问这个</b><p>' + escapeHtml(r.whyAsk || '') + '</p></div>' +
        '<div class="handoff"><span class="handoff-label">递话筒 ↓</span>' +
        '<p>' + escapeHtml(r.handoff || '') + '</p>' +
        '<button class="claim-btn host-reply" data-topic="' + escapeHtml(r.question || '') + '">接这个话 →</button></div>' +
        '<div class="round-status">' + escapeHtml(r.status || '') + '</div></article>';
    }).join('');

    // 回声墙
    el('echoGrid').innerHTML =
      '<p class="echo-note">' + escapeHtml(meta.echoNote || '') + '</p>' +
      (h.echoes || []).map(function (e) {
        return '<article class="echo-card"><p class="echo-voice">“' + escapeHtml(e.voice || '') + '”</p>' +
          '<div class="echo-foot"><span>' + escapeHtml(e.from || '') + '</span>' +
          '<span>回应「' + escapeHtml(e.to || '') + '」 · ' + escapeHtml(e.status || '') + '</span></div></article>';
      }).join('');

    // 站规
    el('rulesGrid').innerHTML = (h.rules || []).map(function (r) {
      return '<div class="rule-card"><span class="rule-n">' + escapeHtml(r.n || '') + '</span>' +
        '<div><h4>' + escapeHtml(r.title || '') + '</h4><p>' + escapeHtml(r.body || '') + '</p>' +
        '<span class="rule-from">' + escapeHtml(r.from || '') + '</span></div></div>';
    }).join('');

    Array.prototype.forEach.call(document.querySelectorAll('.host-reply'), function (btn) {
      btn.addEventListener('click', function () {
        copyText(hostReply(btn.getAttribute('data-topic')), btn, '接话文案已复制 ✓');
      });
    });
  }

  // ============ 投稿 / 微信群 ============
  function renderConnect(data) {
    var box = el('connectActions');
    if (!box) return;
    var contact = (data.site && data.site.contact) || {};
    var email = contact.email || '';
    var tpl = (state.community && state.community.meta && state.community.meta.contact.template) || '【十里银滩·投稿】{项目名称}。我的看法：{我的话}。是否愿意署名：{愿意/匿名}。';

    if (el('connectEmail')) el('connectEmail').textContent = email;
    if (el('connectPromise')) el('connectPromise').textContent = contact.promise || '';
    if (el('groupRules')) el('groupRules').textContent = contact.groupRules || '';

    // mailto 预填主题与文案模板（中文需编码）
    var mailBtn = el('mailBtn');
    if (mailBtn && email) {
      var subject = '【十里银滩·投稿】接话/认领';
      var body = tpl;
      mailBtn.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(body);
    }
    var copyTpl = el('copyTplBtn');
    if (copyTpl) copyTpl.addEventListener('click', function () {
      copyText(tpl, copyTpl, '投稿文案已复制 ✓');
    });
    var copyMail = el('copyMailBtn');
    if (copyMail && email) copyMail.addEventListener('click', function () {
      copyText(email, copyMail, '邮箱已复制 ✓');
    });

    // 二维码缺图时降级显示占位说明
    var img = el('qrcodeImg');
    if (img) {
      img.addEventListener('error', function () {
        img.style.display = 'none';
        var ph = document.querySelector('.qr-placeholder');
        if (ph) ph.style.display = 'block';
      });
      if (img.complete && img.naturalWidth === 0) img.dispatchEvent(new Event('error'));
    }
  }

  // ============ 常见问题 FAQ ============
  function renderFaq(faq) {
    if (!faq || !el('faqList')) return;
    el('faqList').innerHTML = (faq.faqs || []).map(function (f) {
      var link = f.url ? '<a class="faq-more" href="' + escapeHtml(f.url) + '">独立页 →</a>' : '';
      return '<details class="faq-item"><summary><span class="faq-q">' + escapeHtml(f.q || '') +
        '</span></summary><div class="faq-body"><p>' + escapeHtml(f.a || '') + '</p>' +
        '<p class="faq-src">信源：' + escapeHtml(f.source || '') +
        (f.checkedOn ? ' · 核于 ' + escapeHtml(f.checkedOn) : '') + '</p>' + link + '</div></details>';
    }).join('');
  }

  // ===== 最近改了啥（事实核查与更新日志） =====
  // 说明：对外显示口语标签，机器状态保留在 data-status / title，便于复核与抓取。
  function renderUpdates(updates) {
    if (!updates || !el('updateList')) return;
    var all = updates.entries || [];
    // 首页只放最近三条，全量在 /gengxin（静态页，便于搜索与引用）
    var items = all.slice(0, 3);
    el('updateList').innerHTML = items.map(function (u) {
      var status = u.status || '已核查';
      var pending = status === '待复核';
      var cls = pending ? 'pending' : 'done';
      var label = u.label || status;
      var date = u.date || '';
      var parts = date.split('-');
      var md = parts.length === 3 ? parts[1] + '.' + parts[2] : date;
      return '<article class="upd-item" data-status="' + escapeHtml(status) + '">' +
        '<div class="upd-when"><span class="upd-md">' + escapeHtml(md) + '</span>' +
        '<span class="upd-yy">' + escapeHtml(parts[0] || '') + '</span></div>' +
        '<div class="upd-main"><div class="upd-top">' +
        '<span class="upd-status ' + cls + '" title="核查状态：' + escapeHtml(status) + '">' +
        escapeHtml(label) + '</span></div>' +
        '<div class="upd-title">' + escapeHtml(u.title || '') + '</div>' +
        '<p class="upd-note">' + escapeHtml(u.note || '') + '</p>' +
        (u.url ? '<a class="upd-link" href="' + escapeHtml(u.url) + '">看看这条 →</a>' : '') +
        '</div></article>';
    }).join('');
    if (el('updateCount')) el('updateCount').textContent = String(all.length);
    var m = updates.meta || {};
    if (el('updateHead')) el('updateHead').textContent = updates.headline || m.headline || '';
    if (el('updateMeta')) el('updateMeta').textContent =
      '每条都写了来路与日子　·　下回再查 ' + (m.nextReview || updates.nextReview || '');
  }

  function initNav() {
    var toggle = el('navToggle');
    var nav = el('nav');
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    Array.prototype.forEach.call(nav.querySelectorAll('a'), function (a) {
      a.addEventListener('click', function () {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  function showError(message) {
    var main = document.querySelector('main');
    var box = document.createElement('div');
    box.className = 'wrap';
    var local = location.protocol === 'file:';
    console.error('[boot]', message);
    box.innerHTML = local
      ? '<div class="error">数据没加载出来：' + escapeHtml(message) +
        '<br>这是本地双击打开 HTML 文件导致的，改用 HTTP 服务预览（例如 <code>python -m http.server 8000</code>）。</div>'
      : '<div class="error">内容没加载出来，刷新一下试试。还不行，把这段现象发到 ' +
        '<a href="mailto:jinge@shiliyintan.cn">jinge@shiliyintan.cn</a>。</div>';
    main.insertBefore(box, main.firstChild);
  }

  function boot() {
    initNav();
    Promise.all([
      fetch('content.json', { cache: 'no-store' }).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      }),
      fetch('businesses.json', { cache: 'no-store' }).then(function (r) {
        return r.ok ? r.json() : null;
      }).catch(function () { return null; }),
      fetch('community.json', { cache: 'no-store' }).then(function (r) {
        return r.ok ? r.json() : null;
      }).catch(function () { return null; }),
      fetch('host.json', { cache: 'no-store' }).then(function (r) {
        return r.ok ? r.json() : null;
      }).catch(function () { return null; }),
      fetch('faq.json', { cache: 'no-store' }).then(function (r) {
        return r.ok ? r.json() : null;
      }).catch(function () { return null; }),
      fetch('updates.json', { cache: 'no-store' }).then(function (r) {
        return r.ok ? r.json() : null;
      }).catch(function () { return null; })
    ])
      .then(function (res) {
        var data = res[0];
        var biz = res[1];
        state.community = res[2];
        state.host = res[3];
        renderFaq(res[4]);
        renderUpdates(res[5]);
        if (biz && biz.businesses && biz.businesses.length) {
          state.bizMeta = biz;
          data.businesses = biz.businesses;
        }
        state.data = data;
        safe(function () { renderSite(data); });
      })
      .catch(function (err) { showError(err.message || String(err)); });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
