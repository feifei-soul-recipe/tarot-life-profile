/* 配方巷大廳的文字和連結。要改字、改連結，改這個檔案就好。 */
export const LINKS = {
  first: './index.html',                                                  // 第一夜
  second: './second.html',                                                // 第二夜
  manual: 'https://feifei-soul-recipe.github.io/tarot-life-profile/',     // 靈魂配方使用手冊
  line: 'https://line.me/R/ti/p/%40103rvgsu', ig: 'https://www.instagram.com/babybabyfeifei/',
};
export const T = {
  loading: '正在走過去', go: '走進巷子', hook: '凌晨兩點十七分，雨還沒停。',
  hint: { phone: '手機左右轉一轉，就能看看四周。', desk: '拖曳看四周，點一下就走過去。' },
  arrive: { phone: '滑動看四周，點地上就走過去。', desk: '拖曳看四周，點地上就走過去。' },
  tiltOff: '傾斜沒有打開，用手指滑也可以。',
  noGL: '這個瀏覽器畫不出這條巷子，三扇門一樣可以進去。', noLoad: '巷子沒有載入成功，三扇門一樣可以進去。', retry: '再試一次',
  ui: { menu: '選單', soundOn: '聲音開著', soundOff: '聲音關著', left: '往左走', right: '往右走', close: '離開', direct: '直接進去', back: '退回巷子' },

  places: {
    back: { tag: '第一夜', name: '深夜靈魂廚房', line: '後門沒有鎖，只是燈還沒開。', done: '你來煮湯，等人敲門。約七分鐘。', ask: '拉一下燈繩', go: '推門進去' },
    second: { tag: '第二夜', name: '配方巷 22 號', line: '燈亮著，就可以敲門。', done: '這一次，換你坐下來喝湯。五到七分鐘。', ask: ['敲門', '再敲一下', '再一下'], go: '進去坐坐' },
    board: { tag: '布告欄', name: '這條巷子', line: '有人把話釘在這裡。', ask: '讀一讀' },
    shop: { tag: '使用手冊', name: '靈魂配方', line: '櫥窗裡，那本手冊是翻開的。', done: '輸入生日，先看你手上有哪些材料。', go: '進去翻翻' },
  },
  note: { first: '燈亮著，\n就可以敲門。', again: '湯還熱著，\n你回來啦。' },        // 22 號門上的紙條：走完第一夜以後會換一句
  sign: ['靈魂配方', 'SOUL RECIPE'],

  about: {
    head: '這條巷子', by: '菲菲',
    text: ['如果人生像做菜，在查食譜之前，你可能要先知道，你有哪些材料。', '我是菲菲。我把靈性帶回現實，也陪人重新看懂自己。'],
    doors: [['第一夜', '你在廚房裡煮湯，有人來敲門。', 'back'], ['第二夜', '換你站在門外，進去坐下。', 'second'], ['使用手冊', '用生日，看懂自己帶著哪些材料。', 'shop']],
    line: '官方 LINE', ig: 'Instagram',
  },

  gadgets: {
    puddle: { label: '看看水窪', say: (c) => `水裡映出一張${c.name}。`, again: '再踩一下' },
    plate: { label: '翻門牌', back: ['22', '愚者'], say: '二十二號，愚者。不必看清整條路，也可以先相信下一步。' },
    mail: { label: '看信箱', head: '今天的紙條', again: '明天會換一張。' },
    cat: { label: '摸摸貓', say: { back: '貓看了一眼後門，那裡還沒開燈。', second: '貓看了一眼 22 號的門。', shop: '貓往巷底的書店看過去。', none: '貓瞇起眼睛，哪裡也不想去。' } },
  },
};
