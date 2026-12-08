# QKMJ 規則規格與原版程式碼的對照

這份文件把 `qkmj-rules/*` 規格對回原版的程式碼，並記錄各項核對的結果。規格在 `openspec/specs/qkmj-rules/`；文中提到的 design.md 隨 change 封存在 `openspec/changes/archive/2026-11-27-add-qkmj-rules-baseline-specs/`。

- 行號是 `qkmjclient/` 與 `qkmjserver/` 原始檔的行號。原始檔是 Big5 編碼，用 `iconv -f CP950 -t UTF-8 <檔案>` 轉碼後行號不變。
- 「修正」表示規格刻意與原版不同；「補上」表示原版沒有這個行為。兩者的理由見 design.md 附錄 A 與 D。
- 這份文件對照的是 0.94 的原始碼。原作者 0.95 版的聽牌宣告（立直與天聽）已由 `add-qkmj-riichi-baseline-specs` 寫成 `qkmj-rules/ready-declaration` 與 `scoring`「聽牌宣告台型」，同時修改了 `game-model`、`turn-cycle`、`claim-arbitration` 的六條 requirement；這些內容對 0.95p4 執行檔與 0.95p5 快照的追溯在 [`riichi-trace.md`](riichi-trace.md)，不在這裡重複。下面有因此更新的地方都會註明。
- 原作者 0.95 版的四圈統計（每打完一將顯示的統計畫面）由 `add-qkmj-four-round-stats-baseline-specs` 寫進 `match-progression`、`hand-lifecycle`「結算」與 `game-model`「公開資訊」；它們對 0.95p4 執行檔與 0.95p5 快照的追溯在 [`rounds-trace.md`](rounds-trace.md)。0.94 沒有這個功能。

## 1. 狀態轉移對照

### 1.1 match-progression（牌局進程）

| 轉移 | 原版的程式位置 | 說明 |
|---|---|---|
| 起點 → 等人 | `message.c:182`–`208`（開桌）、`message.c:437`–`447`（桌長離開）、`message.c:505`–`514`（成員離開） | 開桌後只有桌長一人；有人離開時回到大廳畫面等人 |
| 等人 → 開賽（第 4 人入座） | `socket.c:176`–`181` | 人數等於 4 時廣播訊息 300，接著 `opening()`、`open_deal()` |
| 開賽 → 一局（東風圈、1 號座位做莊、連莊 0） | `screen.c:430`–`432` | 進入打牌畫面時重設圈風、莊家、連莊數 |
| 一局 → 更新莊家與圈風（全員確認、金額已記入） | `checkscr.c:273`（訊息 020）、`checkscr.c:325`–`327`、`qkmj.c:840`–`850` | 桌長等四家都送出確認（訊息 450）才開下一局 |
| 更新 → 下一局 | `checkscr.c:312`–`322`（胡牌）、`qkmj.c:880`（流局） | 閒家胡牌換莊，換完一輪換圈；莊家胡牌或流局連莊數加一 |
| 牌局沒有終點：北風圈 → 東風圈 | `checkscr.c:315`–`319` | 圈風超過北就回到東，沒有任何結束牌局的分支，只有人離開時才結束。0.95 版在這一步多了四圈統計：圈風回到東風圈的那一局，金額統計之後先顯示四圈統計，全員在統計畫面上確認後才開下一局（0.95p4 `process_make` 0xE78B–0xE7E0、0xE806–0xE829，見 `rounds-trace.md` 第 1 節）。規格「牌局沒有終點」照 0.95 版寫：每打完一將公布四圈統計，牌局繼續 |
| 一局 → 等人（有人離開） | `socket.c:246`–`264`、`message.c:505`–`514` | 人數從 4 變 3 時，所有人回到大廳畫面；沒有結算 |

### 1.2 hand-lifecycle（一局的生命週期）

