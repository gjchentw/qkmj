# 用快照核對畫面矩陣、游標位置、聽牌宣告與四圈統計

這份表由 docs/qkmj-ux/capture/check_screens.py 產生，請不要直接修改。座標寫成（列,欄），從 0 起算；ASCII 字元佔 1 欄，其他字元佔 2 欄。

快照有兩批：`riichi-`、`rounds-` 開頭的來自 0.95p5，其餘來自 0.94。動作選擇列的規格已改採 0.95 的六項排法，0.94 快照的動作列檢查另外標成「0.94 的排法」。結果欄寫「說明」的列不是檢查，是快照與規格刻意不同的地方，或是比對時要注意的事。四圈統計表格的預期內容由示範牌局的計畫 `rounds_plan.py` 算出來；所花時間每次擷取都不同，只檢查位置與格式。

共 899 項檢查，899 項相符，0 項不符；另有 13 項沒有快照、依原始碼。

## screen-matrix：原版格線與 2 欄字元規則

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | 每一列都不超過 78 欄 | 相符 |
| `play-101-deal-seat1` | (18,56) 「┼」 | 相符 |
| `play-101-deal-seat1` | (18,76) 「┤」 | 相符 |
| `account-09-registered` | 每一列都不超過 78 欄 | 相符 |

## screen-matrix：使用的字元

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-104-discard-seat2` | 畫面中出現 ─ │ ┌ ┐ └ ┘ ├ ┤ ┼ ┴ | 相符 |
| `rounds-201-stats-seat1` | 畫面中出現 ─ │ ┌ ┐ └ ┘ ├ ┤ ┼ ┴ ═ ╞ ╤ ╡ | 相符 |
| `play-101-deal-seat1` | 畫面中出現 □ ▉ ▇ ０ ５ ８ ＄ ： 【 】 | 相符 |
| `play-104-discard-seat2` | 畫面中出現 （ ） | 相符 |
| `account-09-registered` | 畫面中出現 ◇ ★ | 相符 |

## screen-matrix：純 ASCII 模式的字元對照

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 新專案的功能，原版沒有對應的畫面 | 依原始碼 |

## screen-matrix：大廳畫面框架

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-09-registered` | 欄 0 的第 0、1、2、3、4、5、6、7、8、9、10、11、12、13、14、15、16、17、18、19、20、21、23 列都是「│」 | 相符 |
| `account-09-registered` | 欄 76 的第 0、1、2、3、4、5、6、7、8、9、10、11、12、13、14、15、16、17、18、19、20、21、23 列都是「│」 | 相符 |
| `account-09-registered` | (22,0) 「├─────────────────────────────────────┤」 | 相符 |
| `account-09-registered` | (23,2) 「【對話】」 | 相符 |
| `account-09-registered` | 游標在 (23,11) | 相符 |

## screen-matrix：打牌畫面框架

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | 欄 0 的第 0、2、4、5、6、7、8、9、10、11、13、14、15、16、17、19、20、21、22、23 列都是「│」 | 相符 |
| `play-101-deal-seat1` | 欄 56 的第 0、2、4、5、6、7、8、9、10、11、13、14、15、16、17、19、20、21、22、23 列都是「│」 | 相符 |
| `play-101-deal-seat1` | 欄 76 的第 0、2、4、5、6、7、8、9、10、11、13、14、15、16、17、19、20、21、22、23 列都是「│」 | 相符 |
| `play-101-deal-seat1` | (18,0) 「├───────────────────────────┼─────────┤」 | 相符 |
| `play-101-deal-seat1` | (1,56) 「├────┼────┤」 | 相符 |
| `play-101-deal-seat1` | (3,56) 「├────┴────┤」 | 相符 |
| `play-101-deal-seat1` | (12,56) 「├─────────┤」 | 相符 |
| `play-101-deal-seat1` | (0,66) 「│」 | 相符 |
| `play-101-deal-seat1` | (2,66) 「│」 | 相符 |
| `play-101-deal-seat1` | (23,2) 「【對話】 」 | 相符 |

## screen-matrix：訊息區的位置與捲動

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-09-registered` | (0,2) 起 74 欄是空白 | 相符 |
| `account-09-registered` | (1,2) 「連往 QKMJ Server 127.0.0.1 7001」 | 相符 |
| `play-101-deal-seat1` | (19,2) 起 54 欄是空白 | 相符 |
| `play-101-deal-seat1` | (20,2) 「<小華> 大家好，請多指教」 | 相符 |
| `play-604-talk-sent-seat1` | (21,2) 「<小明> 打牌中聊天」 | 相符 |
| `play-610-stat-in-play` | (19,2) 「--------------------------------------------------」 | 相符 |
| `play-610-stat-in-play` | (22,2) 「◇金額:33200 排名:無 上線次數:1 已玩局數:4」 | 相符 |
| `lobby-27-message-wrap` | (12,2) 「<長名字先生> 1234567890123456789012345678901234567890123456789012345678901」 | 相符 |
| `lobby-27-message-wrap` | (13,2) 「23」 | 相符 |
| `session-18-leave-during-play-host` | (1,2) 「大頭 離開此桌，目前人數剩下 3 人」 | 相符 |
| `session-18-leave-during-play-host` | (2,2) 起 74 欄是空白 | 相符 |

## screen-matrix：輸入欄與提示的位置

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-01-name-prompt` | (23,11) 「請輸入你的名字：」 | 相符 |
| `account-01-name-prompt` | 游標在 (23,27) | 相符 |
| `account-03-name-typed` | (23,27) 「小明」 | 相符 |
| `account-03-name-typed` | 游標在 (23,31) | 相符 |
| `lobby-25-input-full` | (23,11) 「123456789012345678901234567890123456789012345678901234567890123」 | 相符 |
| `lobby-25-input-full` | (23,74) 起 2 欄是空白 | 相符 |
| `play-611-input-full` | (23,11) 「123456789012345678901234567890123456789012」 | 相符 |
| `play-611-input-full` | (23,54) 起 2 欄是空白 | 相符 |
| `play-122-win-seat1` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |
| `play-122-win-seat1` | 游標在 (23,34) | 相符 |

## screen-matrix：公告分頁視窗

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | fork 版伺服器把公告當一般訊息送出，不會觸發分頁；依原始碼 qkmjclient/screen.c:757–783 | 依原始碼 |

## screen-matrix：資訊欄

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (0,58) 「東風東局」 | 相符 |
| `play-101-deal-seat1` | (0,68) 「連 ０ 莊」 | 相符 |
| `play-101-deal-seat1` | (2,58) 「門風：東」 | 相符 |
| `play-101-deal-seat1` | (2,68) 「剩５８張」 | 相符 |
| `play-201-deal-seat1` | (0,58) 「東風南局」 | 相符 |
| `play-401-deal-seat1` | (0,71) 「２」 | 相符 |
| `play-101-deal-seat3` | (2,64) 「西」 | 相符 |
| — | 連莊數 10 以上寫在 (0,70)、剩餘張數不足兩位時補「０」：依原始碼 qkmjclient/screen.c:664–670、844–875 | 依原始碼 |

## screen-matrix：玩家名單

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (4,58) 「東家：小明」 | 相符 |
| `play-101-deal-seat1` | (6,58) 「南家：小華」 | 相符 |
| `play-101-deal-seat1` | (8,58) 「西家：阿土」 | 相符 |
| `play-101-deal-seat1` | (10,58) 「北家：大頭」 | 相符 |
| `play-101-deal-seat1` | (4,74) 「莊」 | 相符 |
| `play-101-deal-seat1` | (4,74) 的屬性含「反白」 | 相符 |
| `play-101-deal-seat1` | (5,62) 「＄40000」 | 相符 |
| `play-201-deal-seat1` | (6,74) 「莊」 | 相符 |
| `play-201-deal-seat1` | (6,74) 的屬性含「反白」 | 相符 |
| `play-201-deal-seat1` | (4,74) 起 2 欄是空白 | 相符 |
| `play-201-deal-seat1` | (5,62) 「＄38900」 | 相符 |

## screen-matrix：動作選擇列（0.94 的排法，規格已改採 0.95）

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 這一節是 0.94 的快照：動作列只有五項，第 i 項在欄 60+3i。規格已改採 0.95 的六項排法（下一節），所以這幾項與規格的座標差 1 欄，只用來確認 0.94 快照本身沒有變 | 說明 |
| `play-108-discard-seat4` | (13,60) 「0  1  2  3  4」 | 相符 |
| `play-108-discard-seat4` | (14,60) 「無 吃 碰 杠 胡」 | 相符 |
| `play-108-discard-seat4` | (14,60) 的屬性含「反白」 | 相符 |
| `play-108-discard-seat4` | (14,66) 的屬性含「反白」 | 相符 |
| `play-108-discard-seat4` | (14,63) 沒有「反白」 | 相符 |
| `play-108-discard-seat4` | (14,69) 沒有「反白」 | 相符 |
| `play-108-discard-seat4` | (14,72) 沒有「反白」 | 相符 |
| `play-109-pong-seat4` | (14,60) 沒有「反白」 | 相符 |
| `play-109-pong-seat4` | (14,66) 沒有「反白」 | 相符 |

## screen-matrix：動作選擇列

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-101-deal-seat1` | (13,59) 「0  1  2  3  4  5」 | 相符 |
| `riichi-101-deal-seat1` | (13,59) 「0」 | 相符 |
| `riichi-101-deal-seat1` | (13,62) 「1」 | 相符 |
| `riichi-101-deal-seat1` | (13,65) 「2」 | 相符 |
| `riichi-101-deal-seat1` | (13,68) 「3」 | 相符 |
| `riichi-101-deal-seat1` | (13,71) 「4」 | 相符 |
| `riichi-101-deal-seat1` | (13,74) 「5」 | 相符 |
| `riichi-101-deal-seat1` | (14,59) 「無」 | 相符 |
| `riichi-101-deal-seat1` | (14,62) 「吃」 | 相符 |
| `riichi-101-deal-seat1` | (14,65) 「碰」 | 相符 |
| `riichi-101-deal-seat1` | (14,68) 「槓」 | 相符 |
| `riichi-101-deal-seat1` | (14,71) 「胡」 | 相符 |
| `riichi-101-deal-seat1` | (14,74) 「聽」 | 相符 |
| — | 代號 3 的項目（欄 68–69）在 0.95p5 的畫面上是「槓」；規格沿用基線（0.94 畫面）的用字「杠」，位置相同 | 說明 |
| `riichi-101-deal-seat1` | (13,58) 起 1 欄是空白 | 相符 |
| `riichi-101-deal-seat1` | (14,58) 起 1 欄是空白 | 相符 |
| `riichi-101-deal-seat1` | (13,76) 「│」 | 相符 |
| `riichi-101-deal-seat1` | (14,76) 「│」 | 相符 |
| `riichi-101-deal-seat1` | (14,59) 沒有「反白」 | 相符 |
| `riichi-101-deal-seat1` | (14,62) 沒有「反白」 | 相符 |
| `riichi-101-deal-seat1` | (14,65) 沒有「反白」 | 相符 |
| `riichi-101-deal-seat1` | (14,68) 沒有「反白」 | 相符 |
| `riichi-101-deal-seat1` | (14,71) 沒有「反白」 | 相符 |
| `riichi-101-deal-seat1` | (14,74) 沒有「反白」 | 相符 |
| `riichi-401-check-pong` | (14,59) 的屬性含「反白」 | 相符 |
| `riichi-401-check-pong` | (14,65) 的屬性含「反白」 | 相符 |
| `riichi-401-check-pong` | (14,62) 沒有「反白」 | 相符 |
| `riichi-401-check-pong` | (14,68) 沒有「反白」 | 相符 |
| `riichi-401-check-pong` | (14,71) 沒有「反白」 | 相符 |
| `riichi-401-check-pong` | (14,74) 沒有「反白」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (14,59) 沒有「反白」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (14,65) 沒有「反白」 | 相符 |

## screen-matrix：最近出牌框

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-104-discard-seat2` | (15,58) 「┌───────┐」 | 相符 |
| `play-104-discard-seat2` | (16,58) 「│上家打（四索）│」 | 相符 |
| `play-104-discard-seat2` | (17,58) 「└───────┘」 | 相符 |
| `play-104-discard-seat2` | (16,68) 「四索」 | 相符 |
| `play-104-discard-seat2` | (16,68) 的屬性含「綠字」 | 相符 |
| `play-104-discard-seat1` | (16,60) 「玩」 | 相符 |
| `play-104-discard-seat3` | (16,60) 「對」 | 相符 |
| `play-104-discard-seat4` | (16,60) 「下」 | 相符 |
| `play-111-check-concealed-kong` | (15,58) 起 18 欄是空白 | 相符 |
| `play-111-check-concealed-kong` | (16,58) 起 18 欄是空白 | 相符 |
| `play-109-pong-seat4` | (16,58) 起 18 欄是空白 | 相符 |

