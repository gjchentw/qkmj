# QKMJ 原版參考資料

這份文件整理原版 QKMJ（本 repo 的 0.94 fork，以及原作者 0.95 版的文件）中，規格以外但實作時會用到的資料：牌面代碼與配色、按鍵、台型、相對於原版的調整、沒有納入規格的候選功能，以及產品背景。

- 正式的要求在 `openspec/specs/qkmj-ux/` 與 `openspec/specs/qkmj-rules/`；這份文件只是背景資料，兩者不一致時以規格為準。
- 內容取自 `add-qkmj-uiux-baseline-specs` 的 design.md 附錄 B 到 G（封存在 `openspec/changes/archive/2026-11-27-add-qkmj-uiux-baseline-specs/`），章節編號沿用原本的附錄字母。附錄 A（畫面座標）已經成為 `qkmj-ux/screen-matrix` 規格，不在這裡重複。
- 每一節最後的「原版依據」列出對應的畫面快照或原始碼位置。快照的讀法見 [`legacy-screens/README.md`](legacy-screens/README.md)。
- 文中提到「`add-qkmj-rules-baseline-specs` 的 design.md」的地方，指的是規則那一批規格的設計文件，位於 `openspec/changes/archive/2026-11-27-add-qkmj-rules-baseline-specs/`。
- 文中提到「`add-qkmj-riichi-baseline-specs`」的地方，指的是聽牌宣告（立直與天聽）那一批規格，封存在 `openspec/changes/archive/2026-12-08-add-qkmj-riichi-baseline-specs/`。

## 附錄 B：原版牌面代碼與配色

讀原始碼時對照用；代碼是原版的內部編號，新專案不必沿用。

| 代碼 | 牌面 | 預設色（ANSI） |
|---|---|---|
| 1–9 | 一萬…九萬 | 紅（31，粗體） |
| 11–19 | 一索…九索 | 綠（32，粗體） |
| 21–29 | 一筒…九筒 | 青（36，粗體） |
| 31–34 | 東風、南風、西風、北風 | 黃（33，粗體） |
| 41–43 | 紅中、白板、青發 | 洋紅（35，粗體） |
| 51–58 | 春１、夏２、秋３、冬４、梅１、蘭２、菊３、竹４ | 粗體（花牌區只顯示第一個字） |
| 30／40 | 牌背 ▉▉（直式）／▇▇（橫式） | 綠（32） |
| 10 | 「摸牌」提示 | 反白 |
| 20 | 空白（清除牌位） | — |

**原版依據**：[`attrs/play-101-deal-seat1`](legacy-screens/attrs/play-101-deal-seat1.txt) 列出發牌後畫面上每一段文字實際的顏色與粗體；[`play-304-exhausted-seat2`](legacy-screens/play-304-exhausted-seat2.txt) 是亮牌後 34 種牌的橫式牌面。牌名表在 `qkmjclient/qkmj.c:40–46`，上色與直式、橫式的畫法在 `qkmjclient/screen.c:355` 起的 `show_card`。

## 附錄 C：原版按鍵對照

