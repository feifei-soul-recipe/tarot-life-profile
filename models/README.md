# 巷子裡的東西怎麼做的

`kitchen/assets/m/*.json` 是網站讀的模型檔，`kitchen/assets/t/` 是貼圖。配方巷裡細的東西都是用這裡的 Python 腳本做出來的：先在 Blender 裡用程式建高精度的形狀，把凹凸、顏色、縫裡的灰、縫隙的暗都烘進貼圖，再輸出成很輕的模型檔。沒有用別人的現成模型。

網站本身不需要這個資料夾，只有想改這些東西的長相時才用得到。

## 需要什麼

- Python 3.11、`pip install bpy==4.5.* numpy scipy opencv-python pillow`（bpy 就是 Blender）
- 找看不到的面、算接觸陰影另外要 `trimesh embreex`
- 變輕那一步要 Node 和 `npm install meshoptimizer`（MIT 授權，只在做檔案的時候用，沒有放進網站）
- 人的身體底稿用 MakeHuman 的基本網格，CC0 授權。`git clone` 他們的專案，把 `MAKEHUMAN` 指到裡面的 `makehuman/data`

## 從頭到尾

每支腳本都有兩種用法：`look` 算一張預覽圖，`bake` 烘焙並輸出。結果放在這裡的 `out/m`（模型）和 `out/t`（貼圖），沒有收進專案。

```
python vend.py bake 1024 768                                     # 1. 做東西：顏色 1024、凹凸 768
node tools/dump.js geo still                                     # 2. 把不會動的東西抓下來當遮擋
python tools/vis.py geo out/m vis main 0/1                       # 3. 走到哪都看不到的面，記下來（空巷的東西用 gap）
MESHOPT=路徑/x.js node thin.mjs out/m vis thin vend              # 4. 拿掉那些面，另外做一份遠看用的
python pack.py thin ../kitchen/assets/m vend                     # 5. 壓縮，放進網站
```

貼圖從 `out/t` 複製到 `kitchen/assets/t`。東西的位置或形狀改了很多，再跑這兩樣：

```
node tools/dump.js geo && python tools/touch.py geo ../kitchen/assets/t/lane_touch.webp     # 接觸陰影
node tools/env.js env && python tools/env.py env ../kitchen/assets/t/lane_env.webp          # 金屬和水面映出來的四周
python tools/grit.py out && cp out/grit.jpg ../kitchen/assets/t/lane_grit.jpg                 # 地上的小石子、砂粒、氣孔
```

有三個檔案，重烤以後還要多一步。都只搬動或調色，不改形狀：

```
python warmshelf.py vend.json 新的.json                                                          # 販賣機下排是溫的，那一格的光調暖
python boxsplit.py front.json 新的.json front scallion -1.25,-0.99,-2.45 -.60,-.69,-2.04         # 22 號門口的蔥盆拆成一組，才能整盆抬起來
python leafsplit.py plants.json 新的.json                                                        # 葉子拆成左右兩半，才能往兩邊撥開
```

撐傘的人現在穿的大衣在 `coat/`，是照真的做衣服的步驟來的：打紙樣、車起來、讓布自己垂。從頭做一次：`bash coat/make.sh 工作資料夾`，兩三分鐘，要準備什麼寫在檔案開頭。

