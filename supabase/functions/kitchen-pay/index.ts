/* 深夜靈魂廚房：付款後台（Supabase Edge Function，名稱 kitchen-pay，要關掉 Verify JWT）

   order   客人按結帳：開一張付款單，回傳要送去 PAYUNi 付款頁的欄位
   notify  PAYUNi 的伺服器來通知付款結果
   return  客人付完款，PAYUNi 把客人送回來；確認以後轉到指令頁
   open    指令頁來拿指令：確認收到錢的付款單才拿得到

   價錢和方案以這裡為準，網頁那邊改不了。
   金鑰放在 Supabase 後台的 Edge Function Secrets，不要寫在這個檔案裡：
     PAYUNI_MER_ID、PAYUNI_HASH_KEY、PAYUNI_HASH_IV   商店代號和兩把金鑰
     PAYUNI_MODE      填 live 才會真的收錢；沒填就是 PAYUNi 的測試環境
     PAYUNI_METHODS   只想開某幾種付款方式才填，例如 Credit,ApplePay,GooglePay；沒填就照商店後台開通的
     TEST_UNTIL       正式環境想先用 1 元試刷才填，例如 2027-01-05T12:00:00+08:00；時間一到自動恢復原價
     SITE_URL         網頁搬家才填 */

const PLANS: Record<string, { price: number; name: string }> = {
  A: { price: 888, name: '靈魂配方完整版' },
  B: { price: 1980, name: '靈魂配方完整版＋小菲助理' },
};
const SITE = 'https://feifei-soul-recipe.github.io/tarot-life-profile/kitchen/';
const NO = /^K22(-[0-9A-HJKMNP-TV-Z]{4}){3}$/, LETTERS = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

type Dict = Record<string, string>;
type Env = (name: string) => string | undefined;
type Shop = { id: string; key: string; iv: string; api: string };
type Tools = { env: Env; go: typeof fetch };

/* ---------- PAYUNi 的加密和簽章 ---------- */
const enc = new TextEncoder(), dec = new TextDecoder();
const hex = (u: Uint8Array) => Array.from(u, (x) => x.toString(16).padStart(2, '0')).join('');
const unhex = (s: string) => Uint8Array.from(s.match(/../g) || [], (x) => parseInt(x, 16));
const b64 = (u: Uint8Array) => btoa(Array.from(u, (x) => String.fromCharCode(x)).join(''));
const unb64 = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

function shop(env: Env): Shop {
  const [id, key, iv] = ['PAYUNI_MER_ID', 'PAYUNI_HASH_KEY', 'PAYUNI_HASH_IV'].map((n) => (env(n) || '').trim());
  if (!id || enc.encode(key).length !== 32 || enc.encode(iv).length !== 16) throw new Error('PAYUNi 的商店代號或金鑰還沒填好，或長度不對');
  return { id, key, iv, api: env('PAYUNI_MODE') === 'live' ? 'https://api.payuni.com.tw' : 'https://sandbox-api.payuni.com.tw' };
}
const lock = (s: Shop) => crypto.subtle.importKey('raw', enc.encode(s.key), 'AES-GCM', false, ['encrypt', 'decrypt']);
const stamp = async (s: Shop, info: string) => hex(new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(s.key + info + s.iv)))).toUpperCase();
const same = (a: string, b: string) => { let d = a.length ^ b.length; for (let i = 0; i < b.length; i++) d |= (a.charCodeAt(i) || 0) ^ b.charCodeAt(i); return d === 0; };

