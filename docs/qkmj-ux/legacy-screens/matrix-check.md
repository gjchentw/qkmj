# 用快照核對畫面矩陣與游標位置

這份表由 docs/qkmj-ux/capture/check_screens.py 產生，請不要直接修改。座標寫成（列,欄），從 0 起算；ASCII 字元佔 1 欄，其他字元佔 2 欄。

共 327 項檢查，327 項相符，0 項不符；另有 6 項沒有快照、依原始碼。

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

## screen-matrix：動作選擇列

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-108-discard-seat4` | (13,60) 「0  1  2  3  4」 | 相符 |
| `play-108-discard-seat4` | (14,60) 「無 吃 碰 杠 胡」 | 相符 |
| `play-108-discard-seat4` | (14,60) 的屬性含「反白」 | 相符 |
| `play-108-discard-seat4` | (14,66) 的屬性含「反白」 | 相符 |
| `play-108-discard-seat4` | (14,63) 沒有「反白」 | 相符 |
| `play-108-discard-seat4` | (14,69) 沒有「反白」 | 相符 |
| `play-108-discard-seat4` | (14,72) 沒有「反白」 | 相符 |
| `play-109-pong-seat4` | (14,60) 沒有「反白」 | 相符 |
| `play-109-pong-seat4` | (14,66) 沒有「反白」 | 相符 |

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

## client-shell：游標位置：動作選擇

| 快照 | 檢查內容 | 結果 |
|---|---|---|
| `play-111-check-concealed-kong` | 游標在 (13,60) | 相符 |
| `play-112-check-cursor-on-kong` | 游標在 (13,69) | 相符 |
| `play-104-discard-seat2` | 游標在 (13,60) | 相符 |
| `play-606-check-after-tab` | 游標在 (13,60) | 相符 |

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
