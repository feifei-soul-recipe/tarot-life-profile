/* 付款後的指令最後面那一段「專屬使用者資料」。
   下面三段程式逐字搬自正式網站的 04（建立命卡）和 05／05b（指令頁），不要在這裡改；官方那邊更新，再整段換過來。 */

/* ---------- 搬自 04_付費入口建立命卡頁.html ---------- */
/* ===== 正式算法：逐字複製自 02_建立命卡頁.html 的 birthCardAlgorithm / hiddenCardAlgorithm / repeatCardRules
   對應 soul-recipe-rules.json。此區塊不得自行重寫、簡化或改變公式；若日後 02 更新算法，這裡需手動同步。===== */
function sumDigits(n){return String(Math.abs(Number(n)||0)).split('').reduce((a,b)=>a+Number(b),0)}
function mod22(x){const r=x%22;return r===0?22:r}
function isLeap(y){return (y%4===0&&y%100!==0)||y%400===0}
function dim(y,m){if(m===2)return isLeap(y)?29:28;return [1,3,5,7,8,10,12].includes(m)?31:30}

function external(y,m,d){
  const n1=mod22(sumDigits(`${String(y).padStart(4,'0')}${String(m).padStart(2,'0')}${String(d).padStart(2,'0')}`));
  const n2=mod22(sumDigits(y)+m+d);
  let days=0; for(let i=1;i<m;i++){days+=dim(y,i)} days+=d;
  const x=mod22(days);
  const n3=(x===1)?22:x-1;
  const n4=x;
  const n5=(x===22)?1:x+1;
  let n6=d; if(n6>22){ while(n6>=10){ n6=sumDigits(n6) } }
  return [n1,n2,n3,n4,n5,n6];
}
function hidden(y,m,d){
  let b=sumDigits(y+m+d);
  while(b>22){ b=sumDigits(b) }
  if(m===1){ b=b-1; if(b===0){ b=22 } }
  const chain=new Set([b]); let v=b;
  while(v>=10){ v=sumDigits(v); chain.add(v) }
  const targets=chain;
  const res=new Set();
  for(let n=1;n<=22;n++){ if(targets.has(n)||targets.has(sumDigits(n))){ res.add(n) } }
  res.add(b);
  return Array.from(res).sort((a,b)=>a-b);
}
function repeatedFromRaw(raw){
  const c={}; raw.forEach(n=>c[n]=(c[n]||0)+1);
  return Object.keys(c).map(Number).sort((a,b)=>a-b)
    .filter(n=>c[n]>=2).map(n=>({cardNumber:n,count:c[n]}));
}
function isFutureDate(y,m,d){
  const today = new Date();
  const input = new Date(y, m-1, d);
  const todayMid = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  return input.getTime() > todayMid.getTime();
}

/* ---------- 搬自 05_付費專屬指令頁.html（05b 的這一段完全一樣） ---------- */
/* ===== 正式算法（流年／年齡）：逐字複製自 03_塔羅靈數結果頁.html。
   此區塊不得自行重寫、簡化或改變公式；若日後 03 更新算法，這裡需手動同步。===== */
function isLeapYear(y){ return (y%4===0&&y%100!==0)||y%400===0 }
function calculateAge(y,m,d){
  const today = new Date();
  const currentYear = today.getFullYear();
  const currentMonth = today.getMonth()+1;
  const currentDate = today.getDate();

  let effectiveMonth = m, effectiveDay = d;
  if(m===2 && d===29 && !isLeapYear(currentYear)){
    effectiveMonth = 3;
    effectiveDay = 1;
  }

  let age = currentYear - y;
  const birthdayNotYetThisYear =
    (currentMonth < effectiveMonth) ||
    (currentMonth === effectiveMonth && currentDate < effectiveDay);
  if(birthdayNotYetThisYear){
    age--;
  }
  return age;
}
function digitSum(n){
  return String(n).split('').reduce((s,ch) => s + Number(ch), 0);
}
function reduceToYearCard(total){
  while(total > 22){ total = digitSum(total); }
  if(total === 0) total = 22;
  return total;
}
function getYearCardNumber(targetYear, month, day){
  return reduceToYearCard(targetYear + month + day);
}
function getEffectiveBirthdayForYear(month, day, referenceYear){
  if(month===2 && day===29 && !isLeapYear(referenceYear)){
    return { month: 3, day: 1 };
  }
  return { month, day };
}
function computeYearCards(data){
  const today = new Date();
  const currentYear = today.getFullYear();
  const currentMonth = today.getMonth()+1;
  const currentDate = today.getDate();

  const calendarYear = currentYear;
  const calendarYearCard = getYearCardNumber(calendarYear, data.month, data.day);

  const eff = getEffectiveBirthdayForYear(data.month, data.day, currentYear);
  const hasHadBirthday = (currentMonth > eff.month) || (currentMonth === eff.month && currentDate >= eff.day);
  const birthdayYearRef = hasHadBirthday ? currentYear : currentYear - 1;
  const birthdayYearCard = getYearCardNumber(birthdayYearRef, data.month, data.day);

  return { calendarYear, calendarYearCard, birthdayYearRef, birthdayYearCard };
}
function formatDatePart(y, m, d){
  return `${y}.${String(m).padStart(2,'0')}.${String(d).padStart(2,'0')}`;
}
function computeBirthdayRangeLabel(month, day, birthdayYearRef){
  const startEff = getEffectiveBirthdayForYear(month, day, birthdayYearRef);
  const startLabel = formatDatePart(birthdayYearRef, startEff.month, startEff.day);

  const nextYear = birthdayYearRef + 1;
  const nextEff = getEffectiveBirthdayForYear(month, day, nextYear);
  const nextBirthday = new Date(nextYear, nextEff.month - 1, nextEff.day);
  const endDate = new Date(nextBirthday.getTime() - 24*60*60*1000);
  const endLabel = formatDatePart(endDate.getFullYear(), endDate.getMonth()+1, endDate.getDate());

  return `${startLabel} – ${endLabel}`;
}
function formatTodayDisplay(){
  const today = new Date();
  return `${today.getFullYear()}.${String(today.getMonth()+1).padStart(2,'0')}.${String(today.getDate()).padStart(2,'0')}`;
}