## screen-matrix：吃法選擇框

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-105-eat-choice` | (15,58) 「┌───────┐」 | 相符 |
| `play-105-eat-choice` | (16,58) 「│ 234 345 456  │」 | 相符 |
| `play-105-eat-choice` | (16,61) 「234」 | 相符 |
| `play-105-eat-choice` | (16,65) 「345」 | 相符 |
| `play-105-eat-choice` | (16,69) 「456」 | 相符 |
| `play-105-eat-choice` | (17,58) 「└───────┘」 | 相符 |
| `play-107-chow-seat2` | (16,58) 起 18 欄是空白 | 相符 |

## screen-matrix：牌面的直式與橫式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (16,12) 「八」 | 相符 |
| `play-101-deal-seat1` | (17,12) 「萬」 | 相符 |
| `play-101-deal-seat1` | (16,12) 的屬性含「紅字」 | 相符 |
| `play-101-deal-seat1` | (0,14) 「▉」 | 相符 |
| `play-101-deal-seat1` | (1,14) 「▉」 | 相符 |
| `play-101-deal-seat1` | (0,14) 的屬性含「綠字」 | 相符 |
| `play-101-deal-seat1` | (2,52) 「▇▇」 | 相符 |
| `play-101-deal-seat1` | (2,52) 的屬性含「綠字」 | 相符 |
| `play-110-draw-prompt-seat1` | (16,45) 「摸」 | 相符 |
| `play-110-draw-prompt-seat1` | (17,45) 「牌」 | 相符 |
| `play-110-draw-prompt-seat1` | (16,45) 的屬性含「反白」 | 相符 |
| `play-110-draw-prompt-seat1` | (17,45) 的屬性含「反白」 | 相符 |
| `play-110-draw-prompt-seat1` | (15,52) 「六索」 | 相符 |

## screen-matrix：牌桌框

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (4,10) 「□─────────────────□」 | 相符 |
| `play-101-deal-seat1` | 欄 10 的第 5–12 列都是「│」 | 相符 |
| `play-101-deal-seat1` | 欄 46 的第 5–12 列都是「│」 | 相符 |
| `play-101-deal-seat1` | (13,10) 「□─────────────────□」 | 相符 |
| `play-101-deal-seat1` | (5,12) 起 34 欄是空白 | 相符 |

## screen-matrix：牌河

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-104-discard-seat1` | (5,12) 「四」 | 相符 |
| `play-104-discard-seat1` | (6,12) 「索」 | 相符 |
| `play-107-chow-seat1` | (5,12) 起 2 欄是空白 | 相符 |
| `play-108-discard-seat1` | (5,12) 「西」 | 相符 |
| `play-302-river-seat1` | (5,44) 「三」 | 相符 |
| `play-302-river-seat1` | (6,44) 「萬」 | 相符 |
| `play-302-river-seat1` | (7,12) 起 34 欄是空白 | 相符 |
| `play-303-river-seat1` | (7,12) 「七」 | 相符 |
| `play-303-river-seat1` | (8,12) 「索」 | 相符 |
| `play-303-river-seat1` | (9,12) 「九」 | 相符 |
| `play-303-river-seat1` | (10,12) 「萬」 | 相符 |
| — | 無色彩模式下第 2、4 排以粗體顯示：依原始碼 qkmjclient/qkmj.c:285–310；原版的變數 color 固定為 1（qkmj.c:223），無色模式實際上不會啟用 | 依原始碼 |

## screen-matrix：自己的手牌與選牌代號

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `play-101-deal-seat1` | (15,45) 「Q」 | 相符 |
| `play-101-deal-seat1` | (16,12) 「八八九九九四九一一七南北北紅白白」 | 相符 |
| `play-101-deal-seat1` | (16,44) 起 1 欄是空白 | 相符 |
| `play-101-deal-seat1` | (16,45) 「青」 | 相符 |
| `play-101-deal-seat1` | (17,45) 「發」 | 相符 |
| `play-608-pong-after-talk` | (15,16) 起 2 欄是空白 | 相符 |
| `play-608-pong-after-talk` | (15,18) 「A B C D E F G H I J K L M 」 | 相符 |
| `play-608-pong-after-talk` | (15,45) 「N」 | 相符 |
| `play-608-pong-after-talk` | (16,18) 「一二三四五六七八九北紅白白」 | 相符 |
| `play-608-pong-after-talk` | (16,45) 「青」 | 相符 |
| `play-120-second-pong-seat4` | (15,24) 「A B C D E F G H I J 」 | 相符 |
| `play-120-second-pong-seat4` | (15,45) 「K」 | 相符 |

## screen-matrix：自己的牌組

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-107-chow-seat2` | (15,10) 「┌─┐」 | 相符 |
| `play-107-chow-seat2` | (16,10) 「五四六」 | 相符 |
| `play-107-chow-seat2` | (17,10) 「索索索」 | 相符 |
| `play-109-pong-seat4` | (15,10) 「┌─┐」 | 相符 |
| `play-109-pong-seat4` | (16,10) 「西西西」 | 相符 |
| `play-113-concealed-kong-seat1` | (15,10) 「┌杠┐」 | 相符 |
| `play-113-concealed-kong-seat1` | (15,12) 的屬性含「反白」 | 相符 |
| `play-113-concealed-kong-seat1` | (16,10) 「▉九▉」 | 相符 |
| `play-113-concealed-kong-seat1` | (17,10) 「▉萬▉」 | 相符 |
| `play-115-exposed-kong-seat3` | (15,10) 「┌杠┐」 | 相符 |
| `play-115-exposed-kong-seat3` | (16,10) 「紅紅紅」 | 相符 |
| `play-117-added-kong-seat4` | (15,10) 「┌杠┐」 | 相符 |
| `play-117-added-kong-seat4` | (15,12) 的屬性含「反白」 | 相符 |
| `play-117-added-kong-seat4` | (16,10) 「西西西」 | 相符 |
| `play-120-second-pong-seat4` | (15,16) 「┌─┐」 | 相符 |
| `play-120-second-pong-seat4` | (16,16) 「五五五」 | 相符 |

## screen-matrix：對家的牌區

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (0,10) 起 4 欄是空白 | 相符 |
| `play-101-deal-seat1` | (0,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `play-101-deal-seat1` | (1,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `play-101-deal-seat1` | (0,46) 起 6 欄是空白 | 相符 |
| `play-109-pong-seat2` | (0,42) 「西西西」 | 相符 |
| `play-109-pong-seat2` | (1,42) 「風風風」 | 相符 |
| `play-109-pong-seat2` | (2,42) 「└─┘」 | 相符 |
| `play-115-exposed-kong-seat1` | (0,42) 「紅紅紅」 | 相符 |
| `play-115-exposed-kong-seat1` | (2,42) 「└杠┘」 | 相符 |
| `play-115-exposed-kong-seat1` | (2,44) 的屬性含「反白」 | 相符 |
| `play-115-exposed-kong-seat1` | (0,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `play-115-exposed-kong-seat1` | (0,40) 起 2 欄是空白 | 相符 |
| `play-113-concealed-kong-seat3` | (0,42) 「▉▉▉」 | 相符 |
| `play-113-concealed-kong-seat3` | (2,42) 「└杠┘」 | 相符 |
| `play-117-added-kong-seat2` | (2,42) 「杠─┘」 | 相符 |
| `play-120-second-pong-seat2` | (0,36) 「五五五西西西」 | 相符 |
| `play-120-second-pong-seat2` | (2,36) 「└─┘」 | 相符 |

## screen-matrix：下家的牌區

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | 欄 52 的第 2–17 列都是「▇▇」 | 相符 |
| `play-101-deal-seat1` | (0,52) 起 4 欄是空白 | 相符 |
| `play-101-deal-seat1` | (1,52) 起 4 欄是空白 | 相符 |
| `play-107-chow-seat1` | (17,52) 「五索」 | 相符 |
| `play-107-chow-seat1` | (16,52) 「四索」 | 相符 |
| `play-107-chow-seat1` | (15,52) 「六索」 | 相符 |
| `play-107-chow-seat1` | (15,50) 「┌」 | 相符 |
| `play-107-chow-seat1` | (16,50) 「│」 | 相符 |
| `play-107-chow-seat1` | (17,50) 「└」 | 相符 |
| `play-107-chow-seat1` | 欄 52 的第 2–14 列都是「▇▇」 | 相符 |
| `play-115-exposed-kong-seat2` | (16,50) 「杠」 | 相符 |
| `play-115-exposed-kong-seat2` | (16,50) 的屬性含「反白」 | 相符 |
| `play-115-exposed-kong-seat2` | (15,52) 「紅中」 | 相符 |
| `play-113-concealed-kong-seat4` | (15,52) 「▇▇」 | 相符 |
| `play-113-concealed-kong-seat4` | (16,52) 「▇▇」 | 相符 |
| `play-113-concealed-kong-seat4` | (16,50) 「杠」 | 相符 |
| `play-120-second-pong-seat3` | (12,50) 「┌五筒」 | 相符 |
| `play-120-second-pong-seat3` | (13,50) 「│五筒」 | 相符 |
| `play-120-second-pong-seat3` | (14,50) 「└五筒」 | 相符 |

## screen-matrix：上家的牌區

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | 欄 2 的第 0–15 列都是「▇▇」 | 相符 |
| `play-101-deal-seat1` | (16,2) 起 4 欄是空白 | 相符 |
| `play-101-deal-seat1` | (17,2) 起 4 欄是空白 | 相符 |
| `play-107-chow-seat3` | (0,2) 「五索┐」 | 相符 |
| `play-107-chow-seat3` | (1,2) 「四索│」 | 相符 |
| `play-107-chow-seat3` | (2,2) 「六索┘」 | 相符 |
| `play-107-chow-seat3` | 欄 2 的第 3–15 列都是「▇▇」 | 相符 |
| `play-115-exposed-kong-seat4` | (1,2) 「紅中杠」 | 相符 |
| `play-115-exposed-kong-seat4` | (1,6) 的屬性含「反白」 | 相符 |
| `play-113-concealed-kong-seat2` | (0,2) 「▇▇┐」 | 相符 |
| `play-113-concealed-kong-seat2` | (1,2) 「▇▇杠」 | 相符 |
| `play-113-concealed-kong-seat2` | (2,2) 「▇▇┘」 | 相符 |
| `play-120-second-pong-seat1` | (3,2) 「五筒┐」 | 相符 |
| `play-120-second-pong-seat1` | (4,2) 「五筒│」 | 相符 |
| `play-120-second-pong-seat1` | (5,2) 「五筒┘」 | 相符 |

## screen-matrix：其他玩家的新牌位置

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat4` | (0,52) 「▇▇」 | 相符 |
| `play-101-deal-seat2` | (17,2) 「▇▇」 | 相符 |
| `play-101-deal-seat3` | (0,11) 「▉」 | 相符 |
| `play-101-deal-seat3` | (1,11) 「▉」 | 相符 |
| `play-104-discard-seat4` | (0,52) 起 4 欄是空白 | 相符 |
| `play-104-discard-seat2` | (17,2) 起 4 欄是空白 | 相符 |
| `play-104-discard-seat3` | (0,11) 起 2 欄是空白 | 相符 |
| `play-122-win-seat1` | (0,11) 「九」 | 相符 |
| `play-122-win-seat1` | (1,11) 「索」 | 相符 |
| `play-122-win-seat1` | (0,14) 「東東四三二八七六五四三二一」 | 相符 |
| `play-122-win-seat2` | (1,2) 「九萬」 | 相符 |
| `play-122-win-seat2` | (0,2) 「▇▇」 | 相符 |
| `play-122-win-seat4` | (16,52) 「九萬」 | 相符 |
| `play-122-win-seat4` | (15,52) 「▇▇」 | 相符 |
| `play-122-win-seat3` | (0,42) 「九▉▉」 | 相符 |
| — | 原版對家的暗槓在亮牌時翻開的是最左邊那張（上一項），上家與下家翻開的是中間那張；見 qkmjclient/screen.c:231–256，規格統一為中間那張 | 依原始碼 |

