# 聽牌宣告規格的追溯：0.95 版執行檔

這份文件把 `qkmj-rules/ready-declaration`、`qkmj-ux/ready-declaration` 的每條 requirement，以及同一個 change 修改的 12 條 requirement，對回 QKMJ 0.95 版執行檔中的函式。0.95 版沒有原始碼，依據全部來自反組譯。

- **主要對象**：`legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd`（FreeBSD a.out、i386、保有符號表）。除非另外註明，本文件的位址都指這個檔案；位址是函式起點，或括號裡註明的那一道指令。
- **比對對象**：`qkmj95p3-freebsd`（第 5 節）、`qkmj95p6-sunos`（第 4 節）、`legacy/qkmj95p5-linux`（實際執行，第 6 節）。
- **規格與設計文件的位置**：兩份 `ready-declaration` 與被修改的 requirement 已併入 `openspec/specs/`。文中的 design.md 與「本 change」指 `add-qkmj-riichi-baseline-specs`，2026-12-08 封存在 `openspec/changes/archive/2026-12-08-add-qkmj-riichi-baseline-specs/`。第 8、9 節是封存前做的檢查，指令裡的路徑是當時的位置；封存當時的紀錄在第 10 節。
- **名詞**：`pool` 是每位玩家的牌局資料，`pool+0x98` 表示「已宣告聽牌」旗標，其餘欄位見 design.md 附錄 B。`check_flag[座位][1..5]` 是吃、碰、槓、胡、聽五個選項的旗標，第 5 項在這裡的意思是「宣告待確認」。

## 怎麼重跑

```sh
docker run --rm -v "$PWD:/repo:ro" -w /repo debian:bookworm-slim bash -c '
  apt-get update -qq && apt-get install -y -qq python3 python3-capstone >/dev/null
  python3 docs/qkmj-rules/tools/aout_dis.py legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd dis _process_listen
  python3 docs/qkmj-rules/tools/verify_riichi.py'
```

- `tools/aout_dis.py`：還原執行檔（只在記憶體中把 `0D 0A` 換回 `0A`）、列符號、反組譯函式。
- `tools/verify_riichi.py`：用一個小型的 i386 模擬器實際執行下表的函式，記下它們呼叫了誰、帶什麼參數、寫了哪些記憶體，再與 design.md 附錄 B、E、G 的數值逐項比對。目前 246 項全部相符，結束碼為 0。下表中標「✔ 模擬」的列，行為是這支腳本跑出來的，不只是讀組合語言的結論。

## 1. `qkmj-rules/ready-declaration`