| 想改什麼 | 改哪裡 |
| --- | --- |
| 袖長、衣長、開衩、領口 | `coat/draft.py`。兩隻袖子長度不一樣（`CUFFS`），一隻手垂著、一隻手彎著，袖口才會都停在手腕 |
| 布多硬、垂多久、風多大 | `coat/make.sh` 裡 `wearit.py` 那一行：`B` 是硬度，`wind` 是迎面的風 |
| 腰以下垂幾道波、多深 | `coat/dress.py` 的 `FLUTE`，一組是一道：從正面算幾度、往下偏多少、下襬多深（公釐）、多寬、從多高開始 |
| 領子、後腰帶、口袋蓋、袖口、扣子、布邊的厚度 | `coat/trim_.py` |
| 接縫、車線、顏色、縫隙的暗 | `coat/bake.py` |
| 手腕伸進袖子多深、袖口裡面往裡折的那一圈 | `coat/export.py` 的 `wrist()`、`deep` |
| 兩層布疊在一起的地方（前襟、開衩、口袋蓋底下）怎麼收，走路時才不會互相穿過去 | `coat/under.py`；檢查用 `coat/layers.py` |
| 皺褶明暗的份量 | `coat/dress.py` 的 `form()` 先加強，`coat/export.py` 的 `calm()` 再收回一些 |
| 手腕的深淺、人的貼圖空出來的地方塗平 | `coat/tidy.py`（從換大衣之前的 `man_a.webp`、`man_n.jpg` 做，不要拿做好的再做一次） |
| 人字紋、毛邊那圈亮、光照進皺褶多少 | `kitchen/js/second/outside.js` 裡 `#ifdef COAT` 的那幾段 |

一片布看起來會像塑膠、像一整片，通常是少了這五樣：
- 主要的燈要從側面來。從正前方照，再深的皺褶都看不見。巷子的路燈都在人的正前方或正後方，所以照大衣的時候每一盞都往旁邊轉 34 度，另一邊讓店裡的暖光補上。
- 路燈要一盞一盞分開算（`outside.js` 的 `lamps()`）。前後兩盞平均成一個方向，會變成正上方打下來的光，布只要稍微朝下就全黑，遠看像髒掉。
- 遠看用的模型也要檢查。三角形大，走路時裡面那層布最容易從外層戳出來，四公尺外的手機畫面看得到。
- 皺褶裡要暗，而且要分方向。每一點記著從哪一邊看得到外面（頂點顏色 `aC`），被擋住的那一邊，燈就照不進去。
- 明暗的交界要軟，最暗的地方要帶一點布自己的顏色，不是黑的。
- 沒有反光，只有邊緣一圈細細的毛。
- 近看有布紋，遠看看不見。布紋跟著紙樣走，不是貼一張重複的圖。

以前那件大衣（帽子、手、圍巾現在還是從這一版接過去的）要先算一次底稿 `c7.npz`（放在這個資料夾，沒有收進專案。`man.py`、`handfix.py` 和下面換帽子的工具都要用）：`python coat7.py 1 76 c7`。

從 `man.py` 重做的話，後面還要照順序補三步（每一步都從沒補過的檔案開始，不要重複跑）：

```
python hairfix.py man.json 1.json                                    # 頭髮
python handfix.py 1.json man_a.webp 2.json hand.npz                  # 手、袖口
python coatfix.py man_a.webp 新的_a.webp man_n.jpg 新的_n.jpg hand.npz  # 貼圖
```

### 換帽子、大衣的顏色、手上的菜

頭上的東西、大衣的顏色、手上那袋菜，都是後來才加上去的，可以單獨換。**每次都從戴帽子之前的那一份開始**，不要接著現在的做：

```
git show 4facf66:kitchen/assets/m/man.json > 原本.json
git show 4facf66:kitchen/assets/t/man_a.webp > 原本_a.webp
export MESHOPT=路徑/x.js
python wear.py 原本.json man.json wool crook.json                          # 樣式：wool 毛線帽（現在的）、bucket 漁夫帽、bun 頭髮紮起來、scooter 安全帽
python bag.py bag.json crook.json                                          # 紅白塑膠袋和一把蔥
python bagtex.py 輸出資料夾                                                  # 塑膠袋的貼圖 bag_a.webp、bag_n.jpg
python coatdye.py 原本.json 原本_a.webp 染好_a.webp '#b58c60' '#70492f'    # 大衣、領子的顏色
python level.py man.json 染好_a.webp man_a.webp                             # 貼圖每一小塊的深淺對齊，腋下和圍巾底下壓暗
```

