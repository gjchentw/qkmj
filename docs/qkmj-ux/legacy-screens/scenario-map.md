# 規格情境與原版依據的對照

這份表由 docs/qkmj-ux/capture/map_scenarios.py 依 scenario_map.tsv 產生，請不要直接修改。快照的讀法見 README.md。

共 351 個情境（`qkmj-ux` 十份規格 278 個，`qkmj-rules` 與聽牌宣告、四圈統計有關的 73 個）：270 個有原版快照，51 個依原始碼或反組譯，30 個是原版沒有對應的新要求。依命名空間分開算（快照、原始碼、新要求）：`qkmj-ux` 231、25、22；`qkmj-rules` 39、26、8。

- **快照**：有原版畫面可以對照。`riichi-`、`rounds-` 開頭的快照來自 0.95p5，其餘來自 0.94。說明欄若寫「原版的反例」，表示快照呈現的是規格要求不得沿用的原版行為。
- **原始碼**：擷取不到這個情境，依原始碼（0.94）或 0.95 版執行檔的反組譯撰寫，說明欄附上位置。反組譯的位址都指 0.95p4，細節見 docs/qkmj-rules/riichi-trace.md（聽牌宣告）與 docs/qkmj-rules/rounds-trace.md（四圈統計）。
- **新要求**：重製版的新要求，原版沒有對應的行為，或規格刻意不沿用原版的做法。

`qkmj-rules` 只列出聽牌宣告（`ready-declaration`），以及因為聽牌宣告或四圈統計而修改或新增的 requirement；規則規格其餘情境的依據見 docs/qkmj-rules/legacy-trace.md。

## qkmj-ux/terminal-environment

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 純文字終端即可完整遊玩 | 只用鍵盤完成一局 | 快照 | `account-09-registered`、`play-123-settle-seat1`；所有快照都只用按鍵產生，動作紀錄見 logs/play.log |
| 純文字終端即可完整遊玩 | 遠端終端工作階段 | 新要求 | 原版讓玩家以 telnet 或瀏覽器連到伺服器上的用戶端；擷取環境本身就是 tmux 裡的終端工作階段 |
| 不得沿用 cp950 的位元組等於欄寬假設 | 以顯示寬度定位 | 快照 | `evidence-ambiguous-width`、`evidence-byte-grid`；原版的反例：以位元組數定位，同一段輸出轉成 UTF-8 後右側整個位移 |
| 不得沿用 cp950 的位元組等於欄寬假設 | 拆字做直式牌 | 快照 | `play-101-deal-seat1`；原版以位元組把牌名切成上下兩半（qkmjclient/screen.c 的 show_card）；快照是切開後的結果 |
| 不得沿用 cp950 的位元組等於欄寬假設 | 與舊資料互通 | 新要求 | 原版的公告檔與名稱都是 Big5；capture.sh 以 iconv 產生公告檔 |
| 依 Unicode 字寬規則計算顯示寬度 | 框線在 UTF-8 終端對齊 | 快照 | `evidence-ambiguous-width`；原版的反例：框線被算成 1 欄，右欄往左擠、框線斷開 |
| 依 Unicode 字寬規則計算顯示寬度 | 終端把 Ambiguous 字元顯示為 2 欄 | 快照 | `play-101-deal-seat1`；所有快照都是「每個非 ASCII 字元 2 欄」的格點，相當於這種終端看到的畫面 |
| 依 Unicode 字寬規則計算顯示寬度 | 純 ASCII 後備 | 新要求 | 原版沒有這個模式 |
| 顏色能力分層且資訊不只靠顏色 | 無色模式 | 原始碼 | 原版在無色時把牌河的第 2、4 排改成粗體（qkmjclient/qkmj.c:296–303），但變數 color 固定為 1（qkmj.c:223），無色模式實際上不會啟用 |
| 顏色能力分層且資訊不只靠顏色 | 高色彩終端 | 新要求 | 原版只用 8 色，屬性見 attrs/play-101-deal-seat1.txt |
| 80×24 基線尺寸與尺寸調整 | 剛好 80×24 | 快照 | `play-101-deal-seat1`；擷取視窗就是 80×24，六個區域都在畫面內 |
| 80×24 基線尺寸與尺寸調整 | 終端太小 | 新要求 | 原版不處理終端尺寸 |
| 80×24 基線尺寸與尺寸調整 | 調整視窗大小 | 新要求 | 原版不處理終端尺寸改變 |
| 手動重繪完整還原畫面 | 被外部輸出打亂後重繪 | 快照 | `play-611-input-full`、`play-613-back-to-play`；原版的反例：按 Ctrl-L 之後文字還在，但顏色與粗體全部消失（attrs 從 50 段剩 2 段） |
| 技術選型必須重新評估 | 新專案提出實作技術 | 新要求 | 給新專案的流程要求 |
| 技術選型必須重新評估 | 引用本規格要求特定技術 | 新要求 | 給新專案的流程要求 |

## qkmj-ux/tile-glyphs

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 每張牌以兩個全形字表示 | 數字牌 | 快照 | `play-101-deal-seat1`、`play-122-win-seat1`；直式見自己的手牌，橫式見亮牌後左右兩側 |
| 每張牌以兩個全形字表示 | 字牌 | 快照 | `play-304-exhausted-seat2`；亮牌後右側是東風、南風、西風、北風、紅中、白板、青發 |
| 每張牌以兩個全形字表示 | 全部牌種都可區分 | 快照 | `play-304-exhausted-seat1`、`play-304-exhausted-seat2`、`play-304-exhausted-seat3`、`play-304-exhausted-seat4`；完整的牌名表見 qkmjclient/qkmj.c:40–46 |
| 直式牌佔兩欄兩列 | 自己的手牌 | 快照 | `play-101-deal-seat1` |
| 橫式牌佔四欄一列 | 下家攤牌 | 快照 | `play-122-win-seat1`；亮牌後欄 52–55 每列一張橫式牌 |
| 依花色上色 | 預設配色 | 快照 | `play-101-deal-seat1`；屬性檔列出萬紅、索綠、筒青、風黃、三元洋紅、牌背綠 |
| 無色彩時仍可辨識 | 單色終端 | 快照 | `play-613-back-to-play`；Ctrl-L 之後顏色消失的畫面等於單色顯示，牌面與牌背仍可分辨 |
| 牌背顯示未公開的牌 | 對家 16 張 | 快照 | `play-101-deal-seat1` |
| 花牌以單字顯示 | 補出兩張花 | 快照 | `play-118-flower-after-kong-seat4`；自己的花牌區是梅、蘭、竹 |
| 手牌依固定順序排列 | 排序結果 | 快照 | `play-101-deal-seat1`；萬、索、筒、風、三元 |

## qkmj-ux/table-screen

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 打牌畫面的六個區域 | 四人到齊 | 快照 | `play-101-deal-seat1` |
| 自己永遠在下方 | 自己坐南 | 快照 | `play-101-deal-seat2`；羅盤：下南、右西、上北、左東 |
| 自己永遠在下方 | 自己坐北 | 快照 | `play-101-deal-seat4`；羅盤：下北、右東、上南、左西 |
| 自己的手牌區與選牌代號 | 開局莊家 17 張 | 快照 | `play-101-deal-seat1` |
| 自己的手牌區與選牌代號 | 碰牌之後 | 快照 | `play-109-pong-seat4` |
| 其他三家的牌區 | 下家碰牌 | 快照 | `play-109-pong-seat3`；大頭是阿土的下家 |
| 其他三家的牌區 | 對家暗槓 | 快照 | `play-113-concealed-kong-seat3`；小明是阿土的對家 |
| 共用牌河 | 出牌加到牌河 | 快照 | `play-104-discard-seat1`、`play-303-river-seat1` |
| 共用牌河 | 被吃走的牌 | 快照 | `play-107-chow-seat2` |
| 各家花牌區 | 對家補花 | 快照 | `play-101-deal-seat1`；對家的秋在 (3,32) |
| 牌局資訊欄 | 有人摸牌 | 快照 | `play-110-draw-prompt-seat1`、`play-111-check-concealed-kong`；摸牌前「剩５８張」，摸牌後「剩５７張」 |
| 牌局資訊欄 | 換莊 | 快照 | `play-123-settle-seat1`、`play-201-deal-seat1`；「東風東局」變成「東風南局」 |
| 玩家名單與莊家標記 | 莊家標記 | 快照 | `play-201-deal-seat1` |
| 動作選擇列與最近出牌提示 | 對家出牌 | 快照 | `play-104-discard-seat3`；「對家打（四索）」 |
| 動作選擇列與最近出牌提示 | 六個動作 | 快照 | `riichi-101-deal-seat1` |
| 方位羅盤與思考時間 | 輪替 | 快照 | `play-109-pong-seat1`、`play-110-draw-prompt-seat1`；反白從上家 (21,64) 移到自己 (22,66) |
| 方位羅盤與思考時間 | 思考時間 | 快照 | `play-104-discard-seat1`；出牌前是「0:00」（play-102-throw-default），出牌後 (23,64) 的計時增加 |
| 訊息區與對話輸入列 | 打牌時收到對話 | 快照 | `play-604-talk-sent-seat3` |