| Requirement | 函式（位址） | 原版怎麼做 | 規格與原版的差異 |
|---|---|---|---|
| 聽牌的判定 | `check_listen`（0xD440）、`check_make`（0x1074C） | 五個迴圈依序對牌碼 1–9、11–19、21–29、31–34、41–43 呼叫 `check_make(自己, 牌, 0)`，第一個成立就回傳 1，共 34 種。只看牌型，不看那張牌還有沒有。✔ 模擬 | 無 |
| 宣告聽牌的時機 | `process_key`（數字鍵 0x3D4C、執行 0x4140） | 打牌模式按 1–5：要求 `play_mode` 是 1 或 2（0x3D4C），而且還沒宣告（0x3D6A）。選到 5 時再要求還沒宣告（0x415E）且 `play_mode` 為 2，也就是輪到自己出牌（0x416B）。整段沒有檢查門清 | 無。作者的說明文字寫要門清，程式沒有這個限制，規格依程式（design.md D3） |
| 宣告的檢查 | `process_key`（0x3F74–0x402F）、`check_make`（0x1078A） | 先呼叫 `user_throw_card` 把牌打出去；還沒宣告而 `check_flag[5]` 為 1 時呼叫 `check_listen`：成立就呼叫 `process_listen(自己)`，不成立就把旗標清掉、把「聽」畫回正常。最後清除第一輪旗標（0x4025）。`check_make` 一開始就看過水旗標，過水中直接回傳 0，所以過水中的宣告一定不成立。✔ 模擬（過水的部分） | 原版由宣告者的程式自己判定，成立後才通知別人；規格把判定放在裁判那一邊。原版宣告無效時沒有任何文字；規格要求私下告知 |
| 已宣告聽牌的限制 | `check_card`（0xD0CC）、`check_newcard`（0xD4FC）、`send_one_card`（0xFFC0）、`process_msg`（0xB8A2） | 別人出牌：已宣告者略過 `check_eat`、`check_pong`、`check_kang`，只呼叫 `check_make`（0xD0F1）。自己摸牌：已宣告者略過 `check_kang`（0xD56D、桌長替人發牌時是 0x1007D）。收到選項通知時，已宣告者只理會第 4 項（0xB8A2）。✔ 模擬 | 無 |
| 系統代為摸打 | `next_player`（0x1604）、`process_msg`（0xC3AC）、`check_flower`（0xD34C）、`check_newcard`、`user_throw_card`（0x32B0） | 輪到已宣告者：不顯示「摸牌」、不響鈴，直接呼叫 `user_get_card`（0x16D3；加入者收到輪到自己的通知時是 0xC3AC）。摸到花牌：補花後直接再呼叫 `user_get_card`（0xD422）。摸到的牌槓與胡的旗標都沒有時，已宣告者直接呼叫 `user_throw_card`（0xD615–0xD61F）；打出的是 `current_item` 那一張，而 `current_item` 在每次出牌後都被設成暗手張數（0x35F4），也就是新牌的位置。能胡時呼叫 `init_check_mode` 並響鈴（0xD628）。✔ 模擬 | 無 |
| 放棄胡牌成為相公 | `write_check`（0xD658）、`check_newcard`、`send_one_card`、`process_key`（0x4884–0x48F5） | 胡的旗標為 1 而選的不是胡：設定過水旗標（0xD68F–0xD6A6）。過水旗標只在 0xD640 與 0x10101 清除，兩處都先看已宣告旗標（0xD615、0x100EE），已宣告就不清，所以之後 `check_make` 永遠回傳 0。已宣告者選「無」之後（0x48BB）：當時是自摸的提示就直接 `user_throw_card`，當時是別人出牌的提示而且輪到自己就直接 `user_get_card`。✔ 模擬（不清除的部分） | 原版沒有「相公」這個狀態，也沒有任何提示；規格命名並要求私下告知 |
| 宣告者可以看到其他三家的牌 | `process_listen`（0x360C）、`show_newcard`（0x5DF8）、`show_allcard`（0x5A30）、`show_kang`（0x5C94）、`generate_epk`（0xEBC4）、`draw_epk`（0xF1B0） | 自己宣告成立：`showout` 設為 1，對其他三個座位呼叫 `show_allcard(座位, 0)` 與 `show_kang(座位)`（0x369B–0x36C7）。之後別家摸牌以第 4 種顯示（牌面）畫出（0x1000B、0xC444），別家出牌或吃碰槓之後重畫他的暗手（0xB6F0、0xC6FF、0xF14C），別家新做的暗槓中間那張保留牌面（0xF6A9、0xF7FB、0xF9B4）。✔ 模擬（宣告成立的那一段） | 原版平常就把每一家的起手牌與摸到的牌送給所有人的程式，只是不畫；規格要求從宣告成立才開始送，宣告無效時不能送 |
| 天聽 | `process_listen`（0x3632–0x363C） | 宣告成立時第一輪旗標（`pool+0x80`）仍為 1 就把 `pool+0x9C` 設為 1。第一輪旗標每局開始設為 1（`opening` 0x18A4、`open_deal` 0x1C0C），該座位出牌後清除（自己 0x4025；別人的程式收到出牌時 0xB66C、0xC6A7），該座位吃碰槓後清除（`generate_epk` 0xEBE6）。宣告者自己的程式先呼叫 `process_listen`（0x3FB2）才清除旗標（0x4025）；別人的程式先收到出牌、清除旗標，之後才收到宣告，所以只有宣告者自己的程式記下天聽。✔ 模擬 | 原版只看宣告者自己有沒有出過牌、吃碰槓過；規格與天胡、地胡、人胡用同一個「第一輪」（任何人吃碰槓之後就不算），見 design.md D7。原版四家算出的台型不同（宣告者的畫面天聽 8 台，其他三家立直 1 台）；規格要求由系統判定一次，四家相同（第 6 節） |
| 聽牌宣告的公開與私有資訊 | `process_listen`、`process_msg`（0xB544、0xC610） | 自己宣告成立時送出「320」加座位：桌長直接廣播，加入者送給桌長（0x3677–0x3693），桌長收到後先處理再轉給所有人（0xB544–0xB55A）。每個人收到後呼叫 `process_listen(座位)` 畫出立直棒。待確認的旗標、過水旗標都只在自己的程式裡。✔ 模擬 | 無（相公的告知是規格補上的，見上） |
| 每局重置與四家宣告 | `opening`（0x1800） | 每局開始把每個座位的 `pool+0x98`、`+0x9C`、`+0x84` 清為 0（0x1918、0x1923、0x1902），`showout` 清為 0（0x1950）。和局名稱表 `draw_kind[6]` 還留著「四 立 直」，但沒有任何程式碼用到。✔ 模擬（讀資料與寫入的值） | 無。四立直流局原作者在 0.95k 取消，規格不納入 |

## 2. `qkmj-ux/ready-declaration`

畫面座標的推導：0.95 版把打牌畫面分成幾個視窗，牌桌視窗的左上角在畫面 (0,2)，右欄視窗在 (0,58)，所以視窗內的 (列, 欄) 分別加上 (0,2)、(0,58) 就是畫面座標（design.md 附錄 E）。

