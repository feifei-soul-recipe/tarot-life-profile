/* 右上角的全螢幕：按一下，上下的條就不見了；再按一下回來。標題那一頁就看得到，一打開就能先按。
   做得到的地方才有這顆按鈕（電腦、Android、iPad）。iPhone 不讓網頁變成整個螢幕，就不放，免得按了沒反應。 */
import { T } from './story.js';

const D = document, R = D.documentElement, b = D.getElementById('full'), enter = R.requestFullscreen || R.webkitRequestFullscreen, leave = D.exitFullscreen || D.webkitExitFullscreen, on = () => !!(D.fullscreenElement || D.webkitFullscreenElement);
const icon = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const BIG = icon('M9.200 4.800H5.800a1 1 0 0 0-1 1v3.400M14.800 4.800h3.400a1 1 0 0 1 1 1v3.400M19.200 14.800v3.400a1 1 0 0 1-1 1h-3.400M9.200 19.200H5.800a1 1 0 0 1-1-1v-3.400'), SMALL = icon('M4.800 9.200h3.400a1 1 0 0 0 1-1V4.800M19.200 9.200h-3.400a1 1 0 0 1-1-1V4.800M14.800 19.200v-3.400a1 1 0 0 1 1-1h3.400M9.200 19.200v-3.400a1 1 0 0 0-1-1H4.800');
const paint = () => { const f = on(), t = f ? T.ui.full.off : T.ui.full.on; b.innerHTML = f ? SMALL : BIG; b.setAttribute('aria-label', t); b.title = t; };

if (enter && (D.fullscreenEnabled ?? D.webkitFullscreenEnabled)) {
  paint(); b.hidden = false; b.parentElement.classList.add('wide'); for (const k of ['fullscreenchange', 'webkitfullscreenchange']) D.addEventListener(k, paint);
  // 標題那一頁點哪裡都算開始，所以按這顆的時候要擋下來
  b.onclick = async (e) => { e.stopPropagation(); const m = D.getElementById('menu'); if (m.getAttribute('aria-expanded') === 'true') m.click(); try { await (on() ? leave.call(D) : enter.call(R, { navigationUI: 'hide' })); } catch { /* 這次沒成，畫面照舊 */ } };
}