async function seal(s: Shop, data: Dict): Promise<Dict> {
  const text = new URLSearchParams({ MerID: s.id, Timestamp: String(Math.floor(Date.now() / 1000)), ...data }).toString();
  const box = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: enc.encode(s.iv) }, await lock(s), enc.encode(text)));
  const EncryptInfo = hex(enc.encode(b64(box.slice(0, -16)) + ':::' + b64(box.slice(-16))));
  return { MerID: s.id, Version: '2.0', EncryptInfo, HashInfo: await stamp(s, EncryptInfo) };
}
/* 簽章不對、解不開、不是自己商店的，一律當作沒收到 */
async function unseal(s: Shop, form: Dict): Promise<Dict | null> {
  const info = String(form.EncryptInfo || '');
  if (!/^([0-9a-f]{2})+$/i.test(info) || !same(String(form.HashInfo || '').toUpperCase(), await stamp(s, info))) return null;
  try {
    const [box, tag] = dec.decode(unhex(info)).split(':::').map(unb64), all = new Uint8Array(box.length + tag.length);
    all.set(box); all.set(tag, box.length);
    const text = dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: enc.encode(s.iv) }, await lock(s), all));
    const d = text.startsWith('{') ? JSON.parse(text) : Object.fromEntries(new URLSearchParams(text));
    return !d.MerID || d.MerID === s.id ? d : null;
  } catch { return null; }
}