| 轉移 | 原版的程式位置 | 說明 |
|---|---|---|
| 起點 → 洗牌 | `qkmj.c:534`、`card.c:25`–`54` | `generate_card()` 把 144 張牌隨機排列 |
| 洗牌 → 分配門風 | `qkmj.c:514`–`521` | 亂數決定門風為東的一家，其後依座位順序；廣播訊息 518。原版先分配門風再洗牌，順序對玩家沒有差別 |
| 分配門風 → 發牌 | `qkmj.c:535`–`558`、`qkmj.c:559`–`579` | 每家 16 張（訊息 302），莊家第 17 張（訊息 304） |
| 發牌 → 開局補花 | `qkmj.c:581`–`597`、`check.c:163`–`189` | 先檢查莊家的第 17 張，再從莊家起每家逐張檢查 |
| 開局補花 → 花牌宣告 → 本局結束 | — | 補上（七搶一、八仙過海，原版判定是空的） |
| 開局補花 → 莊家第一手 | `qkmj.c:576`、`qkmj.c:603`–`625` | 莊家直接進入出牌狀態；可槓或可胡時送出選項 |
| 莊家第一手 → 摸打循環 | `qkmj.c:636`–`643` | 排序手牌、開始計時 |
| 摸打循環 → 本局結束 | `check.c:278`–`290`（胡）、`qkmj.c:870`–`889`（流局） | |
| 本局結束 → 亮牌 | `check.c:245`–`269`、`checkscr.c:203`–`210`（胡）、`qkmj.c:872`–`881`（流局） | 訊息 521 送出四家手牌 |
| 亮牌 → 結算 | `checkscr.c:225`–`254`、`checkscr.c:298`–`306` | 計算每家金額變動，顯示金額統計 |
| 結算 → 等待全員確認 | `checkscr.c:323`–`328` | 胡牌時每家按 Enter 後送出訊息 450 |
| 等待全員確認 → 結束 | `qkmj.c:840`–`850` | 修正：原版流局時只等桌長按 Enter（`qkmj.c:886`–`889`），規格改為等全員 |

### 1.3 turn-cycle（摸打循環）

| 轉移 | 原版的程式位置 | 說明 |
|---|---|---|
| 起點 → WaitDraw（輪到此家） | `qkmj.c:355`–`382` | 廣播訊息 310，對該家送訊息 303；桌長自己則直接顯示「摸牌」 |
| 起點 → 計算自身選項（莊家第一手） | `qkmj.c:603`–`625` | 只檢查槓與胡 |
| WaitDraw → 取得一張牌（摸牌） | `input.c:107`–`142`（桌長）、`input.c:112` 與 `message.c:259`–`262`、`qkmj.c:312`–`353`（其他人） | 訊息 313 請求摸牌，訊息 304 送出牌面，訊息 306 更新剩餘張數 |
| 取得一張牌 → 亮花並補牌 | `qkmj.c:280`、`check.c:191`–`226` | 摸到的是花牌 |
| 亮花並補牌 → 取得一張牌 | `check.c:201`–`204`、`message.c:347`–`351`（其他人）；`check.c:209`–`219`（桌長） | 修正：原版桌長會多跳過一張牌，且要再按一次摸牌 |
| 亮花並補牌 → 本局結束（花牌宣告） | — | 補上 |
| 取得一張牌 → 計算自身選項 | `qkmj.c:335`–`349`、`input.c:132`–`142` | 修正：原版只檢查剛摸到的那張能不能槓 |
| 計算自身選項 → WaitSelfDeclare | `qkmj.c:345`–`347`（訊息 501）、`checkscr.c:20`–`46` | |
| 計算自身選項 → WaitDiscard | `qkmj.c:281` | 沒有選項時直接是出牌狀態 |
| WaitSelfDeclare → WaitDiscard（無） | `input.c:330`、`check.c:228`–`243`、`check.c:372` | 選「無」後仍是出牌狀態 |
| WaitSelfDeclare → 本局結束（自摸） | `check.c:278`–`290`、`checkscr.c:48` | |
| WaitSelfDeclare → WaitDraw（暗槓） | `check.c:299`–`302`、`checkscr.c:353`–`371` | 槓後顯示「摸牌」，要再按一次 |
| WaitSelfDeclare → 搶槓視窗（加槓） | `check.c:307`、`checkscr.c:372`–`387` | 原版加槓後直接補牌；搶槓視窗是補上的 |
| 搶槓視窗 → 本局結束／WaitDraw | — | 補上 |
| WaitDiscard → 出牌後的宣告視窗 | `input.c:150`–`212`（桌長）、`message.c:267`–`328`（其他人） | 訊息 401 出牌、402 公開、312 思考時間 |
| 宣告視窗 → 本局結束（胡） | `check.c:278`–`290` | |
| 宣告視窗 → WaitDraw（槓） | `check.c:292`–`328`、`checkscr.c:353`–`371` | |
| 宣告視窗 → WaitDiscard（碰或吃） | `check.c:330`–`370`、`checkscr.c:338`–`351`（碰）、`checkscr.c:388`–`420`（吃） | |
| 宣告視窗 → 流局檢查（沒人宣告） | `check.c:372`–`373` | |
| 流局檢查 → WaitDraw | `qkmj.c:891`–`895` | |
| 流局檢查 → 本局結束（流局） | `qkmj.c:870`–`889` | 剩餘張數等於保留的 16 張 |

