// 改完東西以後看畫面：巷子裡每一樣點得到的東西各拍一張，再從兩個地方各轉一圈。
// 測試只看流程走不走得通，看不出「販賣機的燈沒亮」這種事，所以要拍下來跟上一版比。
//   node looks.js 埠 資料夾 [第幾份/共幾份]      （要先在那個埠放 kitchen 的上一層；拍兩版，再用 looks.py 比）
const { chromium } = require('playwright'), fs = require('fs'), [,, port, out, part = '1/1'] = process.argv, [n, of] = part.split('/').map(Number);
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } }); p.on('pageerror', (e) => console.log('錯誤', e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/404|ERR_/.test(m.text())) console.log('錯誤', m.text().slice(0, 500)); });
  await p.addInitScript(() => { window.sd = 77; Math.random = () => (window.sd = (window.sd * 16807) % 2147483647) / 2147483647; });
  await p.goto(`http://localhost:${port}/kitchen/lane.html?dev`); await p.waitForFunction(() => window.W && window.things && (!S.more || S.full), null, { timeout: 90000 }); await p.waitForTimeout(1500);
  const list = await p.evaluate(() => { W.stop(); W.resize = () => {}; document.getElementById('poster')?.remove(); return Object.keys(things.L); });
  const all = [...list.map((id) => ({ id })), ...[0, 1].flatMap((g) => Array.from({ length: 12 }, (_, i) => ({ id: `${g ? 'gap' : 'main'}_${String(i * 30).padStart(3, '0')}`, g, yaw: i * 30 })))];
  for (const v of all.filter((_, i) => i % of === n - 1)) {
    const u = await p.evaluate((v) => {
      const hyp = Math.hypot; let o, fov, d; S.me.on = false; S.him.on = false;
      if (v.yaw == null) { const q = things.L[v.id], x = q.gap ? S.blanks[0].c : 0, t = [q.p[0] + x, q.p[1], q.p[2]], l = hyp(...q.d), k = Math.tan(23 * Math.PI / 180); d = Math.min(4.6, Math.max(0.42, q.r / (k * 0.62))); const e = q.d.map((c, i) => t[i] + c / l * d); e[1] = Math.max(-0.78, e[1]); const g = t.map((c, i) => c - e[i]), m = hyp(...g); fov = 46; o = { x: e[0], y: e[1], z: e[2], yaw: Math.atan2(-g[0], g[2]), pitch: Math.asin(g[1] / m) }; }
      else { o = { x: v.g ? S.blanks[0].c : -0.6, y: 0.5, z: -4.9, yaw: v.yaw * Math.PI / 180, pitch: 0.12 }; fov = 74; d = 4; }
      body.shot = { ...o, fov, d }; Object.assign(aim, o); Object.assign(me, o); W.setSize(120, 160); for (let i = 0; i < 24; i++) W.update(0.05); W.st.t = 300; window.sd = 77; W.setSize(360, 480); W.update(0.0001); W.render(); return document.getElementById('scene').toDataURL('image/jpeg', 0.92);
    }, v);
    fs.writeFileSync(`${out}/${v.id}.jpg`, Buffer.from(u.split(',')[1], 'base64'));
  }
  console.log('拍好了', out, part); await b.close();
})().catch((e) => { console.log('ERR', e.message.slice(0, 500)); process.exit(1); });