## screen-matrix：花牌區

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (14,20) 「春」 | 相符 |
| `play-101-deal-seat1` | (14,20) 的屬性含「粗體」 | 相符 |
| `play-101-deal-seat1` | (3,32) 「秋」 | 相符 |
| `play-101-deal-seat1` | (9,8) 「梅」 | 相符 |
| `play-101-deal-seat1` | (12,8) 「竹」 | 相符 |
| `play-101-deal-seat1` | (11,48) 「夏」 | 相符 |
| `play-119-flower-drawn-seat1` | (14,26) 「冬」 | 相符 |
| `play-118-flower-after-kong-seat4` | (14,28) 「梅蘭」 | 相符 |
| `play-118-flower-after-kong-seat4` | (14,34) 「竹」 | 相符 |
| `play-118-flower-after-kong-seat2` | (3,26) 「蘭梅」 | 相符 |
| `play-118-flower-after-kong-seat2` | (3,22) 「竹」 | 相符 |

## screen-matrix：方位羅盤

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (20,64) 「┌西┐」 | 相符 |
| `play-101-deal-seat1` | (21,64) 「北」 | 相符 |
| `play-101-deal-seat1` | (21,68) 「南」 | 相符 |
| `play-101-deal-seat1` | (22,64) 「└東┘」 | 相符 |
| `play-101-deal-seat1` | (22,66) 的屬性含「反白」 | 相符 |
| `play-101-deal-seat1` | (20,66) 沒有「反白」 | 相符 |
| `play-202-draw-prompt-seat1` | (20,66) 的屬性含「反白」 | 相符 |
| `play-202-draw-prompt-seat1` | (22,66) 沒有「反白」 | 相符 |
| `play-202-draw-prompt-seat2` | (21,68) 的屬性含「反白」 | 相符 |
| `play-202-draw-prompt-seat4` | (21,64) 的屬性含「反白」 | 相符 |
| `play-101-deal-seat3` | (22,64) 「└西┘」 | 相符 |

## screen-matrix：思考時間

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-101-deal-seat1` | (19,64) 「 0:00」 | 相符 |
| `play-101-deal-seat1` | (21,58) 「 0:00」 | 相符 |
| `play-101-deal-seat1` | (21,71) 「0:00」 | 相符 |
| `play-101-deal-seat1` | (23,64) 「 0:00」 | 相符 |
| `play-122-win-seat3` | (19,64) 起 5 欄符合  \d:\d\d | 相符 |
| `play-122-win-seat3` | (21,71) 起 4 欄符合 \d:\d\d | 相符 |

## screen-matrix：每局開始的重畫範圍

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-201-deal-seat1` | (5,12) 起 34 欄是空白 | 相符 |
| `play-201-deal-seat1` | (15,6) 起 6 欄是空白 | 相符 |
| `play-201-deal-seat1` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `play-201-deal-seat1` | 欄 2 的第 0–15 列都是「▇▇」 | 相符 |
| `play-201-deal-seat1` | (20,2) 「<小華> 大家好，請多指教」 | 相符 |
| `play-201-deal-seat1` | (19,64) 「 0:00」 | 相符 |
| `play-201-deal-seat1` | (23,64) 「 0:00」 | 相符 |

## screen-matrix：胡牌畫面

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-122-win-seat1` | (5,12) 「阿土 胡牌」 | 相符 |
| `play-122-win-seat1` | (5,18) 的屬性含「綠字」 | 相符 |
| `play-122-win-seat1` | (5,31) 「小明 放槍」 | 相符 |
| `play-122-win-seat1` | (6,12) 「紅中       1 台」 | 相符 |
| `play-122-win-seat1` | (6,12) 的屬性含「黃字」 | 相符 |
| `play-122-win-seat1` | (7,12) 「花牌       1 台」 | 相符 |
| `play-122-win-seat1` | (11,38) 「共  2 台」 | 相符 |
| `play-122-win-seat1` | (11,38) 的屬性含「紅字」 | 相符 |
| `play-122-win-seat1` | (12,36) 「莊家  3 台」 | 相符 |
| `play-204-win-self-draw-seat1` | (5,12) 「小華 自摸」 | 相符 |
| `play-204-win-self-draw-seat1` | (5,31) 起 14 欄是空白 | 相符 |
| `play-204-win-self-draw-seat1` | (6,12) 「莊家       1 台」 | 相符 |
| `play-204-win-self-draw-seat1` | (11,12) 「三暗刻     2 台」 | 相符 |
| `play-204-win-self-draw-seat1` | (7,30) 「門清自摸   3 台」 | 相符 |
| `play-204-win-self-draw-seat1` | (11,38) 「共 10 台」 | 相符 |
| `play-204-win-self-draw-seat1` | (12,12) 起 34 欄是空白 | 相符 |
| `play-402-win-seat1` | (8,12) 「連２拉２   4 台」 | 相符 |
| `play-502-win-seat1` | (12,27) 「莊家 連３拉３ 10 台」 | 相符 |

## screen-matrix：金額統計畫面

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-123-settle-seat1` | (6,24) 「金 額 統 計」 | 相符 |
| `play-123-settle-seat1` | (6,24) 的屬性含「粗體」 | 相符 |
| `play-123-settle-seat1` | (8,12) 「東家：  40000 -    1100 =   38900」 | 相符 |
| `play-123-settle-seat1` | (9,12) 「南家：  40000 +       0 =   40000」 | 相符 |
| `play-123-settle-seat1` | (10,12) 「西家：  40000 +    1100 =   41100」 | 相符 |
| `play-123-settle-seat1` | (11,12) 「北家：  40000 +       0 =   40000」 | 相符 |
| `play-123-settle-seat1` | (5,12) 起 34 欄是空白 | 相符 |
| `play-205-settle-seat1` | (9,12) 「南家：  40000 +    7500 =   47500」 | 相符 |

## screen-matrix：海底流局畫面

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-304-exhausted-seat1` | (8,24) 「海 底 流 局」 | 相符 |
| `play-304-exhausted-seat1` | (5,12) 起 34 欄是空白 | 相符 |
| `play-304-exhausted-seat1` | (8,12) 起 12 欄是空白 | 相符 |
| `play-304-exhausted-seat1` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |

## screen-matrix：名單類回應的格式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `lobby-05-player-lurker` | /PLAYER 的四列與規格相同 | 相符 |
| `lobby-05-player-lurker` | /LURKER 的四列與規格相同 | 相符 |
| `lobby-09-who` | /WHO 桌長：桌長後 2 個空白 | 相符 |
| `session-16-table-full` | /WHO 桌長：成員後 3 個空白 | 相符 |
| `play-609-who-in-table` | 在牌桌內的 /WHO：名稱後 2 個空白 | 相符 |
| — | 名稱列的換列門檻（50、53、49 欄）：線上人數不夠多，依原始碼 qkmjserver/mjgps.c 的 list_player、list_lurker、who 與 qkmjclient/command.c:127–162 | 依原始碼 |

## screen-matrix：牌桌列表的格式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `lobby-06-table-free-lurker` | /TABLE 的五列與規格相同 | 相符 |
| `session-16-table-full` | /FREE 不列出滿 4 人的牌桌 | 相符 |
| `session-16-table-full` | 有一列是「   小明       ４」 | 相符 |

## screen-matrix：查詢結果的格式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `lobby-07-stat` | /STAT 的三列與規格相同 | 相符 |
| `lobby-08-find` | 有一列是「◇大頭 □置中」 | 相符 |
| `lobby-08-find` | 有一列是「◇小華 在 小華 桌內」 | 相符 |
| `lobby-08-find` | 有一列是「◇沒有 路人 這個人」 | 相符 |
| `lobby-08-find` | 有一列是「◇老王 不在線上」 | 相符 |
| `lobby-08-find` | 有一列符合 ◇上次連線時間: \w{3} \w{3} [ \d]\d \d\d:\d\d:\d\d \d{4} | 相符 |

## screen-matrix：說明畫面的內容

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `lobby-03-help` | /HELP 的 20 列與規格的區塊逐字相同 | 相符 |

## screen-matrix：啟動與登入後的訊息

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-09-registered` | 啟動訊息、歡迎、公告、人數、狀態與操作提示的順序與字串 | 相符 |