### 1.4 claim-arbitration（宣告與仲裁）

| 轉移 | 原版的程式位置 | 說明 |
|---|---|---|
| 起點 → 計算各家選項 | `input.c:172`–`178`、`message.c:295`–`300`、`check.c:150`–`161` | 出牌後對其他三家呼叫 `check_card`。加槓與亮花的視窗是補上的 |
| 計算各家選項 → 仲裁（沒有人有選項） | `qkmj.c:854`–`866` | 沒有人在等待時直接進入 `compare_check()` |
| 計算各家選項 → WaitClaims | `input.c:186`–`190`、`message.c:308`–`313`、`message.c:596`–`607` | 訊息 501 只送給有選項的人 |
| WaitClaims → WaitChowChoice | `input.c:273`–`318` | 兩種以上吃法時進入吃法選擇 |
| WaitChowChoice → WaitClaims | `input.c:379`–`384` | 選定後送出決定 |
| WaitClaims → 仲裁 | `message.c:335`–`338`（訊息 510）、`qkmj.c:854`–`866` | 所有被詢問的人都回覆後才仲裁 |
| 仲裁 → 結束（公開結果） | `check.c:271`–`378`、`message.c:352`、`message.c:633` | 胡、槓、碰、吃的順序；訊息 520 通知宣告者，530 公開牌組，522 公開胡牌 |

## 2. 規格中「原版……」敘述的核對

規格裡每一句關於原版的敘述，都對回程式碼或原版文件確認過。`gb/mjgps.c` 指 `legacy/QKMJ/gb/mjgps.c`（原作者 0.95p3 版伺服器，GB2312 編碼）；`mjgps.c`、`mjgps.h` 指 `qkmjserver/` 下的 fork 版。

