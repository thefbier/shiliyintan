// 十里银滩生活站 · 投稿/纠错直发接口
// 架构照 dressodm.com /api/contact：Cloudflare Pages Function → Zoho ZeptoMail。
// 环境变量（在 Cloudflare Pages > 设置 > 环境变量 中配置）：
//   ZOHO_API_KEY  ZeptoMail API Key（机密，不写入代码）
//   FROM_EMAIL    已在 ZeptoMail 验证的发件地址
//   TO_EMAIL      收件地址
// 未配置密钥时返回 server_misconfigured，前端会降级为复制/邮件，不冒充发送成功。

const ZEPTO_ENDPOINT = 'https://api.zeptomail.com/v1.1/email';
const MAX_BODY = 1200;

function json(obj, status, extra) {
  return new Response(JSON.stringify(obj), {
    status: status || 200,
    headers: Object.assign(
      { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
      extra || {}
    ),
  });
}

function clean(v, max) {
  return String(v == null ? '' : v).trim().slice(0, max || 200);
}

export async function onRequestPost({ request, env }) {
  const url = new URL(request.url);
  if (url.pathname !== '/api/tougao') {
    return json({ ok: false, error: 'not_found' }, 404);
  }

  const key = env.ZOHO_API_KEY;
  if (!key) return json({ ok: false, error: 'server_misconfigured' }, 500);

  let form;
  try {
    form = await request.formData();
  } catch (e) {
    return json({ ok: false, error: 'bad_form_data' }, 400);
  }

  // 蜜罐：机器人填了隐藏字段就假装成功，不真的发信。
  if (form.get('hp_field')) return json({ ok: true });

  const kind = clean(form.get('kind'), 20) || '纠错';
  const page = clean(form.get('page'), 120);
  const body = clean(form.get('body'), MAX_BODY);
  const way = clean(form.get('way'), 20);
  const contact = clean(form.get('contact'), 120);
  const sign = clean(form.get('sign'), 20) || '匿名';
  const name = clean(form.get('name'), 30);

  if (!body) return json({ ok: false, error: 'empty_body' }, 400);
  if (body.length < 20) return json({ ok: false, error: 'body_too_short' }, 400);
  if (way && !contact) return json({ ok: false, error: 'contact_required' }, 400);
  if (sign === '署名' && !name) return json({ ok: false, error: 'name_required' }, 400);

  const lines = [
    '【十里银滩·' + kind + '】' + (page ? '关于：' + page : ''),
    '',
    body,
    '',
    '回信方式：' + (way && contact ? way + ' ' + contact : '不用回'),
    '署名：' + (sign === '署名' ? (name || '愿意署名，称呼待定') : '匿名'),
    '',
    '来源页：https://shiliyintan.cn/tougao',
    '提交时间：' + new Date().toISOString(),
  ];
  const textbody = lines.join('\n');

  const payload = {
    from: {
      address: env.FROM_EMAIL || 'form@shiliyintan.cn',
      name: '十里银滩生活站 · 投稿',
    },
    to: [{
      email_address: {
        address: env.TO_EMAIL || 'jinge@shiliyintan.cn',
        name: '十里银滩生活站',
      },
    }],
    subject: '【十里银滩·' + kind + '】' + (page ? page.slice(0, 40) : '读者投稿'),
    textbody,
  };

  try {
    const r = await fetch(env.ZEPTO_ENDPOINT || ZEPTO_ENDPOINT, {
      method: 'POST',
      headers: {
        Authorization: 'Zoho-enczapikey ' + key,
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify(payload),
    });
    if (!r.ok) {
      const detail = (await r.text()).slice(0, 300);
      console.error('zeptomail_error', r.status, detail);
      return json({ ok: false, error: 'mail_provider_error', status: r.status }, 502);
    }
    return json({ ok: true });
  } catch (e) {
    console.error('zeptomail_fetch_failed', e);
    return json({ ok: false, error: 'send_failed' }, 502);
  }
}

export async function onRequestOptions() {
  return json({ ok: true }, 204, {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
  });
}
