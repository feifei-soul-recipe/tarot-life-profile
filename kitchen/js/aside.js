/* 旁邊的執行緒：進場以後才載的模型和圖片在這裡解開，走路的時候畫面才不會頓一下。主程式那一頭是 gl.js 的 aside() */
import { decodeModel } from './gl.js';

const KEEP = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };       // 貼圖的透明度裡放的是粗糙度，顏色和透明度都要原封不動
onmessage = async ({ data: { id, kind, url } }) => {
  let out = null; const give = new Set();
  try {
    const r = await fetch(url); if (!r.ok) throw 0;
    if (kind === 'model') { const j = await r.json(), list = await decodeModel(j); out = { list, hair: j.hair || null }; for (const q of list) for (const k of ['P', 'N', 'U', 'C', 'S', 'L', 'I', 'J']) if (q[k]) give.add(q[k].buffer); }
    else { out = await createImageBitmap(await r.blob(), KEEP); give.add(out); }
  } catch { out = null; give.clear(); }                                      // 不行就回 null，主程式照原來的辦法再來一次
  postMessage({ id, out }, [...give]);
};
postMessage({ up: typeof createImageBitmap === 'function' ? 2 : 1 });