## qkmj-ux/input-controls

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 單一焦點的輸入模式 | 打牌模式的游標 | 快照 | `play-102-throw-default`、`play-103-throw-moved` |
| 單一焦點的輸入模式 | 動作選擇模式的游標 | 快照 | `riichi-111-check-win`、`riichi-112-check-cursor-on-win`、`play-111-check-concealed-kong`、`play-112-check-cursor-on-kong`；0.95p5：游標從「無」(13,59) 移到「胡」(13,71)；0.94 的兩張是五項的排法 |
| 單一焦點的輸入模式 | 繼續模式的游標 | 快照 | `rounds-203-continue-mode`；游標在 (16,21) |
| TAB 在對話與遊戲操作之間切換 | 選擇動作時先講話 | 快照 | `play-605-check-while-talking`、`play-606-check-after-tab`、`play-607-talk-again` |
| TAB 在對話與遊戲操作之間切換 | 在四圈統計畫面來回切換 | 快照 | `rounds-203-continue-mode`、`rounds-205-back-to-talk`、`rounds-207-continue-ctrl-l`；游標依序在 (16,21)、(23,11)、(16,21)；回到對話模式時提示還在，沒有出現「開始新的牌局...」 |
| 打字時不搶焦點 | 打字中可以碰牌 | 快照 | `play-605-check-while-talking`、`play-606-check-after-tab` |
| 摸牌鍵 | 按 Enter 摸牌 | 快照 | `play-110-draw-prompt-seat1`、`play-111-check-concealed-kong` |
| 左右選牌並循環 | 從最左邊往左 | 原始碼 | `play-103-throw-moved`；快照只有往左三格；兩端循環見 qkmjclient/input.c:57–80 |
| 左右選牌並循環 | 不是自己出牌 | 原始碼 | qkmjclient/input.c:59、71 |
| 出牌與代號快速出牌 | 代號出牌 | 快照 | `play-104-discard-seat1`；擷取腳本按代號 F 的鍵打出四索，動作紀錄見 logs/play.log |
| 出牌與代號快速出牌 | 大寫代號 | 新要求 | 原版只接受小寫（qkmjclient/input.c:37） |
| 動作選擇按鍵 | 直接按數字 | 快照 | `play-108-discard-seat4`、`play-109-pong-seat4` |
| 動作選擇按鍵 | 不能執行的動作 | 原始碼 | qkmjclient/input.c:263–264 |
| 動作選擇按鍵 | 別人出牌的提示中按 5 | 原始碼 | 反組譯 0.95p4 process_key 0x415E–0x416B：選到「聽」時要求還沒宣告而且輪到自己出牌，否則忽略 |
| 吃法選擇按鍵 | 兩種吃法 | 快照 | `play-105-eat-choice`、`play-106-eat-choice-moved`、`play-107-chow-seat2`；快照是三種吃法 |
| 吃法選擇按鍵 | 只有一種吃法 | 原始碼 | qkmjclient/input.c:320–326 |
| 輸入列編輯 | 刪除中文字 | 快照 | `lobby-34-backspace-half-char`；原版的反例：按一次 Backspace 只刪掉半個字 |
| 輸入列編輯 | 輸入中文 | 快照 | `play-603-talk-typed`；擷取腳本直接送出 Big5 位元組；原版的玩家要先下 stty pass8 |
| 輸入歷史 | 叫出上一個指令 | 快照 | `lobby-35-history-up`、`lobby-36-history-up-twice`、`lobby-37-history-down` |
| 送出內容的解讀 | 送出指令 | 快照 | `lobby-19-input-typed`、`lobby-03-help` |
| 問答輸入 | 輸入密碼 | 快照 | `account-06-password-masked` |
| 按 Enter 繼續 | 結算後繼續 | 快照 | `play-123-settle-seat1`；只接受 Enter：qkmjclient/screen.c:114–127 |
| 全域按鍵 | 用指令離開 | 快照 | `lobby-01-quit`、`lobby-39-exit`；同桌的離開通知見 session-18-leave-during-play-host |
| 方向鍵的替代按鍵 | 沒有方向鍵 | 快照 | `play-112-check-cursor-on-kong`、`play-106-eat-choice-moved`；擷取腳本用「.」移動游標 |
| 方向鍵的替代按鍵 | CR LF | 原始碼 | qkmjclient/input.c:542–556 |
| 繼續模式的按鍵 | 沒按 TAB 就按 Enter | 快照 | `rounds-201-stats-seat2`、`rounds-202-enter-without-tab`；按鍵前後的文字、屬性與游標完全相同 |
| 繼續模式的按鍵 | 按 TAB 再按 Enter | 快照 | `rounds-203-continue-mode`、`rounds-210-confirmed-enter`；小明按 TAB 再按 Enter：提示換成「開始新的牌局...」，游標回到 (23,11) |
| 繼續模式的按鍵 | 用 Space 確認 | 快照 | `rounds-211-confirmed-space`；小華在繼續模式按 Space，結果與按 Enter 的 rounds-210-confirmed-enter 相同 |
| 繼續模式的按鍵 | 繼續模式按其他鍵 | 快照 | `rounds-203-continue-mode`、`rounds-204-continue-other-keys`；按 a、3 與四個方向鍵，畫面與游標都不變 |
| 繼續模式的按鍵 | 繼續模式按 Ctrl-L | 新要求 | `rounds-207-continue-ctrl-l`；原版的反例：繼續模式按 Ctrl-L 沒有反應，擷取工具事先寫在第 3 列的記號「####」還留在畫面上（process_key 只有 0x4FF0 一處呼叫 redraw_screen）。規格依「全域按鍵」要求重繪 |
| 繼續模式的按鍵 | 先講話再確認 | 快照 | `rounds-208-talk-typed`、`rounds-209-talk-sent-seat4`、`rounds-209-talk-sent-seat1`、`rounds-212-three-confirmed-seat4`、`rounds-301-new-hand-seat4`；大頭送出「打完一將了」，同桌的小明看到這句話；之後大頭才按 TAB 與 Enter 確認，下一局開始 |
| 繼續模式的按鍵 | 統計畫面出現時正在打字 | 快照 | `rounds-106-typing-during-hand`、`rounds-201-stats-seat4`、`rounds-208-talk-typed`；大頭在最後一局打了「打完」沒有送出。胡牌畫面與金額統計的提示暫時蓋住輸入欄；統計畫面出現後輸入欄仍是「打完」、游標仍在 (23,15)，接著把整句打完 |