| Requirement | 函式（位址） | 原版怎麼做 | 規格與原版的差異 |
|---|---|---|---|
| 宣告聽牌的按鍵 | `process_key`（0x3D4C、0x4140–0x425C） | 選到第 5 項時：`check_flag[5]` 原本是 1 就清為 0，把「聽」畫回正常（0x418F）；原本是 0 就設為 1，呼叫 `write_check(0, 目前的牌)` 與 `close_check_mode`，再把「聽」以反白畫出（0x41DC–0x4254）。`write_check(0, …)` 在胡的旗標為 1 時會設定過水，所以詢問自摸時按 5 等於先選了「無」。動作選擇模式的數字鍵接受 0 到 `check_number`−1（0x404A–0x405E） | 無 |
| 「聽」的顯示狀態 | `process_key`（0x41F8）、`close_check_mode`（0xDDB0）、`init_check_mode`（0xDC94） | 待確認：按 5 時以反白屬性畫出。已宣告：`close_check_mode` 重畫動作列時，`pool+0x98` 為 1 就以反白畫「聽」（0xDE4E–0xDE89）。出現提示時 `init_check_mode` 的迴圈涵蓋第 1 到 5 項，旗標為 1 的都反白。✔ 模擬 | 原版重畫動作列時只依「已宣告」決定是否反白，待確認的「聽」有可能被畫回正常而旗標還在；規格要求重畫時維持狀態 |
| 宣告無效的提示 | `process_key`（0x3FBC–0x400F） | 清除 `check_flag[5]`，在右欄視窗 (14,16) 先寫兩個空白再寫「聽」（正常屬性）。沒有任何訊息 | 規格要求在訊息區顯示只有自己看得到的說明 |
| 立直棒 | `show_cardbar`（0x57A8） | 依宣告者相對於自己的位置分四種畫法，位置、字元、色彩配對見 design.md 附錄 E；不在打牌畫面時不畫。✔ 模擬（暗手 16、13、10、7、4、1 張，四個方位） | 無 |
| 自己宣告後的手牌區 | `show_cardbar`（0x5875–0x58A9）、`user_throw_card`（0x32C6） | 自己的立直棒畫在牌桌視窗第 15 列，蓋掉選牌代號；畫完把屬性還原，在 (15,43) 寫「A 」。出牌時 `pos_x` 設為 43，游標回到新牌位置。已宣告之後程式不再停在選牌出牌等按鍵（摸到的牌不是直接打出就是進入動作選擇），數字鍵也在 0x3D6A 被擋掉。✔ 模擬 | 無 |
| 宣告者畫面上其他三家的牌 | 同上表「宣告者可以看到其他三家的牌」；`show_newcard`（0x5DF8） | 第 4 種顯示把牌面畫在該家的新牌位置：下家是牌桌視窗的 (0,50)、對家 (0,9)、上家 (17,0)，也就是畫面的 (0,52)、(0,11)、(17,2)。✔ 模擬 | 無 |
| 自動摸打的呈現 | `next_player`（0x16D3）、`user_get_card`（0x3199）、`check_flower`（0xD3D0） | 已宣告者：輪到時不畫「摸牌」也不響鈴；加入者送出摸牌要求時不畫變暗的「摸牌」；補花之後不畫「摸牌」。打出時照常呼叫 `throw_card` 與 `show_cardmsg`（0x3558–0x356F），所以牌河與最近出牌框照常更新 | 無 |
| 已宣告者可以胡時的提示 | `check_newcard`（0xD628–0xD639）、`process_msg`（0xB8A2–0xB8C1）、`init_check_mode`、`process_key`（0x4264–0x4278、0x4884） | 自摸或別人出牌能胡：`current_check` 設為 0，呼叫 `init_check_mode`（「無」與可用的項目反白，游標在第 0 項）並響鈴。確認時，選到的項目旗標為 0 就忽略（0x4270）；選 5 因為已宣告而忽略（0x415E）。選「無」之後沒有任何訊息 | 規格要求選「無」之後顯示成為相公的說明 |
| 胡牌畫面上的立直與天聽 | 台型表 `tai[53]`、`tai[54]`；`check_tai53`（0x133E4）、`check_tai54`（0x13434）；`process_make`（0xE290–0xE34A） | 名稱是「立直」「天聽」。`process_make` 的迴圈依台型表的順序列出第 0 到 54 項，但略過第 52 項（0xE290）；迴圈結束後（0xE2FC）才看連莊的台數，另外印出「連Ｎ拉Ｎ」（0xE30D–0xE34A）。所以立直、天聽排在其他台型之後、「連Ｎ拉Ｎ」之前。每欄 5 項，第 6 項起換到第二欄（0xE2E4–0xE2EE）。✔ 模擬（名稱、台數與計台條件）；指令的先後由 `verify_riichi.py` 檢查 | 原版的天聽只記在宣告者自己的程式（見第 1 節「天聽」），其他三家的畫面列成立直；規格要求四家相同 |
| 純 ASCII 與無色彩模式的立直棒 | 無對應 | 原版沒有純 ASCII 模式；無色彩時立直棒只剩方塊字元本身 | 新要求，配合 `qkmj-ux/terminal-environment` |
| 每局開始清除聽牌的標示 | `opening`（0x1800） | 每局開始清除旗標與 `showout`，並重畫整個牌桌區，立直棒與牌面隨之消失；動作列由 `close_check_mode` 依旗標重畫 | 無 |