## client-shell：游標位置：問答

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-01-name-prompt` | 游標在 (23,27) | 相符 |
| `account-03-name-typed` | 游標在 (23,31) | 相符 |
| `account-04-new-user-confirm` | 游標在 (23,56) | 相符 |
| `account-06-password-masked` | 游標在 (23,33) | 相符 |
| `lobby-20-passwd-old` | 游標在 (23,31) | 相符 |

## client-shell：游標位置：對話（大廳畫面）

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `account-09-registered` | 游標在 (23,11) | 相符 |
| `lobby-19-input-typed` | 游標在 (23,18) | 相符 |
| `lobby-28-edit-left` | 游標在 (23,14) | 相符 |
| `lobby-29-edit-insert` | 游標在 (23,15) | 相符 |
| `lobby-30-edit-home` | 游標在 (23,11) | 相符 |
| `lobby-35-history-up` | 游標在 (23,18) | 相符 |
| `lobby-38-tab-in-lobby` | 游標在 (23,11) | 相符 |

## client-shell：游標位置：對話（打牌畫面）

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-602-talk-mode` | 游標在 (23,11) | 相符 |
| `play-603-talk-typed` | 游標在 (23,21) | 相符 |
| `play-605-check-while-talking` | 游標在 (23,19) | 相符 |
| `play-607-talk-again` | 游標在 (23,19) | 相符 |

## client-shell：游標位置：打牌模式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-102-throw-default` | 游標在 (15,45) | 相符 |
| `play-103-throw-moved` | 游標在 (15,38) | 相符 |
| `play-101-deal-seat2` | 游標在 (15,45) | 相符 |
| `play-110-draw-prompt-seat1` | 游標在 (15,45) | 相符 |
| `play-608-pong-after-talk` | 游標在 (15,45) | 相符 |
| `play-613-back-to-play` | 游標在 (15,45) | 相符 |

## client-shell：游標位置：動作選擇（0.94 的排法，規格已改採 0.95）

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 0.94 的快照：第 i 項在 (13, 60+3i)。規格是 0.95 的 (13, 59+3i)，見下一節 | 說明 |
| `play-111-check-concealed-kong` | 游標在 (13,60) | 相符 |
| `play-112-check-cursor-on-kong` | 游標在 (13,69) | 相符 |
| `play-104-discard-seat2` | 游標在 (13,60) | 相符 |
| `play-606-check-after-tab` | 游標在 (13,60) | 相符 |

## client-shell：游標位置：動作選擇

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-401-check-pong` | 游標在 (13,59) | 相符 |
| `riichi-111-check-win` | 游標在 (13,59) | 相符 |
| `riichi-112-check-cursor-on-win` | 游標在 (13,71) | 相符 |
| `riichi-203-check-self-draw` | 游標在 (13,59) | 相符 |
| `riichi-505-self-draw-prompt` | 游標在 (13,59) | 相符 |

## client-shell：游標位置：吃法選擇

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-105-eat-choice` | 游標在 (16,61) | 相符 |
| `play-106-eat-choice-moved` | 游標在 (16,69) | 相符 |

## client-shell：游標位置：按 Enter 繼續

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-122-win-seat1` | 游標在 (23,34) | 相符 |
| `play-123-settle-seat1` | 游標在 (23,34) | 相符 |
| `play-304-exhausted-seat1` | 游標在 (23,34) | 相符 |
| `lobby-21-passwd-wrong` | 游標在 (23,29) | 相符 |
| `lobby-24-passwd-changed` | 游標在 (23,22) | 相符 |

## ready-declaration：宣告聽牌的按鍵

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-102-listen-pending` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `riichi-102-listen-pending` | (16,45) 「紅」 | 相符 |
| `riichi-102-listen-pending` | 游標在 (15,45) | 相符 |
| `riichi-103-listen-cancelled` | 游標在 (15,45) | 相符 |
| `riichi-105-declared-seat2` | (5,22) 「西」 | 相符 |
| `riichi-105-declared-seat2` | (6,22) 「風」 | 相符 |
| `riichi-105-declared-seat2` | (16,68) 「西風」 | 相符 |
| — | 詢問自摸時按 5：下面三張快照是同一手牌，依序是提示出現、按 5、打出摸到的四索 | 說明 |
| `riichi-505-self-draw-prompt` | (14,59) 的屬性含「反白」 | 相符 |
| `riichi-505-self-draw-prompt` | (14,71) 的屬性含「反白」 | 相符 |
| `riichi-505-self-draw-prompt` | (14,74) 沒有「反白」 | 相符 |
| `riichi-505-self-draw-prompt` | (16,45) 「四」 | 相符 |
| `riichi-506-listen-at-self-draw` | (14,59) 沒有「反白」 | 相符 |
| `riichi-506-listen-at-self-draw` | (14,71) 沒有「反白」 | 相符 |
| `riichi-506-listen-at-self-draw` | (14,74) 的屬性含「反白」 | 相符 |
| `riichi-506-listen-at-self-draw` | 游標在 (15,45) | 相符 |
| `riichi-507-listen-after-pass-invalid` | (16,68) 「四索」 | 相符 |
| `riichi-507-listen-after-pass-invalid` | (14,74) 沒有「反白」 | 相符 |
| `riichi-507-listen-after-pass-invalid` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `riichi-507-listen-after-pass-invalid` | 畫面中沒有 ▂ | 相符 |
| — | 不在選牌出牌狀態或宣告成立之後按 5 沒有作用：依反組譯，0.95p4 process_key 的 0x3D4C、0x3D6A、0x415E–0x416B；見 docs/qkmj-rules/riichi-trace.md「宣告聽牌的時機」 | 依原始碼 |

## ready-declaration：「聽」的顯示狀態

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-101-deal-seat1` | (14,74) 沒有「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,74) 的屬性含「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,59) 沒有「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,62) 沒有「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,65) 沒有「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,68) 沒有「反白」 | 相符 |
| `riichi-102-listen-pending` | (14,71) 沒有「反白」 | 相符 |
| `riichi-103-listen-cancelled` | (14,74) 沒有「反白」 | 相符 |
| `riichi-105-declared-seat2` | (14,74) 的屬性含「反白」 | 相符 |
| `riichi-105-declared-seat3` | (14,74) 沒有「反白」 | 相符 |
| `riichi-105-declared-seat4` | (14,74) 沒有「反白」 | 相符 |
| `riichi-105-declared-seat1` | (14,74) 沒有「反白」 | 相符 |
| `riichi-111-check-win` | (14,59) 的屬性含「反白」 | 相符 |
| `riichi-111-check-win` | (14,71) 的屬性含「反白」 | 相符 |
| `riichi-111-check-win` | (14,74) 的屬性含「反白」 | 相符 |
| `riichi-502-passed` | (14,59) 沒有「反白」 | 相符 |
| `riichi-502-passed` | (14,71) 沒有「反白」 | 相符 |
| `riichi-502-passed` | (14,74) 的屬性含「反白」 | 相符 |
| `riichi-109-auto-flower-seat2` | (14,74) 的屬性含「反白」 | 相符 |

## ready-declaration：宣告無效的提示

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-104-listen-invalid-seat2` | (16,60) 「玩家打」 | 相符 |
| `riichi-104-listen-invalid-seat2` | (16,68) 「紅中」 | 相符 |
| `riichi-104-listen-invalid-seat2` | (14,74) 沒有「反白」 | 相符 |
| `riichi-104-listen-invalid-seat2` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `riichi-104-listen-invalid-seat2` | 畫面中沒有 ▂ | 相符 |
| `riichi-104-listen-invalid-seat2` | 欄 2 起 54 欄的第 19–22 列都是空白 | 相符 |
| — | 規格要求在訊息區顯示宣告無效的說明；原版沒有任何文字（上一項），規格刻意不沿用 | 說明 |
| `riichi-104-listen-invalid-seat3` | 畫面中沒有 ▎ ▄ ▊ | 相符 |
| `riichi-104-listen-invalid-seat3` | (16,60) 「上家打」 | 相符 |

## ready-declaration：立直棒

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-105-declared-seat2` | (15,12) 「▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂」 | 相符 |
| `riichi-105-declared-seat2` | (15,12) 的屬性含「黑字、紅底」 | 相符 |
| `riichi-105-declared-seat2` | (15,42) 的屬性含「黑字、紅底」 | 相符 |
| `riichi-105-declared-seat2` | (15,10) 起 2 欄是空白 | 相符 |
| `riichi-105-declared-seat2` | (15,44) 起 1 欄是空白 | 相符 |
| `riichi-105-declared-seat3` | 欄 6 的第 0–15 列都是「▎」 | 相符 |
| `riichi-105-declared-seat3` | 欄 6 的第 0–15 列屬性都含「黑字、紅底」 | 相符 |
| `riichi-105-declared-seat3` | 欄 2 的第 0–15 列都是「▆▆」 | 相符 |
| `riichi-105-declared-seat3` | 欄 6 起 2 欄的第 16、17 列都是空白 | 相符 |
| `riichi-105-declared-seat4` | (2,14) 「▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄」 | 相符 |
| `riichi-105-declared-seat4` | (2,14) 的屬性含「紅字」 | 相符 |
| `riichi-105-declared-seat4` | (2,44) 的屬性含「紅字」 | 相符 |
| `riichi-105-declared-seat4` | (2,14) 沒有「紅底」 | 相符 |
| `riichi-105-declared-seat4` | (2,12) 起 2 欄是空白 | 相符 |
| `riichi-105-declared-seat4` | (2,46) 起 6 欄是空白 | 相符 |
| `riichi-105-declared-seat4` | (1,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `riichi-105-declared-seat1` | 欄 50 的第 2–17 列都是「▊」 | 相符 |
| `riichi-105-declared-seat1` | 欄 50 的第 2–17 列屬性都含「紅字」 | 相符 |
| `riichi-105-declared-seat1` | (2,50) 沒有「紅底」 | 相符 |
| `riichi-105-declared-seat1` | 欄 52 的第 2–17 列都是「▆▆」 | 相符 |
| `riichi-105-declared-seat1` | 欄 50 起 2 欄的第 0、1 列都是空白 | 相符 |
| — | 以下是暗手 13 張（碰過一組）時的立直棒 | 說明 |
| `riichi-402-declared-after-pong-seat3` | (15,10) 「┌─┐」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (15,16) 起 2 欄是空白 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (15,18) 「▂▂▂▂▂▂▂▂▂▂▂▂▂」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (15,18) 的屬性含「黑字、紅底」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (15,44) 起 1 欄是空白 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (16,18) 「一二三四五六七八二三四北北」 | 相符 |
| `riichi-402-declared-after-pong-seat4` | (0,2) 「紅中┐」 | 相符 |
| `riichi-402-declared-after-pong-seat4` | (2,2) 「紅中┘」 | 相符 |
| `riichi-402-declared-after-pong-seat4` | 欄 6 的第 3–15 列都是「▎」 | 相符 |
| `riichi-402-declared-after-pong-seat4` | 欄 6 的第 3–15 列屬性都含「黑字、紅底」 | 相符 |
| `riichi-402-declared-after-pong-seat1` | (2,14) 「▄▄▄▄▄▄▄▄▄▄▄▄▄」 | 相符 |
| `riichi-402-declared-after-pong-seat1` | (2,38) 的屬性含「紅字」 | 相符 |
| `riichi-402-declared-after-pong-seat1` | (2,40) 起 2 欄是空白 | 相符 |
| `riichi-402-declared-after-pong-seat1` | (2,42) 「└─┘」 | 相符 |
| `riichi-402-declared-after-pong-seat2` | 欄 50 的第 2–14 列都是「▊」 | 相符 |
| `riichi-402-declared-after-pong-seat2` | 欄 50 的第 2–14 列屬性都含「紅字」 | 相符 |
| `riichi-402-declared-after-pong-seat2` | (15,50) 「┌紅中」 | 相符 |
| `riichi-402-declared-after-pong-seat2` | (16,50) 「│紅中」 | 相符 |
| `riichi-402-declared-after-pong-seat2` | (17,50) 「└紅中」 | 相符 |
| — | 立直棒一直留到本局結束：下面是胡牌畫面與金額統計畫面 | 說明 |
| `riichi-113-win-seat3` | 欄 6 的第 0–15 列都是「▎」 | 相符 |
| `riichi-114-settle-seat2` | (15,12) 「▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂」 | 相符 |

## ready-declaration：自己宣告後的手牌區

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-105-declared-seat2` | (15,45) 「A」 | 相符 |
| `riichi-105-declared-seat2` | (15,46) 起 4 欄是空白 | 相符 |
| `riichi-105-declared-seat2` | 游標在 (15,45) | 相符 |
| `riichi-105-declared-seat2` | (16,12) 「一二三四五六七八二三四九九九北北」 | 相符 |
| `riichi-105-declared-seat2` | (17,12) 「萬萬萬萬萬萬索索筒筒筒筒筒筒風風」 | 相符 |
| `riichi-105-declared-seat2` | (16,45) 起 2 欄是空白 | 相符 |
| `riichi-402-declared-after-pong-seat3` | (15,45) 「A」 | 相符 |
| `riichi-402-declared-after-pong-seat3` | 游標在 (15,45) | 相符 |
| `riichi-106-next-player-draw` | 游標在 (15,45) | 相符 |
| `riichi-110-auto-discard-seat2` | 游標在 (15,45) | 相符 |
| — | 宣告之後選牌與出牌的按鍵沒有作用：依反組譯，已宣告之後程式不再停在選牌出牌等按鍵，數字鍵在 0.95p4 process_key 的 0x3D6A 被擋掉；見 docs/qkmj-rules/riichi-trace.md「自己宣告後的手牌區」 | 依原始碼 |

