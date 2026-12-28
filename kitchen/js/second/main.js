/* 第二夜的開機、選單。流程在 night.js、台詞在 story.js。 */
import { createWorld } from '../world.js';
import { createSound } from '../sound.js';
import { createUI, progress, el, lines, btn, ICON } from '../ui.js';
import { loadFonts } from '../fonts.js';
import { createOutside } from './outside.js';
import { createCook } from './cook.js';
import { createRoom } from './room.js';
import { createNight } from './night.js';
import { createPanels } from './panels.js';
import * as story from './story.js';
import * as official from './official.js';
import { CARDS } from '../cards.js';

const { T } = story, $ = (id) => document.getElementById(id), reduced = matchMedia('(prefers-reduced-motion: reduce)').matches, HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif';
/* 只記在這支裝置上。關掉分頁，今晚寫的東西就清掉 */
const keep = (where, k) => ({
  get() { try { return JSON.parse(window[where].getItem(k)); } catch { return null; } },
  set(v) { try { v == null ? window[where].removeItem(k) : window[where].setItem(k, JSON.stringify(v)); } catch { /* 無痕模式可能不給存，那就不存 */ } },
});
const seen = keep('localStorage', 'kitchen.second.seen'), silent = keep('localStorage', 'kitchen.silent'), manual = keep('localStorage', 'kitchen.manual'), tonight = keep('sessionStorage', 'kitchen.second');
const usable = (s) => (s && s.v === 1 && s.act >= 2 && s.act < 6 && s.birth && s.name && Date.now() - s.at < 3 * 3600e3 ? s : null);

function cover(...kids) { const o = $('over'); o.replaceChildren(...kids.filter(Boolean)); o.hidden = !kids.length; if (kids.length) o.querySelector('button,a')?.focus({ preventScroll: true }); }
const fail = (text, label) => cover(lines('p', 'ask', text), label && btn(label, 'paper', () => location.reload()));

async function boot() {
  const hot = window.claude?.hot, carried = new Promise((ok) => (hot?.ready ? hot.ready(ok) : ok(hot?.data))), load = (k) => { if (!up) progress(k, T.ui.loading); }; let up = false;                    // up：標題的按鈕能按了，之後在背景載入的東西就不再改按鈕上的字
  const foods = Object.values(CARDS).map((c) => c.food), readings = Object.keys(CARDS).map((n) => official.card(n)), names = readings.map((c) => c.name); load(0);
  loadFonts({ serif: [story, foods, readings.map((c) => [c.name, c.teaser])], sans: [story, foods, names], hand: [story, foods, readings, official.GLYPHS], bold: [T.slip.head, T.slip.no, T.bill.head, T.bill.stamped, names] });          // bold：印刷的粗體標題、牌名、收據章
  const probe = document.createElement('canvas').getContext('webgl2'); if (!probe) return fail(T.ui.noGL); probe.getExtension('WEBGL_lose_context')?.loseContext();
  const snd = createSound(); let W = null, X, cook, room;
  try {
    W = await createWorld($('scene'), { onProgress: (k) => load(k * 0.8), reduced }); if (!W) return fail(T.ui.noGL);
    [X, cook] = await Promise.all([createOutside(W, { plate: T.plate, no: T.no, note: T.doorNote, font: HAND }), createCook(W, { reduced, onStir: (a) => snd.set('stir', a > 0.2 ? 0.25 + 0.25 * Math.random() : 0, 0.3) })]); room = createRoom(W); load(1); up = true;                    // 兩隻手、屋裡後面的東西、菜罩、食譜本和碟子在門外看不清楚，不用等，開始以後在背景載入（night.js 的 ready）
  } catch (e) { console.error(e); return fail(T.ui.noLoad, T.ui.retry); }
  $('scene').addEventListener('webglcontextlost', (e) => { e.preventDefault(); fail(T.ui.lost, T.ui.lostGo); });
  addEventListener('unhandledrejection', (e) => { console.error(e.reason); if (/載入失敗/.test(e.reason?.message)) fail(T.ui.noLoad, T.ui.retry); });

  const ui = createUI(W, { T, reduced, onStart: () => snd.unlock() }), panels = createPanels(W, ui, snd, { reduced, HAND });
  const night = createNight(W, ui, snd, { X, cook, room, panels, reduced, known: !!keep('localStorage', 'kitchen.seen').get(), onAct: (S) => { tonight.set({ ...S, at: Date.now() }); if (S.act === 6) seen.set(1); } });
  snd.mute(!!silent.get()); ui.auto = !manual.get(); W.onSplash((r) => snd.plop(r));
  for (const k of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) addEventListener(k, () => { if (snd.on) snd.unlock(); }, true);   // 接電話回來，手機會把聲音停掉；再碰一下畫面就接回來
  hot?.snapshot?.(() => { const S = tonight.get(); return S ? { night: S } : {}; });

  const run = (o = {}) => night.play({ ...o, again: !!seen.get() });
  const restart = async (o) => { document.body.classList.remove('ready'); W.halt(); ui.abort(); cover(); snd.hush(0.4); tonight.set(null); await new Promise((r) => setTimeout(r, reduced ? 50 : 700)); run(o); requestAnimationFrame(() => document.body.classList.add('ready')); };
  panels.restart = restart; tools({ ui, snd, restart }); rescue();
  const data = await carried; W.start(); run({ saved: usable(tonight.get()) || usable(data?.night) }); requestAnimationFrame(() => document.body.classList.add('ready')); setTimeout(() => $('poster')?.remove(), 2500);
  if (/[?&]dev\b/.test(location.search)) Object.assign(window, { W, ui, snd, night, X, cook, room, panels });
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
  addEventListener('pointerdown', (e) => { if (box.hidden || e.target.closest('.tools')) return; open(false); if (!e.target.closest('button,a,select,textarea,input')) e.stopPropagation(); }, true);
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) { open(false); menu.focus(); } });
}

/* 很快地滑一下（翻頁、擦水氣、寫名字）之後，有些手機瀏覽器會把下一次的點按吃掉：有按下、有放開，就是沒有 click。
   所以滑過之後的第一次點按多看一眼：等一下還沒有 click，就替它按；晚到的那一次不再算 */
function rescue() {
  let from = null, slid = false, wait = 0, done = null;
  addEventListener('pointerdown', (e) => { done = null; from = e.pointerType === 'mouse' || !e.isPrimary ? null : { x: e.clientX, y: e.clientY, far: 0, b: slid && e.target.closest?.('button,a') }; slid = false; }, true);
  addEventListener('pointermove', (e) => { if (from && e.isPrimary) from.far = Math.max(from.far, Math.hypot(e.clientX - from.x, e.clientY - from.y)); }, true);
  addEventListener('pointercancel', () => { from = null; }, true);                 // 上下捲動：捲到一半點一下是要它停，不用補
  addEventListener('pointerup', () => {
    const f = from; from = null; if (!f) return; slid = f.far > 40; if (!f.b || f.far > 12) return;
    clearTimeout(wait); wait = setTimeout(() => { if (!f.b.isConnected || f.b.disabled) return; if (!from) done = [f.b, performance.now() + 600]; f.b.click(); }, 120);
  }, true);
  addEventListener('click', (e) => { if (!e.isTrusted) return; clearTimeout(wait); if (done && done[0].contains(e.target) && performance.now() < done[1]) { e.stopImmediatePropagation(); e.preventDefault(); } done = null; }, true);
}

boot();