## 3. 同一個 change 修改或新增的 requirement

| 規格 | Requirement | 函式（位址） | 依據 |
|---|---|---|---|
| `qkmj-rules/game-model` | 玩家動作 | `process_key`（0x4140、0x3F74） | 宣告是出牌前設定的旗標，出牌後才判定。原版的出牌訊息本身不帶宣告，成立後另外通知；規格把宣告寫成出牌動作的一部分，由裁判判定 |
| `qkmj-rules/game-model` | 私有資訊 | `process_listen`（0x3658） | 只有宣告者自己的程式把 `showout` 設為 1 |
| `qkmj-rules/game-model` | 隱藏資訊不得外洩 | `send_one_card`（0x1010C）、`user_get_card`（0x324B） | 0.95 版把「某座位摸到某張牌」廣播給所有人；這是規格明文不沿用的做法 |
| `qkmj-rules/turn-cycle` | 計算自身選項 | `check_newcard`（0xD56D）、`send_one_card`（0x1007D） | 已宣告者摸牌後不計算槓 |
| `qkmj-rules/claim-arbitration` | 出牌後的選項 | `check_card`（0xD0F1）、`process_msg`（0xB8A2） | 已宣告者只計算胡 |
| `qkmj-rules/claim-arbitration` | 過水 | `check_newcard`（0xD50C–0xD516、0xD5E2–0xD640）、`send_one_card`（0x100EE、0x10101）、`check_make`（0x1078A） | 已宣告者的過水旗標不會清除。未宣告者：摸到花牌時補花就返回，不清除；摸到其他的牌而槓與胡的旗標都是 0 時清除。過水中 `check_make` 一律回傳 0，所以摸到原本能胡的牌也不提供自摸，並且照樣清除。✔ 模擬。規格的解除條件依此修改（第 7 節第 3 項）；摸到的牌可以槓時原版不清除，規格不沿用 |
| `qkmj-rules/scoring` | 聽牌宣告台型（新增） | `check_tai53`、`check_tai54`、台型表 | 立直：已宣告，而且這手牌的「門清」（第 1 項）或「門清自摸」（第 32 項）有計台，計 1 台。天聽：把立直清為 0，計 8 台。天聽不看門清 |
| `qkmj-ux/screen-matrix` | 動作選擇列 | `close_check_mode`（0xDDB0）、`init_variable`（0x1F08） | 右欄視窗第 13 列寫數字、第 14 列寫名稱，第 i 項在視窗欄 3i+1；第六項寫在視窗欄 16。右欄視窗從畫面欄 58 開始，所以畫面欄號是 59+3i，「聽」在欄 74–75 |
| `qkmj-ux/client-shell` | 游標位置 | `init_check_mode`（0xDCCA–0xDCD3）、`process_key`（0x4132） | 動作選擇時游標欄號 `check_x` = 3 × 選中的項 + 1（視窗內），列是 `check_y` = 13 |
| `qkmj-ux/client-shell` | 各模式接受的按鍵 | `process_key`（0x3D4C、0x404A） | 打牌模式多了數字鍵；動作選擇模式的數字鍵範圍是 0 到 `check_number`−1，也就是 0–5 |
| `qkmj-ux/input-controls` | 單一焦點的輸入模式 | `check_name`、`check_number` | 動作名稱表六項：無、吃、碰、槓、胡、聽；`check_number` 為 6 |
| `qkmj-ux/input-controls` | 動作選擇按鍵 | `process_key`（0x404A–0x405E、0x4146–0x4172） | 5 只在還沒宣告且輪到自己出牌時有作用，其他情況被忽略 |
| `qkmj-ux/table-screen` | 動作選擇列與最近出牌提示 | `close_check_mode` | 同 `screen-matrix` |

### 規格刻意與原版不同的地方（彙整）

1. **誰來判定聽牌**：原版由宣告者自己的程式判定，成立後才通知別人；規格由裁判判定。
2. **宣告無效的告知**：原版只把「聽」畫回正常；規格要求私下說明。
3. **相公的告知**：原版沒有這個狀態名稱，也沒有提示；規格要求私下說明。
4. **揭露的時機**：原版平常就把所有人的牌送到每個用戶端；規格要求從宣告成立才開始。
5. **天聽的第一輪**：原版只看宣告者自己；規格與天胡、地胡、人胡一致。
6. **「聽」在重畫時的狀態**：原版只保證已宣告的反白；規格連待確認也要維持。
7. **純 ASCII 與無色彩模式**：原版沒有，規格新增。
8. **動作列的用字**：0.95 版畫面上是「槓」，規格沿用基線的「杠」。
9. **四立直流局**：字串還在，功能已取消，規格不納入。
10. **天聽只記在宣告者自己的程式**：原版四家算出的台數與金額不同；規格由系統判定一次，四家相同。
11. **過水在摸到的牌可以槓時不解除**：原版只在摸到的牌沒有帶來任何選項時清除過水；規格一律在下一次摸到非花牌時解除。