| 情境 | 按鍵 | 作用 |
|---|---|---|
| 打牌 | ← → 或 `,` `.` | 選牌，兩端循環 |
| 打牌 | Enter／Space | 摸牌，或打出選中的牌 |
| 打牌 | a–q | 直接打出該代號的牌 |
| 動作選擇 | 0–4 | 直接選無／吃／碰／杠／胡 |
| 動作選擇、打牌（輪到自己出牌） | 5（0.95 才有） | 宣告聽牌，再按一次取消；規格見 `qkmj-ux/ready-declaration`「宣告聽牌的按鍵」 |
| 動作選擇 | ← → 或 `,` `.`，再按 Enter／Space | 移動後確認 |
| 吃法選擇 | 組合的第一個數字 | 直接選定 |
| 任何遊戲模式 | TAB | 切換到對話；在對話中再按 TAB 切回 |
| 對話 | Ctrl-A／Ctrl-E | 行首／行尾 |
| 對話 | Ctrl-U | 清空整行 |
| 對話 | Backspace、Ctrl-H／Ctrl-D | 刪除前一字／刪除游標處的字 |
| 對話 | ↑ ↓ 或 Ctrl-P／Ctrl-N | 瀏覽輸入歷史（50 筆） |
| 全域 | Ctrl-L | 重繪 |
| 全域 | Ctrl-C | 離開 |
| 原版作弊鍵 | `` ` `` | 開發用的換牌鍵，**不得沿用** |

**原版依據**：按鍵處理在 `qkmjclient/input.c:23–540`。對應的快照：選牌 [`play-102-throw-default`](legacy-screens/play-102-throw-default.txt)、[`play-103-throw-moved`](legacy-screens/play-103-throw-moved.txt)；動作選擇 [`play-111-check-concealed-kong`](legacy-screens/play-111-check-concealed-kong.txt)、[`play-112-check-cursor-on-kong`](legacy-screens/play-112-check-cursor-on-kong.txt)；吃法選擇 [`play-105-eat-choice`](legacy-screens/play-105-eat-choice.txt)、[`play-106-eat-choice-moved`](legacy-screens/play-106-eat-choice-moved.txt)；TAB 切換 [`play-605-check-while-talking`](legacy-screens/play-605-check-while-talking.txt)、[`play-606-check-after-tab`](legacy-screens/play-606-check-after-tab.txt)、[`play-607-talk-again`](legacy-screens/play-607-talk-again.txt)；輸入欄的編輯與歷史 [`lobby-28-edit-left`](legacy-screens/lobby-28-edit-left.txt) 到 [`lobby-37-history-down`](legacy-screens/lobby-37-history-down.txt)；Ctrl-L [`play-613-back-to-play`](legacy-screens/play-613-back-to-play.txt)。每個快照當下的游標位置記在 [`legacy-screens/cursors.tsv`](legacy-screens/cursors.tsv)。

## 附錄 D：原版台型參考（屬規則範圍，不是 UI 規格）

> 台數表與付款公式已成為 `qkmj-rules/scoring` 的正式要求（見 `add-qkmj-rules-baseline-specs`），包含修正後的條件與取代關係；以下僅保留原版的摘要，兩者不一致時以 `qkmj-rules/scoring` 為準。

- **1 台**：莊家、門清、自摸、斷么九、一杯口、杠上開花、海底摸月、河底撈魚、搶杠、東風、南風、西風、北風、紅中、白板、青發、花牌
- **2 台**：東風東、南風南、西風西、北風北、春夏秋冬、梅蘭菊竹、全求人、平胡、混全帶么、三色同順、一條龍、二杯口、三暗刻、三杠子、三色同刻；連莊每次另加 2 台（顯示為「連Ｎ拉Ｎ」）
- **3 台**：門清自摸
- **4 台**：碰碰胡、混一色、純全帶么、混老頭、小三元
- **6 台**：四暗刻、四杠子
- **8 台**：大三元、小四喜、清一色、字一色、七搶一、五暗刻、清老頭
- **16 台**：大四喜、八仙過海、天胡、地胡、人胡
- **聽牌宣告（0.95 才有）**：立直 1 台、天聽 8 台（0.95p4 台型表第 53、54 項），條件見 `qkmj-rules/scoring`「聽牌宣告台型」

原版的金額公式：每位付錢者付「底 + 台數 × 每台」；付錢者是莊家時，台數另加 1 + 連莊數 × 2。自摸由其他三家各付一份，放槍由放槍者獨付。預設底為 500、每台 200。

**原版依據**：台型表在 `qkmjclient/qkmj.c:48–106`，判定在 `qkmjclient/chkmake.c`，金額在 `qkmjclient/checkscr.c:225–254`。胡牌畫面的快照：放槍 [`play-122-win-seat1`](legacy-screens/play-122-win-seat1.txt)；莊家自摸、七項台型 [`play-204-win-self-draw-seat1`](legacy-screens/play-204-win-self-draw-seat1.txt)；連莊的兩種顯示 [`play-402-win-seat1`](legacy-screens/play-402-win-seat1.txt)、[`play-502-win-seat1`](legacy-screens/play-502-win-seat1.txt)。金額統計：[`play-123-settle-seat1`](legacy-screens/play-123-settle-seat1.txt)、[`play-205-settle-seat1`](legacy-screens/play-205-settle-seat1.txt)。原版對 59 手樣本牌實際算出的台數見 `docs/qkmj-rules/scoring-samples.md`。

## 附錄 E：現代化調整清單

| 原版行為 | 調整後的要求 | 所在規格 |
|---|---|---|
| 以位元組數當欄寬、以位元組切割字串 | 依 Unicode 字寬與字素計算 | terminal-environment |
| 框線與牌背在 UTF-8 下錯位 | 每個非 ASCII 字元佔滿 2 欄、座標不變；提供純 ASCII 對照 | screen-matrix、terminal-environment、tile-glyphs |
| Ctrl-L 重繪會丟失顏色與牌面 | 重繪必須完整還原 | terminal-environment |
| 視窗大小改變不會重排 | 自動重排；太小時顯示提示 | terminal-environment |
| 輸入中文要先下 `stty pass8`，以位元組刪字 | 支援輸入法，以字元為單位編輯 | input-controls |
| 代號出牌只接受小寫 | 大小寫都接受 | input-controls |
| 每局開始時直接切到打牌模式，打斷打字 | 不搶焦點（原版在出現宣告選項時不搶，但每局開始會搶） | input-controls、client-shell |
| 問答與「按 Enter 繼續」是同步迴圈，期間不處理網路訊息也不更新畫面 | 提示期間照常接收與顯示 | client-shell |
| 問答時不接受 Ctrl-L | 任何狀態都能重繪 | client-shell |
| 對家的加槓標記畫在牌組左下角，蓋掉「└」 | 畫在括號中間 | screen-matrix |
| 終端不能響鈴就沒有任何提醒 | 改用視覺提醒 | hand-presentation |
| 不在牌桌時說話只顯示在自己畫面 | 告知沒有對話對象 | session |
| 與牌桌斷線時不說明就回到大廳 | 回到大廳並顯示說明 | session |
| 名稱不合法時伺服器直接中斷連線 | 說明原因並重新詢問 | session |
| 不在牌桌也能 /INVITE，對方收到不存在的牌桌的邀請 | 不在牌桌時說明無法邀請 | session |
| 要求加入時就把牌桌人數加一，連線失敗也不扣回 | 入座成功才計入人數 | session |
| /SIT 顯示「Unknow command id」，/LOGIN、/SHOW、/EXEC 沒有反應，除錯指令 /NUM、/NEW 可直接使用 | 一律視為未知指令 | session |
| 程式結束前的說明寫在遊戲畫面上，隨即還原終端，玩家看不到；密碼連錯三次與重複登入回答否沒有說明 | 說明要留在終端上 | session |
| 被踢的人回到大廳後沒有任何說明 | 要說明被踢出牌桌 | session |
| 離開牌桌後一律清空訊息區 | 等桌時可以保留原有訊息 | session、screen-matrix |
| 桌長摸到花要再按一次摸牌鍵，加入牌桌的玩家則自動補牌 | 一律自動補牌 | hand-presentation |
| 金額統計顯示時，玩家名單的金額要到下一局才更新 | 顯示金額統計時就更新 | hand-presentation |
| 亮牌時對家的暗槓翻開最左邊那張，上家與下家翻開中間那張 | 一律翻開中間那張 | screen-matrix |
| 補花補到保留的牌之後，剩餘張數變成負數，顯示成「０」加兩個空白 | 最小顯示「００」 | screen-matrix |
| 打牌畫面的輸入欄是 43 欄，卻收 44 個字元，最後一格被蓋掉 | 以顯示寬度為上限 | screen-matrix、input-controls |
| 加入牌桌的玩家，自己的名稱前面多一個控制字元（顯示成「^B」等） | 名稱不含這個字元 | screen-matrix |
| 密碼明碼寫在設定檔 | 不得以明碼保存憑證 | preferences |
| 只能從顏色辨識部分狀態 | 每個狀態都要有非顏色的辨識方式 | terminal-environment、tile-glyphs |

**原版依據**：表中每一項原版行為的快照或原始碼位置，列在 [`legacy-screens/README.md`](legacy-screens/README.md) 的「擷取時發現的差異」；[`legacy-screens/scenario-map.md`](legacy-screens/scenario-map.md) 裡說明欄寫「原版的反例」的情境，就是這些行為的畫面。字寬錯位的對照是 [`evidence-ambiguous-width`](legacy-screens/evidence-ambiguous-width.txt) 與 [`evidence-byte-grid`](legacy-screens/evidence-byte-grid.txt)。

## 附錄 F：候選功能（不在本批規格內）

**立直與天聽已經不是候選功能。** 原作者 0.95 版的聽牌宣告由 `add-qkmj-riichi-baseline-specs` 寫成規格：規則在 `qkmj-rules/ready-declaration` 與 `qkmj-rules/scoring`「聽牌宣告台型」，畫面與操作在 `qkmj-ux/ready-declaration`，動作選擇列也隨之改成 0.95 的六項排法（`qkmj-ux/screen-matrix`「動作選擇列」）。規格對 0.95p4 執行檔與 0.95p5 快照的追溯見 [`../qkmj-rules/riichi-trace.md`](../qkmj-rules/riichi-trace.md)。

**打完四圈的統計畫面也已經不是候選功能。** 原作者 0.95p 版加入的四圈統計由 `add-qkmj-four-round-stats-baseline-specs` 寫成規格：什麼時候累計、公布與歸零在 `qkmj-rules/match-progression`（「四圈統計的累計」「四圈統計的時間」「四圈統計的公布」「中止時不公布四圈統計」）；畫面在 `qkmj-ux/screen-matrix` 以「四圈統計畫面」開頭的五條；流程在 `qkmj-ux/hand-presentation`「四圈統計」；操作在 `qkmj-ux/input-controls`「繼續模式的按鍵」與 `qkmj-ux/client-shell` 的輸入模式。規格對 0.95p4 執行檔與 0.95p5 快照的追溯見 [`../qkmj-rules/rounds-trace.md`](../qkmj-rules/rounds-trace.md)，快照見 [`legacy-screens/README.md`](legacy-screens/README.md)「四圈統計的快照（0.95p5）」。它是每打完一將的回顧，不是終局；要不要加入真正的終局仍然留給新專案。

下面的清單是仍然沒有納入規格的項目。

- 好友名單（伺服器支援，0.95 說明檔有 `friend` 設定，0.94 用戶端沒有指令）；0.95p3 版伺服器的列表標題為「-------------   目前在線上的牌友   ---------------」，格式與 /PLAYER 相同
- 刪除自己的帳號、封鎖名單、管理者以密碼登入、人數已滿時列出其他伺服器（0.95p3 版或 fork 版伺服器的功能，規則面的說明見 `add-qkmj-rules-baseline-specs` 的 design.md 待決問題）
- 牌局紀錄的查詢與重播畫面（fork 版伺服器會記錄每次胡牌的完整結果，但玩家看不到）
- 依類別開關提醒（0.95 說明檔：吃碰槓胡／輪到自己／訊息／邀請／按鍵繼續）
- 功能鍵巨集（0.95 說明檔：F1–F4 對應指令）
- 原作者在 0.95 版加入的操作（出處 `legacy/QKMJ/CHANGES`，完整對照見 `add-qkmj-rules-baseline-specs` 的 design.md 附錄 D）：
  - 選擇吃法時可以按 Esc 反悔（0.95f）。
  - 按 Ctrl-C 離開時先詢問確認（0.95f）。
  - 一開始玩牌時預設為對話模式（0.95e）；0.94 相反，會切到打牌模式。
  - 按下摸牌後，「摸牌」字樣消失或變暗，「以減少誤打的情形」（0.95m、0.95o）。
  - 對話可以超過一行，換行遇到中文會自動斷行（0.95d）。
  - 吃、碰、槓時先更新牌的指標（選牌代號列）再更新牌，「以減少看錯牌的機會」（0.95d）。
  - 有人離開牌桌後，其他人不再跳回大廳畫面（0.95p；實際的做法與位址見下面「分析四圈統計時順便看到」一組）；離開牌桌後恢復原本在大廳時的畫面內容（0.95d）。
  - 打完一局後游標停在原來的地方（0.95f）；打最右邊一張牌時不重新排列手牌（0.95i）。
  - `/query`：鎖定一個對話對象，之後輸入的文字都送給他（0.95f）；同桌時不能用來私下通訊（0.95g）。
  - `/serv talk`：開一張只聊天、不打牌的桌（0.95f）。
  - 彩色的公告畫面（0.95d）。
- 0.95p5 用戶端執行檔（`legacy/qkmj95p5-linux`）中出現、0.94 沒有的功能與文字（分析方法見 `add-qkmj-rules-baseline-specs` 的 design.md 附錄 F）：
  - 開桌時選擇底與台：`/SERV <底> <台>`，成功時顯示「開桌: 底/台 <底>/<台>」；牌桌列表多一欄「底/台」；加入被拒時顯示「你的等級不夠, 無法連往此桌」。這些都屬於 VIP 等級制度。
  - 新指令：`/AUTHOR`（查看作者資料）、`/FRIEND`、`/QUERY <名稱>`（「開啟和 <名稱> 之間的對話」「關閉和 <名稱> 之間的對話」「你現在並沒有和任何人對話」）、`/SUICIDE`（「你確定要刪除此帳號嗎?」「此帳號已刪除」）、`/MACRO <f1-f4> <訊息>`（「將功能鍵 <鍵> 設為 <訊息>」）、`/BEEP <種類> [ON|OFF]`（「設定第 N 種聲音為開啟」）。
  - 離開前確認：「你確定要離開嗎？」。
  - 內建的說明瀏覽器：主題有簡介、所有指令說明、功能鍵說明、麻將規則介紹、和局牌型、胡牌牌型、守則、新版取得方法、作者資料；底部提示「[功能鍵]  離開 ←,q │ 上頁 ↑,b │ 下頁 ↓,f,<Space>」。
  - 按鍵：「'1' to '5'」選擇吃、碰、槓、胡或聽；選擇吃牌或槓牌後有一組以上的選擇時，按 q 反悔。其中 5（聽）已經寫進規格（`qkmj-ux/input-controls`「動作選擇按鍵」、`qkmj-ux/ready-declaration`「宣告聽牌的按鍵」），選牌出牌時按 1 到 4 仍是候選（見下一組）。
  - 打完四圈的統計畫面（欄位為座位、使用者代號、輸贏金額、放槍、胡牌、自摸）：已經寫進規格，不再是候選，見本附錄開頭。
  - 畫面文字的變動：最近出牌框改用「家打〔　〕」；金額統計每列的格式改為原金額 8 欄、變動 6 欄、新金額 8 欄；每局開始在牌桌中央顯示「<圈風> 風 <局> 局」（位址見下面「分析四圈統計時順便看到」一組）；九么九和的詢問「九么九和，你要和局嗎？」。「開始新的牌局...」不是每局開始都顯示：它只在四圈統計畫面上確認之後出現，已經寫進規格（`qkmj-ux/screen-matrix`「四圈統計畫面的繼續提示」）。這份文件先前把它寫成「每局開始顯示」，是只看字串時的推測。
- 分析聽牌宣告時順便看到、與聽牌無直接關係的 0.95 行為（整理自 `add-qkmj-riichi-baseline-specs` 的 design.md 附錄 H）。位址是 `legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd` 的反組譯，可以用 `docs/qkmj-rules/tools/aout_dis.py` 重現；`riichi-` 開頭的是 0.95p5 的快照，對照表在 [`legacy-screens/README.md`](legacy-screens/README.md)「與 0.94 快照在聽牌以外的差異」。
  - 規則：
    - 下家不能槓上家打出的牌：出牌後替各家計算選項時，下家的槓被清掉（`user_throw_card` 0x3477–0x348E；CHANGES 0.95p「修正可以槓上一家牌的規定」）。
    - 四暗刻是 5 台（台型表 `tai` 第 38 項）；0.94 的原始碼（`qkmjclient/qkmj.c:91`）與 0.95 的說明文件（`legacy-docs/readme.txt:440`、`legacy-docs/qkmj.faq.txt:416`）都是 6 台。
    - 摸到花牌後，不分桌長或加入者都要再按一次摸牌鍵：補花後回到等待摸牌的狀態並畫出「摸牌」（`check_flower` 0xD3B3–0xD3ED）。0.94 只有桌長要再按；規格要求自動補牌（`qkmj-rules/turn-cycle`「摸到花牌時補花」）。
    - 每一局的牌牆是把上一局的牌牆再洗一次，不是從排好的牌重新洗：`open_deal` 呼叫 `shuffle`（0x1BD3），排好整副牌的 `generate_card` 只在開桌指令裡呼叫（`command_parser` 0x9DD7）。
    - 每個用戶端各自計算台數與金額，台型算得不一樣時，四家畫面上的金額從那一局起就不一致（`riichi-204-win-heaven-ready-seat1` 對照 `seat2`、`riichi-305-settle-seat1` 對照 `seat2`）。規格要求結果由系統判定一次（`qkmj-rules/ready-declaration`「天聽」）。
    - 新帳號的金額是 20000（`riichi-101-deal-seat1` 的金額欄，由 0.95 版伺服器決定）；0.94 fork 是 40000。
  - 操作：
    - 選牌出牌時按 1 到 4 可以直接宣告吃、碰、槓、胡（CHANGES 0.95d「按數字鍵可隨時跳到選擇吃、碰、槓或胡牌的區域」）；輪到自己出牌時這樣按，槓的選項會包括手上任何四張相同的牌（`process_key` 0x3DD5–0x3E1C 呼叫 `check_kang` 與 `check_selfkang`）。
    - 剛進入打牌畫面時停在對話模式，按 TAB 才進入打牌模式；之後每一局都留在打牌模式（擷取時由 `capture/capture.sh` 的 `seat_four` 先按一次 TAB；`legacy-screens/cursors.tsv` 中 `riichi-201-next-hand-seat1` 到 `seat4` 的游標已在 (15,45)，`legacy-screens/logs/riichi.log` 五局都沒有再按 TAB）。這是上面 0.95e 那一條的實際行為。
    - 註冊或登入之後先顯示站方公告與「請按 <ENTER> 繼續.......」，按 Enter 才進入大廳（`capture/capture.sh` 的 `enter_lobby`）；開桌與加入的訊息是「*** 開桌: 底/台 500/200」「*** 小華 加入此桌」（`capture/capture.sh` 的 `seat_four`）。
  - 畫面：
    - 台型名稱的用字：「斷么九」「一盃口」「二盃口」「槓上開花」「海底撈月」「混全帶么」「純全帶么」（`tai` 第 3、4、28、5、6、25、35 項），「杠」都寫作「槓」；0.94 是「斷麼九」「一杯口」「二杯口」「杠上開花」「海底摸月」「混全帶麼」「純全帶麼」（`qkmjclient/qkmj.c:56`–`88`）。
    - 牌碼 42、43 是青發、白板（`mj_item` 第 42、43 項），0.94 相反（`qkmjclient/qkmj.c:45`）；手牌排序時青發在白板前面。
    - 橫式牌背是「▆▆」（`mj_item` 第 40 項；`riichi-101-deal-seat1`），fork 版是「▇▇」（`play-101-deal-seat1`）。
    - 最近出牌框的括號是「〔〕」，牌河框線的四個角是「╭╮╰╯」（`riichi-105-declared-seat1`）；0.94 是「（）」與「□」。
    - 「摸牌」提示是黑字白底（`legacy-screens/attrs/riichi-105-declared-seat3.txt` 第 16、17 列）；0.94 是反白。
    - 動作選擇列代號 3 的項目寫作「槓」（`riichi-101-deal-seat1` 第 14 列）；規格沿用基線的「杠」。
    - 胡牌畫面的台型列表每欄 5 項，第二欄與第一欄同一列起（`process_make` 0xE2E4–0xE2EE）；0.94 第一欄 6 項，第二欄從下一列起。
    - 金額統計各列的欄寬不同：加減號在欄 27（`riichi-114-settle-seat1`），0.94 在欄 26（`play-123-settle-seat1`）。
    - 加入牌桌的玩家名稱前沒有控制字元（`riichi-101-deal-seat2`）；0.94 fork 會顯示成「^B」等，規格已要求不得沿用。
- 分析四圈統計時順便看到、沒有納入規格的 0.95 行為（整理自 `add-qkmj-four-round-stats-baseline-specs` 的 design.md 附錄 D）。位址同樣是 `legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd` 的反組譯，可以用 `docs/qkmj-rules/tools/verify_rounds.py -v` 與 `aout_dis.py` 重現；`rounds-` 開頭的是 0.95p5 的快照。
  - 有人離開牌桌時，其他人留在打牌畫面，只清掉離開者在右欄的名稱與金額，並結束牌局（`process_msg` 0xC158–0xC258：0xC16E 引用「%s 離開此桌」，0xC1A9 把牌局標成不在進行中）。當時若停在四圈統計的繼續模式，模式會保留；其他模式一律設回對話（0xC1B3 的比較與 0xC1BC）。0.94 與基線是回到大廳畫面；規格依基線，四圈統計也不保留（`qkmj-rules/match-progression`「中止時不公布四圈統計」）。
  - 每局開始時在牌桌中央顯示圈風與局數：`new_game` 在 0x17F8 呼叫 `show_game`（0x61E0），把「%s 風 %s 局」寫在牌桌視窗的 (8,22)，也就是畫面的 (8,24)；連莊數不是零時，在視窗 (9,25) 多寫一列「連 莊」。發完牌的快照（例如 `rounds-301-new-hand-seat1`）上已經看不到這兩列。
  - 「開始新的牌局...」在整個執行檔只有一處引用（`process_key` 0x52AA），就是四圈統計畫面上的確認（`rounds-210-confirmed-enter`）。
  - 確認四圈統計時，程式把自己記的圈風、莊家、連莊數再設成東風圈、1 號、0（`process_key` 0x51E0、0x51EA、0x51F4）。這些值在顯示統計之前就已經是這樣，沒有可觀察的效果。
  - 確認四圈統計之後，輸入模式回到對話，下一局開始時仍在對話模式，要按 TAB 才進入打牌模式（`rounds-301-new-hand-seat1`、`rounds-302-new-hand-play-mode-seat1`）；平常的每一局則留在原本的模式。這與規格「進入打牌畫面」的規定一致。
- 原版的除錯指令 /NUM、/NEW、/SHOW、/EXEC，以及作弊鍵：**不得沿用**

**原版依據**：0.95 版的說明文件已轉成 UTF-8，放在 [`legacy-docs/readme.txt`](legacy-docs/readme.txt)、[`legacy-docs/qkmj.faq.txt`](legacy-docs/qkmj.faq.txt)、[`legacy-docs/qkmj.hlp.txt`](legacy-docs/qkmj.hlp.txt)；原作者的修改紀錄是 `legacy/QKMJ/CHANGES`；0.95p5 的文字取自執行檔 `legacy/qkmj95p5-linux`；0.95p4 的位址取自 `legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd`，`riichi-`、`rounds-` 開頭的快照是實際執行 0.95p5 擷取的（見 [`legacy-screens/README.md`](legacy-screens/README.md)「聽牌宣告的快照（0.95p5）」與「四圈統計的快照（0.95p5）」）。0.94 對這些指令的實際反應見 [`lobby-18-beep-note-admin-legacy`](legacy-screens/lobby-18-beep-note-admin-legacy.txt)。

## 附錄 G：原版的產品背景

規格以外、但新專案需要知道的事。出處是 `README.md`、`Dockerfile`、`legacy/QKMJ/readme.txt`（0.95 說明文件）、`legacy/qkmj.faq`（第 9 節「關於作者」）、`qkmjserver/mjgps.h`、`qkmjserver/mjgps.c`、`qkmjserver/mjrec.c`。引文的標點略作調整。

### G.1 交付方式

- **原作者時代**：玩家依自己的機器下載執行檔（SunOS、Linux、FreeBSD 等十多種）。沒有工作站帳號的人，可以連到提供 QKMJ 的 BBS 站或公用帳號（readme 4.1.3 列了近二十個站）。
- **fork 版**：`Dockerfile` 把用戶端放在伺服器上執行，以 telnet 與 WebSocket 轉接對外提供；`README.md` 的用法是啟動容器後用 `ws://` 或 `telnet://` 連線。玩家不需要安裝任何程式，用瀏覽器或 telnet 連進去就是遊戲畫面。
- **對規格的影響**：
  - 這是 `terminal-environment` 的選型準則「遠端遊玩」所指的實際情境，也是這個 fork 目前的產品形態。
  - 所有玩家的用戶端都在同一台機器、同一個系統帳號下執行，玩家沒有自己的設定檔；偏好設定要能跟著遊戲帳號走。
  - 用戶端送給伺服器的「本機帳號名稱」與連線來源，在這種模式下對每個人都一樣，原版依帳號與主機封鎖的做法也就無法區分玩家。