## qkmj-ux/hand-presentation

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 開局畫面 | 自己是莊家 | 快照 | `play-101-deal-seat1` |
| 開局畫面 | 自己不是莊家 | 快照 | `play-101-deal-seat2`；莊家是上家，(17,2) 多一張牌背 |
| 開局自動補花 | 開局手上有花 | 快照 | `play-101-deal-seat4` |
| 回合指示 | 輪到對家 | 快照 | `play-202-draw-prompt-seat1` |
| 輪到自己摸牌的提示 | 無人吃碰後輪到自己 | 快照 | `play-110-draw-prompt-seat1` |
| 出牌的公開 | 自己出牌 | 快照 | `play-104-discard-seat1` |
| 摸到花牌自動補花 | 自己摸到花 | 快照 | `play-118-flower-after-kong-seat4`；加入牌桌的玩家會自動補牌 |
| 摸到花牌自動補花 | 桌長摸到花 | 快照 | `play-119-flower-drawn-seat1`；原版的反例：桌長補花後又出現一次「摸牌」提示 |
| 可執行動作的提示 | 對家打出可碰的牌 | 快照 | `play-108-discard-seat4` |
| 可執行動作的提示 | 自摸 | 快照 | `play-203-check-self-draw` |
| 可執行動作的提示 | 沒有任何動作 | 快照 | `play-104-discard-seat3` |
| 等所有人決定後才公布結果 | 碰與吃同時 | 原始碼 | 示範牌局沒有安排兩家同時宣告；qkmjclient/qkmj.c:840–868 |
| 吃碰槓的公開 | 別人吃牌 | 快照 | `play-107-chow-seat1` |
| 吃碰槓的公開 | 加槓 | 快照 | `play-117-added-kong-seat4` |
| 胡牌畫面 | 放槍胡 | 快照 | `play-122-win-seat1`、`play-122-win-seat2`、`play-122-win-seat3`、`play-122-win-seat4` |
| 胡牌畫面 | 自摸 | 快照 | `play-204-win-self-draw-seat1` |
| 金額統計 | 東家自摸 | 快照 | `play-205-settle-seat1`；莊家（南家）自摸；原版的玩家名單要到下一局才更新（play-301-deal-seat1） |
| 海底流局 | 摸到海底沒人胡 | 快照 | `play-304-exhausted-seat1`；最後一張補了花，張數變成負數，顯示成「剩０  張」 |
| 局間節奏 | 有人還沒按 | 原始碼 | qkmjclient/checkscr.c:323–327、qkmjclient/qkmj.c:844 |
| 局間節奏 | 四圈統計畫面上有人還沒確認 | 快照 | `rounds-212-three-confirmed-seat1`、`rounds-212-three-confirmed-seat3`、`rounds-212-three-confirmed-seat4`、`rounds-301-new-hand-seat1`；小明、阿土停在「開始新的牌局...」，大頭的畫面還是「[ ] <- 在此按鍵繼續」；大頭確認後才發下一局的牌 |
| 提醒 | 提醒已關閉 | 快照 | `lobby-18-beep-note-admin-legacy`；響鈴本身不在畫面上：qkmjclient/misc.c:31–41 |
| 提醒 | 終端無法發聲 | 新要求 | 原版只有響鈴 |
| 四圈統計 | 打完北風圈 | 快照 | `rounds-107-last-hand-win-seat1`、`rounds-108-last-hand-settle-seat1`、`rounds-201-stats-seat1`；示範的最後一局是閒家（阿土）自摸。統計畫面出現時終端沒有響鈴（logs/rounds.log 記錄「出現時響鈴 0 次」）；資訊欄仍是「北風北局」「連 １ 莊」 |
| 四圈統計 | 還沒打完一將 | 快照 | `rounds-102-south-round-end`、`rounds-101-east-round-end`、`rounds-103-west-round-end`、`rounds-104-north-dealer-win`；東、南、西風圈的最後一局，以及北風圈 4 號座位做莊而莊家胡牌的那一局：小明在金額統計按 Enter 之後都沒有出現四圈統計畫面 |
| 四圈統計 | 統計畫面上有人說話 | 快照 | `rounds-209-talk-sent-seat1`、`rounds-209-talk-sent-seat2`；訊息區多了「<大頭> 打完一將了」，第 0–17 列的統計畫面不變；小華在繼續模式，游標仍在 (16,21) |
| 四圈統計 | 統計畫面上重繪 | 快照 | `rounds-206-redraw`；對話模式按 Ctrl-L：文字與屬性都與重繪之前相同，擷取工具事先寫在第 3 列的記號被清掉，可見確實重畫過。繼續模式見 input-controls「繼續模式的按鍵」的情境「繼續模式按 Ctrl-L」 |
| 四圈統計 | 確認之後繼續打 | 快照 | `rounds-301-new-hand-seat1`、`rounds-301-new-hand-seat2`、`rounds-301-new-hand-seat3`、`rounds-301-new-hand-seat4`；資訊欄是「東風東局」「連 ０ 莊」，莊家標記在東家（小明），四個人的座位不變 |

## qkmj-ux/preferences

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 啟動時載入偏好設定 | 沒有設定檔 | 快照 | `account-01-name-prompt` |
| 啟動時載入偏好設定 | 設定中有未知項目 | 快照 | `account-20-rc-auto-login`；設定檔有一列「color red」 |
| 預設名稱與自動登入 | 已設定名稱與憑證 | 快照 | `account-20-rc-auto-login` |
| 預設名稱與自動登入 | 只設定名稱 | 快照 | `account-19-rc-name-prefilled` |
| 連線目標 | 啟動參數優先 | 原始碼 | qkmjclient/qkmj.c:1017–1027；擷取時都以參數指定伺服器 |
| 預設牌桌附註 | 開桌時自動帶附註 | 快照 | `account-21-rc-note` |
| 提醒開關 | 查詢狀態 | 快照 | `lobby-18-beep-note-admin-legacy` |
| 提醒開關 | 關閉提醒 | 快照 | `lobby-18-beep-note-admin-legacy` |
| 牌面配色自訂 | 改筒子顏色 | 新要求 | 0.95 說明檔的功能，0.94 沒有 |
| 顯示模式偏好 | 保存 ASCII 模式 | 新要求 | 原版沒有這個模式 |