沒有門清也可以宣告、過水中的宣告必然無效，這兩點規格與程式相同，只是與作者的說明文字或直覺不同（design.md D3、D11）。

## 4. 0.95p6（SPARC）與 0.95p4 的比對

`legacy/QKMJ/qkmj95p6-sunos` 是 SunOS 的 SPARC 執行檔，指令集不同，無法逐道指令比對。做法是把七個函式都反組譯出來，逐段對照 0.95p4 的流程；另外由 `verify_riichi.py` 比對每個函式呼叫的對象、用到的全域變數、欄位位移、字串與比較的常數，七個函式全部相同。

| 函式 | 0.95p4 位址 | 0.95p6 位址 | 結果 | 對照的重點 |
|---|---|---|---|---|
| `check_listen` | 0xD440 | 0x10F74 | 相同 | 五個迴圈的起點 1、11、21、31、41 與終點 9、19、29、34、43；都呼叫 `check_make(自己, 牌, 0)` |
| `process_listen` | 0x360C | 0x4B10 | 相同 | `+0x98` 設為 1；`+0x80` 不為 0 時 `+0x9C` 設為 1；`show_cardbar`；自己宣告時設 `showout`、送「320%c」、對其他有人的座位呼叫 `show_allcard(座位, 0)` 與 `show_kang` |
| `check_newcard` | 0xD4FC | 0x1108C | 相同 | 先 `check_flower`；第一輪時 `check_9_peace`；已宣告略過 `check_kang`；沒有選項時已宣告就 `user_throw_card`，否則清除 `+0x84`。SPARC 版用「呼叫後調整返回位址」做尾端呼叫，效果相同 |
| `check_card` | 0xD0CC | 0x10A6C | 相同 | 已宣告略過 `check_eat`、`check_pong`、`check_kang`，只呼叫 `check_make` |
| `write_check` | 0xD658 | 0x11290 | 相同 | 胡的旗標為 1 而選的不是 4：`+0x84` 設為 1；加入者送出「510%c%c」 |
| `check_tai53` | 0x133E4 | 0x1A134 | 相同 | `+0x98` 為 0 就不計；牌型資料的 `+0xD4` 或 `+0x150` 不為 0 才把 `tai[53]` 的台數寫到 `+0x1A4` |
| `check_tai54` | 0x13434 | 0x1A1EC | 相同 | `+0x9C` 為 0 就不計；否則 `+0x1A4` 清為 0，把 `tai[54]` 的台數寫到 `+0x1A8` |

另外核對了 0.95p6 的 `show_cardbar`：四種情況的屬性值依序是 0x800、0x100、0x100、0x800（色彩配對 8、1、1、8），字元是 `mj_item` 的第 60 到 63 項，自己那一種最後在第 15 列寫「A 」，都與 0.95p4 相同。台型表第 53、54 項是「立直」1 台、「天聽」8 台。

沒有發現差異，規格不需要因為 0.95p6 而修改或標註版本。

## 5. 0.95p3 與 0.95p4 的比對

`qkmj95p3-freebsd` 與 `qkmj95p4-freebsd` 都是 i386，但用不同的編譯器選項與不同版本的 curses 函式庫編出來（緩衝區大小、乘法的寫法、`wattron` 的名稱都不一樣），指令無法逐道比對。`verify_riichi.py` 改用同一組輸入把附錄 B、E 的檢查對 0.95p3 再跑一次，結果與 0.95p4 全部相同，只有一處實作上的差別：

- **色彩配對的編號**：0.95p3 的 FreeBSD 執行檔逐一建立配對，立直棒用的是配對 16（黑字紅底）與 17（紅字黑底）；0.95p4 以「背景 × 8 + 前景」建立全部 64 個配對，立直棒用配對 8 與 1。畫出來的顏色相同，規格寫的是顏色，不受影響。

0.95p4 的 FreeBSD 版比 0.95p3 的 FreeBSD 版多出內建說明的函式、`draw_playing_title` 與 `mywrefresh`；0.95p3 的 SunOS 版已經有這些函式，而且函式清單與 0.95p4、0.95p6 的 SunOS 版相同（0.95p6 只多了函式庫的字元分類函式）。可見 0.95p3 的 FreeBSD 執行檔是用稍早的原始碼編的，但聽牌相關的行為已經定型。

## 6. 實際執行 0.95p5