### G.2 既有資料

fork 版的資料放在 `/var/qkrecord/`（容器的資料卷）：

| 檔案 | 內容 |
|---|---|
| `qkmj.rec` | 玩家帳號，固定長度的二進位紀錄，第 N 筆就是 id 為 N 的帳號 |
| `qkmj_game.log` | 每次胡牌的紀錄（JSON 形式的文字，逐筆附加） |
| `news.txt` | 登入時顯示的公告 |
| `baduser.txt` | 封鎖名單 |
| `qkmj.log` | 伺服器記錄檔 |

`qkmj.rec` 每筆紀錄的欄位（`qkmjserver/mjgps.h` 的 `struct player_record`）：

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | unsigned int | 帳號編號，也是紀錄在檔案中的位置 |
| name | char[20] | 名稱，Big5 編碼，用戶端限制 10 個位元組；第一個位元組為 0 表示帳號已刪除 |
| password | char[15] | 傳統 DES `crypt()` 的結果（13 個字元），密碼只有前 8 個字元有效；管理工具的「重設密碼」會把這個欄位清成空字串 |
| money | long | 金額，可以是負數 |
| level | int | 未見使用 |
| login_count、game_count | int | 上線次數、已玩局數 |
| regist_time、last_login_time | long | 註冊時間、上次登入時間（Unix 時間） |
| last_login_from | char[60] | 「本機帳號@主機」 |