| 規格 | 敘述 | 依據 | 結果 |
|---|---|---|---|
| game-model：座位與輪轉順序 | 開桌者坐 1 號，之後的人依序補空位 | `message.c:182`–`199`、`socket.c:132`–`142` | 相符 |
| game-model：牌牆與保留牌 | 以目前時間當亂數種子 | `card.c:35`–`36` | 相符 |
| game-model：隱藏資訊不得外洩 | 開桌者的程式握有整副牌牆，有換牌鍵；暗槓牌面送給其他人 | `qkmj.c:534`、`input.c:81`–`98`、`checkscr.c:434`–`439` | 相符；換牌鍵只在除錯旗標開啟時有效 |
| match-progression：開賽 | 1 號座位就是開桌者 | `message.c:188`–`193` | 相符 |
| hand-lifecycle：分配門風 | 以亂數決定開門的一家 | `qkmj.c:514`–`518`；0.95p5 用戶端內建說明「花牌」條目 | 相符 |
| hand-lifecycle：等待全員確認 | 流局時只等開桌者確認 | `qkmj.c:886`–`889` | 相符 |
| turn-cycle：等待摸牌 | 槓後補牌也要送出摸牌 | `checkscr.c:367`、`checkscr.c:383` | 相符 |
| turn-cycle：摸到花牌時補花 | 開桌者多跳過一張牌並要再按一次摸牌；其他人自動補 | `check.c:209`–`219`、`message.c:347`–`351` | 相符 |
| turn-cycle：計算自身選項 | 只檢查剛摸到的那張牌能不能槓 | `qkmj.c:336`、`input.c:133`、`check.c:52`–`75` | 相符 |
| turn-cycle：最後一張只能胡 | 這時仍可吃碰槓，槓了會摸進保留牌 | `check.c:150`–`161`、`checkscr.c:367`、`input.c:117` | 相符；摸牌時沒有檢查剩餘張數 |
| turn-cycle：思考時間；claim-arbitration：等待所有被詢問的玩家 | 沒有時限 | `qkmjclient/*.c` 中沒有任何計時中斷 | 相符 |
| claim-arbitration：搶槓 | 判定是空的；加槓後直接補牌 | `chkmake.c:753`–`757`、`check.c:307`、`checkscr.c:372`–`387` | 相符 |
| claim-arbitration：花牌宣告 | 七搶一、八仙過海的判定是空的 | `chkmake.c:1439`–`1443`、`chkmake.c:1528`–`1532` | 相符 |
| claim-arbitration：過水 | 0.94 沒有過水；0.95 加入。原版只在摸到的牌沒有帶來槓的選項時才解除過水 | `qkmjclient/*.c` 沒有相關程式；`legacy/QKMJ/CHANGES` 0.95d、0.95f、0.95m；0.95p4 的 `check_newcard`（0xD4FC–0xD640，見 `riichi-trace.md` 第 3 節） | 相符；解除條件已由 `add-qkmj-riichi-baseline-specs` 改為依執行檔 |
| scoring：基本台型 | 暗槓會讓門清不成立 | `chkmake.c:661`、`checkscr.c:365` | 相符 |
| scoring：情境台型 | 第一輪只看自己是否出過牌 | `input.c:153`、`message.c:274`、`message.c:589`、`chkmake.c:1535`–`1563` | 相符 |
| scoring：風牌台型 | 北風北不計台 | `chkmake.c:828`–`832` | 相符；台數寫到陣列範圍之外，北風也被歸零 |
| scoring：三元牌與字一色 | 有牌組時判斷會出錯 | `chkmake.c:1421`–`1432` | 相符；迴圈的索引固定為 1 且不會前進 |
| scoring：花色與么九台型 | 混老頭對字牌牌組的檢查有錯 | `chkmake.c:1279` | 相符 |
| scoring：付款 | 底 500、每台 200 | `mjdef.h:85`–`86`、`qkmj.c:673`–`674` | 相符 |
| scoring：胡牌結果 | 「莊家 N 台」「莊家 連Ｎ拉Ｎ N 台」 | `checkscr.c:186`–`199` | 相符 |

## 3. 張數的核對

| 規格的敘述 | 原版 | 結果 |
|---|---|---|
| 發完牌、尚未補花時可摸張數為 63 | 每家 16 張共 64 張、莊家多 1 張，牌牆指標為 65；畫面顯示 `144 − 指標 − 16`（`qkmj.c:599`） | 相符 |
| 開局補花每補一張，可摸張數減一 | `check.c:176` | 相符 |
| 牌局中摸到花牌，從摸牌到補完共減少兩張 | 其他玩家：摸牌與補牌各取一張（`qkmj.c:321`）。開桌者：摸牌一張、`check.c:209` 多取一張、再按摸牌又取一張，共三張 | 其他玩家相符；開桌者的情況是規格修正的對象 |
| 可摸張數為 0 時流局 | `qkmj.c:870`：`144 − 指標 <= 16` | 相符 |
| 海底摸月、河底撈魚以「最後一張可摸的牌」判斷 | `chkmake.c:739`、`chkmake.c:748`：`144 − 指標 == 16` | 相符 |