0.95p5 只有 Linux 的執行檔（`legacy/qkmj95p5-linux`），沒有符號表，所以不反組譯，改成實際執行來核對前面各節由 0.95p4 推出來的行為。

- **環境**：`docs/qkmj-ux/capture/Dockerfile.p5` 建出 32 位元的映像檔，四個 0.95p5 用戶端連到用 `legacy/QKMJ/gb/mjgps.c` 建置的 0.95 版伺服器，牌牆由 `fixedwall.c` 固定。對執行檔與伺服器做的調整都只作用在映像檔裡的副本，逐項列在 `docs/qkmj-ux/capture/README.md`。
- **牌局**：`docs/qkmj-ux/capture/riichi_plan.py` 安排五局，擷取 84 張快照（`docs/qkmj-ux/legacy-screens/riichi-*.txt`），情境與檔名的對照見 `docs/qkmj-ux/legacy-screens/README.md`「聽牌宣告的快照（0.95p5）」。
- **核對**：`docs/qkmj-ux/capture/check_screens.py` 逐項比對座標、字元、屬性與游標位置，結果在 `docs/qkmj-ux/legacy-screens/matrix-check.md`（共 579 項，全部相符）。

| 項目 | 由 0.95p4 推出的行為 | 0.95p5 的畫面 | 快照 |
|---|---|---|---|
| 動作列 | 六項，第 i 項在欄 59+3i | 相符；代號 3 的項目寫作「槓」 | `riichi-101-deal-seat1`、`riichi-401-check-pong` |
| 按 5、再按 5 | (14,74) 的「聽」反白、恢復正常，游標不動 | 相符 | `riichi-102-listen-pending`、`riichi-103-listen-cancelled` |
| 宣告無效 | 牌照常打出，「聽」恢復正常，沒有任何文字 | 相符 | `riichi-104-listen-invalid-seat2`、`seat3` |
| 立直棒（暗手 16 張、13 張） | 四種畫法的位置、字元與顏色如 design.md 附錄 E | 相符 | `riichi-105-declared-seat1` 到 `seat4`、`riichi-402-declared-after-pong-seat1` 到 `seat4` |
| 自己宣告後的手牌區 | 第 15 列的代號被立直棒取代，(15,45) 是「A」，游標在 (15,45) | 相符 | `riichi-105-declared-seat2` |
| 其他三家的牌 | 暗手在亮牌的位置畫出牌面；新牌在 (0,52)、(0,11)、(17,2) | 相符 | `riichi-105-declared-seat2`、`riichi-106-next-player-draw`、`riichi-107-opposite-player-draw`、`riichi-108-previous-player-draw` |
| 暗槓 | 既有的與之後新做的暗槓，中間那張畫出牌面 | 相符 | `riichi-302-declared-sees-concealed-kong`、`riichi-303-concealed-kong-after-declare-seat2` |
| 程式代為摸打、補花 | 不畫「摸牌」，摸到的牌直接打出；摸到花牌補花後照樣處理 | 相符 | `riichi-110-auto-discard-seat1` 到 `seat4`、`riichi-109-auto-flower-seat1` 到 `seat4` |
| 可以胡的提示 | 「無」「胡」反白，游標在 (13,59) | 相符（「聽」因為已宣告也是反白） | `riichi-111-check-win`、`riichi-203-check-self-draw` |
| 門清立直 | 門清 1 台、立直 1 台 | 相符 | `riichi-113-win-seat1` 到 `seat4` |
| 碰牌之後宣告 | 宣告成立、有立直棒；胡牌不計立直 | 相符 | `riichi-402-declared-after-pong-seat1` 到 `seat4`、`riichi-403-win-open-hand-seat1` 到 `seat4` |
| 放棄胡牌之後 | 不再有提示；程式摸到他聽的牌直接打掉；沒有任何文字 | 相符 | `riichi-502-passed`、`riichi-503-no-prompt-after-pass`、`riichi-504-no-self-draw-after-pass-seat4` |
| 自摸的提示出現時按 5 | 視同選「無」而過水，接下來的宣告無效（design.md D11） | 相符：剩下的牌聽牌，宣告仍然沒有成立 | `riichi-505-self-draw-prompt`、`riichi-506-listen-at-self-draw`、`riichi-507-listen-after-pass-invalid` |
| 新的一局 | 立直棒、「聽」的反白、其他三家的牌面都清除 | 相符 | `riichi-201-next-hand-seat1` 到 `seat4` |
| 立直、天聽在台型列表的位置 | 原本推成排在「連Ｎ拉Ｎ」之後 | **不符**：排在「連Ｎ拉Ｎ」之前。回頭查 `process_make` 之後更正（第 7 節第 1 項） | `riichi-304-win-dealer-streak-seat2` |
| 天聽 | 莊家第一手宣告後胡牌：天聽 8 台，不計立直 | 胡牌者自己的畫面相符；**其他三家的畫面是立直 1 台**，共 5 台而不是 12 台，金額統計也不同（第 7 節第 2 項） | `riichi-204-win-heaven-ready-seat1` 到 `seat4`、`riichi-205-settle-seat1` 到 `seat4` |