匯入時要注意：`long` 的長度隨編譯平台而不同（4 或 8 個位元組），要用產生檔案的同一種平台解讀；名稱要從 Big5 轉成 Unicode；舊密碼只能在玩家登入時驗證，驗證通過後換成新的雜湊；`last_login_from` 依 `qkmj-rules/economy` 不應沿用。

### G.3 使用規範

readme 第 7 節的內容：

- 請在開桌前使用 /note 公告這桌的一些說明。
- 加入一桌後，請至少玩一圈，等每個人都當過莊家後再離開。
- 如果有事要離開，請事先聲明，切勿直接 /quit。
- 遇到有人連莊，最好不要胡莊家以外的人。
- 使用 modem、bbs，或是一些來自網路比較慢的使用者，請不要加入速度較快的桌。
- 不可一人在同一桌開兩個以上的視窗同時打牌（不同桌沒有關係）。
- 原則上一人使用一個帳號，請勿隨意申請，以免增加 server 負擔。

其中兩件事是公平性問題，原版只靠規範約束，沒有任何機制：同一個人在同一桌佔多個座位；以及用另一個帳號故意輸錢給自己（readme 4.2.2 提到「有人用你的帳號送錢」）。金額有排名意義（`qkmj-rules/economy`），新專案要決定是否防範。