## qkmj-ux/session

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 連線與登入的狀態機 | 新玩家第一次登入 | 快照 | `account-01-name-prompt`、`account-04-new-user-confirm`、`account-06-password-masked`、`account-08-password-confirm`、`account-09-registered` |
| 登入完成前不處理指令 | 在名稱提示輸入指令 | 原始碼 | qkmjclient/qkmj.c:746–759，回答直接當成名稱送出 |
| 連線與啟動訊息 | 伺服器沒開 | 快照 | `account-22-server-down`；結束前的最後畫面 |
| 結束時的說明留在終端上 | 伺服器沒開 | 快照 | `account-22-server-down`；原版的反例：說明只出現在結束前的畫面 |
| 結束時的說明留在終端上 | 密碼連錯三次 | 快照 | `account-16-three-wrong-passwords`；原版的反例：沒有任何說明 |
| 名稱輸入 | 直接按 Enter | 快照 | `account-02-name-empty` |
| 名稱輸入 | 名稱含空白 | 快照 | `account-18-name-with-space`；原版的反例：顯示「Invalid username!」後中斷 |
| 既有帳號輸入密碼 | 打錯一次 | 快照 | `account-11-wrong-password` |
| 既有帳號輸入密碼 | 連錯三次 | 快照 | `account-16-three-wrong-passwords` |
| 新名稱當場註冊 | 註冊新帳號 | 快照 | `account-04-new-user-confirm`、`account-09-registered` |
| 新名稱當場註冊 | 不想用這個名稱 | 快照 | `account-05-rename-prompt` |
| 新名稱當場註冊 | 名稱已被別人註冊 | 快照 | `account-10-password-prompt` |
| 重複登入 | 踢掉舊連線 | 快照 | `account-12-duplicate-login`、`account-13-duplicate-login-yes`、`account-14-killed-by-duplicate` |
| 伺服器拒絕進入 | 人數已滿 | 原始碼 | 上限是 200 人，qkmjserver/mjgps.c:826 |
| 被伺服器中斷連線 | 被管理者踢下線 | 快照 | `account-14-killed-by-duplicate`；同樣是被伺服器中斷，顯示「Closed by QKMJ Server.」；/kill 見 qkmjserver/mjgps.c |
| 修改密碼 | 修改成功 | 快照 | `lobby-20-passwd-old`、`lobby-22-passwd-new`、`lobby-24-passwd-changed` |
| 玩家位置的狀態機 | 牌局中有人離開 | 快照 | `session-17-leave-during-play`、`session-18-leave-during-play-host`、`session-19-leave-during-play-member` |
| 各位置可用的指令 | 成員想開桌 | 快照 | `session-02-serv-join-at-table`；快照是桌長；成員走同一段程式（qkmjclient/command.c:255–258） |
| 牌桌的狀態機 | 打牌中桌長離開 | 快照 | `session-20-close-during-play-host`、`session-21-close-during-play-member` |
| 座位分配 | 中間有人離開後補位 | 原始碼 | qkmjclient/socket.c:132–140 |
| 牌桌人數只計入已入座的玩家 | 加入時連線失敗 | 新要求 | 原版在收到加入要求時就把人數加一（qkmjserver/mjgps.c:993–1044） |
| 大廳畫面 | 查詢結果 | 快照 | `lobby-05-player-lurker` |
| 登入後的進場訊息 | 公告很長 | 原始碼 | fork 版伺服器不會觸發分頁；qkmjclient/screen.c:757–783 |
| 斜線指令的解析 | 大小寫 | 快照 | `lobby-04-unknown-talk-empty-table`；輸入的是「/Free」與「/TABLE」 |
| 斜線指令的解析 | 未知指令 | 快照 | `lobby-04-unknown-talk-empty-table` |
| 查詢類指令 | 用別名查線上玩家 | 快照 | `lobby-05-player-lurker`；第二組列表是 /list 的結果 |
| 牌桌類指令 | 用簡寫開桌 | 原始碼 | 擷取時用的是 /serv；簡寫見 qkmjclient/command.c:248–249 |
| 溝通與個人指令 | 用 /exit 離開 | 快照 | `lobby-39-exit` |
| /HELP 的內容 | 查看說明 | 快照 | `lobby-03-help` |
| 管理者指令 | 一般玩家試用廣播 | 快照 | `lobby-18-beep-note-admin-legacy`；/broadcast 與 /kill 都沒有任何回應 |
| 不沿用的指令 | 輸入除錯指令 | 快照 | `lobby-18-beep-note-admin-legacy`；原版的反應：/sit、/preserve1 有訊息，/login、/exec、/show 沒有反應 |
| 線上玩家列表 | 三人在線 | 快照 | `lobby-05-player-lurker`；快照是四人 |
| 牌桌與空桌列表 | 有一桌已滿 | 快照 | `session-16-table-full` |
| 閒置玩家列表 | 找人湊桌 | 快照 | `lobby-06-table-free-lurker` |
| 尋找玩家 | 對方在牌桌內 | 快照 | `lobby-08-find` |
| 玩家狀態 | 新手查自己 | 快照 | `lobby-07-stat` |
| 牌桌成員查詢 | 查自己這桌 | 快照 | `lobby-10-who-own-table` |
| 私訊 | 私訊不同桌的玩家 | 快照 | `lobby-11-msg-sender`、`lobby-12-msg-receiver` |
| 私訊 | 私訊同桌的玩家 | 快照 | `lobby-13-msg-same-table-sender`、`lobby-14-msg-same-table-receiver` |
| 邀請 | 邀請成功 | 快照 | `lobby-15-invite-sender`、`lobby-16-invite-receiver` |
| 邀請 | 不在牌桌時邀請 | 快照 | `lobby-16-invite-receiver`、`lobby-17-invite-from-idle`；原版的反例：對方收到一張不存在的牌桌的邀請 |
| 開桌 | 開桌成功 | 快照 | `session-01-serv`、`lobby-06-table-free-lurker` |
| 開桌 | 金額不足 | 原始碼 | qkmjserver/mjgps.c:1076–1090 |
| 加入牌桌 | 加入成功 | 快照 | `session-04-join-member`、`session-05-join-host` |
| 無法加入時的說明 | 牌桌已滿 | 快照 | `session-16-table-full` |
| 無法加入時的說明 | 桌長名稱打錯 | 快照 | `session-03-join-not-found` |
| 湊滿四人自動開打 | 第四人加入 | 快照 | `play-101-deal-seat1`、`play-101-deal-seat2`、`play-101-deal-seat3`、`play-101-deal-seat4` |
| 牌桌附註 | 桌長設定附註 | 快照 | `lobby-06-table-free-lurker` |
| 牌桌附註 | 開桌前先設定附註 | 快照 | `lobby-06-table-free-lurker`；小華先 /note 再 /serv |
| 同桌對話 | 打牌中聊天 | 快照 | `play-604-talk-sent-seat1`、`play-604-talk-sent-seat3` |
| 同桌對話 | 在大廳說話 | 快照 | `lobby-04-unknown-talk-empty-table`；原版的反例：只顯示在自己的畫面 |
| 一般成員離開 | 牌局中有人離開 | 快照 | `session-17-leave-during-play`、`session-18-leave-during-play-host`、`session-19-leave-during-play-member` |
| 離開牌桌後的大廳訊息 | 等桌時離開 | 快照 | `session-09-leave-member` |
| 桌長離開即解散 | 桌長關桌 | 快照 | `session-12-close-host`、`session-13-close-member`、`session-14-table-after-close` |
| 踢人 | 桌長踢人 | 快照 | `session-07-kick-host`、`session-08-kicked`；原版被踢的人沒有看到任何說明 |
| 踢人 | 一般成員試圖踢人 | 快照 | `session-06-kick-by-member` |
| 與牌桌失去連線 | 桌長斷線 | 原始碼 | 原版直接回到大廳，沒有說明：qkmjclient/qkmj.c:903–914 |

## qkmj-ux/client-shell

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 頂層狀態與畫面 | 開桌之後 | 快照 | `session-01-serv` |
| 登入問答 | 名稱超過長度 | 快照 | `account-17-name-max-length` |
| 大廳與等桌的輸入 | 大廳按 TAB | 快照 | `lobby-38-tab-in-lobby` |
| 進入打牌畫面 | 開局時正在打字 | 新要求 | 原版每局開始都切到打牌模式：qkmjclient/qkmj.c:477 |
| 打牌畫面的輸入模式 | 對話中出現可碰的牌 | 快照 | `play-605-check-while-talking`、`play-606-check-after-tab` |
| 打牌畫面的輸入模式 | 四圈統計畫面出現 | 快照 | `rounds-108-last-hand-settle-seat1`、`rounds-201-stats-seat1`、`rounds-203-continue-mode`；統計畫面出現時游標在輸入欄 (23,11)；按 TAB 後在 (16,21) |
| 打牌畫面的輸入模式 | 確認之後的下一局 | 快照 | `rounds-301-new-hand-seat1`、`rounds-302-new-hand-play-mode-seat1`；下一局發完牌時游標仍在輸入欄 (23,11)，按 TAB 後在 (15,45) |
| 摸打狀態 | 等待時按 Enter | 原始碼 | qkmjclient/input.c:104–217 |
| 各模式接受的按鍵 | 動作選擇時按不可用的數字 | 原始碼 | qkmjclient/input.c:263–264 |
| 各模式接受的按鍵 | 選牌出牌時按 5 | 快照 | `riichi-102-listen-pending`；「聽」反白，游標仍在 (15,45)，選牌代號不變 |
| 各模式接受的按鍵 | 繼續模式按 Enter | 快照 | `rounds-210-confirmed-enter`；提示換成「開始新的牌局...」，游標回到輸入欄 |
| 各模式接受的按鍵 | 繼續模式按數字鍵 | 快照 | `rounds-204-continue-other-keys`；按的鍵包含 3 |
| 游標位置 | 選牌 | 快照 | `play-103-throw-moved`；游標在 (15,38)，是從新牌位置往左第三張的欄 |
| 游標位置 | 問答時的游標 | 快照 | `account-03-name-typed` |
| 游標位置 | 動作選擇時移到「胡」 | 快照 | `riichi-112-check-cursor-on-win`；按四次「.」，游標在 (13,71) |
| 游標位置 | 繼續模式的游標 | 快照 | `rounds-203-continue-mode`、`rounds-205-back-to-talk`；(16,21)；再按 TAB 回到 (23,11) |
| 選牌的預設位置 | 摸牌後直接出牌 | 快照 | `play-102-throw-default`；擷取腳本沒有指定時就按 Enter 打新牌，見 logs/play.log |
| 結果畫面與按 Enter 繼續 | 胡牌後按兩次 Enter | 快照 | `play-122-win-seat1`、`play-123-settle-seat1`、`play-201-deal-seat1` |
| 結果畫面與按 Enter 繼續 | 打完一將 | 快照 | `rounds-107-last-hand-win-seat1`、`rounds-108-last-hand-settle-seat1`、`rounds-109-first-to-confirm-seat1`、`rounds-210-confirmed-enter`；示範的最後一局是閒家（阿土）自摸。小明在金額統計按 Enter 之後畫面換成四圈統計；確認要到統計畫面上才送出（process_make 0xE806–0xE829、process_key 0x51CC–0x52C8） |
| 提示期間不得凍結 | 結算時有人說話 | 新要求 | 原版的提示是同步迴圈：qkmjclient/screen.c:114–127 |
| 回到大廳畫面 | 同桌有人離開 | 快照 | `session-18-leave-during-play-host`、`session-19-leave-during-play-member` |
| 隨時可以離開與重繪 | 在問答時按 Ctrl-C | 原始碼 | qkmjclient/qkmj.c:1009 |

