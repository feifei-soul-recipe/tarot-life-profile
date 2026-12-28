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
python tools/walk.py 結果.png                                      # 撐傘的人走一圈，腿有沒有從大衣穿出來（改了大衣、腿、走法之後跑一次）
python tools/handwalk.py ../kitchen/assets/m/man.json hand.npz     # 撐傘的人走一圈，垂著的手有沒有插進大衣
node tools/env.js env && python tools/env.py env ../kitchen/assets/t/lane_env.webp          # 金屬和水面映出來的四周
python tools/grit.py out && cp out/grit.jpg ../kitchen/assets/t/lane_grit.jpg                 # 地上的小石子、砂粒、氣孔
```

撐傘的人從 `man.py` 重做的話，後面還要照順序補三步（每一步都從沒補過的檔案開始，不要重複跑）：

```
python hairfix.py man.json 1.json                                    # 頭髮
python handfix.py 1.json man_a.webp 2.json hand.npz                  # 手、袖口
python coatfix.py man_a.webp 新的_a.webp man_n.jpg 新的_n.jpg hand.npz  # 貼圖
```

`tools/` 裡的 `.js` 會開 `http://localhost:8000/kitchen/lane.html`，要先在專案根目錄開一個小伺服器。

## 哪支做什麼

| 腳本 | 做出來的檔 | 裡面有什麼 |
|---|---|---|
| `man.py` `coat7.py` `legs.py` `head.py` `body.py` | man | 撐傘的人：大衣是布料模擬，圍巾、頭髮、手、長褲、靴子 |
| `hairfix.py` | man | 只換撐傘的人的頭髮，其他部分原樣不動，十幾秒就好 |
| `handpose.py` `handfix.py` | man | 只改撐傘的人的形狀：垂著的手擺成放鬆的樣子、手臂往外開兩度、袖口的內裡收好 |
| `coatfix.py` | man | 只補撐傘的人的貼圖：烤進去的黑手印、背後開衩的陰影、袖口、鞋底的紋路、兩隻手的皮膚和指甲 |
| `inset.py` `speck.py` `texfix.py` | man | 大衣接縫的細色線：貼圖座標往內縮、掃描還看得到的點、把那幾格換成旁邊的顏色 |
| `scarffix.py` | man | 大衣從圍巾底下穿出來的地方往裡收 |
| `umb.py` `drops.py` | umbrella | 透明的傘和傘布上的水珠 |
| `catg.py` | cat | 貓。毛是一層一層疊的 |
| `phone.py` | phone | 公用電話和罩子 |
| `vend.py` | vend | 販賣機、塑膠椅、玻璃罐 |
| `can.py` | can | 販賣機掉出來的那一罐。瓶身的圖和水珠是網頁畫的（`kitchen/js/lane/signs.js` 的 `tex.can`） |
| `smooth_rough.py` | | 粗糙度那一層的壓縮格子抹順，鐵板加一點髮絲紋（販賣機用過） |
| `shop.py` `rice.py` | shop、rice | 米行門口和門面 |
| `facade.py` `gap.py` | facade、gap、win、gas | 對面牆上的東西、鐵窗、瓦斯桶、空巷那一節 |
| `ours.py` `door.py` `front.py` | ours、door22、front | 我們這一側、22 號門口（第二夜也用） |
| `leafs.py` `leafkit.py` | plants | 葉子 |
| `bike.py` | bike | 腳踏車 |
| `high.py` | high | 樓上的窗、水塔、路燈、天線 |
| `books.py` | shopf、shopr | 書店的門面和裡面。裡面的光先算好在貼圖裡 |
| `kit.py` `kit2.py` `mats.py` `trim.py` `merge.py` `rd.py` | | 共用的工具和材質 |

## 規矩

- 單位是公尺。工作檯的高度是 y = 0，巷子的地面是 −1.02，我們這面牆 z = −1.905，對面牆 z = −7.9。
- 字不要烘進貼圖：巷子的字有一輪會左右顛倒，都由網頁自己畫。
- 同一個面不要疊兩層，遠看會閃。至少隔 2 毫米。
- 三個塑膠籃一個面都不拿掉，從哪個洞看進去都要是滿的。
- 模型檔有兩種格式，網站都讀得懂：`v: 2` 是壓過的，沒有 `v` 的是還沒壓的。第一夜和第二夜的模型檔還沒壓，之後想讓那兩頁也載得快一點，跑一次 `pack.py` 就好。