- 做好的 `man.json`、`bag.json` 放進 `kitchen/assets/m`，貼圖放進 `kitchen/assets/t`。漁夫帽另外要 `python cord.py 輸出資料夾` 的燈芯絨貼圖。
- 毛線帽和漁夫帽底下的頭髮塞在耳朵後面，臉頰、耳朵、眼睛都看得見，才不會像頭髮蓋住臉。從哪裡開始有頭髮、耳朵前面留幾撮碎髮，是 `wear.py` 的 `FRONT` 和 `WISPS`；瀏海往哪邊撥在 `hats.py` 的 `locks`；髮色是 `wear.py` 裡染頭髮的那個色碼。
- 手指勾著提把的位置是 `crook.json` 四個點的平均，跟 `street.js` 的 `GRIP`、`walk/coat.py` 的 `GRIP` 要一樣。
- 沒有 `bag.json` 的話，手就照空手的樣子擺。
- 換了樣子，尋人啟事上的照片也要重拍：`tools/photos.js 照片資料夾 him`，再重印 `ink2`（看下面「有字的東西」）。

## 走路

人怎麼走，是 `kitchen/js/lane/gait.js` 即時算的，沒有動作檔。腳踩下去就釘在地上，身體從腳上面過去，膝蓋和腳踝再從腳的位置往回算。`walk/` 裡是檢查和調整它的工具，讀的就是網站上那一份：

```
cd walk
node check.mjs                                   # 走得順不順：腳有沒有滑、身體有沒有抖。各種速度、起步、停下、轉身、繞圈
node tune.mjs                                    # 髖、膝、踝跟真人的步態差幾度。tune.mjs tune 45 1 會自己試四十五秒，找更接近的數字
node curve.mjs 1.3                               # 用這個速度走一圈，角度一格一格印出來
node poses.mjs poses.json && python coat.py poses.json ../../kitchen/assets/m/man.json 結果.png ../../kitchen/assets/m/bag.json     # 腿有沒有從大衣穿出來，手和袋子有沒有插進大衣
```

最後兩個快得不像走路的（滑行、橫著走）只有自己的倒影會用到，`check.mjs` 對它們比較寬。改了大衣、腿、`gait.js` 或 `street.js` 裡的 `VS_MAN`，最後一行要重跑一次。

`tools/` 裡的 `.js` 會開 `http://localhost:8000/kitchen/lane.html`，要先在專案根目錄開一個小伺服器。

改完任何東西，最後都用 `tools/looks.js` 把巷子裡每一樣東西和兩圈街景拍下來，跟上一版比（`python tools/looks.py 舊 新 拼圖.jpg`，差最多的排最前面）。沒有要改的東西應該差 0；流程的測試看不出「販賣機的燈不亮了」這種事，這個看得出來。

## 有字的東西

門牌、電話、尋人啟事、包裹單、布告欄、招牌、春聯、報紙、手冊這些，都是照真的印刷品做的：門牌是壓出來的鐵牌再烤漆，尋人啟事是影印的紙，包裹單是複寫的，門上的便條是用筆寫的。每一樣都有顏色、高低、粗糙，舊的地方會掉漆、起毛邊、沾水。

**要改字，改 `words.js`**，再重印一次：

```
export FONTS=字型資料夾 PHOTOS=照片資料夾
python signs.py look lost,parcel out                             # 先看幾樣（名字在 words.js 和 signs.py）
python signs.py bake out 2                                       # 重印第幾張大圖，不寫就四張都印
python signs.py single out                                       # 自己一張圖的：販賣機的面板、手冊、門上的便條、22 號門牌
python signs.py map out                                          # 每一樣在圖上的哪裡，寫進 kitchen/js/lane/inkmap.js
cp out/*.webp out/*.jpg ../kitchen/assets/t/
```