## ready-declaration：宣告者畫面上其他三家的牌

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-105-declared-seat2` | 畫面中沒有 ▆ ▉ | 相符 |
| `riichi-105-declared-seat2` | (0,2) 「一萬」 | 相符 |
| `riichi-105-declared-seat2` | (0,2) 的屬性含「紅字」 | 相符 |
| `riichi-105-declared-seat2` | (15,2) 「八筒」 | 相符 |
| `riichi-105-declared-seat2` | (15,2) 的屬性含「青字」 | 相符 |
| `riichi-105-declared-seat2` | 欄 2 起 4 欄的第 16、17 列都是空白 | 相符 |
| `riichi-105-declared-seat2` | (0,14) 「八六五三二八六五三二九八六五三二」 | 相符 |
| `riichi-105-declared-seat2` | (1,14) 「筒筒筒筒筒索索索索索萬萬萬萬萬萬」 | 相符 |
| `riichi-105-declared-seat2` | (0,14) 的屬性含「青字」 | 相符 |
| `riichi-105-declared-seat2` | (0,44) 的屬性含「紅字」 | 相符 |
| `riichi-105-declared-seat2` | (2,52) 「七筒」 | 相符 |
| `riichi-105-declared-seat2` | (17,52) 「一萬」 | 相符 |
| `riichi-105-declared-seat2` | (17,52) 的屬性含「紅字」 | 相符 |
| `riichi-105-declared-seat2` | 欄 52 起 4 欄的第 0、1 列都是空白 | 相符 |
| — | 別家摸牌時，宣告者看到的是牌面 | 說明 |
| `riichi-106-next-player-draw` | (0,52) 「西風」 | 相符 |
| `riichi-106-next-player-draw` | (0,52) 的屬性含「黃字」 | 相符 |
| `riichi-107-opposite-player-draw` | (0,11) 「西」 | 相符 |
| `riichi-107-opposite-player-draw` | (1,11) 「風」 | 相符 |
| `riichi-108-previous-player-draw` | (17,2) 「紅中」 | 相符 |
| `riichi-108-previous-player-draw` | (16,2) 起 4 欄是空白 | 相符 |
| — | 暗槓：宣告之前是三張牌背，宣告成立後中間那張改成牌面，宣告之後別人新做的暗槓也一樣 | 說明 |
| `riichi-301-concealed-kong-seat2` | (0,42) 「▉▉▉」 | 相符 |
| `riichi-301-concealed-kong-seat2` | (2,42) 「└槓┘」 | 相符 |
| `riichi-302-declared-sees-concealed-kong` | (0,42) 「▉八▉」 | 相符 |
| `riichi-302-declared-sees-concealed-kong` | (1,42) 「▉筒▉」 | 相符 |
| `riichi-302-declared-sees-concealed-kong` | (2,42) 「└槓┘」 | 相符 |
| `riichi-303-concealed-kong-after-declare-seat2` | (15,50) 「┌▆▆」 | 相符 |
| `riichi-303-concealed-kong-after-declare-seat2` | (16,50) 「槓七索」 | 相符 |
| `riichi-303-concealed-kong-after-declare-seat2` | (17,50) 「└▆▆」 | 相符 |
| `riichi-303-concealed-kong-after-declare-seat1` | (0,42) 「▉▉▉」 | 相符 |
| — | 沒有宣告的玩家看到的仍是牌背，只多了宣告者的立直棒 | 說明 |
| `riichi-105-declared-seat3` | 欄 52 的第 2–17 列都是「▆▆」 | 相符 |
| `riichi-105-declared-seat3` | (0,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `riichi-105-declared-seat4` | 欄 2 的第 0–15 列都是「▆▆」 | 相符 |

## ready-declaration：自動摸打的呈現

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-110-auto-discard-seat2` | (16,45) 起 2 欄是空白 | 相符 |
| `riichi-110-auto-discard-seat2` | (17,45) 起 2 欄是空白 | 相符 |
| `riichi-110-auto-discard-seat2` | 畫面中沒有 摸 | 相符 |
| `riichi-110-auto-discard-seat2` | (5,38) 「青」 | 相符 |
| `riichi-110-auto-discard-seat2` | (6,38) 「發」 | 相符 |
| `riichi-110-auto-discard-seat2` | (16,60) 「玩家打」 | 相符 |
| `riichi-110-auto-discard-seat2` | (16,68) 「青發」 | 相符 |
| `riichi-110-auto-discard-seat2` | (2,68) 「剩４９張」 | 相符 |
| `riichi-110-auto-discard-seat3` | (5,38) 「青」 | 相符 |
| `riichi-110-auto-discard-seat3` | (16,60) 「上家打」 | 相符 |
| `riichi-110-auto-discard-seat3` | (16,45) 「摸」 | 相符 |
| — | 最近出牌框的括號在 0.95p5 的畫面上是「〔〕」，規格沿用基線（0.94 畫面）的「（）」 | 說明 |
| — | 程式代為摸打時摸到花：花牌放進花牌區，補進來的牌直接打掉 | 說明 |
| `riichi-109-auto-flower-seat2` | (14,26) 「冬」 | 相符 |
| `riichi-109-auto-flower-seat2` | (5,30) 「白」 | 相符 |
| `riichi-109-auto-flower-seat2` | (6,30) 「板」 | 相符 |
| `riichi-109-auto-flower-seat2` | (16,68) 「白板」 | 相符 |
| `riichi-109-auto-flower-seat2` | (16,45) 起 2 欄是空白 | 相符 |
| `riichi-109-auto-flower-seat2` | 游標在 (15,45) | 相符 |
| — | 不發出輪到自己的提醒（嗶聲）：快照看不出聲音，依反組譯，0.95p4 next_player 的 0x16D3；見 docs/qkmj-rules/riichi-trace.md「自動摸打的呈現」 | 依原始碼 |

## ready-declaration：已宣告者可以胡時的提示

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-111-check-win` | (14,59) 的屬性含「反白」 | 相符 |
| `riichi-111-check-win` | (14,71) 的屬性含「反白」 | 相符 |
| `riichi-111-check-win` | (14,62) 沒有「反白」 | 相符 |
| `riichi-111-check-win` | (14,65) 沒有「反白」 | 相符 |
| `riichi-111-check-win` | (14,68) 沒有「反白」 | 相符 |
| `riichi-111-check-win` | 游標在 (13,59) | 相符 |
| `riichi-111-check-win` | (16,60) 「下家打」 | 相符 |
| `riichi-111-check-win` | (16,68) 「九索」 | 相符 |
| `riichi-112-check-cursor-on-win` | 游標在 (13,71) | 相符 |
| `riichi-203-check-self-draw` | (14,59) 的屬性含「反白」 | 相符 |
| `riichi-203-check-self-draw` | (14,71) 的屬性含「反白」 | 相符 |
| `riichi-203-check-self-draw` | (16,45) 「六」 | 相符 |
| `riichi-203-check-self-draw` | (17,45) 「筒」 | 相符 |
| `riichi-203-check-self-draw` | 游標在 (13,59) | 相符 |
| — | 選「無」之後：規格要求在訊息區說明已成為相公；原版沒有任何文字（下面第二項），規格刻意不沿用 | 說明 |
| `riichi-502-passed` | 游標在 (15,45) | 相符 |
| `riichi-502-passed` | 欄 2 起 54 欄的第 19–22 列都是空白 | 相符 |
| — | 放棄之後別人再打出、或程式替他摸到他聽的九索，都不再有提示 | 說明 |
| `riichi-503-no-prompt-after-pass` | (16,60) 「對家打」 | 相符 |
| `riichi-503-no-prompt-after-pass` | (16,68) 「九索」 | 相符 |
| `riichi-503-no-prompt-after-pass` | (14,59) 沒有「反白」 | 相符 |
| `riichi-503-no-prompt-after-pass` | (14,71) 沒有「反白」 | 相符 |
| `riichi-503-no-prompt-after-pass` | 游標在 (15,45) | 相符 |
| `riichi-504-no-self-draw-after-pass-seat4` | (16,60) 「玩家打」 | 相符 |
| `riichi-504-no-self-draw-after-pass-seat4` | (16,68) 「九索」 | 相符 |
| `riichi-504-no-self-draw-after-pass-seat4` | (14,71) 沒有「反白」 | 相符 |
| `riichi-504-no-self-draw-after-pass-seat4` | (16,45) 起 2 欄是空白 | 相符 |

## ready-declaration：胡牌畫面上的立直與天聽

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-113-win-seat2` | (5,12) 「小華 胡牌」 | 相符 |
| `riichi-113-win-seat2` | (5,31) 「阿土 放槍」 | 相符 |
| `riichi-113-win-seat2` | (6,12) 「門清       1 台」 | 相符 |
| `riichi-113-win-seat2` | (7,12) 「立直       1 台」 | 相符 |
| `riichi-113-win-seat2` | (7,12) 的屬性含「黃字」 | 相符 |
| `riichi-113-win-seat2` | (8,12) 起 34 欄是空白 | 相符 |
| `riichi-113-win-seat2` | (11,38) 「共  2 台」 | 相符 |
| `riichi-113-win-seat1` | (7,12) 「立直       1 台」 | 相符 |
| — | 立直排在其他台型之後、「連Ｎ拉Ｎ」之前 | 說明 |
| `riichi-304-win-dealer-streak-seat2` | (6,12) 「莊家       1 台」 | 相符 |
| `riichi-304-win-dealer-streak-seat2` | (7,12) 「門清       1 台」 | 相符 |
| `riichi-304-win-dealer-streak-seat2` | (8,12) 「立直       1 台」 | 相符 |
| `riichi-304-win-dealer-streak-seat2` | (9,12) 「連１拉１   2 台」 | 相符 |
| `riichi-304-win-dealer-streak-seat2` | (10,12) 起 34 欄是空白 | 相符 |
| `riichi-304-win-dealer-streak-seat2` | (11,38) 「共  5 台」 | 相符 |
| — | 天聽：莊家第一手宣告後自摸，胡牌者自己的畫面 | 說明 |
| `riichi-204-win-heaven-ready-seat2` | (5,12) 「小華 自摸」 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (6,12) 「莊家       1 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (7,12) 「門清自摸   3 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (8,12) 「天聽       8 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (8,12) 的屬性含「黃字」 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (9,12) 起 34 欄是空白 | 相符 |
| `riichi-204-win-heaven-ready-seat2` | (11,38) 「共 12 台」 | 相符 |
| `riichi-205-settle-seat2` | (9,12) 「南家：   20900 +   8700 =   29600」 | 相符 |
| — | 原版的缺陷：同一手牌在其他三家的畫面上不是天聽，而是「立直 1 台」，共 5 台，四家算出的金額因此不同（下面五項）。別人的程式收到出牌時就把第一輪的標記清掉，之後才收到宣告。規格由規則引擎統一計台，不沿用 | 說明 |
| `riichi-204-win-heaven-ready-seat1` | (8,12) 「立直       1 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat3` | (8,12) 「立直       1 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat4` | (8,12) 「立直       1 台」 | 相符 |
| `riichi-204-win-heaven-ready-seat1` | (11,38) 「共  5 台」 | 相符 |
| `riichi-205-settle-seat1` | (9,12) 「南家：   20900 +   4500 =   25400」 | 相符 |
| — | 碰過牌之後宣告：有立直棒，但胡牌時不計立直 | 說明 |
| `riichi-403-win-open-hand-seat3` | (5,12) 「阿土 胡牌」 | 相符 |
| `riichi-403-win-open-hand-seat3` | (6,12) 「紅中       1 台」 | 相符 |
| `riichi-403-win-open-hand-seat3` | (7,12) 起 34 欄是空白 | 相符 |
| `riichi-403-win-open-hand-seat3` | (11,38) 「共  1 台」 | 相符 |
| `riichi-403-win-open-hand-seat3` | (15,18) 「▂▂▂▂▂▂▂▂▂▂▂▂▂」 | 相符 |