## qkmj-ux/screen-matrix

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 原版格線與 2 欄字元規則 | 寬度不明確的框線 | 快照 | `play-101-deal-seat1`、`evidence-ambiguous-width` |
| 原版格線與 2 欄字元規則 | 較大的終端 | 新要求 | 原版固定畫在左上角 |
| 使用的字元 | 對家的一張牌背 | 快照 | `play-101-deal-seat1` |
| 使用的字元 | 雙線分隔的寬度 | 新要求 | `rounds-201-stats-seat1`；原版依位元組數定位，在把框線算成 1 欄的終端上會錯位（同 evidence-ambiguous-width）。快照是每個框線字元 2 欄的格點：「╞」在欄 5–6、「╡」在欄 51–52 |
| 純 ASCII 模式的字元對照 | ASCII 模式的牌桌框 | 新要求 | 原版沒有這個模式 |
| 純 ASCII 模式的字元對照 | ASCII 模式的雙線分隔 | 新要求 | 原版沒有這個模式。check_screens.py 把快照第 6 列的框線換成 ASCII 之後，與這個情境的字串相同 |
| 大廳畫面框架 | 登入後的大廳 | 快照 | `account-09-registered` |
| 打牌畫面框架 | 四人到齊 | 快照 | `play-101-deal-seat1` |
| 訊息區的位置與捲動 | 切到打牌畫面後的第一則訊息 | 快照 | `play-101-deal-seat1` |
| 訊息區的位置與捲動 | 訊息區已滿 | 快照 | `play-609-who-in-table`、`play-610-stat-in-play` |
| 訊息區的位置與捲動 | 超過寬度的訊息 | 快照 | `lobby-27-message-wrap` |
| 輸入欄與提示的位置 | 詢問名稱 | 快照 | `account-01-name-prompt` |
| 公告分頁視窗 | 公告有 30 列 | 原始碼 | fork 版伺服器不會觸發分頁；qkmjclient/screen.c:757–783 |
| 資訊欄 | 連莊數為 0 | 快照 | `play-101-deal-seat1` |
| 資訊欄 | 剩 5 張 | 原始碼 | 快照中的張數都是兩位數；補零見 qkmjclient/screen.c:844–875 |
| 玩家名單 | 2 號座位做莊 | 快照 | `play-201-deal-seat1` |
| 動作選擇列 | 可以碰 | 快照 | `riichi-401-check-pong`、`play-108-discard-seat4`；0.95p5 的快照是六項的排法：「無」(14,59)、「碰」(14,65) 反白。0.94 的快照是五項的排法（欄 60、66），與規格差 1 欄 |
| 動作選擇列 | 六個項目的位置 | 快照 | `riichi-101-deal-seat1`；代號 3 的項目在 0.95p5 的畫面上是「槓」，規格沿用基線的「杠」 |
| 最近出牌框 | 對家打出七索 | 快照 | `play-104-discard-seat3`；快照是「對家打（四索）」 |
| 吃法選擇框 | 兩種吃法 | 快照 | `play-105-eat-choice`；快照是三種吃法 |
| 牌面的直式與橫式 | 直式的一萬 | 快照 | `play-201-deal-seat1` |
| 牌桌框 | 開局 | 快照 | `play-101-deal-seat1` |
| 牌河 | 第 18 張出牌 | 快照 | `play-303-river-seat1` |
| 自己的手牌與選牌代號 | 16 張加新牌 | 快照 | `play-101-deal-seat1` |
| 自己的手牌與選牌代號 | 碰過一組之後 | 快照 | `play-608-pong-after-talk` |
| 自己的牌組 | 吃上家的一萬 | 快照 | `play-107-chow-seat2`；快照是用五索、六索吃四索 |
| 對家的牌區 | 對家的第一組碰牌 | 快照 | `play-109-pong-seat2` |
| 下家的牌區 | 下家的第一組碰牌 | 快照 | `play-109-pong-seat3` |
| 上家的牌區 | 上家的第一組碰牌 | 快照 | `play-109-pong-seat1` |
| 其他玩家的新牌位置 | 亮出對家的暗槓 | 快照 | `play-122-win-seat3`；原版的反例：翻開的是最左邊那張 |
| 其他玩家的新牌位置 | 下家摸牌 | 快照 | `play-101-deal-seat4`、`play-104-discard-seat4` |
| 花牌區 | 對家補出梅 | 快照 | `play-101-deal-seat2`；大頭是小華的對家，梅在 (3,28) |
| 方位羅盤 | 輪到對家 | 快照 | `play-202-draw-prompt-seat1` |
| 思考時間 | 自己的計時 | 快照 | `play-122-win-seat3` |
| 每局開始的重畫範圍 | 下一局開始 | 快照 | `play-201-deal-seat1` |
| 胡牌畫面 | 放槍 | 快照 | `play-122-win-seat1` |
| 胡牌畫面 | 七個台型 | 快照 | `play-204-win-self-draw-seat1` |
| 金額統計畫面 | 東家自摸，三家各付 1500 | 快照 | `play-123-settle-seat1`、`play-205-settle-seat1` |
| 海底流局畫面 | 流局 | 快照 | `play-304-exhausted-seat1` |
| 名單類回應的格式 | 線上玩家 | 快照 | `lobby-05-player-lurker` |
| 牌桌列表的格式 | 兩人的牌桌 | 快照 | `lobby-06-table-free-lurker` |
| 查詢結果的格式 | 查詢不在線上的人 | 快照 | `lobby-08-find` |
| 說明畫面的內容 | 說明的對齊 | 快照 | `lobby-03-help` |
| 啟動與登入後的訊息 | 登入成功 | 快照 | `account-09-registered` |
| 四圈統計畫面 | 標題與時間 | 快照 | `rounds-201-stats-seat1`；擷取到的時間是「0:01:10」，在欄 43–49，每次擷取可能差一兩秒。滿一小時的寫法依反組譯（show_result 0x6435–0x6464；verify_rounds.py 模擬 5025 秒得「1:23:45」） |
| 四圈統計畫面 | 欄位名稱列 | 快照 | `rounds-201-stats-seat1` |
| 四圈統計畫面 | 牌桌區被蓋住 | 快照 | `rounds-108-last-hand-settle-seat1`、`rounds-201-stats-seat1`；右欄（第 0–17 列欄 56–77）與訊息區都與按 Enter 之前的金額統計相同 |
| 四圈統計畫面的框線 | 雙線分隔 | 快照 | `rounds-201-stats-seat1` |
| 四圈統計畫面的框線 | 資料列的直線 | 快照 | `rounds-201-stats-seat1` |
| 四圈統計畫面的框線 | 欄位名稱列沒有分隔 | 快照 | `rounds-201-stats-seat1` |
| 四圈統計畫面的資料列 | 贏錢 | 快照 | `rounds-201-stats-seat1`；第 7 列欄 26–31 是「+13200」 |
| 四圈統計畫面的資料列 | 輸錢 | 快照 | `rounds-201-stats-seat1`；第 9 列是「 -3500」、第 13 列是「 -9500」，欄 26 是空白；第 11 列是「  -200」 |
| 四圈統計畫面的資料列 | 不輸不贏 | 原始碼 | 示範牌局沒有輸贏剛好是零的座位。show_result 以「%+6ld」寫出金額；verify_rounds.py 模擬金額為 0 時，畫出來的是「    +0」 |
| 四圈統計畫面的資料列 | 次數 | 快照 | `rounds-201-stats-seat1`；示範牌局的次數都是一位數，寫在欄 37、43、49。兩位數依反組譯：格式是「%2d」（show_result） |
| 四圈統計畫面的資料列 | 不到一小時 | 快照 | `rounds-201-stats-seat1`；擷取到的一將是 70 秒，寫成「0:01:10」。754 秒依 verify_rounds.py 的模擬得「0:12:34」 |
| 四圈統計畫面的資料列 | 坐在 3 號座位的玩家 | 快照 | `rounds-201-stats-seat3`、`rounds-201-stats-seat1`、`rounds-201-stats-seat2`、`rounds-201-stats-seat4`；四個座位的第 2–14 列完全相同，阿土（3 號座位）在第 11 列「西家」 |
| 四圈統計畫面的顏色 | 有顏色的終端 | 快照 | `rounds-201-stats-seat1`；屬性見 attrs/rounds-201-stats-seat1.txt。時間只列「粗體」：白字是預設的前景色，屬性檔不列 |
| 四圈統計畫面的顏色 | 無色彩模式 | 新要求 | 原版沒有關閉顏色的設定，show_result 一律設定色彩配對。金額本來就以正負號表示（「%+6ld」） |
| 四圈統計畫面的繼續提示 | 統計畫面剛出現 | 快照 | `rounds-201-stats-seat1`；一般屬性，所以屬性檔沒有這一段 |
| 四圈統計畫面的繼續提示 | 確認之後 | 快照 | `rounds-210-confirmed-enter`、`rounds-211-confirmed-space`；清空的範圍（第 16、17 列欄 18–47）依反組譯：process_key 0x51CC–0x52C8 |
| 四圈統計畫面的繼續提示 | 下一局開始 | 快照 | `rounds-212-three-confirmed-seat1`、`rounds-301-new-hand-seat1` |

