/* 聲音：全部用瀏覽器即時合成，沒有任何音檔。
   雨、廚房的底噪、燈繩、敲門、刀、湯、鎖、門，和一架很輕的鋼琴。 */
const rnd = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a));
const SCALE = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83];                  // D 大調五聲
export const cardNote = (n) => SCALE[(n * 7) % 10];

export function createSound() {
  let ctx = null, out, room, dry, muted = false, white, pink, brown, timer = 0; const lv = { rain: 0, boil: 0, flame: 0, tone: 0, lid: 0, pour: 0, stir: 0, heart: 0, clock: 0 }, g = {}; let nextDrip = 0, nextHeart = 0, beat = 0;
  const noise = (sec, kind) => { const n = Math.floor(ctx.sampleRate * sec), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); let a = 0, p = [0, 0, 0, 0, 0, 0]; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; if (kind === 'white') d[i] = w; else if (kind === 'brown') { a = (a + 0.02 * w) / 1.02; d[i] = a * 3.5; } else { p[0] = 0.99765 * p[0] + w * 0.099046; p[1] = 0.963 * p[1] + w * 0.2965164; p[2] = 0.57 * p[2] + w * 1.0526913; d[i] = (p[0] + p[1] + p[2] + w * 0.1848) * 0.22; } } const f = Math.floor(ctx.sampleRate * 0.05); for (let i = 0; i < f; i++) { const k = i / f; d[i] = d[i] * k + d[n - f + i] * (1 - k); } return b; };
  const gain = (v, to) => { const n = ctx.createGain(); n.gain.value = v; n.connect(to); return n; };
  const filt = (type, f, q, to) => { const n = ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; n.connect(to); return n; };
  const loop = (buf, to, rate = 1) => { const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.loopEnd = buf.duration - 0.05; s.playbackRate.value = rate; s.connect(to); s.start(0, rnd(1)); return s; };
  const pan = (v, to) => { if (!ctx.createStereoPanner) return to; const n = ctx.createStereoPanner(); n.pan.value = v; n.connect(to); return n; };

  /* iPhone 的靜音開關會把網頁自己合成的聲音一起關掉，影片和歌不會。所以要跟手機說「這一頁在播放」：
     一、Safari 有一個設定可以直接說（audioSession）。可是網頁放在別人的框裡就不算數，舊的 iPhone 也沒有
     二、再墊一段完全沒有聲音、一直循環的音檔，手機就會把整頁當成在播歌
     切走、按了靜音都要放開：不佔著手機，鎖定畫面也不會留一個播放鍵 */
  const IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1); let still = null, url = '';
  const kind = (t) => { try { if (navigator.audioSession) navigator.audioSession.type = t; } catch { /* 沒有這個設定 */ } };
  const silence = () => { const r = ctx.sampleRate, n = r * 4, b = new DataView(new ArrayBuffer(44 + n * 2)), s = (o, t) => [...t].forEach((c, i) => b.setUint8(o + i, c.charCodeAt())); s(0, 'RIFF'); b.setUint32(4, 36 + n * 2, true); s(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true); b.setUint32(24, r, true); b.setUint32(28, r * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); s(36, 'data'); b.setUint32(40, n * 2, true); return URL.createObjectURL(new Blob([b], { type: 'audio/wav' })); };
  const hold = (v) => {
    kind(v ? 'playback' : 'ambient'); if (!IOS || !ctx) return; if (!v) { if (still?.hasAttribute('src')) { still.pause(); still.removeAttribute('src'); still.load(); } return; }
    if (!still) { still = new Audio(); still.loop = true; still.preload = 'auto'; still.disableRemotePlayback = true; still.setAttribute('playsinline', ''); still.setAttribute('x-webkit-airplay', 'deny'); }
    if (!still.hasAttribute('src')) still.src = url ||= silence(); if (still.paused) still.play()?.catch(() => { /* 這一下不算碰到畫面；下一下再試 */ });
  };
  const wake = () => { if (!muted) hold(true); if (ctx.state !== 'running') ctx.resume(); };

  function init() {
    if (ctx) return; const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ctx = new AC({ latencyHint: 'interactive' });
    white = noise(2.2, 'white'); pink = noise(3.1, 'pink'); brown = noise(3.7, 'brown');
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -12; comp.ratio.value = 4; comp.attack.value = 0.004; comp.release.value = 0.22; comp.connect(ctx.destination);
    out = gain(muted ? 0 : MASTER, comp); dry = gain(1, out);
    // 小木屋廚房的殘響
    const conv = ctx.createConvolver(), n = Math.floor(ctx.sampleRate * 1.7), ir = ctx.createBuffer(2, n, ctx.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { const t = i / ctx.sampleRate, w = (Math.random() * 2 - 1) * (Math.exp(-t * 9) * 0.8 + Math.exp(-t * 2.9) * 0.16) * (t < 0.006 ? t / 0.006 : 1), k = Math.min(0.92, 0.30 + t * 0.9); y = y * k + w * (1 - k); d[i] = y; } }
    conv.buffer = ir; conv.connect(gain(1.6, out)); room = gain(0.34, conv);
    // 雨：窗外的沙沙聲、屋頂的低鳴
    g.rain = gain(0, dry); loop(pink, filt('lowpass', 3400, 0.3, filt('highpass', 420, 0.3, gain(0.30, g.rain)))); loop(brown, filt('lowpass', 300, 0.4, gain(0.34, g.rain)), 0.8); loop(white, filt('bandpass', 5200, 0.5, gain(0.016, g.rain)), 0.9);
    // 屋裡的底噪：很遠的冰箱
    g.tone = gain(0, dry); for (const [f, v] of [[60, 0.020], [120, 0.011], [180, 0.004]]) { const o = ctx.createOscillator(); o.frequency.value = f; o.connect(gain(v, g.tone)); o.start(); }
    g.boil = gain(0, dry); loop(brown, filt('lowpass', 240, 0.8, gain(0.85, g.boil)), 1.15); g.hiss = gain(0, dry); loop(white, filt('highpass', 3600, 0.4, gain(0.05, g.hiss))); g.flame = gain(0, dry); loop(pink, filt('bandpass', 380, 0.5, gain(0.16, g.flame)), 0.7);
    g.pour = gain(0, dry); loop(pink, filt('bandpass', 1250, 1.1, gain(0.22, g.pour)), 1.1);
    // 湯勺刮過鍋底
    g.stir = gain(0, dry); loop(pink, filt('bandpass', 640, 0.9, gain(0.30, g.stir)), 0.8); loop(brown, filt('lowpass', 340, 0.6, gain(0.30, g.stir)), 1.4);
    timer = setInterval(tick, 90); nextDrip = ctx.currentTime + 1;
    document.addEventListener('visibilitychange', () => { if (!document.hidden) return wake(); ctx.suspend(); hold(false); });
  }
  const ramp = (p, v, t) => { const n = ctx.currentTime; p.cancelScheduledValues(n); p.setValueAtTime(p.value, n); p.linearRampToValueAtTime(v, n + Math.max(0.01, t)); };
  // 各種底噪的音量：雨要輕，敲門才聽得清楚
  const LEVEL = { rain: 0.13, tone: 0.8, flame: 0.28, pour: 0.7, stir: 0.42 }, MASTER = 1.6;
  const set = (k, v, t = 0.8) => { lv[k] = v; if (!ctx) return; if (k === 'boil') { ramp(g.boil.gain, 0.05 * v + 0.36 * v * v, t); ramp(g.hiss.gain, Math.max(0, v - 0.55) * 1.6, t); } else if (g[k]) ramp(g[k].gain, v * (LEVEL[k] ?? 1), t); };

  // 一次性的聲音：正弦滑音、噪音短擊、金屬泛音
  const env = (a, t, at, peak, dec) => { a.setValueAtTime(0.0001, t); a.linearRampToValueAtTime(peak, t + at); a.exponentialRampToValueAtTime(0.0001, t + at + dec); };
  const send = (node, wet) => { node.connect(dry); if (wet) node.connect(gain(wet, room)); };
  const blip = (t, f0, f1, dec, peak, { type = 'sine', at = 0.002, wet = 0.4, p = 0, lp = 0 } = {}) => { const o = ctx.createOscillator(), a = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + at + dec * 0.8); env(a.gain, t, at, peak, dec); const e = ctx.createGain(); send(e, wet); let to = pan(p, e); if (lp) to = filt('lowpass', lp, 0.5, to); a.connect(to); o.connect(a); o.start(t); o.stop(t + at + dec + 0.05); };
  const hit = (t, type, f, q, dec, peak, { at = 0.001, wet = 0.4, p = 0, buf = white } = {}) => { const s = ctx.createBufferSource(), a = ctx.createGain(); s.buffer = buf; env(a.gain, t, at, peak, dec); const e = ctx.createGain(); send(e, wet); a.connect(pan(p, e)); s.connect(filt(type, f, q, a)); s.start(t, rnd(1.5)); s.stop(t + at + dec + 0.05); };
  const metal = (t, f, dec, peak, { wet = 0.5, p = 0, r = [1, 2.32, 3.71, 5.43] } = {}) => r.forEach((k, i) => blip(t, f * k * rnd(0.995, 1.005), f * k, dec / (1 + i * 0.7), peak / (1 + i * 0.9), { wet, p }));
  const now = (d = 0) => ctx.currentTime + 0.012 + d;

  function tick() {
    if (!ctx || ctx.state !== 'running') return; const t = now(), W = 0.09;
    // 打在窗框和屋簷上的雨滴
    for (let n = lv.rain * 2.1; n > 0; n--) if (Math.random() < n) { const d = rnd(W), f = rnd(1500, 4600); Math.random() < 0.7 ? hit(t + d, 'bandpass', f, 5, rnd(0.010, 0.035), rnd(0.012, 0.055) * lv.rain, { p: rnd(-0.9, 0.5), wet: 0.3 }) : blip(t + d, f * 0.5, f * 0.72, rnd(0.02, 0.05), rnd(0.003, 0.011) * lv.rain, { p: rnd(-0.9, 0.5), wet: 0.6 }); }
    if (t > nextDrip) { if (lv.rain > 0.05 || drips > 0) { drips--; const f = rnd(820, 1050), v = lv.rain > 0.05 ? 0.018 : 0.034; blip(t, f, f * 1.75, 0.07, v, { p: -0.55, wet: 1.6 }); blip(t + 0.055, f * 1.5, f * 2.2, 0.05, v * 0.5, { p: -0.55, wet: 1.6 }); } nextDrip = t + (lv.rain > 0.05 ? rnd(1.3, 2.8) : rnd(1.9, 2.3)); }
    // 湯泡
    for (let n = lv.boil * 2.6; n > 0; n--) if (Math.random() < n) { const f = rnd(170, 480) * (1 + lv.boil * 0.3); blip(t + rnd(W), f, f * rnd(1.5, 2.3), rnd(0.03, 0.085), rnd(0.010, 0.045) * (0.35 + lv.boil), { p: rnd(0.05, 0.5), wet: 0.25, at: 0.006 }); }
    for (let n = lv.lid * 1.5; n > 0; n--) if (Math.random() < n) metal(t + rnd(W), rnd(760, 980), rnd(0.05, 0.12), rnd(0.012, 0.04) * lv.lid, { p: 0.25, wet: 0.35, r: [1, 1.83, 2.94] });
    if (lv.heart && t > nextHeart) { for (const [d, f, v] of [[0, 62, 0.42], [0.27, 54, 0.30]]) { blip(t + d, f, f * 0.62, 0.17, v * lv.heart, { wet: 0, at: 0.012 }); hit(t + d, 'lowpass', 300, 0.6, 0.075, v * 0.55 * lv.heart, { at: 0.010, wet: 0.05, buf: pink }); } nextHeart = t + 1.02; }
  }
  let drips = 0;

  const S = {
    get on() { return !!ctx; }, get muted() { return muted; },
    // 要在手指碰到的那一下裡面叫：瀏覽器規定，碰過畫面才准出聲
    unlock() { if (!muted) kind('playback'); init(); if (ctx) wake(); },
    mute(v) { muted = v; if (ctx) { ramp(out.gain, v ? 0 : MASTER, 0.15); hold(!v); } }, set, level: lv,
    lampClick(ok) { if (!ctx) return; const t = now(); hit(t, 'highpass', 2600, 0.6, 0.012, 0.20, { p: 0.05 }); metal(t, 2150, 0.045, 0.045); hit(t + 0.085, 'highpass', 1900, 0.6, 0.016, 0.15); metal(t + 0.085, 1560, 0.05, 0.035); if (ok) blip(t + 0.02, 118, 96, 0.11, 0.10, { wet: 0.5 }); },
    buzz(sec = 0.35, v = 1) { if (!ctx) return; const t = now(), o = ctx.createOscillator(), a = ctx.createGain(); o.type = 'sawtooth'; o.frequency.value = 120; for (let k = 0; k < sec; k += 0.035) a.gain.setValueAtTime(Math.random() < 0.55 ? rnd(0.05, 0.13) * v : 0.002, t + k); a.gain.setValueAtTime(0, t + sec); const f = filt('bandpass', 1900, 0.7, a); o.connect(f); send(a, 0.2); o.start(t); o.stop(t + sec + 0.05); },
    // 敲門：times 是每一下的秒數，由玩家點燈的節奏決定
    knock(times, v = 1) { if (!ctx) return; const t = now(0.02); times.forEach((d, i) => { const k = t + d, a = v * [0.92, 0.80, 1][i % 3] * rnd(0.95, 1.05); blip(k, 168, 92, 0.085, 0.62 * a, { wet: 0.9 }); blip(k, 320, 240, 0.045, 0.22 * a, { wet: 0.8 }); blip(k, 505, 420, 0.040, 0.20 * a, { wet: 0.8, type: 'triangle' }); hit(k, 'bandpass', 760, 0.9, 0.026, 0.42 * a, { wet: 0.8 }); for (const f of [2840, 3910, 5230]) blip(k + 0.004, f * rnd(0.99, 1.01), f, 0.055, 0.010 * a, { wet: 0.7 }); }); },
    chop(v = 1) { if (!ctx) return; const t = now(); hit(t, 'bandpass', 2700, 0.8, 0.050, 0.20 * v, { at: 0.020, p: -0.2, wet: 0.2 }); const k = t + 0.058; blip(k, 248, 176, 0.060, 0.40 * v, { p: -0.2, wet: 0.5 }); blip(k, 560, 470, 0.028, 0.16 * v, { p: -0.2, wet: 0.4 }); hit(k, 'highpass', 2300, 0.5, 0.009, 0.24 * v, { p: -0.2 }); hit(k + 0.05, 'bandpass', 1300, 1.2, 0.030, 0.05 * v, { p: -0.15 }); },
    plop(r = 0.012) { if (!ctx) return; const t = now(), k = Math.min(1, r / 0.014), f = 760 - 420 * k; blip(t, f, f * 0.55, 0.05 + 0.05 * k, 0.05 + 0.17 * k, { p: 0.25, wet: 0.5, at: 0.004 }); blip(t + 0.035, f * 0.8, f * 1.7, 0.05, 0.03 + 0.07 * k, { p: 0.25, wet: 0.5 }); hit(t, 'bandpass', 1900, 0.7, 0.05, 0.04 + 0.07 * k, { p: 0.25 }); },
    // 鐘：秒針動一格，響一下。late 是這一格畫面晚了多少，補回來，節奏才會穩
    tock(late = 0) { if (!ctx || ctx.state !== 'running' || !lv.clock) return; const t = now(Math.max(0, 0.034 - late)), k = beat++ % 2; metal(t, k ? 2050 : 2480, 0.026, 0.070 * lv.clock, { p: 0.4, wet: 0.9, r: [1, 1.7] }); hit(t, 'bandpass', k ? 1500 : 1900, 1.5, 0.014, 0.120 * lv.clock, { p: 0.4, wet: 0.9 }); },
    // 煮菜的手邊聲音：瓦斯爐點火、旁邊切料、碗盤碰到檯面、敲蛋、舀湯、喝一口
    spark(v = 1) { if (!ctx) return; const t = now(); hit(t, 'highpass', 3400, 0.8, 0.007, 0.34 * v, { p: 0.2, wet: 0.35 }); hit(t + 0.004, 'bandpass', 1500, 1.4, 0.012, 0.16 * v, { p: 0.2 }); },
    ignite(v = 1) { if (!ctx) return; const t = now(); hit(t, 'lowpass', 460, 0.6, 0.34, 0.60 * v, { at: 0.050, p: 0.2, wet: 0.4, buf: brown }); hit(t, 'bandpass', 820, 0.6, 0.17, 0.20 * v, { at: 0.030, p: 0.2, buf: pink }); blip(t, 98, 58, 0.24, 0.24 * v, { at: 0.030, p: 0.2 }); },
    mince(n = 6) { if (!ctx) return; for (let i = 0; i < n; i++) { const k = now(i * 0.125 + rnd(0.016)), v = rnd(0.7, 1); blip(k, 262, 188, 0.046, 0.17 * v, { p: 0.1, wet: 0.45 }); hit(k, 'highpass', 2500, 0.5, 0.008, 0.10 * v, { p: 0.1 }); } },
    clink(v = 1) { if (!ctx) return; const t = now(); metal(t, rnd(2280, 2480), 0.090, 0.034 * v, { p: 0.2, wet: 0.5, r: [1, 1.47, 2.09] }); blip(t, 205, 148, 0.050, 0.17 * v, { p: 0.2, wet: 0.4 }); hit(t, 'bandpass', 1700, 1, 0.012, 0.08 * v, { p: 0.2 }); },
    pick(v = 1) { if (!ctx) return; hit(now(), 'bandpass', rnd(1500, 2100), 1.1, 0.020, 0.07 * v, { p: 0.15 }); },
    crack(v = 1) { if (!ctx) return; const t = now(); for (const [d, a] of [[0, 1], [0.030, 0.55], [0.075, 0.7], [0.105, 0.35]]) hit(t + d, 'bandpass', rnd(2600, 4200), 1.3, 0.013, 0.30 * a * v, { p: 0.2, wet: 0.35 }); blip(t, 420, 300, 0.030, 0.10 * v, { p: 0.2 }); },
    scoop(v = 1) { if (!ctx) return; const t = now(); hit(t, 'bandpass', 760, 0.8, 0.17, 0.17 * v, { at: 0.040, p: 0.2, buf: pink }); blip(t + 0.05, 330, 560, 0.090, 0.10 * v, { at: 0.010, p: 0.2 }); blip(t + 0.15, 450, 690, 0.060, 0.05 * v, { p: 0.25 }); },
    sip(v = 1) { if (!ctx) return; const t = now(), s = ctx.createBufferSource(), a = ctx.createGain(), f = filt('bandpass', 900, 1.6, a); s.buffer = pink; f.frequency.setValueAtTime(850, t); f.frequency.exponentialRampToValueAtTime(2300, t + 0.34); a.gain.setValueAtTime(0.0001, t); for (let i = 1; i < 13; i++) a.gain.linearRampToValueAtTime((i % 2 ? 0.20 : 0.09) * v * Math.sin(i / 13 * Math.PI), t + i * 0.030); a.gain.linearRampToValueAtTime(0.0001, t + 0.42); send(a, 0.15); s.connect(f); s.start(t, rnd(1.5)); s.stop(t + 0.5); blip(t + 0.62, 190, 120, 0.070, 0.10 * v, { at: 0.012, wet: 0.1 }); },
    sizzle(sec = 0.7, v = 1) { if (!ctx) return; hit(now(), 'highpass', 3300, 0.4, sec, 0.10 * v, { at: 0.03, p: 0.3 }); },
    drawer(sec = 0.55, v = 1) { if (!ctx) return; const t = now(), n = Math.floor(sec / 0.028); for (let i = 0; i < n; i++) hit(t + i * 0.028 + rnd(0.01), 'bandpass', rnd(380, 760), 1.6, 0.035, rnd(0.04, 0.11) * v * Math.sin((i + 0.5) / n * Math.PI), { buf: pink, p: -0.3, wet: 0.35 }); blip(t + sec, 150, 98, 0.09, 0.20 * v, { p: -0.3, wet: 0.6 }); hit(t + sec, 'bandpass', 620, 1, 0.03, 0.12 * v, { p: -0.3 }); },
    lock(v = 1) { if (!ctx) return; const t = now(); hit(t, 'highpass', 2400, 0.7, 0.010, 0.16 * v, { p: -0.25, wet: 0.7 }); metal(t, 1240, 0.06, 0.05 * v, { p: -0.25, wet: 0.9 }); blip(t + 0.075, 210, 130, 0.07, 0.26 * v, { p: -0.25, wet: 0.9 }); hit(t + 0.075, 'bandpass', 1500, 1, 0.014, 0.20 * v, { p: -0.25 }); metal(t + 0.078, 880, 0.10, 0.06 * v, { p: -0.25, wet: 0.9 }); },
    paper(v = 1) { if (!ctx) return; const t = now(); for (let i = 0; i < 6; i++) hit(t + i * 0.045 + rnd(0.02), 'highpass', rnd(2600, 5200), 0.6, rnd(0.02, 0.05), rnd(0.04, 0.11) * v, { p: -0.1, wet: 0.25 }); },
    // 湯抹在紙上：先是濕濕的一下，越到後面越乾，聽得到紙的粗細（dry：最後有多乾）
    brush(sec = 0.9, v = 1, dry = 0.5) {
      if (!ctx) return; const t = now(), lane = (buf, kind, f0, f1, q, pts) => { const s = ctx.createBufferSource(), a = ctx.createGain(), f = filt(kind, f0, q, a); s.buffer = buf; s.loop = true; f.frequency.setValueAtTime(f0, t); f.frequency.linearRampToValueAtTime(f1, t + sec); a.gain.setValueAtTime(0.0001, t); for (const [k, g] of pts) a.gain.linearRampToValueAtTime(Math.max(0.0001, g * v), t + k * sec); a.gain.linearRampToValueAtTime(0.0001, t + sec + 0.06); send(a, 0.3); s.connect(f); s.start(t, rnd(1.2)); s.stop(t + sec + 0.1); };
      lane(pink, 'bandpass', 620, 980, 0.8, [[0.06, 0.15], [0.35, 0.10], [0.8, 0.05], [1, 0.01]]); const n = Math.max(6, Math.round(sec * 14)); lane(white, 'bandpass', 2100, 3300, 0.9, Array.from({ length: n }, (_, i) => { const k = (i + 1) / n; return [k, (0.010 + 0.040 * dry * k) * rnd(0.55, 1.25) * (k > 0.96 ? 0.3 : 1)]; })); blip(t, 190, 120, 0.05, 0.07 * v, { wet: 0.3 });
    },
    // 第二夜：鉛筆、翻頁、踩在濕地上、湯氣衝出來、蓋章
    pencil(v = 1, sec = 0.09) { if (!ctx) return; hit(now(), 'bandpass', rnd(2300, 3900), 0.9, sec, rnd(0.05, 0.10) * v, { at: 0.012, wet: 0.12, buf: pink }); },
    page(v = 1) { if (!ctx) return; const t = now(), s = ctx.createBufferSource(), a = ctx.createGain(), f = filt('bandpass', 900, 0.8, a); s.buffer = pink; f.frequency.setValueAtTime(700, t); f.frequency.exponentialRampToValueAtTime(3600, t + 0.24); a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(0.16 * v, t + 0.10); a.gain.exponentialRampToValueAtTime(0.0001, t + 0.34); send(a, 0.25); s.connect(f); s.start(t, rnd(1.5)); s.stop(t + 0.4); hit(t + 0.27, 'lowpass', 520, 0.6, 0.05, 0.14 * v, { buf: pink }); },
    // 小碟在布上推過來：布的沙沙聲，到底時輕輕一頓
    slide(v = 1) { if (!ctx) return; const t = now(), s = ctx.createBufferSource(), a = ctx.createGain(), f = filt('bandpass', 760, 0.9, a); s.buffer = pink; f.frequency.setValueAtTime(1150, t); f.frequency.exponentialRampToValueAtTime(430, t + 0.72); a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(0.15 * v, t + 0.09); a.gain.exponentialRampToValueAtTime(0.0001, t + 0.76); send(a, 0.2); s.connect(f); s.start(t, rnd(1.5)); s.stop(t + 0.8); },
    step(v = 1) { if (!ctx) return; const t = now(); blip(t, 96, 58, 0.075, 0.20 * v, { wet: 0.3 }); hit(t, 'lowpass', 700, 0.6, 0.05, 0.16 * v, { buf: pink, wet: 0.3 }); hit(t + 0.02, 'bandpass', rnd(1700, 2600), 0.7, 0.09, 0.055 * v, { at: 0.015, wet: 0.5 }); },
    gush(sec = 1.6, v = 1) { if (!ctx) return; hit(now(), 'highpass', 2400, 0.4, sec, 0.13 * v, { at: 0.18, p: 0.3, wet: 0.3 }); hit(now(), 'bandpass', 620, 0.6, sec * 0.7, 0.13 * v, { at: 0.12, p: 0.3, buf: pink }); },
    // 配方巷的貓：很輕的一聲
    meow(v = 1) { if (!ctx) return; const t = now(), o = ctx.createOscillator(), a = ctx.createGain(), f = filt('bandpass', 900, 1.8, a); o.type = 'sawtooth'; o.frequency.setValueAtTime(430, t); o.frequency.linearRampToValueAtTime(640, t + 0.13); o.frequency.linearRampToValueAtTime(400, t + 0.50); f.frequency.setValueAtTime(700, t); f.frequency.linearRampToValueAtTime(1900, t + 0.17); f.frequency.linearRampToValueAtTime(800, t + 0.50); a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(0.13 * v, t + 0.08); a.gain.linearRampToValueAtTime(0.09 * v, t + 0.3); a.gain.linearRampToValueAtTime(0.0001, t + 0.55); o.connect(f); send(a, 0.5); o.start(t); o.stop(t + 0.6); },
    // 配方巷：公用電話的鈴（兩聲一組）、腳踏車的鈴鐺
    ring(v = 1) { if (!ctx) return; for (const b of [0, 0.62]) for (let i = 0; i < 9; i++) metal(now(b + i * 0.046), i % 2 ? 1180 : 1490, 0.075, 0.020 * v, { p: -0.2, wet: 0.7, r: [1, 2.41] }); },
    bell(v = 1) { if (!ctx) return; for (const d of [0, 0.13]) metal(now(d), 2350, 0.42, 0.030 * v, { p: 0.2, wet: 0.7, r: [1, 1.52, 2.7] }); },
    stamp(v = 1) { if (!ctx) return; const t = now(); blip(t, 150, 78, 0.10, 0.42 * v, { wet: 0.4 }); hit(t, 'lowpass', 900, 0.7, 0.045, 0.30 * v, { buf: pink, wet: 0.4 }); },
    keyPick(v = 1) { if (!ctx) return; const t = now(); [0, 0.07, 0.13, 0.22].forEach((d) => metal(t + d, rnd(2600, 3700), 0.16, 0.030 * v, { wet: 0.8, r: [1, 1.51, 2.67] })); },
    keyIn(v = 1) { if (!ctx) return; const t = now(); for (let i = 0; i < 5; i++) hit(t + i * 0.032, 'bandpass', rnd(2200, 3400), 2.2, 0.015, 0.19 * v, { wet: 0.5 }); metal(t + 0.17, 1420, 0.08, 0.05 * v); },
    ratchet(v = 1) { if (!ctx) return; const t = now(); hit(t, 'bandpass', rnd(1500, 2300), 1.6, 0.016, 0.42 * v, { wet: 0.7 }); metal(t, rnd(900, 1150), 0.030, 0.035 * v, { wet: 0.8, r: [1, 1.9] }); },
    unlatch(v = 1) { if (!ctx) return; const t = now(); blip(t, 172, 84, 0.15, 0.50 * v, { wet: 1.3 }); hit(t, 'bandpass', 900, 0.8, 0.03, 0.34 * v, { wet: 1.2 }); metal(t, 640, 0.20, 0.09 * v, { wet: 1.3 }); blip(t + 0.13, 120, 70, 0.10, 0.22 * v, { wet: 1 }); },
    creak(sec = 1.8, v = 1) { if (!ctx) return; const t = now(), o = ctx.createOscillator(), a = ctx.createGain(); o.type = 'sawtooth'; let f = 64; a.gain.setValueAtTime(0.0001, t); for (let k = 0; k < sec; k += 0.045) { f += rnd(-5, 7.4); o.frequency.setValueAtTime(Math.max(38, f), t + k); a.gain.linearRampToValueAtTime(Math.sin(k / sec * Math.PI) ** 0.7 * rnd(0.08, 0.34) * v, t + k + 0.04); } a.gain.linearRampToValueAtTime(0.0001, t + sec + 0.05); const m = gain(1, a); o.connect(filt('bandpass', 760, 7, m)); o.connect(filt('bandpass', 1580, 9, gain(0.7, m))); o.connect(filt('bandpass', 2900, 11, gain(0.35, m))); send(a, 1.2); o.start(t); o.stop(t + sec + 0.1); },
    stopRain(sec = 0.5) { set('rain', 0, sec); drips = 3; if (ctx) nextDrip = now(1.7); },
    // 毛氈鋼琴：低音量、短延音、很多空氣
    note(m, v = 0.5, d = 0, dec = 2.6) { if (!ctx) return; const t = now(d), f = 440 * 2 ** ((m - 69) / 12), e = ctx.createGain(); e.connect(gain(0.55, dry)); e.connect(gain(1.5, room)); const lp = filt('lowpass', Math.min(5200, 700 + f * 2.2 + v * 1400), 0.3, e); for (let i = 1; i <= 6; i++) { const o = ctx.createOscillator(), a = ctx.createGain(); o.frequency.value = f * i * Math.sqrt(1 + 0.0004 * i * i) * rnd(0.9993, 1.0007); const k = v * 0.17 * [1, 0.55, 0.26, 0.15, 0.08, 0.05][i - 1]; a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(k, t + 0.012); a.gain.exponentialRampToValueAtTime(k * 0.32, t + dec * 0.22 / Math.sqrt(i)); a.gain.exponentialRampToValueAtTime(0.0001, t + dec / Math.sqrt(i)); o.connect(a); a.connect(lp); o.start(t); o.stop(t + dec / Math.sqrt(i) + 0.05); } hit(t, 'lowpass', 420, 0.5, 0.04, 0.05 * v, { wet: 0.6 }); },
    chord(ms, v = 0.4, gap = 0.09, dec = 4.2) { ms.forEach((m, i) => S.note(m, v * (1 - i * 0.04), i * gap, dec)); },
    melody(cards, v = 0.4, gap = 0.62) { cards.forEach((c, i) => S.note(cardNote(c) - 12, v * [1, 0.82, 0.9, 0.8, 0.95, 1][i % 6], i * gap * (i === 5 ? 1.12 : 1), 3)); },
    hush(sec = 0.05) { if (!ctx) return; for (const k of ['rain', 'boil', 'flame', 'tone', 'lid', 'pour', 'stir', 'heart', 'clock']) set(k, 0, sec); lv.lid = 0; drips = 0; },
    close() { clearInterval(timer); if (ctx) ctx.close(); ctx = null; },
  };
  return S;
}