- 四張大圖：`ink0` 是 22 號門牌的正面和背面；`ink1` 是書店的燈箱招牌、簡介、三扇門的說明；`ink2` 是電話、尋人啟事、包裹單、椅子上的紙條、報紙；`ink3` 是米行招牌、米袋、海報、鐵捲門、21 號門牌、電表、磅秤、春聯。每一樣貼在哪裡、多大，在 `kitchen/js/lane/ink.js`。
- 照片用 `tools/photos.js` 在巷子裡拍：`node tools/photos.js photos`。撐傘的人或貓換了樣子，就重拍再重印 `ink2`。
- 「迷惘」那一圈字會左右顛倒，是網頁畫的時候翻的，圖不用另外做。
- 字型沒有收進專案，只有印好的圖。從 npm 下載，解開放在 `FONTS` 裡（資料夾名字看 `ink.py` 的 `SRC`）：

| 用在哪裡 | 字型 | 授權 |
|---|---|---|
| 手寫的字：包裹單、門上的便條、紙條 | 辰宇落雁體 `@fontpkg/chenyuluoyan` | SIL OFL 1.1 |
| 尋人啟事、報紙的報頭、米行的小字、印章 | 文鼎中楷，Ubuntu 的套件 `fonts-arphic-ukai` | Arphic Public License |
| 門牌、電話、販賣機 | 昭源環方 `@fontsource/chiron-goround-tc` | SIL OFL 1.1 |
| 電表、磅秤 | 滑油字 `@fontsource/wdxl-lubrifont-tc` | SIL OFL 1.1 |
| 海報、鐵捲門 | 霞鶩漫黑 `@fontsource/lxgw-marker-gothic` | SIL OFL 1.1 |
| 春聯、米行招牌、米袋 | Yuji Boku `@fontsource/yuji-boku` | SIL OFL 1.1 |
| 三扇門的說明、簡介 | 芫荽 `@fontsource/iansui` | SIL OFL 1.1 |
| 手冊、書店招牌、表格、內文 | 思源宋體、思源黑體 `@fontsource/noto-serif-tc`、`noto-sans-tc` | SIL OFL 1.1 |
| 電話的本機號碼 | Special Elite `@fontsource/special-elite` | Apache 2.0 |
| 電話的時間 | DSEG7 `dseg` | SIL OFL 1.1 |

文鼎中楷是四套字包在一起，取出臺灣的那一套：

```
apt-get download fonts-arphic-ukai && dpkg-deb -x fonts-arphic-ukai_*.deb ukai
python -c "from fontTools.ttLib import TTCollection as C; C('ukai/usr/share/fonts/truetype/arphic/ukai.ttc').fonts[2].save('字型資料夾/xukai/package/ukai-tw-400-normal.ttf')"
```

這套字的「啟」是舊寫法「啓」，`ink.py` 會用同一套字的零件拼成現在通行的樣子。

## 哪支做什麼