天聽在四家畫面上不同的原因可以從 0.95p4 的指令順序看出來：宣告者的程式在 `process_key` 裡依序呼叫 `user_throw_card`（送出出牌）、`check_listen`、`process_listen`（記下天聽、送出宣告），最後才清除自己的第一輪旗標；別人的程式在 `process_msg` 收到出牌時就清除那個座位的第一輪旗標（0xB66C、0xC6A7），等宣告的通知到達、呼叫 `process_listen` 時旗標已經是 0。0.95 版每個用戶端各自計算台數與金額，所以這一局之後四家畫面上的金額不再一致（`riichi-305-settle-seat1` 與 `seat2`）。

0.95p5 的畫面與 0.94 fork 在聽牌以外還有十幾處不同（牌背的字元、最近出牌框的括號、牌河框線的四個角、「摸牌」的屬性、剛進入打牌畫面時的模式等），列在 `docs/qkmj-ux/legacy-screens/README.md`「與 0.94 快照在聽牌以外的差異」與 design.md 附錄 H；除了動作列以外，`qkmj-ux/*` 規格仍以 0.94 的畫面為準。

## 7. 依快照與比對所做的修正

apply 階段依第 4、5 節的比對與第 6 節的快照修正了下列地方。第 4 節（0.95p6）與第 5 節（0.95p3）的比對沒有發現需要修改規格的差異。

| # | 修正 | 依據 | 改了哪裡 |
|---|---|---|---|
| 1 | 立直、天聽在胡牌畫面的台型列表中排在其他台型之後、「連Ｎ拉Ｎ」之前；原本寫成排在「連Ｎ拉Ｎ」之後 | `riichi-304-win-dealer-streak-seat2`；`process_make` 0xE290–0xE34A | `qkmj-ux/ready-declaration`「胡牌畫面上的立直與天聽」的條文，新增情境「連莊的莊家立直」；本文件第 2 節 |
| 2 | 天聽由系統判定一次，四家得到相同的台型與金額；寫明「原版只有宣告者自己的程式記下天聽」 | `riichi-204-win-heaven-ready-seat1` 到 `seat4`、`riichi-205-settle-seat1` 到 `seat4`；`process_key` 0x3F74–0x4025、`process_msg` 0xB66C、0xC6A7 | `qkmj-rules/ready-declaration`「天聽」的條文，新增情境「四家得到相同的結果」；`qkmj-ux/ready-declaration`「胡牌畫面上的立直與天聽」的條文，新增情境「天聽在四家的畫面上相同」；design.md D7 |
| 3 | 過水的解除條件依執行檔：下一次摸到或補到非花牌就解除，那一張即使能胡也不提供自摸。基線原本依 CHANGES 的文字寫成「摸到不能胡的牌才解除，摸到能胡的牌時過水持續」 | `check_newcard` 0xD5E2–0xD640、`check_make` 0x1078A；`verify_riichi.py` 模擬 | `qkmj-rules/claim-arbitration`「過水」的條文、狀態圖與情境（「摸牌後解除」「過水中摸到能胡的牌」「放棄自摸」改寫，新增「過水中摸到花牌」）；design.md D12 |
| 4 | 已宣告者放棄自摸之後，剛摸到的那張牌由系統打出，這一點與原版相同；提案階段誤判成原版會讓玩家自己選牌 | `process_key` 0x48BB–0x48F5 | `qkmj-rules/ready-declaration`「放棄胡牌成為相公」的「原版……」敘述；design.md D6 |
| 5 | 動作列的用字：寫明 0.95 版畫面上代號 3 的項目是「槓」，規格沿用基線的「杠」 | `riichi-101-deal-seat1`；`check_name` | `qkmj-ux/screen-matrix`「動作選擇列」的條文 |
| 6 | 宣告者看到的暗槓包括宣告之後別人新做的 | `riichi-303-concealed-kong-after-declare-seat2`；`draw_epk` 0xF6A9、0xF7FB、0xF9B4 | `qkmj-ux/ready-declaration`「宣告者畫面上其他三家的牌」的條文，新增情境「別家的暗槓」 |
| 7 | 補上程式代為摸打時摸到花牌的畫面情境 | `riichi-109-auto-flower-seat2` | `qkmj-ux/ready-declaration`「自動摸打的呈現」新增情境「替自己摸到花牌」 |
| 8 | design.md 附錄 G 依 `verify_riichi.py` 的結果填寫：0.95p3 FreeBSD 版的立直棒用色彩配對 16、17（0.95p4 是 8、1，顏色相同）；這個檔案沒有內建的規則說明；0.95p5 改以實際執行核對 | 第 5 節、第 6 節 | design.md 附錄 G |

座標、字元、顏色、游標位置與其餘的流程都與規格相符，沒有修正。

