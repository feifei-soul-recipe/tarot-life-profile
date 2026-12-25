/* 這一夜的完整劇本。要改字，改這個檔案和 cards.js 就好。
   n 旁白、g 門外的人、y 你。停頓的秒數寫在 night.js。
   句子裡的 \u200b 看不見，意思是「這裡可以換行」。 */
export const T = {
  title: '深夜靈魂廚房',
  hook: '今晚有人會來敲你的門',
  hookAgain: '這一次你知道門外是誰',
  start: '走進廚房',
  soundHint: { phone: '約七分鐘，晚上玩最好。先關掉手機的靜音。', desk: '約七分鐘，晚上玩最好。把聲音打開。' },

  // 朋友敲門：從分享連結進來時，先看到這一段
  friendHook: '有人在敲你的門',
  friendGo: '去看看',
  friendAfter: ['說完他就走了。', '燈要你自己點。'],

  lampIntro: '凌晨兩點十七分，雨還沒停。',
  lampAsk: ['拉一下燈', '接觸不良，再一次', '再一次'],

  birthIntro: ['這間廚房裡的東西，都是你的。'],
  birthAsk: '你的生日',
  birthGo: '把食材拿出來',
  birthDemo: '先借一個生日看看',
  birthNote: '只在你的裝置上計算，不會傳出去。',

  shelf: '六樣都是你帶來的。',
  shelfAsk: '點一樣，拿起來看看',
  shelfPut: '放回去',
  shelfNext: '開始煮',
  repeat: { 2: (f) => `今晚的${f}特別多。`, 3: (f) => `半張桌子都是${f}。`, 4: (f) => `整間廚房都是${f}的味道。` },

  stoveAsk: '按住，轉開爐火',

  unsaidAsk: ['水還沒滾。', '今天有哪一句話，你沒有說出口？'],
  unsaidNothing: '沒什麼。',
  unsaidOwn: '我自己寫',
  unsaidOwnHint: '只留在這支裝置上，不會傳出去。',
  unsaidOwnGo: '收進抽屜',
  drawerLock: ['你把它寫下來，收進抽屜。', '抽屜自己鎖上了。'],

  knock: ['有人敲門。', '門從裡面鎖著，鑰匙不在你身上。', '你不記得自己鎖過。'],
  greet: ['……我看到燈還亮著。', '不用開門，我站一下就好。', '你在煮東西嗎？'],

  cutAsk: '切一刀',
  cutLead: ['你切菜的聲音，隔著門也聽得到。', '我本來只是路過。'],
  cutBreak: ['其實我……', '沒什麼。'],
  cutAfter: '他沒有說完。',
  scoopAsk: '按住，把蘿蔔撥下去',

  addIntro: '湯裡還沒有你的味道。',
  addAsk: '要放哪一樣？',
  addMore: '再放一樣？',
  addHow: { pour: '按住，倒下去', piece: '點一下，放一塊', grain: '按著來回抹，撒下去' },
  addEnough: '夠了',
  addDone: '試試味道',
  stirAsk: '按著畫圈，攪一攪',
  addNotes: ['你沒有告訴他，你放了什麼。', '他好像很熟這間廚房。', '你從頭到尾，都沒有開過門。'],

  tasteAsk: '按住，吹一吹',
  taste: [(a) => `喝到的是${a}。`, (a, b) => `先是${a}，後面跟著${b}。`, (a, b, c) => `先是${a}，再來是${b}，最後留下${c}。`],
  tasteSame: [(a, b, w) => `${a}和${b}，兩種${w}疊在一起。`, (a, b, c, w) => `${a}、${b}、${c}，三種${w}疊在一起。`],          // 每一樣都是同一種味道的時候
  tasteLack: '好像少了一樣。',
  tasteHim: '少了一樣，對吧。',
  tasteAfter: '他一口都還沒喝。',

  boil: '湯要滾出來了。',
  boilAsk: '按住鍋蓋',
  boilHard: '按得更緊',
  boilSay: '其實不是沒什麼。',
  boilLet: '放手',
  boilAfter: ['那是你剛才收進抽屜的那一句。'],

  quiet: '雨停了。',
  drawerSelf: '抽屜自己開了一點。',
  drawerAsk: '拉開抽屜',
  drawerIn: ['你寫的那張紙條。', '一把鑰匙。', '還有一樣東西，你一直沒有拿出來。'],
  hiddenNote: '平常你不一定會發現它。今晚是那句話把它帶出來的。',
  hiddenAdd: '放進湯裡',
  tasteRight: '這次味道對了。',

  serveAsk: ['按住，舀一勺', '放手，倒進碗裡', '再一勺'],
  serveAfter: '這一碗是要給他的。',

  leave: ['湯好了吧。', '那我走了。'],
  replyAsk: '他要走了。你想對他說什麼？',
  reply: ['慢慢來，我把燈留著。', '不用先想好理由，也可以進來。', '你怎麼現在才來？湯都好了。'],
  handle: ['外面安靜了一下。', '門把動了。'],
  keyAsk: '按住，轉開鑰匙',

  dark: ['好暗。', '再靠近一點。', '看到了嗎？', '是你。'],
  proof: ['那三下敲門，是你點燈的節奏。', '你往左，影子就往左。', '他說的那句話，是你親手收起來的。'],
  truth: '原來你在外面\u200b站了這麼久。',
  turn: ['你剛才對他說的那句話，', '現在換你聽。'],
  last: '趁熱。',

  shareTitle: '換你去敲一個人的門。',
  shareAsk: '選一句話，留在他的門口',
  knocks: ['沒什麼事，只是看到你的燈還亮著。', '你上次說沒事，我後來想了很久。', '湯煮太多了，分你一碗。', '不知道怎麼開口，所以先敲門。', '不用回我，我敲一下就走。'],
  shareGo: '敲門',
  shareRhythm: '他會聽到三下敲門，那是你今晚點燈的節奏。',
  shareSecret: '門外是誰，先別告訴他。',
  cardAsk: '敲你門的人會說什麼？',
  cardHint: '手機長按圖片，選「儲存影像」；電腦按右鍵另存。',
  again: '再煮一晚',
  egg: '第二次來，聽聽看他敲門的節奏。',
  site: '這六樣食材，也是你的六張牌。',
  siteGo: '看完整的解讀',
  names: { g: '門外的人', y: '你', f: '敲門的人' },

  // 介面上的小字
  ui: {
    loading: '正在整理廚房',
    tap: '點一下畫面，可以先看下一句',
    year: '年', month: '月', day: '日', pick: '選擇',
    birthErr: '年、月、日都要選，食材才拿得出來。',
    ownPh: '寫一句就好',
    back: '回去選',
    empty: '先寫一句，再收進抽屜。',
    soundOn: '聲音：開', soundOff: '聲音：關',
    autoOn: '字幕：自動往下', autoOff: '字幕：點一下才往下',
    restart: '從頭開始', restartSure: '真的要從頭開始？', menu: '選單', close: '關閉',
    resume: '回到剛才那一刻', fresh: '從頭開始',
    prev: '上一句', next: '下一句',
    cardGo: '做成圖卡', cardWait: '正在畫圖卡', cardSend: '存下來，或傳給他', cardSave: '下載圖卡', cardOwn: '換成我寫的那一句', cardPlain: '不要放我寫的',
    copied: '連結複製好了，貼給他就好。', shared: '敲過了。', manual: '這個瀏覽器不能自動複製，請長按下面的連結。',
    preview: '這裡是預覽版，朋友還打不開。放上靈魂配方網站以後，這顆按鈕會把敲門的連結交給對方。', tryFriend: '先看看他會看到什麼',
    fetching: '翻一下櫃子',
    noGL: '這支裝置的瀏覽器打不開這間廚房。更新系統，或換成 Safari、Chrome 再來一次。',
    noLoad: '有些東西沒有搬進廚房，可能是網路斷了。', retry: '再試一次',
    lost: '燈熄了。', lostGo: '重新點亮',
  },
};