### G.4 定位與設計理由

- **定位**（readme 第 1 節）：網路休閒麻將，不賭錢，「根據自己的分數進而可知道自己的實力究竟如何」。
- **宣告為什麼由電腦判斷**（原作者在 `legacy/qkmj.faq` 第 9 節的自述）：「因為每個人打牌的速度不一樣，網路速度也有快有慢，無法做到像真正的打牌一樣吃、碰完全都由自己來決定。因此在 QKMJ 中的設計是交由電腦判斷，再讓玩家選則是否要吃、碰。」
- **畫面**（同一節）：「用文字模式要如何完整的把資訊呈現在畫面上，關於畫面的設計，是經過一次又一次的修改與設計才完成的。」
- **門風由開門決定**：0.95p5 用戶端內建的說明以「莊家（東家）由對面的西家開門」為例，從開門的一家起算各家的花牌台。資訊欄的「門風」因此每局都可能不同，也與玩家名單上依座位稱呼的「東家、南家」無關。
- **同桌不能私下通訊**：0.94 把同桌的 /MSG 改成公開對話，0.95g 又修正 /query 的同類問題，目的是防止同桌串通（`qkmj-ux/session` 予以保留）。

### G.5 致謝與授權

- 原作者：吳先祐（sywu）。QKMJ 是他大學三、四年級的專題；寫說明文件時他就讀交大資訊工程研究所。
- fork：TonyQ 從 0.94 Beta 分支；gjchen 加上 WebSocket 轉接與容器化（`README.md`）。
- readme 第 8 節的致謝名單：葉義雄老師（支持與鼓勵）、陳紹俊（PowerBBS 作者，技術支援）、黃彬先（程式架構、畫面設計的建議與測試；QKMJ 這個名字是他建議的）、張立璿、黃正志（多方面的幫忙與鼓勵）、吳軒豪（鼓勵與建議）。
- 授權：repo 沒有 LICENSE 檔，原版文件也沒有授權聲明。