/* ---------- 資料庫：只透過三個專用的函式 ---------- */
async function db({ env, go }: Tools, fn: string, args: unknown) {
  let key = ''; try { key = JSON.parse(env('SUPABASE_SECRET_KEYS') || '{}').default || ''; } catch { /* 舊的專案沒有這一項 */ }
  key ||= env('SUPABASE_SERVICE_ROLE_KEY') || '';
  const headers: Dict = { 'content-type': 'application/json', apikey: key }; if (key.startsWith('eyJ')) headers.authorization = 'Bearer ' + key;
  const r = await go(`${env('SUPABASE_URL')}/rest/v1/rpc/${fn}`, { method: 'POST', headers, body: JSON.stringify(args), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`資料庫 ${fn} 回覆 ${r.status}：${(await r.text()).slice(0, 200)}`);
  return await r.json();
}

/* ---------- 付款結果 ---------- */
/* TradeStatus：1 已付款；0 已取號、8 待審，都是還在等；9 還沒付；其餘都是沒有付成 */
const stateOf = (status: string, trade: string) => (trade === '1' ? (status === 'SUCCESS' ? 'paid' : '') : trade === '0' || trade === '8' ? 'waiting' : trade === '9' ? 'unpaid' : /^[2-6]$/.test(trade) ? 'failed' : '');
async function settle(tools: Tools, t: Dict, status: string, from: string) {
  const state = stateOf(status, String(t.TradeStatus ?? '')), no = String(t.MerTradeNo || '');
  if (!NO.test(no) || !state || state === 'unpaid') return state;
  const pay = state === 'waiting' && t.PayNo ? { bank: t.BankType || '', no: t.PayNo, until: t.ExpireDate || '' } : null;
  return await db(tools, 'kitchen_order_settle', { p_no: no, p_amount: /^\d+$/.test(String(t.TradeAmt)) ? Number(t.TradeAmt) : null, p_state: state, p_trade_no: t.TradeNo || null, p_pay_type: t.PaymentType ? [t.PaymentType, t.AuthType].filter(Boolean).join('-') : null, p_pay_info: pay, p_from: from });
}
/* 通知晚到或漏掉的時候，自己去問 PAYUNi 這一筆到底付了沒 */
async function ask(tools: Tools, s: Shop, no: string) {
  const r = await tools.go(s.api + '/api/trade/query', { method: 'POST', headers: { 'user-agent': 'payuni' }, body: new URLSearchParams(await seal(s, { MerTradeNo: no })), signal: AbortSignal.timeout(8000) });
  const d = await unseal(s, await r.json()); if (!d) return '';
  if (d.Status === 'QUERY03001') return 'unpaid';                 // PAYUNi 沒有這一筆：客人還沒真的付
  let row: Dict = {}; const list = d.Result as unknown;
  try { const a = typeof list === 'string' ? JSON.parse(list) : list; row = (Array.isArray(a) ? a[0] : a) || {}; } catch { /* 不是 JSON，用下面攤平的寫法 */ }
  for (const [k, v] of Object.entries(d)) { const m = /^Result\[0\]\[(.+)\]$/.exec(k); if (m) row[m[1]] = v; }
  return row.MerTradeNo === no ? await settle(tools, row, d.Status, '主動查詢') : '';
}

/* ---------- 四個入口 ---------- */
export async function handle(req: Request, tools: Tools): Promise<Response> {
  const { env } = tools, site = new URL(env('SITE_URL') || SITE), what = new URL(req.url).pathname.split('/').filter(Boolean).pop();
  const headers = { 'access-control-allow-origin': site.origin, 'access-control-allow-headers': 'content-type', 'access-control-allow-methods': 'POST, OPTIONS', 'access-control-max-age': '86400', 'cache-control': 'no-store', vary: 'origin' };
  const say = (body: unknown, status = 200) => Response.json(body, { status, headers });
  const page = (no = '') => new Response(null, { status: 303, headers: { location: new URL('pickup.html' + (no && '#' + no), site).href, 'cache-control': 'no-store' } });
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers });
  if (what === 'return' && req.method === 'GET') return page();
  if (req.method !== 'POST') return say({ error: 'no' }, 405);
  const body = await req.text(); if (body.length > 60000) return say({ error: 'no' }, 413);

  if (what === 'notify' || what === 'return') {
    const s = shop(env), t = await unseal(s, Object.fromEntries(new URLSearchParams(body)));
    if (what === 'notify') { if (!t) return new Response('no', { status: 400 }); await settle(tools, t, t.Status, 'PAYUNi 通知'); return new Response('OK'); }
    if (t) try { await settle(tools, t, t.Status, '客人返回'); } catch (e) { console.error(String(e)); }     // 記不進去也先讓客人回到頁面，那一頁會再問一次
    return page(t && NO.test(t.MerTradeNo) ? t.MerTradeNo : '');
  }

  let j: Record<string, unknown>; try { j = JSON.parse(body); } catch { return say({ error: 'no' }, 400); }
  if (what === 'order') {
    const plan = Object.hasOwn(PLANS, String(j?.plan)) ? String(j.plan) : '', terms = String(j?.terms || '');
    if (!plan || !/^[\w.-]{1,40}$/.test(terms)) return say({ error: 'no' }, 400);
    const s = shop(env), price = Date.parse(env('TEST_UNTIL') || '') > Date.now() ? 1 : PLANS[plan].price;
    const no = 'K22-' + Array.from(crypto.getRandomValues(new Uint8Array(12)), (x) => LETTERS[x & 31]).join('').match(/.{4}/g)!.join('-');
    if (await db(tools, 'kitchen_order_new', { p_no: no, p_plan: plan, p_amount: price, p_terms: terms }) !== 'ok') return say({ error: 'busy' }, 503);
    const self = env('SUPABASE_URL') + '/functions/v1/kitchen-pay', only = Object.fromEntries((env('PAYUNI_METHODS') || '').split(',').map((x) => x.trim()).filter((x) => /^\w+$/.test(x)).map((x) => [x, '1']));
    return say({ no, url: s.api + '/api/upp', fields: await seal(s, { MerTradeNo: no, TradeAmt: String(price), ProdDesc: PLANS[plan].name, ReturnURL: self + '/return', NotifyURL: self + '/notify', BackURL: new URL('second.html', site).href, ...only }) });
  }
  if (what === 'open') {
    const no = String(j?.no || ''); if (!NO.test(no)) return say({ state: 'lost' });
    let o = await db(tools, 'kitchen_order_open', { p_no: no });
    if (o.ask) {
      let now = ''; try { now = await ask(tools, shop(env), no); } catch (e) { console.error(String(e)); }
      if (now === 'unpaid') { if (o.state === 'new') o.state = 'unpaid'; } else if (now) o = await db(tools, 'kitchen_order_open', { p_no: no });
    }
    delete o.ask; return say(o);
  }
  return say({ error: 'no' }, 404);
}

if (typeof Deno !== 'undefined') Deno.serve((req) => handle(req, { env: (n) => Deno.env.get(n), go: fetch }).catch((e) => { console.error(String(e)); return Response.json({ error: 'later' }, { status: 500, headers: { 'access-control-allow-origin': '*' } }); }));