## 4. economy 與兩版伺服器的核對

| 規格 | fork 版 | 0.95p3 版 | 結果 |
|---|---|---|---|
| 初始金額 40000 | `mjgps.h:19`、`mjgps.c:582` | `gb/mjgps.c:36`（20000） | 相符 |
| 金額小於或等於 0 時不能開桌或加入 | `mjgps.c:39`、`mjgps.c:1003`、`mjgps.c:1052`、`mjgps.c:1083` | 沒有檢查 | 相符 |
| 被拒時的訊息 | `mjgps.c:1004`（加入）、`mjgps.c:1053`、`mjgps.c:1084`（開桌） | — | 相符 |
| 不提供登入救濟 | 已註解掉（`mjgps.c:677`–`684`） | `gb/mjgps.c:1025`–`1030` | 相符 |
| 金額由開桌者回報，伺服器直接寫入 | `checkscr.c:273`–`275`、`mjgps.c:1091`–`1098` | `gb/mjgps.c:1401`–`1415`；簽章驗證在 `gb/mjgps.c:124`–`146` | 相符 |
| 胡牌結算時已玩局數加一，流局不計 | `mjgps.c:1097`；流局時不送金額（`qkmj.c:870`–`889`） | `gb/mjgps.c:1414` | 相符 |
| 排名只計 16 局以上的玩家 | `mjgps.c:289`–`301` | 沒有排名（`gb/mjgps.c:383`–`408`） | 相符 |
| 登入成功時上線次數加一並記錄時間 | `mjgps.c:899`–`908`、`mjgps.c:948`–`957` | `gb/mjgps.c:1240` | 相符 |
| 原版記錄並顯示「帳號@主機」 | `qkmj.c:743`、`mjgps.c:900`–`906`（只記錄） | `gb/mjgps.c:403`（/STAT 會顯示） | 相符 |

## 5. design.md 附錄 D 與 CHANGES 的核對

逐條讀過 `legacy/QKMJ/CHANGES`（0.91 Beta 到 0.95p2，共 17 個版本），確認每一條影響規則或操作的修改都出現在附錄 D 的某一張表中。

- **核對時補上的條目**：0.95p「修正可以槓上一家牌的規定」、0.95p「修正有人中途加入時，圈風和局的資料不一致的 bug」、0.95m「數字鍵只要按一次就直接執行」、0.95i「解決莊家有時一開始不能槓的 bug」，以及 0.95d、0.95m 三條畫面相關的修改。
- **沒有列入附錄 D 的條目**：只修正當機、畫面殘留或訊息遺失的條目，例如「解決有時胡牌會當機的 bug」「修正一開始莊家補花時，最右邊那張牌背會消失的問題」「加快牌的重排速度」。0.94 Beta 與更早的條目描述的是基線本身。
- **過水**：`claim-arbitration` 的「過水」依據 CHANGES 的三條紀錄，解除條件另依 0.95p4 的執行檔。
  - CHANGES 0.95d「可判斷過水」：規格有這條規則。
  - CHANGES 0.95f「過水也考慮自摸的狀況」：規格把放棄自摸算作過水，過水期間也不提供自摸。這一條原文很短，兩種讀法（放棄自摸會觸發過水、過水時不能自摸）規格都採用了。
  - CHANGES 0.95m「修正過水的判斷方式，摸到一張花牌外自己不能胡的牌後才能胡」：規格原本照這句話寫成「摸到不能胡的牌才解除」。`add-qkmj-riichi-baseline-specs` 反組譯 0.95p4 之後改為依執行檔：下一次摸到或補到不是花牌的牌就解除，那張牌即使能胡也不提供自摸（`check_newcard` 0xD4FC–0xD640；過水期間 `check_make` 一律回報不能胡，0x1078A）。兩種寫法只差在「過水中摸到能胡的牌」之後：原本的寫法過水持續，現在的寫法過水解除。原版只在這張牌沒有帶來槓的選項時才解除，規格不沿用這一點（該 change 的 design.md D12）。
  - `legacy/QKMJ/readme.txt` 4.3.3「在你打出一張牌之前，你都不能再胡」是較早的寫法，與 0.95m 不同；規格不採用（design.md 的 D10），解除條件依上一點。
  - 0.95p5 用戶端內建的說明只在「立直」條目提到過水，沒有另外的定義。已宣告聽牌的玩家過水之後不會解除（成為相公），見 `qkmj-rules/ready-declaration`「放棄胡牌成為相公」。