## 8. 圖與格式的檢查

- **mermaid 圖**：把本 change 規格中的 5 個 mermaid 區塊（`qkmj-rules/ready-declaration` 2 個，`qkmj-rules/claim-arbitration`、`qkmj-ux/ready-declaration`、`qkmj-ux/client-shell` 各 1 個）抽成 `.mmd` 檔，用 `npx -y @mermaid-js/mermaid-cli -i <檔案> -o <檔案>.svg` 逐一轉成 SVG，全部成功。另外用一個故意寫錯的圖確認工具會回報錯誤（結束碼 1，沒有產生 SVG）。
- **技術中立**：`grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(|訊息碼|a\.out|ELF' openspec/changes/add-qkmj-riichi-baseline-specs/specs` 沒有任何命中。另外搜尋十六進位位址與函式名稱（`0x…`、`process_`、`check_`），規格裡也沒有；這些只出現在 design.md 與本文件。
- **格式**：`openspec validate add-qkmj-riichi-baseline-specs --strict` 的結果是 valid，沒有警告。

## 9. 封存演練與一致性檢查

在暫存目錄建立空專案並執行 `openspec init`，複製目前的 `openspec/specs/`（16 份）與本 change，執行 `openspec archive add-qkmj-riichi-baseline-specs -y`。

- **封存**：10 份規格被更新或建立，合計新增 22 條、修改 12 條 requirement，沒有移除或改名。
- **規格數量**：`openspec list --specs` 列出 18 份，10 份 `qkmj-ux/*`、8 份 `qkmj-rules/*`。新的兩份是 `qkmj-ux/ready-declaration`（11 條）與 `qkmj-rules/ready-declaration`（10 條），`qkmj-rules/scoring` 從 12 條變成 13 條。
- **格式**：`openspec validate --specs --strict` 的結果是 18 份全部通過。
- **被修改的 12 條 requirement**：逐條與 delta 比對，在主規格中各只出現一次，內容與 delta 的版本逐字相同；主規格中沒有殘留的 `## ADDED Requirements` 或 `## MODIFIED Requirements` 標題。
- **兩份新規格的 Purpose**：與 delta 的 Purpose 逐字相同，沒有佔位文字。
- **mermaid 區塊**：封存前主規格 24 個，本 change 5 個，其中 2 個取代原有的圖（`claim-arbitration`「過水」、`client-shell`「各模式接受的按鍵」），封存後是 27 個。
- **核對腳本**：把 `docs/qkmj-ux/` 與 `docs/qkmj-rules/` 複製到演練專案後執行，`map_scenarios.py` 印出「共 293 個情境」，`check_screens.py` 印出「共 579 項檢查，579 項相符，0 項不符」，結束碼都是 0。這時已經沒有進行中的 change，兩支腳本讀的是主規格。
- **六項動作列的一致性**：在演練專案的主規格中搜尋 `60+3i`、`（0–4）`、`0 到 4`、`0 1 2 3 4」`、`杠、胡）`，只有 `60+3i` 命中一次，在 `qkmj-ux/screen-matrix`「動作選擇列」說明 0.94 排法的那一句；其餘四個樣式沒有命中。
- **演練時還沒有改的地方**：`qkmj-ux/screen-matrix` Purpose 的打牌畫面總覽圖，第 13、14 列與圖例仍是五項的畫法（`0  1  2  3  4`、`NN CC PP KK HH`）。delta 不能修改既有規格的 Purpose，所以留到封存之後直接修改主規格（見第 10 節）。

## 10. 封存（2026-12-08）

- **併入主規格**：依 delta 逐條併入，8 份既有規格共修改 12 條、新增 1 條 requirement，另外建立兩份 `ready-declaration`（10 條與 11 條）。被修改的 requirement 原有的情境全部保留，沒有情境被移除或改名。併入後的 `openspec/specs/` 與第 9 節演練中 `openspec archive` 產生的結果逐位元組相同。
- **驗證**：`openspec validate --specs --strict` 的結果是 18 份全部通過；主規格中沒有殘留的 delta 標題。
- **總覽圖**：封存後直接修改 `qkmj-ux/screen-matrix` Purpose 的打牌畫面總覽圖，第 13 列改為 `0  1  2  3  4  5`（「0」在欄 59、「5」在欄 74），第 14 列改為 `NN CC PP KK HH YY`，圖例加上 `YY` 代表「聽」。「動作選擇列」的 requirement 裡「取代 Purpose 總覽圖第 13、14 列的畫法」這半句也跟著拿掉，因為總覽圖已經一致；這是主規格與封存的 delta 唯一不同的地方。
- **重跑核對**：`map_scenarios.py` 印出「共 293 個情境」，`check_screens.py` 印出「共 579 項檢查，579 項相符，0 項不符」，`verify_riichi.py` 是 246 項全部相符；兩份核對表重新產生後內容沒有變化。
