/* 開機、選單，還有最後「換你去敲一個人的門」。
   一整晚的流程在 night.js，按鈕和字幕在 ui.js；要改字，改 story.js 和 cards.js。 */
import { createWorld, SHOTS, clamp } from './world.js';
import { createSound } from './sound.js';
import { createNight } from './night.js';
import { createUI, progress, el, lines, btn, link, ICON } from './ui.js';
import { loadFonts, wholeFonts, ready } from './fonts.js';
import { T } from './story.js';
import * as share from './share.js';

const $ = (id) => document.getElementById(id), reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const SITE = 'https://feifei-soul-recipe.github.io/tarot-life-profile/02_建立命卡頁.html';

/* 只記在這支裝置上的小事。關掉分頁，今晚的進度和寫過的話就清掉 */
const keep = (where, k) => ({
  get() { try { return JSON.parse(window[where].getItem(k)); } catch { return null; } },
  set(v) { try { v == null ? window[where].removeItem(k) : window[where].setItem(k, JSON.stringify(v)); } catch { /* 無痕模式可能不給存，那就不存 */ } },
});
const seen = keep('localStorage', 'kitchen.seen'), silent = keep('localStorage', 'kitchen.silent'), manual = keep('localStorage', 'kitchen.manual'), tonight = keep('sessionStorage', 'kitchen.tonight');
// v：流程改版以後，舊的進度就不接了
const usable = (s) => { if (!s || s.v !== 3 || !(s.act >= 2) || !s.six || Date.now() - s.at > 3 * 3600e3) return null; return s.act > 2 && !s.line ? { ...s, act: 2 } : s; };

/* 蓋在最上面的一層：圖卡、打不開的時候 */
function cover(...kids) { const o = $('over'); o.replaceChildren(...kids.filter(Boolean)); o.hidden = !kids.length; if (kids.length) o.querySelector('button,a')?.focus({ preventScroll: true }); }
const fail = (text, label) => cover(lines('p', 'ask', text), label && btn(label, 'paper', () => location.reload()));

async function boot() {
  const hot = window.claude?.hot, carried = new Promise((ok) => (hot?.ready ? hot.ready(ok) : ok(hot?.data)));
  loadFonts(); progress(0); document.querySelector('.hook').textContent = share.incoming() ? T.friendHook : T.hook;
  const probe = document.createElement('canvas').getContext('webgl2'); if (!probe) return fail(T.ui.noGL); probe.getExtension('WEBGL_lose_context')?.loseContext();
  let W = null; try { W = await createWorld($('scene'), { onProgress: progress, reduced, person: true }); } catch (e) { console.error(e); return fail(T.ui.noLoad, T.ui.retry); } if (!W) return fail(T.ui.noGL);
  $('scene').addEventListener('webglcontextlost', (e) => { e.preventDefault(); fail(T.ui.lost, T.ui.lostGo); });
  addEventListener('unhandledrejection', (e) => { console.error(e.reason); if (/載入失敗/.test(e.reason?.message)) fail(T.ui.noLoad, T.ui.retry); });

  const snd = createSound(), ui = createUI(W, { reduced, onStart: () => snd.unlock(), onWrite: wholeFonts });
  const night = createNight(W, ui, snd, { reduced, onAct: (S) => tonight.set({ ...S, at: Date.now() }) });
  snd.mute(!!silent.get()); ui.auto = !manual.get(); W.onSplash((r) => snd.plop(r)); W.onSecond((late) => snd.tock(late));
  // 接電話、切出去再回來，手機會把聲音停掉；再碰一下畫面就接回來
  for (const k of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) addEventListener(k, () => { if (snd.on) snd.unlock(); }, true);
  // 頁面更新時把進度帶過去；玩家自己寫的句子不帶
  hot?.snapshot?.(() => { const S = tonight.get(); return S ? { night: S.own ? { ...S, line: '' } : S } : {}; });

  const run = async (o = {}) => { const S = await night.play({ ...o, again: !!seen.get() }); seen.set(1); ending(S, { W, ui, snd, run, restart }); };
  const restart = async (o) => { document.body.classList.remove('ready'); W.halt(); ui.abort(); cover(); snd.hush(0.4); tonight.set(null); await new Promise((r) => setTimeout(r, reduced ? 50 : 700)); run(o); requestAnimationFrame(() => document.body.classList.add('ready')); };
  tools({ ui, snd, restart });
  const data = await carried; W.start(); run({ friend: share.incoming(), saved: usable(tonight.get()) || usable(data?.night) }); requestAnimationFrame(() => document.body.classList.add('ready'));
  setTimeout(() => $('poster')?.remove(), 2500);
}