## ready-declaration：純 ASCII 與無色彩模式的立直棒

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 新專案的功能，原版沒有對應的畫面 | 依原始碼 |

## ready-declaration：每局開始清除聽牌的標示

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `riichi-201-next-hand-seat2` | (15,12) 「A B C D E F G H I J K L M N O P 」 | 相符 |
| `riichi-201-next-hand-seat2` | (15,45) 「Q」 | 相符 |
| `riichi-201-next-hand-seat2` | (14,74) 沒有「反白」 | 相符 |
| `riichi-201-next-hand-seat2` | 畫面中沒有 ▂ ▎ ▄ ▊ | 相符 |
| `riichi-201-next-hand-seat2` | 欄 2 的第 0–15 列都是「▆▆」 | 相符 |
| `riichi-201-next-hand-seat2` | 欄 52 的第 2–17 列都是「▆▆」 | 相符 |
| `riichi-201-next-hand-seat2` | (0,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |
| `riichi-201-next-hand-seat2` | (5,12) 起 34 欄是空白 | 相符 |
| `riichi-201-next-hand-seat2` | 游標在 (15,45) | 相符 |
| `riichi-201-next-hand-seat1` | 畫面中沒有 ▂ ▎ ▄ ▊ | 相符 |
| `riichi-201-next-hand-seat3` | 畫面中沒有 ▂ ▎ ▄ ▊ | 相符 |
| `riichi-201-next-hand-seat4` | 畫面中沒有 ▂ ▎ ▄ ▊ | 相符 |

## screen-matrix：四圈統計畫面

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 所花時間每次擷取都不同，只檢查位置與格式 | 說明 |
| `rounds-201-stats-seat1` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat1` | (2,43) 起 7 欄符合 \d:[0-5]\d:[0-5]\d | 相符 |
| `rounds-201-stats-seat2` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat2` | (2,43) 起 7 欄符合 \d:[0-5]\d:[0-5]\d | 相符 |
| `rounds-201-stats-seat3` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat3` | (2,43) 起 7 欄符合 \d:[0-5]\d:[0-5]\d | 相符 |
| `rounds-201-stats-seat4` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat4` | (2,43) 起 7 欄符合 \d:[0-5]\d:[0-5]\d | 相符 |
| `rounds-201-stats-seat1` | 第 2 列欄 9–42 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | (2,2) 起 7 欄是空白 | 相符 |
| `rounds-201-stats-seat1` | (2,50) 起 6 欄是空白 | 相符 |
| `rounds-201-stats-seat1` | (5,7) 「座位」 | 相符 |
| `rounds-201-stats-seat1` | (5,13) 「使用者代號」 | 相符 |
| `rounds-201-stats-seat1` | (5,25) 「輸贏金額」 | 相符 |
| `rounds-201-stats-seat1` | (5,35) 「放槍」 | 相符 |
| `rounds-201-stats-seat1` | (5,41) 「胡牌」 | 相符 |
| `rounds-201-stats-seat1` | (5,47) 「自摸」 | 相符 |
| `rounds-201-stats-seat1` | 第 5 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 欄 2 起 54 欄的第 0、1、3、15、17 列都是空白 | 相符 |
| `rounds-201-stats-seat1` | 欄 2 起 3 欄的第 4–14 列都是空白 | 相符 |
| `rounds-201-stats-seat1` | 欄 53 起 3 欄的第 4–14 列都是空白 | 相符 |
| `rounds-201-stats-seat1` | (16,2) 起 18 欄是空白 | 相符 |
| `rounds-201-stats-seat1` | (16,39) 起 17 欄是空白 | 相符 |
| `rounds-201-stats-seat1` | 右欄與按 Enter 之前的金額統計相同（第 0–17 列、欄 56–77 與 rounds-108-last-hand-settle-seat1 相同） | 相符 |
| `rounds-201-stats-seat1` | 訊息區與按 Enter 之前的金額統計相同（第 18–22 列、欄 0–55 與 rounds-108-last-hand-settle-seat1 相同） | 相符 |
| `rounds-201-stats-seat2` | 右欄與按 Enter 之前的金額統計相同（第 0–17 列、欄 56–77 與 rounds-108-last-hand-settle-seat2 相同） | 相符 |
| `rounds-201-stats-seat2` | 訊息區與按 Enter 之前的金額統計相同（第 18–22 列、欄 0–55 與 rounds-108-last-hand-settle-seat2 相同） | 相符 |
| `rounds-201-stats-seat3` | 右欄與按 Enter 之前的金額統計相同（第 0–17 列、欄 56–77 與 rounds-108-last-hand-settle-seat3 相同） | 相符 |
| `rounds-201-stats-seat3` | 訊息區與按 Enter 之前的金額統計相同（第 18–22 列、欄 0–55 與 rounds-108-last-hand-settle-seat3 相同） | 相符 |
| `rounds-201-stats-seat4` | 右欄與按 Enter 之前的金額統計相同（第 0–17 列、欄 56–77 與 rounds-108-last-hand-settle-seat4 相同） | 相符 |
| `rounds-201-stats-seat4` | 訊息區與按 Enter 之前的金額統計相同（第 18–22 列、欄 0–55 與 rounds-108-last-hand-settle-seat4 相同） | 相符 |
| `rounds-201-stats-seat1` | (23,2) 「【對話】 」 | 相符 |
| `rounds-201-stats-seat1` | (23,11) 起 43 欄是空白 | 相符 |

## screen-matrix：四圈統計畫面的框線

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-201-stats-seat1` | (4,5) 「┌──────────────────────┐」 | 相符 |
| `rounds-201-stats-seat1` | (5,5) 「│」 | 相符 |
| `rounds-201-stats-seat1` | (5,51) 「│」 | 相符 |
| `rounds-201-stats-seat1` | 第 5 列欄 7–50 沒有直線 | 相符 |
| `rounds-201-stats-seat1` | (6,5) 「╞══╤═════╤════╤══╤══╤══╡」 | 相符 |
| `rounds-201-stats-seat1` | (8,5) 「├──┼─────┼────┼──┼──┼──┤」 | 相符 |
| `rounds-201-stats-seat1` | (10,5) 「├──┼─────┼────┼──┼──┼──┤」 | 相符 |
| `rounds-201-stats-seat1` | (12,5) 「├──┼─────┼────┼──┼──┼──┤」 | 相符 |
| `rounds-201-stats-seat1` | (14,5) 「└──┴─────┴────┴──┴──┴──┘」 | 相符 |
| `rounds-201-stats-seat1` | 欄 5 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 11 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 23 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 33 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 39 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 45 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 欄 51 的第 7、9、11、13 列都是「│」 | 相符 |
| `rounds-201-stats-seat1` | 第 4 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 6 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 8 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 10 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 12 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 14 列欄 5–52 換成純 ASCII 後與規格的示意圖相同 | 相符 |

## screen-matrix：四圈統計畫面的資料列

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 預期的內容由 rounds_plan.py 依 17 局的結果算出：東家 小明 +13200、放槍 5、胡牌 1、自摸 3；南家 小華 -3500、放槍 3、胡牌 0、自摸 2；西家 阿土 -200、放槍 2、胡牌 4、自摸 1；北家 大頭 -9500、放槍 1、胡牌 6、自摸 0 | 說明 |
| `rounds-201-stats-seat1` | (7,5) 「│東家│小明      │ +13200 │  5 │  1 │  3 │」 | 相符 |
| `rounds-201-stats-seat1` | (9,5) 「│南家│小華      │  -3500 │  3 │  0 │  2 │」 | 相符 |
| `rounds-201-stats-seat1` | (11,5) 「│西家│阿土      │   -200 │  2 │  4 │  1 │」 | 相符 |
| `rounds-201-stats-seat1` | (13,5) 「│北家│大頭      │  -9500 │  1 │  6 │  0 │」 | 相符 |
| `rounds-201-stats-seat2` | (7,5) 「│東家│小明      │ +13200 │  5 │  1 │  3 │」 | 相符 |
| `rounds-201-stats-seat2` | (9,5) 「│南家│小華      │  -3500 │  3 │  0 │  2 │」 | 相符 |
| `rounds-201-stats-seat2` | (11,5) 「│西家│阿土      │   -200 │  2 │  4 │  1 │」 | 相符 |
| `rounds-201-stats-seat2` | (13,5) 「│北家│大頭      │  -9500 │  1 │  6 │  0 │」 | 相符 |
| `rounds-201-stats-seat3` | (7,5) 「│東家│小明      │ +13200 │  5 │  1 │  3 │」 | 相符 |
| `rounds-201-stats-seat3` | (9,5) 「│南家│小華      │  -3500 │  3 │  0 │  2 │」 | 相符 |
| `rounds-201-stats-seat3` | (11,5) 「│西家│阿土      │   -200 │  2 │  4 │  1 │」 | 相符 |
| `rounds-201-stats-seat3` | (13,5) 「│北家│大頭      │  -9500 │  1 │  6 │  0 │」 | 相符 |
| `rounds-201-stats-seat4` | (7,5) 「│東家│小明      │ +13200 │  5 │  1 │  3 │」 | 相符 |
| `rounds-201-stats-seat4` | (9,5) 「│南家│小華      │  -3500 │  3 │  0 │  2 │」 | 相符 |
| `rounds-201-stats-seat4` | (11,5) 「│西家│阿土      │   -200 │  2 │  4 │  1 │」 | 相符 |
| `rounds-201-stats-seat4` | (13,5) 「│北家│大頭      │  -9500 │  1 │  6 │  0 │」 | 相符 |
| `rounds-201-stats-seat1` | (7,7) 「東家」 | 相符 |
| `rounds-201-stats-seat1` | (7,13) 「小明」 | 相符 |
| `rounds-201-stats-seat1` | (7,26) 「+13200」 | 相符 |
| `rounds-201-stats-seat1` | (7,36) 「 5」 | 相符 |
| `rounds-201-stats-seat1` | (7,42) 「 1」 | 相符 |
| `rounds-201-stats-seat1` | (7,48) 「 3」 | 相符 |
| `rounds-201-stats-seat1` | 第 7 列欄 5–12 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 7 列的直線與規格的示意圖在相同的欄（5、11、23、33、39、45、51） | 相符 |
| `rounds-201-stats-seat1` | (9,7) 「南家」 | 相符 |
| `rounds-201-stats-seat1` | (9,13) 「小華」 | 相符 |
| `rounds-201-stats-seat1` | (9,26) 「 -3500」 | 相符 |
| `rounds-201-stats-seat1` | (9,36) 「 3」 | 相符 |
| `rounds-201-stats-seat1` | (9,42) 「 0」 | 相符 |
| `rounds-201-stats-seat1` | (9,48) 「 2」 | 相符 |
| `rounds-201-stats-seat1` | 第 9 列欄 5–12 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 9 列的直線與規格的示意圖在相同的欄（5、11、23、33、39、45、51） | 相符 |
| `rounds-201-stats-seat1` | (11,7) 「西家」 | 相符 |
| `rounds-201-stats-seat1` | (11,13) 「阿土」 | 相符 |
| `rounds-201-stats-seat1` | (11,26) 「  -200」 | 相符 |
| `rounds-201-stats-seat1` | (11,36) 「 2」 | 相符 |
| `rounds-201-stats-seat1` | (11,42) 「 4」 | 相符 |
| `rounds-201-stats-seat1` | (11,48) 「 1」 | 相符 |
| `rounds-201-stats-seat1` | 第 11 列欄 5–12 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 11 列的直線與規格的示意圖在相同的欄（5、11、23、33、39、45、51） | 相符 |
| `rounds-201-stats-seat1` | (13,7) 「北家」 | 相符 |
| `rounds-201-stats-seat1` | (13,13) 「大頭」 | 相符 |
| `rounds-201-stats-seat1` | (13,26) 「 -9500」 | 相符 |
| `rounds-201-stats-seat1` | (13,36) 「 1」 | 相符 |
| `rounds-201-stats-seat1` | (13,42) 「 6」 | 相符 |
| `rounds-201-stats-seat1` | (13,48) 「 0」 | 相符 |
| `rounds-201-stats-seat1` | 第 13 列欄 5–12 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-201-stats-seat1` | 第 13 列的直線與規格的示意圖在相同的欄（5、11、23、33、39、45、51） | 相符 |
| `rounds-201-stats-seat1` | 四家的輸贏金額相加為零 | 相符 |
| `rounds-301-new-hand-seat1` | (5,62) 「＄33200」 | 相符 |
| `rounds-301-new-hand-seat1` | (7,62) 「＄16500」 | 相符 |
| `rounds-301-new-hand-seat1` | (9,62) 「＄19800」 | 相符 |
| `rounds-301-new-hand-seat1` | (11,62) 「＄10500」 | 相符 |
| — | 零寫作「+0」、兩位數的次數、超過 6 欄的金額、一小時以上的時間：示範牌局沒有這些數值，依反組譯 0.95p4 show_result 的格式字串「%+6ld」「%2d」「%d:%02d:%02d」 | 依原始碼 |

## screen-matrix：四圈統計畫面的顏色

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-201-stats-seat1` | (2,9) 的屬性是「粗體、黃字」 | 相符 |
| `rounds-201-stats-seat1` | (2,42) 的屬性是「粗體、黃字」 | 相符 |
| `rounds-201-stats-seat1` | (2,43) 的屬性是「粗體」 | 相符 |
| `rounds-201-stats-seat1` | (5,7) 的屬性是「粗體、青字」 | 相符 |
| `rounds-201-stats-seat1` | (5,49) 的屬性是「粗體、青字」 | 相符 |
| `rounds-201-stats-seat1` | (7,7) 的屬性是「粗體、洋紅字」 | 相符 |
| `rounds-201-stats-seat1` | (7,13) 的屬性是「粗體、綠字」 | 相符 |
| `rounds-201-stats-seat1` | (7,31) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (7,37) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (7,43) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (7,49) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (9,7) 的屬性是「粗體、洋紅字」 | 相符 |
| `rounds-201-stats-seat1` | (9,13) 的屬性是「粗體、綠字」 | 相符 |
| `rounds-201-stats-seat1` | (9,31) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (9,37) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (9,43) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (9,49) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (11,7) 的屬性是「粗體、洋紅字」 | 相符 |
| `rounds-201-stats-seat1` | (11,13) 的屬性是「粗體、綠字」 | 相符 |
| `rounds-201-stats-seat1` | (11,31) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (11,37) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (11,43) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (11,49) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (13,7) 的屬性是「粗體、洋紅字」 | 相符 |
| `rounds-201-stats-seat1` | (13,13) 的屬性是「粗體、綠字」 | 相符 |
| `rounds-201-stats-seat1` | (13,31) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (13,37) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (13,43) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (13,49) 的屬性是「粗體、紅字」 | 相符 |
| `rounds-201-stats-seat1` | (4,5) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (5,5) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (6,5) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (6,11) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (7,5) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (7,11) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (8,23) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (14,51) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (16,20) 的屬性是「一般」 | 相符 |
| `rounds-201-stats-seat1` | (16,27) 的屬性是「一般」 | 相符 |
| — | 無色彩模式：擷取視窗固定是彩色的，沒有快照 | 依原始碼 |

## screen-matrix：四圈統計畫面的繼續提示

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-201-stats-seat1` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat2` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat3` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat4` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat1` | 第 16 列欄 20–38 換成純 ASCII 後與規格的示意圖相同 | 相符 |
| `rounds-210-confirmed-enter` | (16,22) 「開始新的牌局...」 | 相符 |
| `rounds-210-confirmed-enter` | (16,22) 的屬性是「一般」 | 相符 |
| `rounds-210-confirmed-enter` | (16,2) 起 20 欄是空白 | 相符 |
| `rounds-210-confirmed-enter` | (16,37) 起 19 欄是空白 | 相符 |
| `rounds-210-confirmed-enter` | (17,2) 起 54 欄是空白 | 相符 |
| `rounds-210-confirmed-enter` | 確認之後標題與表格不變（第 0–15 列、欄 2–55 與 rounds-201-stats-seat1 相同） | 相符 |
| `rounds-211-confirmed-space` | (16,22) 「開始新的牌局...」 | 相符 |
| — | 確認時清空的是第 16、17 列的欄 18–47：依反組譯 0.95p4 process_key 0x51CC–0x52C8，兩列各寫 30 個空白 | 依原始碼 |
| `rounds-301-new-hand-seat1` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-301-new-hand-seat2` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-301-new-hand-seat3` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-301-new-hand-seat4` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-301-new-hand-seat1` | (4,10) 「╭」 | 相符 |
| `rounds-301-new-hand-seat1` | (0,14) 「▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉▉」 | 相符 |

## client-shell：游標位置：繼續

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-203-continue-mode` | 游標在 (16,21) | 相符 |
| `rounds-203-continue-mode` | (16,20) 「[」 | 相符 |
| `rounds-203-continue-mode` | (16,22) 「]」 | 相符 |
| `rounds-204-continue-other-keys` | 游標在 (16,21) | 相符 |
| `rounds-209-talk-sent-seat2` | 游標在 (16,21) | 相符 |
| `rounds-205-back-to-talk` | 游標在 (23,11) | 相符 |

## client-shell：游標位置：對話（四圈統計畫面）

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-201-stats-seat1` | 游標在 (23,11) | 相符 |
| `rounds-201-stats-seat4` | 游標在 (23,15) | 相符 |
| `rounds-208-talk-typed` | 游標在 (23,21) | 相符 |
| `rounds-210-confirmed-enter` | 游標在 (23,11) | 相符 |

## client-shell：打牌畫面的輸入模式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| — | 四圈統計畫面出現時在對話模式；按 TAB 進入繼續模式；確認後回到對話模式；下一局開始時仍在對話模式，按 TAB 才進入打牌模式 | 說明 |
| `rounds-201-stats-seat1` | 游標在 (23,11) | 相符 |
| `rounds-201-stats-seat2` | 游標在 (23,11) | 相符 |
| `rounds-201-stats-seat3` | 游標在 (23,11) | 相符 |
| `rounds-203-continue-mode` | 游標在 (16,21) | 相符 |
| `rounds-211-confirmed-space` | 游標在 (23,11) | 相符 |
| `rounds-301-new-hand-seat1` | 游標在 (23,11) | 相符 |
| `rounds-301-new-hand-seat2` | 游標在 (23,11) | 相符 |
| `rounds-301-new-hand-seat3` | 游標在 (23,11) | 相符 |
| `rounds-301-new-hand-seat4` | 游標在 (23,11) | 相符 |
| `rounds-302-new-hand-play-mode-seat1` | 游標在 (15,45) | 相符 |
| `rounds-302-new-hand-play-mode-seat2` | 游標在 (15,45) | 相符 |

## client-shell：各模式接受的按鍵

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-204-continue-other-keys` | 繼續模式按 a、3 與四個方向鍵之後畫面不變（文字、屬性與游標都與 rounds-203-continue-mode 相同） | 相符 |
| `rounds-206-redraw` | (3,20) 起 4 欄是空白 | 相符 |
| `rounds-206-redraw` | 對話模式按 Ctrl-L 重繪之後（文字、屬性與游標都與 rounds-201-stats-seat2 相同） | 相符 |
| — | 原版在繼續模式按 Ctrl-L 沒有作用：擷取工具事先在 (3,20) 寫上「####」，按 Ctrl-L 之後記號還在。規格要求繼續模式也能重繪 | 說明 |
| `rounds-207-continue-ctrl-l` | (3,20) 「####」 | 相符 |
| `rounds-207-continue-ctrl-l` | 游標在 (16,21) | 相符 |

## client-shell：結果畫面與按 Enter 繼續

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-108-last-hand-settle-seat1` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-108-last-hand-settle-seat1` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |
| `rounds-108-last-hand-settle-seat2` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-108-last-hand-settle-seat2` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |
| `rounds-108-last-hand-settle-seat3` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-108-last-hand-settle-seat3` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |
| `rounds-108-last-hand-settle-seat4` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-108-last-hand-settle-seat4` | (23,11) 「請按 <ENTER> 繼續......」 | 相符 |
| `rounds-109-first-to-confirm-seat1` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-109-first-to-confirm-seat2` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-109-first-to-confirm-seat2` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-101-east-round-end` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-101-east-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-101-east-round-end` | (23,11) 起 43 欄是空白 | 相符 |
| `rounds-101-east-round-end` | 游標在 (23,11) | 相符 |
| `rounds-102-south-round-end` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-102-south-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-102-south-round-end` | (23,11) 起 43 欄是空白 | 相符 |
| `rounds-102-south-round-end` | 游標在 (23,11) | 相符 |
| `rounds-103-west-round-end` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-103-west-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-103-west-round-end` | (23,11) 起 43 欄是空白 | 相符 |
| `rounds-103-west-round-end` | 游標在 (23,11) | 相符 |
| `rounds-104-north-dealer-win` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-104-north-dealer-win` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-104-north-dealer-win` | (23,11) 起 43 欄是空白 | 相符 |
| `rounds-104-north-dealer-win` | 游標在 (23,11) | 相符 |
| `rounds-210-confirmed-enter` | (16,22) 「開始新的牌局...」 | 相符 |

## input-controls：繼續模式的按鍵

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-202-enter-without-tab` | 沒按 TAB 就按 Enter 之後畫面不變（文字、屬性與游標都與 rounds-201-stats-seat2 相同） | 相符 |
| `rounds-203-continue-mode` | 游標在 (16,21) | 相符 |
| `rounds-210-confirmed-enter` | (16,22) 「開始新的牌局...」 | 相符 |
| `rounds-210-confirmed-enter` | 游標在 (23,11) | 相符 |
| `rounds-211-confirmed-space` | (16,22) 「開始新的牌局...」 | 相符 |
| `rounds-211-confirmed-space` | 游標在 (23,11) | 相符 |
| `rounds-204-continue-other-keys` | 繼續模式按 a、3 與四個方向鍵之後畫面不變（文字、屬性與游標都與 rounds-203-continue-mode 相同） | 相符 |
| `rounds-208-talk-typed` | (23,11) 「打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat1` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat2` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat4` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-212-three-confirmed-seat4` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-106-typing-during-hand` | (23,11) 「打完」 | 相符 |
| `rounds-106-typing-during-hand` | 游標在 (23,15) | 相符 |
| `rounds-201-stats-seat4` | (23,11) 「打完」 | 相符 |
| `rounds-201-stats-seat4` | 游標在 (23,15) | 相符 |
| — | 情境「繼續模式按 Ctrl-L」是規格刻意與原版不同的地方：原版在繼續模式按 Ctrl-L 沒有作用，事先寫在 (3,20) 的記號「####」還在（下面兩項）；規格依「全域按鍵」要求重繪 | 說明 |
| `rounds-207-continue-ctrl-l` | (3,20) 「####」 | 相符 |
| `rounds-207-continue-ctrl-l` | 游標在 (16,21) | 相符 |

## input-controls：單一焦點的輸入模式

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-203-continue-mode` | 游標在 (16,21) | 相符 |

## input-controls：TAB 在對話與遊戲操作之間切換

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-203-continue-mode` | 游標在 (16,21) | 相符 |
| `rounds-205-back-to-talk` | 游標在 (23,11) | 相符 |
| `rounds-205-back-to-talk` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |

## hand-presentation：四圈統計

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-105-last-hand-deal-seat1` | (0,58) 「北風北局」 | 相符 |
| `rounds-105-last-hand-deal-seat1` | (0,68) 「連 １ 莊」 | 相符 |
| `rounds-105-last-hand-deal-seat1` | (10,74) 「莊」 | 相符 |
| `rounds-107-last-hand-win-seat1` | (5,12) 「阿土 自摸」 | 相符 |
| `rounds-108-last-hand-settle-seat1` | (6,24) 「金 額 統 計」 | 相符 |
| `rounds-201-stats-seat1` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat1` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat2` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat2` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat3` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat3` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-201-stats-seat4` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-201-stats-seat4` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| — | 統計畫面期間，資訊欄與莊家標記仍是剛打完的那一局（北風圈、4 號座位做莊、連一）；下一局開始才更新 | 說明 |
| `rounds-201-stats-seat1` | (0,58) 「北風北局」 | 相符 |
| `rounds-201-stats-seat1` | (0,68) 「連 １ 莊」 | 相符 |
| `rounds-201-stats-seat1` | (10,74) 「莊」 | 相符 |
| `rounds-201-stats-seat2` | (0,58) 「北風北局」 | 相符 |
| `rounds-201-stats-seat2` | (0,68) 「連 １ 莊」 | 相符 |
| `rounds-201-stats-seat2` | (10,74) 「莊」 | 相符 |
| `rounds-201-stats-seat3` | (0,58) 「北風北局」 | 相符 |
| `rounds-201-stats-seat3` | (0,68) 「連 １ 莊」 | 相符 |
| `rounds-201-stats-seat3` | (10,74) 「莊」 | 相符 |
| `rounds-201-stats-seat4` | (0,58) 「北風北局」 | 相符 |
| `rounds-201-stats-seat4` | (0,68) 「連 １ 莊」 | 相符 |
| `rounds-201-stats-seat4` | (10,74) 「莊」 | 相符 |
| `rounds-101-east-round-end` | (0,58) 「東風北局」 | 相符 |
| `rounds-102-south-round-end` | (0,58) 「南風北局」 | 相符 |
| `rounds-103-west-round-end` | (0,58) 「西風北局」 | 相符 |
| `rounds-104-north-dealer-win` | (0,58) 「北風北局」 | 相符 |
| `rounds-104-north-dealer-win` | (11,12) 「北家：   14500 +    900 =   15400」 | 相符 |
| `rounds-101-east-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-102-south-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-103-west-round-end` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-104-north-dealer-win` | 畫面中沒有「統計資料」 | 相符 |
| `rounds-209-talk-sent-seat1` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat1` | 有人說話之後統計畫面不變（第 0–17 列、欄 2–55 與 rounds-201-stats-seat1 相同） | 相符 |
| `rounds-209-talk-sent-seat2` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat2` | 有人說話之後統計畫面不變（第 0–17 列、欄 2–55 與 rounds-201-stats-seat1 相同） | 相符 |
| `rounds-209-talk-sent-seat4` | (20,2) 「<大頭> 打完一將了」 | 相符 |
| `rounds-209-talk-sent-seat4` | 有人說話之後統計畫面不變（第 0–17 列、欄 2–55 與 rounds-201-stats-seat1 相同） | 相符 |
| `rounds-206-redraw` | 按 Ctrl-L 重繪之後四圈統計畫面完整重現（文字、屬性與游標都與 rounds-201-stats-seat2 相同） | 相符 |
| `rounds-301-new-hand-seat1` | (0,58) 「東風東局」 | 相符 |
| `rounds-301-new-hand-seat1` | (0,68) 「連 ０ 莊」 | 相符 |
| `rounds-301-new-hand-seat1` | (4,74) 「莊」 | 相符 |
| `rounds-301-new-hand-seat1` | (4,58) 「東家：小明」 | 相符 |
| `rounds-301-new-hand-seat1` | (6,58) 「南家：小華」 | 相符 |
| `rounds-301-new-hand-seat1` | (8,58) 「西家：阿土」 | 相符 |
| `rounds-301-new-hand-seat1` | (10,58) 「北家：大頭」 | 相符 |
| `rounds-301-new-hand-seat2` | (0,58) 「東風東局」 | 相符 |
| `rounds-301-new-hand-seat2` | (0,68) 「連 ０ 莊」 | 相符 |
| `rounds-301-new-hand-seat2` | (4,74) 「莊」 | 相符 |
| `rounds-301-new-hand-seat2` | (4,58) 「東家：小明」 | 相符 |
| `rounds-301-new-hand-seat2` | (6,58) 「南家：小華」 | 相符 |
| `rounds-301-new-hand-seat2` | (8,58) 「西家：阿土」 | 相符 |
| `rounds-301-new-hand-seat2` | (10,58) 「北家：大頭」 | 相符 |
| `rounds-301-new-hand-seat3` | (0,58) 「東風東局」 | 相符 |
| `rounds-301-new-hand-seat3` | (0,68) 「連 ０ 莊」 | 相符 |
| `rounds-301-new-hand-seat3` | (4,74) 「莊」 | 相符 |
| `rounds-301-new-hand-seat3` | (4,58) 「東家：小明」 | 相符 |
| `rounds-301-new-hand-seat3` | (6,58) 「南家：小華」 | 相符 |
| `rounds-301-new-hand-seat3` | (8,58) 「西家：阿土」 | 相符 |
| `rounds-301-new-hand-seat3` | (10,58) 「北家：大頭」 | 相符 |
| `rounds-301-new-hand-seat4` | (0,58) 「東風東局」 | 相符 |
| `rounds-301-new-hand-seat4` | (0,68) 「連 ０ 莊」 | 相符 |
| `rounds-301-new-hand-seat4` | (4,74) 「莊」 | 相符 |
| `rounds-301-new-hand-seat4` | (4,58) 「東家：小明」 | 相符 |
| `rounds-301-new-hand-seat4` | (6,58) 「南家：小華」 | 相符 |
| `rounds-301-new-hand-seat4` | (8,58) 「西家：阿土」 | 相符 |
| `rounds-301-new-hand-seat4` | (10,58) 「北家：大頭」 | 相符 |

## hand-presentation：局間節奏

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `rounds-212-three-confirmed-seat1` | (16,22) 「開始新的牌局...」 | 相符 |
| `rounds-212-three-confirmed-seat3` | (16,22) 「開始新的牌局...」 | 相符 |
| `rounds-212-three-confirmed-seat4` | (16,20) 「[ ] <- 在此按鍵繼續」 | 相符 |
| `rounds-212-three-confirmed-seat1` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-212-three-confirmed-seat1` | (0,58) 「北風北局」 | 相符 |
| `rounds-212-three-confirmed-seat3` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-212-three-confirmed-seat3` | (0,58) 「北風北局」 | 相符 |
| `rounds-212-three-confirmed-seat4` | (2,9) 「以下是這四圈的統計資料,所花時間為 」 | 相符 |
| `rounds-212-three-confirmed-seat4` | (0,58) 「北風北局」 | 相符 |
