# 付款後台

客人在第二夜的結帳單按「結帳」→ 後台開一張付款單 → 到 PAYUNi 付款 → PAYUNi 通知後台收到錢 → 指令頁自動打開他勾的那個方案。
不用到 LINE 核對，也不用人工發連結。

客人第一次複製以後 24 小時，那一頁就關閉。有填信箱的，後台會把同一份指令放在附件寄給他。

| 檔案 | 做什麼 |
| --- | --- |
| `migrations/20261229000000_kitchen_orders.sql` | 付款單、專屬指令、紀錄三張表。網頁讀不到，只有後台程式能用 |
| `functions/kitchen-pay/index.ts` | 後台程式：開付款單、收通知、確認收到錢才給指令、寄信 |
| `functions/kitchen-pay/facts.js` | 算命盤那一段，跟 `../kitchen/js/pickup/facts.js` 要一模一樣；官方更新算法，兩邊一起換 |
| `functions/kitchen-pay/letter.js` | 信的文字。要改信的內容改這裡 |
| `functions/kitchen-pay/mail.ts` | 把信寄出去的程式 |
| `../kitchen/js/second/pay.js` | 網頁這邊的開關。`API` 空白＝試看，不連後台、不收錢 |
| `../kitchen/pickup.html` | 付款後的指令頁 |

## 第一次設定

1. **資料表**（2027 年 1 月已裝好）：Supabase → SQL Editor，貼上 `migrations` 那份，按 Run。可以重複執行。
2. **後台程式**（2027 年 1 月已裝好）：Edge Functions → 新增 `kitchen-pay`，四個檔案（`index.ts`、`facts.js`、`letter.js`、`mail.ts`）都放進去，把 **Verify JWT 關掉**（PAYUNi 來通知的時候不會帶登入資料）。這四個檔案以後有改，要再放上去一次才會生效。
3. **金鑰**：Edge Functions → Secrets，新增下面三個。金鑰只放在這裡，不要寫進檔案、不要貼到聊天裡。

   | 名稱 | 填什麼 |
   | --- | --- |
   | `PAYUNI_MER_ID` | 商店代號 |
   | `PAYUNI_HASH_KEY` | Hash Key（32 個字） |
   | `PAYUNI_HASH_IV` | Hash IV（16 個字） |

4. **專屬指令全文**（2027 年 1 月已放好）：放進 `kitchen.prompts`，`plan` 是 `A`（完整版 888）和 `B`（完整版＋小菲助理 1,980）。這是付費內容，不放在這個公開的專案裡。
5. **寄信**（可以晚一點再做；沒做的話，指令頁不會出現信箱那一格，其他都照常）：
   1. 選一個要用來寄信的 Gmail，客人會看到是這個信箱寄的。
   2. 到這個 Google 帳號的「安全性」，打開**兩步驟驗證**，再建立一組**應用程式密碼**（16 個字，只會出現一次）。
   3. 在同一個 Secrets 頁新增 `MAIL_USER`（那個 Gmail）和 `MAIL_PASS`（應用程式密碼，中間有空格也沒關係）。一樣不要貼到聊天裡。

   一般 Gmail 一天大約可以寄 500 封。改了 Google 帳號的密碼，應用程式密碼會失效，要重新建立一組。寄出去的信會留在這個信箱的寄件備份，裡面有客人的生日，不想留可以刪掉。

## 開始收錢

1. 沒有 `PAYUNI_MODE` 的時候，連的是 PAYUNi 的測試環境（測試環境要用測試環境自己的商店代號和金鑰）。
2. 正式的金鑰放好以後，加 `PAYUNI_MODE` = `live`，才會真的收錢。
3. 想先刷 1 元試試：再加 `TEST_UNTIL`，例如 `2027-01-05T12:00:00+08:00`。到那個時間以前，**每個人**結帳都是 1 元；時間一到自動恢復原價，試完就把它刪掉。
4. 最後把 `pay.js` 的 `API` 改成 `https://<專案代號>.supabase.co/functions/v1/kitchen-pay`，網頁就接上了。

只想開某幾種付款方式：加 `PAYUNI_METHODS`，例如 `Credit,ApplePay,GooglePay`。沒填就照 PAYUNi 商店後台開通的。

## 平常用得到的

在 SQL Editor 執行，把編號換成客人給的付款編號。

```sql
-- 查一筆付款，和它發生過什麼事
select * from kitchen.orders where no = 'K22-XXXX-XXXX-XXXX';
select * from kitchen.log where no = 'K22-XXXX-XXXX-XXXX' order by at;

-- 確定有收到錢，但頁面沒打開：手動打開
update kitchen.orders set state = 'paid', paid_at = now() where no = 'K22-XXXX-XXXX-XXXX';

-- 已經退款，要把指令頁關掉（之後要再打開，用上面那一句）
update kitchen.orders set state = 'closed' where no = 'K22-XXXX-XXXX-XXXX';

-- 客人說頁面關閉了、但指令沒存到：重新打開（下次複製再重新算 24 小時）
update kitchen.orders set taken_at = null where no = 'K22-XXXX-XXXX-XXXX';

-- 同一筆最多寄 6 次信（沒寄成的也算）。真的需要再寄：
update kitchen.orders set mails = 0 where no = 'K22-XXXX-XXXX-XXXX';

-- 信沒寄出去的紀錄，note 是停在哪一步（「登入 535」＝信箱或應用程式密碼不對）
select * from kitchen.log where what = 'mailfail' order by at desc limit 20;

-- 金額對不上、找不到付款單的通知
select * from kitchen.log where what in ('mismatch', 'lost') order by at desc limit 20;
```

價錢寫在 `index.ts` 最上面的 `PLANS`，網頁改不了。要改價，`index.ts`、`kitchen/js/second/story.js`、`kitchen/pickup.html` 三個地方要一起改。