/* ===== 卡牌名稱對照表：只保留牌號與牌名，不重複嵌入完整牌義（牌義已在下方指令內文第十六節資料庫中，
   小菲從那裡取得，不需要在這裡重複一份） ===== */
const CARD_NAMES = {1:"魔術師",2:"女祭司",3:"皇后",4:"皇帝",5:"教宗",6:"戀人",7:"戰車",8:"力量",9:"隱者",10:"命運之輪",11:"正義",12:"倒吊人",13:"死亡",14:"節制",15:"惡魔",16:"高塔",17:"星星",18:"月亮",19:"太陽",20:"審判",21:"世界",22:"愚者"};

/* ===== 重複牌分級：對應 xiaofei-assistant-prompt.md 第七節「2次＝明顯加強；3次＝高度集中；4次以上＝非常核心」 ===== */
function repeatGrade(count){
  if(count >= 4) return '非常核心';
  if(count === 3) return '高度集中';
  return '明顯加強';
}
function summarizeRaw(raw){
  const c = {};
  raw.forEach(n => c[n] = (c[n]||0) + 1);
  return Object.keys(c).map(Number).sort((a,b)=>a-b).map(n => ({ n, count: c[n] }));
}

/* ===== HTML escaping：只用於這一頁自己顯示使用者稱呼時（summary-card），採用 textContent，天生安全。
   指令內文本身是複製到剪貼簿的純文字，不會被當成 HTML 解析，不需要在這裡額外 escape；
   HTML escaping 的責任在小菲本人建立報告 HTML 時執行，規則已寫入指令第十九節。===== */

function buildDataBlock(intake){
  const summary = summarizeRaw(intake.rawOrder);
  const summaryDisplay = summary.map(item => CARD_NAMES[item.n] ? `${item.n}｜${CARD_NAMES[item.n]}${item.count>1?'×'+item.count:''}` : String(item.n)).join('、');
  const hiddenDisplay = intake.hiddenCards.map(n => `${n}｜${CARD_NAMES[n]}`).join('、');
  const repeatDisplay = intake.repeatedCards.length
    ? intake.repeatedCards.map(r => `${r.cardNumber}｜${CARD_NAMES[r.cardNumber]}×${r.count}（${repeatGrade(r.count)}）`).join('、')
    : '無';

  const yc = computeYearCards(intake);
  const age = calculateAge(intake.year, intake.month, intake.day);
  const birthdayRangeLabel = computeBirthdayRangeLabel(intake.month, intake.day, yc.birthdayYearRef);
  const sameTrack = yc.calendarYearCard === yc.birthdayYearCard;

  const currentYear = new Date().getFullYear();
  const offsets = [-2,-1,0,1,2];
  const CN_NUM = {1:'一',2:'二'};
  const journeyLines = offsets.map(offset => {
    const y = currentYear + offset;
    const n = getYearCardNumber(y, intake.month, intake.day);
    const label = offset===0 ? '今年' : (offset<0 ? `前${CN_NUM[Math.abs(offset)]}年` : `後${CN_NUM[offset]}年`);
    return `${label}（${y}）：${n}｜${CARD_NAMES[n]}`;
  });

  const genderDisplay = intake.gender === '不指定' ? '不指定（不得自行猜測性別或代名詞）' : intake.gender;

  return `【專屬使用者資料】
稱呼：${intake.name}
出生日期：${intake.dateDisplay}
性別：${genderDisplay}
目前年齡：${age}
報告生成日期：${formatTodayDisplay()}

【已計算命盤資料】
六張本命牌 rawOrder：${intake.rawOrder.join('、')}
本命牌前台顯示：${summaryDisplay}
隱藏牌：${hiddenDisplay}
重複牌：${intake.repeatedCards.length ? intake.repeatedCards.map(r => `${r.cardNumber}｜${CARD_NAMES[r.cardNumber]}`).join('、') : '無'}
重複次數與分級：${repeatDisplay}

【雙軌流年】
目前日期：${formatTodayDisplay()}
年度流年對應年份：西元${yc.calendarYear}年
年度流年牌號與牌名：${yc.calendarYearCard}｜${CARD_NAMES[yc.calendarYearCard]}
生日流年對應年份：${birthdayRangeLabel}
生日流年牌號與牌名：${yc.birthdayYearCard}｜${CARD_NAMES[yc.birthdayYearCard]}
兩軌是否同牌：${sameTrack ? '是（同號，依第十七/十八節規則分外在與內在兩層整合，不得說成雙倍或加倍）' : '否（不同號，需分別呈現外在與內在，不得直接判定支持或拉扯）'}

【五年流年】
${journeyLines.join('\n')}`;
}

/* ---------- 這裡開始才是新的：把 04 送出時整理資料的那幾行收成一個函式 ---------- */
export const intakeOf = (name, y, m, d, gender) => {
  const rawOrder = external(y, m, d);
  return { name, year: y, month: m, day: d, dateDisplay: `${y}.${String(m).padStart(2, '0')}.${String(d).padStart(2, '0')}`, rawOrder, hiddenCards: hidden(y, m, d), repeatedCards: repeatedFromRaw(rawOrder), gender };
};
export { buildDataBlock, isFutureDate };