## qkmj-ux/ready-declaration

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 宣告聽牌的按鍵 | 按 5 再出牌 | 快照 | `riichi-102-listen-pending`、`riichi-105-declared-seat2`；第 1 局小華按 5 再打出西風，宣告成立 |
| 宣告聽牌的按鍵 | 按兩次 5 | 快照 | `riichi-103-listen-cancelled`；快照是按第二次之後「聽」恢復正常。出牌不附帶宣告依反組譯：process_key 0x418F 把待確認清為 0，出牌後只在待確認為 1 時才判定聽牌（0x3F9A） |
| 宣告聽牌的按鍵 | 還沒輪到自己 | 原始碼 | 反組譯 0.95p4 process_key 0x3D4C、0x416B：不是輪到自己出牌時忽略 |
| 宣告聽牌的按鍵 | 詢問自摸時按 5 | 快照 | `riichi-505-self-draw-prompt`、`riichi-506-listen-at-self-draw`、`riichi-507-listen-after-pass-invalid`；按 5 之後提示消失、「聽」反白；接著打出四索，剩下的牌聽牌，宣告仍然沒有成立 |
| 「聽」的顯示狀態 | 待確認 | 快照 | `riichi-102-listen-pending` |
| 「聽」的顯示狀態 | 宣告成立後出現胡的提示 | 快照 | `riichi-501-check-win`、`riichi-502-passed` |
| 宣告無效的提示 | 打錯牌 | 快照 | `riichi-104-listen-invalid-seat2`、`riichi-104-listen-invalid-seat3`；牌照常打出、「聽」恢復正常、別人的畫面沒有變化，這些與原版相同。訊息區的說明是新要求：原版沒有任何文字（原版的反例） |
| 立直棒 | 對家宣告 | 快照 | `riichi-105-declared-seat4` |
| 立直棒 | 下家碰過一組後宣告 | 快照 | `riichi-402-declared-after-pong-seat2` |
| 立直棒 | 上家宣告 | 快照 | `riichi-105-declared-seat3` |
| 自己宣告後的手牌區 | 16 張時宣告 | 快照 | `riichi-105-declared-seat2` |
| 自己宣告後的手牌區 | 宣告後按代號 | 原始碼 | 反組譯 0.95p4：已宣告之後程式不再停在選牌出牌等按鍵，數字鍵在 process_key 0x3D6A 被擋掉 |
| 宣告者畫面上其他三家的牌 | 宣告成立的時候 | 快照 | `riichi-105-declared-seat2` |
| 宣告者畫面上其他三家的牌 | 別家摸牌 | 快照 | `riichi-106-next-player-draw`、`riichi-107-opposite-player-draw`、`riichi-108-previous-player-draw`；快照中下家摸到的是西風，在 (0,52)；對家的在 (0,11)，上家的在 (17,2) |
| 宣告者畫面上其他三家的牌 | 別家的暗槓 | 快照 | `riichi-303-concealed-kong-after-declare-seat2`、`riichi-302-declared-sees-concealed-kong`；宣告之後下家新做的暗槓、宣告之前對家已有的暗槓，中間那張都是牌面 |
| 宣告者畫面上其他三家的牌 | 沒有宣告的玩家 | 快照 | `riichi-105-declared-seat3`、`riichi-105-declared-seat4`、`riichi-105-declared-seat1` |
| 自動摸打的呈現 | 輪到已宣告的自己 | 快照 | `riichi-110-auto-discard-seat2`；0.95p5 最近出牌框的括號是「〔〕」，規格沿用基線的「（）」 |
| 自動摸打的呈現 | 替自己摸到花牌 | 快照 | `riichi-109-auto-flower-seat2`；摸到冬，補進來的白板直接打出 |
| 已宣告者可以胡時的提示 | 別人打出聽的牌 | 快照 | `riichi-111-check-win`、`riichi-113-win-seat2`；快照中是下家打出九索 |
| 已宣告者可以胡時的提示 | 選無 | 快照 | `riichi-502-passed`、`riichi-503-no-prompt-after-pass`、`riichi-504-no-self-draw-after-pass-seat4`；之後不再出現提示與原版相同。訊息區的說明是新要求：原版沒有任何文字（原版的反例） |
| 胡牌畫面上的立直與天聽 | 門清立直 | 快照 | `riichi-113-win-seat2` |
| 胡牌畫面上的立直與天聽 | 連莊的莊家立直 | 快照 | `riichi-304-win-dealer-streak-seat2` |
| 胡牌畫面上的立直與天聽 | 天聽在四家的畫面上相同 | 快照 | `riichi-204-win-heaven-ready-seat2`、`riichi-204-win-heaven-ready-seat1`；胡牌者自己的畫面（seat2）是規格要求的台型。其他三家的畫面是原版的反例：列成「立直 1 台」，共 5 台 |
| 純 ASCII 與無色彩模式的立直棒 | ASCII 模式下對家宣告 | 新要求 | 原版沒有純 ASCII 模式 |
| 每局開始清除聽牌的標示 | 下一局 | 快照 | `riichi-201-next-hand-seat2` |