## 6. design.md 附錄 F（VIP 等級制度）的重新驗證

用 `docs/qkmj-rules/tools/verify_levels.py` 重新從 `legacy/QKMJ/server/mjgps-solaris_x86` 導出數值。這支腳本把 repo 內的執行檔讀進來，在暫存目錄把 CRLF 還原成 LF（共移除 61 個 CR，檔案從 55,305 還原為 55,244 個位元組），以 `objdump` 反組譯後擷取常數，不會改動 repo 內的檔案。

| 檢查項目 | 來源函式 | 結果 |
|---|---|---|
| 等級表七列、每列四個數值與名稱 | `init_variable` | 與附錄 F.2 完全相同 |
| 同時上線上限 240 | `init_variable` | 相符 |
| 經驗值加 5、10、15（輸、不變、贏） | `process_message` | 相符 |
| 同一段程式把已玩局數加一 | `process_message` | 相符 |
| 開桌時底不得低於 500、台不得低於 200 | `process_message` | 相符 |
| 舊用戶端只能加入 500/200 的桌 | `process_message` | 相符 |
| 等級 1 到 4 以高一級的上限檢查加入 | `process_message` | 相符 |
| 救濟金額固定為 20,000、門檻為低於 15,000 | `welcome_user` | 相符 |
| 升等檢查等級 1 到 5、降等一次一級 | `welcome_user` | 相符 |
| 閒置時限 600 秒與 1,800 秒 | `gps_processing` | 相符 |

腳本只檢查常數是否存在於對應的函式中；各分支的條件（例如「等級 0 的玩家金額為負時中斷連線」）是閱讀反組譯結果得出的，寫在附錄 F。

## 7. 圖與格式的檢查

- **mermaid 圖**：把 7 份規則規格中的 14 個 mermaid 區塊抽成 `.mmd` 檔，用 `npx -y @mermaid-js/mermaid-cli -i <檔案> -o <檔案>.svg` 逐一轉成 SVG，全部成功。另外用一個故意寫錯的圖確認工具會回報錯誤（結束碼非 0）。黃底標示的狀態共 7 個，名稱都以 `Wait` 開頭：WaitDraw、WaitSelfDeclare、WaitDiscard、WaitClaims、WaitChowChoice、WaitReady，以及圖例中的 WaitXxx。
- **技術中立**：`grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(|訊息碼' openspec/specs/qkmj-rules` 沒有任何命中。規格中提到「伺服器」「用戶端」的地方都在說明原版的作法（`economy` 的原版參考）；「玩家的程式」出現在 `game-model` 與 `economy`，指的是任何一種玩家端，不指定實作。
- **格式**：`openspec validate add-qkmj-rules-baseline-specs --strict` 的結果是 valid，沒有警告。

## 8. 與 UX 規格的對照

UX 規格中提到「規則引擎」或涉及規則的敘述，都能對到 `qkmj-rules/*` 的 requirement。