### G.6 管理與營運

- **帳號管理工具**（`mjrec`）：依編號或名稱查詢、列出全部、列出金額高於或低於某值的帳號；刪除帳號；改名、重設密碼、改金額。原作者說明：「如果你發現辛苦賺來的錢都不見了，而且是 bug 所造成的，那你可以 mail 給作者，幫你把錢加回來。」
- **伺服器設定**：公告檔、封鎖名單、人數已滿時列出其他伺服器的清單；fork 版的同時上線上限（`LOGIN_LIMIT`）為 200 人。
- **原作者時代的營運**：伺服器每小時檢查一次是否還在運作；美國、大陸、香港另設伺服器給當地玩家使用。

### G.7 原版已知的痛點

readme 第 4 節列出的常見問題，可以當作新專案的驗收反例：

- 所有打牌與對話訊息都由桌長轉送，「如果桌長來自網路較慢的地方，那大家打牌及交談的速度也會跟著變慢」。
- 「有時一桌會有五人」：原作者承認是系統的 bug，建議大家全部離開再重開。
- 網路很慢的玩家會被踢出系統。
- 要先下 `stty pass8` 才能輸入中文；畫面出現亂碼時要切換中英文模式或按 Ctrl-L，而 Ctrl-L 會讓彩色暫時消失。
- 玩家不知道自己正在過水，以為系統出錯。

另外，擷取畫面時確認原版在現在的 64 位元 Linux 上直接建置會有兩個嚴重的問題（細節見 `docs/qkmj-ux/capture/README.md`）：內附的舊版 ncurses 標頭檔與系統的函式庫不相容，畫面上所有空白都會消失；伺服器產生密碼雜湊的程式少了一個結尾字元，新版的 crypt 函式庫會拒絕，註冊之後的帳號再也登不進去。新專案若打算讓舊版與新版並行一段時間，要先處理這兩點。

**原版依據**：各小節開頭已列出文件與原始碼的出處。fork 版玩家實際看到的進場畫面是 [`account-09-registered`](legacy-screens/account-09-registered.txt)；在現在的 Linux 上建置原版要做的調整見 [`capture/README.md`](capture/README.md)。