## qkmj-rules/ready-declaration

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 聽牌的判定 | 聽兩面 | 快照 | `riichi-105-declared-seat2`、`riichi-111-check-win`；示範牌局的小華暗手 16 張，聽六索與九索，宣告成立後可以胡九索。判定方式依反組譯：check_listen（0xD440）對 34 種牌呼叫 check_make |
| 聽牌的判定 | 要的牌已經出完 | 原始碼 | 反組譯 0.95p4 check_listen（0xD440）：只看牌型，不看那種牌還剩幾張 |
| 聽牌的判定 | 還差兩張 | 快照 | `riichi-104-listen-invalid-seat2`；按 5 後打出紅中，剩下的牌沒有聽牌，宣告沒有成立 |
| 宣告聽牌的時機 | 摸牌後宣告 | 快照 | `riichi-102-listen-pending`、`riichi-105-declared-seat2` |
| 宣告聽牌的時機 | 碰牌之後宣告 | 快照 | `riichi-402-declared-after-pong-seat3`、`riichi-403-win-open-hand-seat3`；阿土碰紅中之後宣告成立；胡牌時台型只有紅中 |
| 宣告聽牌的時機 | 已經宣告成立 | 原始碼 | 反組譯 0.95p4 process_key 0x3D6A、0x415E：已宣告時忽略 |
| 宣告的檢查 | 宣告成立 | 快照 | `riichi-105-declared-seat2`、`riichi-105-declared-seat3`；四家的畫面都出現立直棒，接著輪到下家摸牌。原版由宣告者自己的程式判定，規格由系統判定 |
| 宣告的檢查 | 打錯牌 | 快照 | `riichi-104-listen-invalid-seat2`、`riichi-104-listen-invalid-seat3`；私下告知是新要求：原版沒有任何文字（原版的反例） |
| 宣告的檢查 | 過水中宣告 | 快照 | `riichi-505-self-draw-prompt`、`riichi-506-listen-at-self-draw`、`riichi-507-listen-after-pass-invalid`；小明在自摸的提示按 5（視同選無），再打出四索；剩下的牌聽牌，宣告仍然沒有成立。私下告知是新要求 |
| 已宣告聽牌的限制 | 別人打出可以碰的牌 | 原始碼 | 反組譯 0.95p4 check_card 0xD0F1：已宣告者略過吃、碰、槓，只判定胡。示範牌局裡已宣告者沒有遇到可以碰的牌 |
| 已宣告聽牌的限制 | 摸到第四張 | 原始碼 | 反組譯 0.95p4 check_newcard 0xD56D、send_one_card 0x1007D：已宣告者摸牌後不判定槓 |
| 系統代為摸打 | 摸到沒用的牌 | 快照 | `riichi-110-auto-discard-seat2`、`riichi-110-auto-discard-seat3` |
| 系統代為摸打 | 摸到花牌 | 快照 | `riichi-109-auto-flower-seat2` |
| 系統代為摸打 | 摸到能胡的牌 | 快照 | `riichi-203-check-self-draw` |
| 放棄胡牌成為相公 | 放過別人打出的牌 | 快照 | `riichi-501-check-win`、`riichi-502-passed`、`riichi-503-no-prompt-after-pass`；私下的告知是新要求：原版沒有任何文字（原版的反例） |
| 放棄胡牌成為相公 | 放棄自摸 | 原始碼 | 反組譯 0.95p4 process_key 0x48BB：已宣告者在自摸的提示選「無」之後，程式直接替他出牌。示範牌局放棄的是別人打出的牌 |
| 放棄胡牌成為相公 | 相公之後摸到聽的牌 | 快照 | `riichi-504-no-self-draw-after-pass-seat4` |
| 宣告者可以看到其他三家的牌 | 宣告成立之後 | 快照 | `riichi-105-declared-seat2`、`riichi-106-next-player-draw`、`riichi-302-declared-sees-concealed-kong` |
| 宣告者可以看到其他三家的牌 | 宣告無效 | 快照 | `riichi-104-listen-invalid-seat2`；畫面上其他三家仍是牌背。原版平常就把每一家的牌送到每個人的程式，只是不畫；規格要求宣告無效時不能送 |
| 宣告者可以看到其他三家的牌 | 兩家都宣告 | 原始碼 | 反組譯 0.95p4 process_listen 0x3650–0x36C7：每位宣告者自己的程式各自打開顯示。示範牌局沒有兩家同時宣告 |
| 天聽 | 莊家第一手就宣告 | 快照 | `riichi-202-declared-first-discard-seat2`、`riichi-204-win-heaven-ready-seat2` |
| 天聽 | 閒家第一次出牌宣告 | 原始碼 | 反組譯 0.95p4 process_listen 0x3632：宣告成立時宣告者的第一輪旗標仍為 1 就記為天聽 |
| 天聽 | 有人碰過牌 | 新要求 | 原版只看宣告者自己有沒有出過牌、吃碰槓過（generate_epk 0xEBE6 只清除吃碰槓者自己的旗標）；規格與天胡、地胡、人胡用同一個第一輪 |
| 天聽 | 四家得到相同的結果 | 新要求 | `riichi-204-win-heaven-ready-seat1`、`riichi-205-settle-seat1`、`riichi-205-settle-seat2`；原版的反例：胡牌者的畫面計天聽 8 台（共 12 台、每家付 2900），其他三家的畫面計立直 1 台（共 5 台、每家付 1500） |
| 聽牌宣告的公開與私有資訊 | 其他玩家得知宣告 | 快照 | `riichi-105-declared-seat4` |
| 聽牌宣告的公開與私有資訊 | 相公不公開 | 快照 | `riichi-504-no-self-draw-after-pass-seat1`；別人的畫面只看得到立直棒與出牌 |
| 每局重置與四家宣告 | 下一局 | 快照 | `riichi-201-next-hand-seat2`、`riichi-201-next-hand-seat3` |
| 每局重置與四家宣告 | 四家都宣告 | 原始碼 | 反組譯 0.95p4：和局名稱表還留著「四 立 直」，但沒有任何程式碼用到；每位已宣告者各自由程式代為摸打（next_player 0x16D3） |

## qkmj-rules/game-model（只列與聽牌宣告、四圈統計有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 玩家動作 | 沒輪到時出牌 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 玩家動作 | 送出不在選項中的宣告 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 玩家動作 | 出牌時宣告聽牌 | 快照 | `riichi-102-listen-pending`、`riichi-105-declared-seat2`；原版的出牌訊息本身不帶宣告，成立之後另外通知（process_key 0x3F74–0x3FB2）；規格把宣告寫成出牌動作的一部分 |
| 公開資訊 | 被吃的牌移到牌組 | 快照 | `play-107-chow-seat2`；基線既有的情境，這次沒有修改 |
| 私有資訊 | 別人的宣告選項 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 私有資訊 | 一局結束時亮牌 | 快照 | `play-122-win-seat1`；基線既有的情境，這次沒有修改 |
| 私有資訊 | 宣告聽牌的玩家 | 快照 | `riichi-105-declared-seat2`、`riichi-105-declared-seat3`；宣告者的畫面出現其他三家的牌面，其他人的畫面仍是牌背 |
| 隱藏資訊不得外洩 | 開桌者也在牌局中 | 新要求 | 基線既有的情境：原版開桌者的程式握有整副牌牆，規格不沿用（legacy-trace.md 第 2 節） |
| 隱藏資訊不得外洩 | 暗槓的牌面 | 新要求 | 基線既有的情境：原版把暗槓的牌面送給其他人的程式，規格不沿用（legacy-trace.md 第 2 節） |
| 隱藏資訊不得外洩 | 宣告聽牌之前 | 新要求 | `riichi-104-listen-invalid-seat2`；畫面上的結果與原版相同（仍是牌背）。但 0.95 版平常就把每一家摸到的牌廣播給所有人的程式（send_one_card 0x1010C、user_get_card 0x324B），規格不沿用 |
| 隱藏資訊不得外洩 | 宣告聽牌之後的牌牆 | 新要求 | 原版開桌者的程式握有牌牆；規格要求宣告者只多看到其他三家的暗手、暗槓與摸進的牌 |

## qkmj-rules/hand-lifecycle（只列與四圈統計有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 結算 | 胡牌結算 | 快照 | `play-122-win-seat1`、`play-123-settle-seat1`；基線既有的情境，這次沒有修改 |
| 結算 | 流局不結算 | 快照 | `play-304-exhausted-seat1`；基線既有的情境，這次沒有修改：流局畫面之後沒有金額統計 |
| 結算 | 打完一將 | 快照 | `rounds-107-last-hand-win-seat1`、`rounds-108-last-hand-settle-seat1`、`rounds-201-stats-seat1`；原版的順序是胡牌畫面、金額統計、四圈統計，確認要到統計畫面上才送出。示範的最後一局是閒家自摸 |

