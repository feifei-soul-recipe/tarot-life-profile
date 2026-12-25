// 照標點把句子切成短句。字幕、紙條、圖卡都用它斷行，才不會斷在詞的中間。\u200b 是劇本裡自己加的換行點
export const phrases = (t) => t.split('\u200b').flatMap((s) => s.match(/[，。？！…、；：「『]*[^，。？！…、；：「」『』]+[，。？！…、；：」』]*/g) || (s ? [s] : []));
export const plain = (t) => t.replace(/\u200b/g, '');