/* ---------- 右上角：聲音、選單 ---------- */
function tools({ ui, snd, restart }) {
  const sound = $('sound'), menu = $('menu'), box = $('menuBox'), name = (b, t) => { b.setAttribute('aria-label', t); b.title = t; };
  const paint = () => { sound.innerHTML = snd.muted ? ICON.off : ICON.on; name(sound, snd.muted ? T.ui.soundOff : T.ui.soundOn); }; paint(); menu.innerHTML = ICON.menu; name(menu, T.ui.menu);
  sound.onclick = () => { snd.mute(!snd.muted); silent.set(snd.muted || null); paint(); };
  const item = (label, on) => { const b = el('button', '', label); b.type = 'button'; b.onclick = () => on(b); return b; };
  const open = (v) => {
    box.hidden = !v; menu.setAttribute('aria-expanded', v); if (!v) return; let sure = false;
    box.replaceChildren(item(ui.auto ? T.ui.autoOn : T.ui.autoOff, (b) => { ui.auto = !ui.auto; manual.set(ui.auto ? null : 1); b.textContent = ui.auto ? T.ui.autoOn : T.ui.autoOff; }), item(T.ui.restart, (b) => { if (!sure) { sure = true; b.textContent = T.ui.restartSure; return; } open(false); restart({}); }));
  };
  menu.onclick = () => open(box.hidden);
  addEventListener('pointerdown', (e) => { if (box.hidden || e.target.closest('.tools')) return; open(false); if (!e.target.closest('button,a,select,textarea')) e.stopPropagation(); }, true);
  addEventListener('keydown', (e) => { if (e.key !== 'Escape') return; if (!box.hidden) { open(false); menu.focus(); } else if ($('over').dataset.close) shut(); });
}
const shut = () => { delete $('over').dataset.close; cover(); };

/* ---------- 結尾：換你，去敲一個人的門 ---------- */
function ending(S, { W, ui, snd, restart }) {
  let at = 0; const N = T.knocks.length, deck = el('div', 'deck'), note = el('p', 'note'), tell = (t) => note.replaceChildren(...lines('p', '', t).childNodes), extra = el('div', 'row'); tell(T.shareRhythm); note.setAttribute('role', 'status'); deck.tabIndex = 0; deck.setAttribute('role', 'group'); deck.setAttribute('aria-label', T.shareAsk);
  T.knocks.forEach((t, i) => { const p = el('p'); p.onclick = () => show(i); p.append(lines('span', 'paper', t)); deck.append(p); });
  const arrow = (icon, label, d) => { const b = el('button', 'ic'); b.type = 'button'; b.innerHTML = icon; b.setAttribute('aria-label', label); b.onclick = () => turn(d); return b; }, prev = arrow(ICON.prev, T.ui.prev, -1), next = arrow(ICON.next, T.ui.next, 1);
  const mark = () => { prev.disabled = at === 0; next.disabled = at === N - 1; [...deck.children].forEach((p, i) => p.classList.toggle('now', i === at)); }, step = () => deck.children[1].offsetLeft - deck.children[0].offsetLeft, show = (k) => deck.scrollTo({ left: Math.min(N - 1, Math.max(0, k)) * step(), behavior: reduced ? 'auto' : 'smooth' }), turn = (d) => show(at + d);
  deck.onscroll = () => { const k = Math.round(deck.scrollLeft / Math.max(1, step())); if (k !== at) { at = k; tell(T.shareRhythm); extra.replaceChildren(); } mark(); }; deck.onkeydown = (e) => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); turn(e.key === 'ArrowRight' ? 1 : -1); } }; mark();

  const go = btn(T.shareGo, 'paper', async () => {
    snd.knock(S.knock, 0.9); extra.replaceChildren();
    if (!share.isLive) { tell(T.ui.preview); extra.append(link(T.ui.tryFriend, () => restart({ friend: share.incoming(new URL(share.link(at, S.knock)).hash) }))); return; }
    const r = await share.send(at, S.knock); if (r === 'cancel') return; tell(r === 'shared' ? T.ui.shared + T.shareSecret : r === 'copied' ? T.ui.copied + T.shareSecret : T.ui.manual);
    if (r === 'manual') { const u = el('input', 'url'); u.id = 'share-url'; u.readOnly = true; u.value = share.link(at, S.knock); u.setAttribute('aria-label', T.shareGo); u.onfocus = () => u.select(); extra.append(u); }
  });
  const pick = el('div', 'pick'), row = el('div', 'row'), site = el('div', 'site'), a = el('a', 'link', T.siteGo), box = el('div', 'panel end'); a.href = SITE; a.target = '_blank'; a.rel = 'noopener';
  pick.append(prev, deck, next); row.append(link(T.ui.cardGo, () => picture(S, W)), link(T.again, () => restart({}))); site.append(lines('span', '', T.site), a);
  // 直式：湯往上移，把下半邊讓給紙條。矮的手機，碗要讓到標題上面：再高一點，還是不夠就小一點（0.1075 是碗看起來的高度，0.075 是中心到碗底，公尺）。面板變高變矮、手機轉方向時，重新取景
  const tall = () => innerHeight > innerWidth, frame = (dur) => {
    const up = box.offsetParent; if (!up) return; if (!tall()) return W.shoot('bowl', dur); const top = box.offsetTop + up.offsetTop, w = clamp(0.1075 * innerWidth / Math.max(1, top - 33), 0.285, 0.42);
    return W.shoot({ ...SHOTS.bowl, w, h: w, full: 1, lift: 1 - 2 * Math.min(innerHeight / 4, top + 13 - 0.075 * innerWidth / w) / innerHeight }, dur);
  }; let was = tall();
  const turned = () => { if (!box.isConnected) removeEventListener('resize', turned); else if (tall() !== was) { was = tall(); frame(0.9); } }; addEventListener('resize', turned);
  box.append(el('h2', 'ask', T.shareTitle), el('p', 'note', T.shareAsk), pick, go, note, extra, row, site); ui.panel(box); let sec = 2.4; new ResizeObserver(() => { if (tall()) { frame(sec); sec = 0.9; } }).observe(box);
}