## qkmj-rules/turn-cycle（只列與聽牌宣告有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 計算自身選項 | 早就有四張相同的牌 | 新要求 | 基線既有的情境：原版只檢查剛摸到的那張牌能不能槓，規格修正（legacy-trace.md 第 2 節） |
| 計算自身選項 | 之前保留的牌可以加槓 | 新要求 | 基線既有的情境：同上 |
| 計算自身選項 | 牌牆已沒有可摸的牌 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 計算自身選項 | 已宣告聽牌的玩家摸到第四張 | 原始碼 | 反組譯 0.95p4 check_newcard 0xD56D、send_one_card 0x1007D：已宣告者摸牌後不判定槓 |

## qkmj-rules/claim-arbitration（只列與聽牌宣告有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 出牌後的選項 | 字牌不能吃 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 出牌後的選項 | 對家打出的牌不能吃 | 原始碼 | 基線既有的情境，這次沒有修改；依據見 docs/qkmj-rules/legacy-trace.md |
| 出牌後的選項 | 已宣告聽牌的玩家 | 原始碼 | 反組譯 0.95p4 check_card 0xD0F1：已宣告者略過吃、碰、槓，只判定胡 |
| 過水 | 放過之後別人又打出同一張 | 原始碼 | 反組譯 0.95p4：write_check 0xD68F–0xD6A6 設定過水旗標，check_make 0x1078A 在過水中直接回傳不能胡 |
| 過水 | 摸牌後解除 | 原始碼 | 反組譯 0.95p4 check_newcard 0xD640、send_one_card 0x10101：摸到的牌沒有帶來選項時清除過水旗標 |
| 過水 | 過水中摸到能胡的牌 | 原始碼 | 反組譯 0.95p4：過水中 check_make 回傳不能胡，所以不提供自摸，走的是「沒有選項」那一條，過水在這次摸牌解除（verify_riichi.py 模擬）。基線原本依 CHANGES 的文字寫成過水持續，這次依執行檔修正 |
| 過水 | 過水中摸到花牌 | 原始碼 | 反組譯 0.95p4 check_newcard 0xD50C–0xD516：摸到花牌時先補花就返回，不會走到清除過水旗標的地方 |
| 過水 | 放棄自摸 | 快照 | `riichi-505-self-draw-prompt`、`riichi-506-listen-at-self-draw`、`riichi-507-listen-after-pass-invalid`；小明放棄自摸（按 5 視同選無）之後打出的牌附帶宣告，剩下的牌聽牌而宣告沒有成立，可見他處於過水。解除的時機依反組譯（同「摸牌後解除」） |
| 過水 | 已宣告聽牌的玩家過水 | 快照 | `riichi-502-passed`、`riichi-503-no-prompt-after-pass`、`riichi-504-no-self-draw-after-pass-seat4`；大頭放棄之後，別人再打出、程式替他摸到九索都沒有提示 |

## qkmj-rules/scoring（只列與聽牌宣告有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 聽牌宣告台型 | 門清立直 | 快照 | `riichi-113-win-seat2`、`riichi-114-settle-seat2`；門清 1 台、立直 1 台，共 2 台；放槍的阿土付 900 |
| 聽牌宣告台型 | 立直後自摸 | 快照 | `riichi-204-win-heaven-ready-seat1`；這張快照列出莊家、門清自摸、立直，可以看到門清自摸時也計立直；但它其實是原版把天聽誤算成立直的畫面。計台條件依反組譯 check_tai53（0x133E4） |
| 聽牌宣告台型 | 碰過牌之後宣告 | 快照 | `riichi-403-win-open-hand-seat3`；台型只有紅中 1 台 |
| 聽牌宣告台型 | 天聽 | 快照 | `riichi-204-win-heaven-ready-seat2`；示範是自摸：莊家、門清自摸、天聽 8 台，沒有立直 |

## qkmj-rules/match-progression（只列與四圈統計有關的 requirement）

| requirement | 情境 | 依據 | 快照與說明 |
|---|---|---|---|
| 牌局沒有終點 | 北風圈結束 | 快照 | `rounds-201-stats-seat1`、`rounds-301-new-hand-seat1`；全員確認後資訊欄是「東風東局」「連 ０ 莊」，莊家是 1 號座位 |
| 四圈統計的累計 | 自摸 | 快照 | `rounds-201-stats-seat1`；逐局的預期見 logs/rounds-expected.txt：小明自摸 3 次（第 6、7、8 局）、胡牌 1 次（第 11 局），自摸沒有算進胡牌。process_make 0xE17E–0xE19F |
| 四圈統計的累計 | 放槍 | 快照 | `rounds-201-stats-seat1`；小明放槍 5 次（第 1、5、9、13、16 局），胡他的人各多一次胡牌。process_make 0xE21B、0xE231 |
| 四圈統計的累計 | 搶槓 | 原始碼 | 示範牌局沒有搶槓。check_kang 0xCB44、check_rob_kang 0xCCB0–0xCE4C：進入計數時牌的來源是加槓者（docs/qkmj-rules/rounds-trace.md 第 5 節） |
| 四圈統計的累計 | 流局 | 原始碼 | 示範牌局沒有流局。process_draw_game（0xFB8C）不碰四個計數，只把連莊數加一（0xFBDF） |
| 四圈統計的累計 | 連莊的局也算在同一將 | 快照 | `rounds-104-north-dealer-win`、`rounds-105-last-hand-deal-seat1`、`rounds-201-stats-seat1`；示範是北風圈 4 號座位的莊家胡了一局（第 16 局），下一局連一；兩局都計入同一份統計（大頭的 6 次胡牌包含第 16 局）。歸零的條件要連莊數為 0（opening 0x1815–0x1883） |
| 四圈統計的時間 | 一將打了一個多小時 | 原始碼 | `rounds-201-stats-seat1`；擷取到的一將只有 70 秒，快照寫「0:01:10」。開始時間在一將的第一局記下（opening 0x1877–0x187E），結束時間在每次胡牌時記下（process_make 0xDFD6–0xDFDD） |
| 四圈統計的公布 | 打完北風圈 | 快照 | `rounds-201-stats-seat1`、`rounds-201-stats-seat2`、`rounds-201-stats-seat3`、`rounds-201-stats-seat4`、`rounds-301-new-hand-seat1`；四個座位的表格相同。原版是四家各自累計的結果，規格要求由系統算一次 |
| 四圈統計的公布 | 北風圈最後一位莊家連莊 | 快照 | `rounds-104-north-dealer-win`、`rounds-105-last-hand-deal-seat1`；莊家胡牌的情形。流局的情形依反組譯：只有 process_make 會顯示統計（0xE829），流局不經過這裡 |
| 四圈統計的公布 | 其他圈換圈 | 快照 | `rounds-101-east-round-end`、`rounds-102-south-round-end`；東風圈 4 號座位做莊、閒家胡牌之後沒有統計畫面；rounds-102 的資訊欄是「南風北局」，可見之後換成南風圈 |
| 四圈統計的公布 | 下一將從零開始 | 原始碼 | 示範牌局在新的一將第一局發完牌就結束。opening 在圈風 1、莊家 1、連莊數 0 時，把四個座位的四個計數清為零（0x1815–0x1883） |
| 四圈統計的公布 | 四家金額相加為零 | 快照 | `rounds-201-stats-seat1`；+13200、-3500、-200、-9500，相加為零 |
| 中止時不公布四圈統計 | 打到一半有人離開 | 原始碼 | show_result 只在 process_make 0xE829 一處呼叫，有人離開時不會顯示統計。0.95 版有人離開後其他人留在打牌畫面，規格依基線回到大廳畫面（docs/qkmj-rules/rounds-trace.md 第 4 節） |
| 中止時不公布四圈統計 | 重新開賽 | 原始碼 | 開桌者（command_parser 0x9DEE）與加入者（process_msg 0xC286）都先把圈風、莊家、連莊數設為 1、1、0 再呼叫 opening，四個計數因此清為零 |