| UX 規格的 requirement | 涉及規則的內容 | 對應的規則規格 |
|---|---|---|
| hand-presentation：開局畫面 | 莊家第 17 張、莊家直接進入出牌階段、資訊欄的圈風與門風 | hand-lifecycle：發牌、分配門風、莊家第一手 |
| hand-presentation：開局自動補花 | 從莊家開始依序補花 | hand-lifecycle：開局補花 |
| hand-presentation：回合指示、輪到自己摸牌的提示 | 輪到誰、等待按鍵摸牌 | turn-cycle：等待摸牌、摸牌 |
| hand-presentation：出牌的公開 | 牌加到牌河、思考時間 | turn-cycle：等待出牌、思考時間 |
| hand-presentation：摸到花牌自動補花 | 自動補一張 | turn-cycle：摸到花牌時補花 |
| hand-presentation：可執行動作的提示 | 可吃碰槓胡時才提示、只有上家的牌可以吃 | turn-cycle：計算自身選項；claim-arbitration：出牌後的選項、只詢問有選項的玩家 |
| hand-presentation：等所有人決定後才公布結果 | 優先順序、多家胡時取最近的一家、不洩漏別人的選項 | claim-arbitration：等待所有被詢問的玩家、仲裁的優先順序、截胡、只公開最後結果 |
| hand-presentation：吃碰槓的公開 | 被拿走的牌離開牌河、暗槓不顯示牌面、加槓標在原牌組 | game-model：公開資訊、私有資訊；turn-cycle：自身宣告、宣告結果的轉移 |
| hand-presentation：胡牌畫面 | 台型列表、總台數、莊家加台、亮牌 | scoring：胡牌結果；hand-lifecycle：亮牌 |
| hand-presentation：金額統計 | 每家原金額、變動、新金額 | scoring：付款；hand-lifecycle：結算 |
| hand-presentation：海底流局 | 剩保留張數仍無人胡、連莊數加一 | turn-cycle：流局條件；match-progression：每局結束後的莊家與圈風 |
| hand-presentation：局間節奏 | 全員確認後才開下一局 | hand-lifecycle：等待全員確認 |
| input-controls：摸牌鍵、出牌、動作選擇、吃法選擇、按 Enter 繼續 | 五種玩家動作 | game-model：玩家動作；claim-arbitration：選擇吃法 |
| table-screen：共用牌河、其他三家的牌區、牌局資訊欄、方位羅盤與思考時間 | 公開資訊的內容 | game-model：公開資訊；match-progression；hand-lifecycle：分配門風 |
| session：湊滿四人自動開打、一般成員離開、座位分配 | 開賽、有人離開時作廢、座位決定莊家順序 | match-progression：開賽、有人離開時本局作廢；game-model：座位與輪轉順序 |
| session：開桌、玩家狀態 | 金額門檻、排名 | economy：開桌與加入的金額門檻、排名 |

規則規格有、UX 規格還沒有對應畫面的地方共四項，都已列在 design.md 待決問題的「UX 規格需要的對應調整」：有多張牌可以槓時選擇槓哪一張；搶槓、七搶一、八仙過海的詢問；過水的提示；玩家名單與金額統計的「東家、南家」稱呼。這次對照沒有發現新的缺口，也沒有發現兩邊互相矛盾的敘述。

聽牌宣告的規則與畫面是同一個 change（`add-qkmj-riichi-baseline-specs`）一起加入的：`qkmj-rules/ready-declaration` 對應 `qkmj-ux/ready-declaration`，動作選擇列與按鍵改成六項。兩份規格逐條的依據見 `riichi-trace.md` 第 1、2 節。

## 9. 遷移演練

在暫存目錄建立空專案並執行 `openspec init`，把 `add-qkmj-uiux-baseline-specs` 與 `add-qkmj-rules-baseline-specs` 複製進去，依序封存。

- `openspec list --specs` 列出 9 個 `qkmj-ux/*` 與 7 個 `qkmj-rules/*` 規格。
- `openspec validate --specs --strict`：16 份全部通過。
- 每份規格的 Purpose 都帶進主規格，沒有 `TBD`；主規格中沒有殘留的 `## ADDED Requirements` 標題。
- 兩個 change 共 24 個 mermaid 區塊，封存後的主規格中也是 24 個。

加入 `add-qkmj-riichi-baseline-specs` 之後的演練（18 份規格）記在 [`riichi-trace.md`](riichi-trace.md) 第 9 節。