/* 圖卡：門外的影子，和你們各說的一句話。你自己寫的句子，預設不放上去，先放他今晚說過的另一句 */
async function picture(S, W, own = false) {
  const over = $('over'); over.dataset.close = 1; cover(el('p', 'ask', T.ui.cardWait)); const his = S.own && !own ? T.boilSay : S.line;
  await ready(his + S.reply + T.title); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); if (over.hidden) return;
  const { st, nodes } = W, shot = { ...SHOTS.door, eye: [0.050, 0.60, -0.42], at: [0.060, 0.58, -1.80], fov: 46, lift: 0.30, wide: null };
  const photo = W.photo(1080, 1350, shot, () => {
    const old = { st: { lamp: st.lamp, rain: st.rain, ext: st.ext, exposure: st.exposure, fog: st.fog, side: st.side, vig: st.vig }, man: { ...st.man }, q: nodes.door.q, pos: nodes.door.pos };
    Object.assign(st, { lamp: 1, rain: 1, ext: 0.92, exposure: 1.05, fog: 0.5, side: 0, vig: 0.55 }); Object.assign(st.man, { a: 0.96, dist: 0.12, x: 0, s: 1 }); W.openDoor(0);
    return () => { Object.assign(st, old.st); Object.assign(st.man, old.man); nodes.door.q = old.q; nodes.door.pos = old.pos; };
  });
  const c = share.card(photo, his, S.reply), img = new Image(), blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.93)), file = new File([blob], `${T.title}.jpg`, { type: 'image/jpeg' }); img.alt = `${T.names.g}：${his} ${T.names.y}：${S.reply}`; img.src = c.toDataURL('image/jpeg', 0.93); if (over.hidden) return;
  const row = el('div', 'row'), phone = matchMedia('(pointer:coarse)').matches; let hint = T.cardHint;
  if (share.isLive && phone && navigator.canShare?.({ files: [file] })) { hint = ''; row.append(btn(T.ui.cardSend, 'paper', () => navigator.share({ files: [file] }).catch(() => {}))); } else if (share.isLive && !phone) { const a = el('a', 'btn paper', T.ui.cardSave); a.href = URL.createObjectURL(blob); a.download = file.name; hint = ''; row.append(a); }
  if (S.own) row.append(link(own ? T.ui.cardPlain : T.ui.cardOwn, () => picture(S, W, !own))); row.append(link(T.ui.close, shut)); cover(img, hint && el('p', 'note', hint), row);
}

boot();