| 腳本 | 做出來的檔 | 裡面有什麼 |
|---|---|---|
| `man.py` `coat7.py` `legs.py` `head.py` `body.py` | man | 撐傘的人：大衣是布料模擬，圍巾、頭髮、手、長褲、靴子 |
| `hairfix.py` | man | 只換撐傘的人的頭髮，其他部分原樣不動，十幾秒就好 |
| `handpose.py` `handfix.py` | man | 只改撐傘的人的形狀：垂著的手擺成放鬆的樣子、手臂往外開兩度、袖口的內裡收好 |
| `coatfix.py` | man | 只補撐傘的人的貼圖：烤進去的黑手印、背後開衩的陰影、袖口、鞋底的紋路、兩隻手的皮膚和指甲 |
| `inset.py` `speck.py` `texfix.py` | man | 大衣接縫的細色線：貼圖座標往內縮、掃描還看得到的點、把那幾格換成旁邊的顏色 |
| `scarffix.py` | man | 大衣從圍巾底下穿出來的地方往裡收 |
| `hats.py` `wear.py` | man | 撐傘的人頭上的東西：毛線帽、漁夫帽、安全帽、紮起來的頭髮，低頭看路的臉，圍巾蓋到鼻子 |
| `carry.py` `bag.py` `bagtex.py` | man、bag | 左手勾著提把、紅白塑膠袋和一把蔥 |
| `coat/` | coat、man | 撐傘的人現在穿的大衣，做法看上面「從頭做一次」。`man.json` 只剩兩隻手（手腕往袖子裡接長），圍巾換成貼著新大衣的位置 |
| `coatdye.py` `level.py` | man_a | 大衣和領子換顏色，手、長褲、靴子不變；再把貼圖一塊一塊的深淺接平 |
| `cord.py` | cord | 漁夫帽的燈芯絨（現在沒有用到） |
| `umb.py` `drops.py` | umbrella | 透明的傘和傘布上的水珠 |
| `catg.py` | cat | 貓。毛是一層一層疊的 |
| `phone.py` | phone | 公用電話和罩子 |
| `handset.py` | handset | 電話的話筒，單獨一個檔（會被拿起來，也常常湊近看）。`phone.py` 做好以後跑一次 `handset.py split`，把跟電話一起做的舊話筒拿掉，掛鉤套上橡膠套 |
| `vend.py` | vend | 販賣機、塑膠椅、玻璃罐 |
| `can.py` | can | 販賣機掉出來的那一罐。罐身的圖和水珠是網頁畫的（`kitchen/js/lane/signs.js` 的 `tex.can`） |
| `smooth_rough.py` | | 粗糙度那一層的壓縮格子抹順，鐵板加一點髮絲紋（販賣機用過） |
| `shop.py` `rice.py` | shop、rice | 米行門口和門面 |
| `facade.py` `gap.py` | facade、gap、win、gas | 對面牆上的東西、鐵窗、瓦斯桶、空巷那一節 |
| `ours.py` `door.py` `front.py` | ours、door22、front | 我們這一側、22 號門口（第二夜也用） |
| `leafs.py` `leafkit.py` | plants | 葉子 |
| `boxsplit.py` `leafsplit.py` | front、plants | 把要自己動的部分從同一組模型裡拆出來 |
| `warmshelf.py` | vend | 販賣機下排的暖光 |
| `bike.py` | bike | 腳踏車 |
| `high.py` | high | 樓上的窗、水塔、路燈、天線 |
| `rooms.py` | rooms | 亮著的窗裡面的房間：廚房、客廳、書房、開著電視的房間、番茄後面的飯桌。牆上真的有洞，光先算好在貼圖裡，透明度記的是有多亮（燈才會亮過頭）。`bake` 後面是貼圖大小和取樣數：`rooms.py bake 2048 48` |
| `books.py` | shopf、shopr | 書店的門面和裡面。裡面的光先算好在貼圖裡 |
| `signs.py` `ink.py` `words.js` | ink0–ink3、vendface、book、slip0、slip1、plate22 | 所有有字的東西 |
| `kit.py` `kit2.py` `mats.py` `trim.py` `merge.py` `rd.py` | | 共用的工具和材質 |

## 規矩

- 單位是公尺。工作檯的高度是 y = 0，巷子的地面是 −1.02，我們這面牆 z = −1.905，對面牆 z = −7.9。
- 字不要烘進模型的貼圖：巷子的字有一輪會左右顛倒。要印在 `ink` 那幾張上，網頁才翻得過來。
- 同一個面不要疊兩層，遠看會閃。至少隔 2 毫米。
- 三個塑膠籃一個面都不拿掉，從哪個洞看進去都要是滿的。
- 模型檔有兩種格式，網站都讀得懂：`v: 2` 是壓過的，沒有 `v` 的是還沒壓的。第一夜和第二夜的模型檔還沒壓，之後想讓那兩頁也載得快一點，跑一次 `pack.py` 就好。
