# 把 QKMJ 基線規格搬到新專案

這份說明給要在新專案重製 QKMJ 的人。這個 repo 只產出規格與參考資料，不在這裡開發；照下面的步驟把它們搬過去，就可以從新專案的第一個提案開始。

## 要搬的東西

規格分四批，都已經封存：UI/UX 與規則兩批在 2026-11-27；第三批 `add-qkmj-riichi-baseline-specs` 在 2026-12-08，加入原作者 0.95 版的聽牌宣告（立直與天聽），並把動作選擇列改成六項；第四批 `add-qkmj-four-round-stats-baseline-specs` 也在 2026-12-08，加入原作者 0.95 版的四圈統計（每打完一將顯示的統計畫面與它的操作），沒有增加規格的份數。主規格在 `openspec/specs/`，一共 18 份。

複製下列路徑。目的地的相對路徑請保持一樣，文件之間的連結與核對腳本才找得到彼此。

| 來源 | 內容 | 必要性 |
|---|---|---|
| `openspec/specs/qkmj-ux/` | 10 份 UI/UX 規格 | 必要 |
| `openspec/specs/qkmj-rules/` | 8 份規則規格 | 必要 |
| `docs/qkmj-ux/legacy-screens/` | 360 個原版畫面快照（0.94 fork 的 232 個；0.95p5 聽牌宣告的 84 個，檔名以 `riichi-` 開頭；0.95p5 四圈統計的 44 個，檔名以 `rounds-` 開頭）、游標位置、屬性，以及兩份核對表 | 必要，是畫面的參考答案 |
| `docs/qkmj-ux/legacy-reference.md` | 牌面代碼與配色、按鍵、台型、相對於原版的調整、候選功能、產品背景 | 建議 |
| `docs/qkmj-ux/legacy-docs/` | 原作者的三份說明文件（UTF-8） | 建議 |
| `docs/qkmj-ux/capture/` | 擷取與核對用的工具 | 只需要 `check_screens.py`、`rounds_plan.py`（四圈統計的預期數字由它算出）、`map_scenarios.py`、`scenario_map.tsv` 就能在新專案重跑核對；其餘工具要搭配這個 repo 的原版原始碼才能用 |
| `docs/qkmj-rules/` | 規則規格對原始碼的追溯表、59 手台數樣本與原版的計算結果；聽牌宣告與四圈統計對 0.95p4 執行檔的追溯表（`riichi-trace.md`、`rounds-trace.md`） | 建議。`tools/` 底下的反組譯與核對工具要搭配這個 repo 的 `legacy/` 才能用 |
| `openspec/changes/archive/` 底下的四個 change | 四批規格的 proposal 與 design.md（設計理由、待決問題、候選規則） | 選擇性，當背景資料 |

不要搬 `qkmjclient/`、`qkmjserver/`、`mjgps/`、`legacy/` 與根目錄的 `Dockerfile`。規格刻意不綁定原版的實作；需要查原版行為時回到這個 repo 看。

## 步驟

```bash
# 1. 在新專案建立 OpenSpec
cd <新專案>
openspec init

# 2. 複製規格與文件（<qkmj> 是這個 repo 的路徑）
mkdir -p openspec/specs docs
cp -R <qkmj>/openspec/specs/qkmj-ux    openspec/specs/
cp -R <qkmj>/openspec/specs/qkmj-rules openspec/specs/
cp -R <qkmj>/docs/qkmj-ux              docs/
cp -R <qkmj>/docs/qkmj-rules           docs/

# 3. 確認規格能被辨識而且有效
openspec list --specs
openspec validate --specs --strict

# 4. 確認規格與快照仍然對得上
python3 docs/qkmj-ux/capture/map_scenarios.py
python3 docs/qkmj-ux/capture/check_screens.py
```

第 3 步應該列出 10 個 `qkmj-ux/*` 與 8 個 `qkmj-rules/*` 規格，一共 18 份，全部通過。第 4 步應該印出「共 351 個情境」與「共 899 項檢查，899 項相符，0 項不符」。

## 第一個提案：技術選型

規格只規定玩家看得到的結果，沒有指定語言、介面函式庫、終端控制方式或網路傳輸。`qkmj-ux/terminal-environment` 要求在動手實作之前留下選型決策紀錄。建議新專案的第一個提案就做這件事，用下表逐項評估每個候選技術：

| 準則 | 要回答的問題 | 相關的規格與資料 |
|---|---|---|
| Unicode 寬度正確性 | 框線、□、▉、▇、◇、★，以及立直棒的 ▂、▊、▄、▎，在各種終端都能剛好佔 2 欄嗎？做不到時怎麼退到純 ASCII？ | `terminal-environment`、`screen-matrix`「原版格線與 2 欄字元規則」、`ready-declaration`「純 ASCII 與無色彩模式的立直棒」；反例見 `legacy-screens/evidence-ambiguous-width.txt` |
| 顏色分層 | 無色、16 色、256 色、全彩各怎麼呈現？關掉顏色後還分得出莊家、輪到誰、可選的動作嗎？ | `terminal-environment`、`tile-glyphs` |
| 按鍵處理 | 方向鍵、Ctrl 組合鍵、TAB、Enter 的各種送法都收得到嗎？ | `input-controls`、`client-shell` |
| 輸入法組字 | 能直接輸入中文嗎？刪除時以字為單位嗎？ | `input-controls`「輸入列編輯」 |
| 視窗尺寸變更 | 終端變大、變小、小於 80×24 時怎麼處理？ | `terminal-environment`「80×24 基線尺寸與尺寸調整」 |
| 遠端遊玩 | 玩家要安裝程式，還是連線進來就能玩？原版的 fork 是後者 | `legacy-reference.md` 附錄 G.1 |
| 延遲 | 原版所有訊息都經過桌長轉送，桌長慢全桌都慢。新的架構由誰當裁判？ | `qkmj-rules/game-model`；`legacy-reference.md` 附錄 G.7 |
| 跨平台發佈 | 要支援哪些作業系統與終端？ | — |
| 能否擷取畫面做自動化測試 | 能不能把畫面取成 80×24 的文字，與 `legacy-screens/` 的快照逐格比對？ | `legacy-screens/README.md` |

最後一項會決定之後每個提案怎麼驗收，建議在選型時就做一個小實驗：畫出打牌畫面的框線，取成文字，與 `legacy-screens/play-101-deal-seat1.txt` 比對。

## 建議的後續提案順序

每個提案都有對應的規格與可以直接比對的快照。前一個提案做出來的東西，是後一個的基礎。

| 順序 | 提案 | 主要的規格 | 拿來驗收的快照 |
|---|---|---|---|
| 1 | 文字牌與靜態的牌桌畫面：給一個牌局狀態，畫出 80×24 的畫面 | `tile-glyphs`、`table-screen`、`screen-matrix` | `play-101-deal-seat1` 到 `seat4`、`play-120-second-pong-seat1` 到 `seat4`、`play-122-win-*`、`play-123-settle-*`、`play-304-exhausted-*` |
| 2 | 按鍵與模式：選牌、動作選擇、吃法選擇、對話、TAB 切換、輸入欄編輯 | `input-controls`、`client-shell` | `play-102` 到 `play-112`、`play-602` 到 `play-613`、`lobby-28` 到 `lobby-38`，以及 `cursors.tsv` |
| 3 | 登入與大廳：問答、大廳畫面、查詢與溝通指令 | `session`（連線、登入、查詢、私訊、邀請）、`preferences` | `account-*`、`lobby-*` |
| 4 | 牌桌的生命週期：開桌、加入、離開、踢人、湊滿四人 | `session`（牌桌的部分） | `session-*` |
| 5 | 接上規則引擎：摸牌、出牌、宣告、補花、胡牌、結算、流局的呈現 | `hand-presentation`，以及 `qkmj-rules/*`（`ready-declaration` 留到下一項） | `play-1xx` 到 `play-5xx` 的完整牌局，動作順序見 `legacy-screens/logs/play.log` |
| 6 | 聽牌宣告：按 5 宣告與取消、立直棒、宣告者看到其他三家的牌、系統代為摸打、放棄胡牌成為相公、立直與天聽的台數 | `qkmj-ux/ready-declaration`、`qkmj-rules/ready-declaration`，以及 `scoring`「聽牌宣告台型」、`claim-arbitration`「過水」 | `riichi-1xx` 到 `riichi-5xx` 的五局，動作順序見 `legacy-screens/logs/riichi.log` |
| 7 | 四圈統計：每局累計、打完一將時公布、統計畫面、繼續模式（按 TAB 再按 Enter 或 Space）、全員確認後開始下一將 | `qkmj-rules/match-progression` 的四圈統計四條；`screen-matrix` 以「四圈統計畫面」開頭的五條、`hand-presentation`「四圈統計」、`input-controls`「繼續模式的按鍵」、`client-shell`「打牌畫面的輸入模式」 | `rounds-1xx` 到 `rounds-3xx`：一將 17 局加上新的一將第一局，動作順序見 `legacy-screens/logs/rounds.log`，每一局的金額與預期的統計見 `legacy-screens/logs/rounds-expected.txt` |

規則引擎本身不需要畫面，可以與第 1 到 4 項平行進行。建議的順序是 `game-model` → `hand-lifecycle` 與 `turn-cycle` → `claim-arbitration` → `scoring` → `match-progression` → `economy` → `ready-declaration`。台數可以用 `docs/qkmj-rules/scoring-samples.md` 的 59 手樣本驗收。

聽牌宣告排在最後，因為它要靠前面每一項：摸打循環、宣告與仲裁、過水、台數與結算。但動作選擇列從第 1 項起就要照六項的排法畫（`screen-matrix`「動作選擇列」），第 2 項的動作選擇也要有六個位置。建議的做法是：第 6 項完成之前，「聽」先維持正常顯示，選了沒有作用。

四圈統計只需要第 5 項的結算與局間確認，不必等聽牌宣告，第 5 項之後隨時可以做。第 2 項設計輸入模式時，先把「繼續模式」算進去：打牌畫面有五種輸入模式（`client-shell`「打牌畫面的輸入模式」）。

## 拿快照當測試時要注意

- 快照的欄位規則是「ASCII 字元 1 欄，其他字元 2 欄」，比對時要用同一條規則換算欄號。
- 思考時間與登入時間每次都不同，比對時要略過。四圈統計畫面的所花時間也是：有統計畫面的 `rounds-` 快照，第 2 列欄 43–49 寫著那一將實際花的時間（這一批是「0:01:10」），比對時要遮掉這 7 欄，或只比對格式。
- 快照是原版的畫面，包含原版的缺陷。規格要求不得沿用的地方，重製版的畫面應該與快照不同。這些地方列在 `legacy-screens/README.md` 的「原版的缺陷，規格要求不得沿用」，在 `scenario-map.md` 裡標為「原版的反例」。最容易踩到的幾個：
  - 加入牌桌的玩家，快照裡自己的名稱前面有「^B」「^C」「^D」，重製版不該有。
  - 對家的加槓標記，快照畫在 (2,42−6k)，規格要求畫在 (2,44−6k)。
  - 亮牌時對家的暗槓，快照翻開最左邊那張，規格要求翻開中間那張。
  - 按 Ctrl-L 之後的快照沒有顏色，規格要求重繪後顏色完整。
  - 四圈統計的繼續模式按 Ctrl-L，快照沒有反應（`rounds-207-continue-ctrl-l`；第 3 列的「####」是擷取工具留下的記號，不是原版的畫面），規格要求照樣重繪。
  - 四圈統計畫面上，快照的玩家名單還是結算前的金額；規格要求在金額統計時就更新。
- 示範牌局的牌牆與每個座位的動作寫在 `capture/play_plan.py`，可以照同樣的順序餵給新的規則引擎，產生一樣的牌局。原版有幾個會弄亂牌局狀態的錯誤，示範牌局刻意避開，其中一個影響牌牆的順序：桌長摸到花時會多耗掉一張牌（第 1 局牌牆裡小明摸到「冬」之後的那張九筒）。照規格實作的引擎不會跳過那張牌，重現第 1 局時要把它從牌牆拿掉。
- 動作選擇列的 0.94 快照與規格不同。規格已改採 0.95 的六項排法（第 i 項在欄 59+3i，最後一項是「聽」），而檔名不是 `riichi-` 開頭的快照都是 0.94 的五項排法（第 i 項在欄 60+3i）。拿 0.94 的快照比對時要略過第 13、14 列的欄 59 到 75，這兩列改用 `riichi-` 的快照比對。還要注意 0.95 的畫面把代號 3 的項目寫成「槓」，規格沿用「杠」。
- `riichi-` 開頭的 84 個快照是 0.95p5 的畫面，只能拿來核對聽牌宣告與動作選擇列。牌背、牌河框線的四個角、最近出牌框的括號、「摸牌」的屬性、金額統計的欄寬等地方與 0.94 不同，規格仍以 0.94 為準；完整的對照在 `legacy-screens/README.md`「與 0.94 快照在聽牌以外的差異」。
- 天聽的胡牌畫面是原版的反例：`riichi-204-win-heaven-ready-seat2`（胡牌者）顯示天聽 8 台，`seat1`、`seat3`、`seat4` 卻顯示立直 1 台，金額也跟著不同。規格要求四家的台型、台數與金額相同，以胡牌者那一張為準。
- 聽牌宣告的示範牌局寫在 `capture/riichi_plan.py`，一共五局，每一局都指定了牌牆。
- `rounds-` 開頭的 44 個快照同樣是 0.95p5 的畫面，只能拿來核對四圈統計：統計畫面、繼續模式，以及打完一將前後的流程。它們與 0.94 的差異和 `riichi-` 的快照一樣。
- 四圈統計的示範牌局寫在 `capture/rounds_plan.py`：一將 17 局，每一局都指定了牌牆，而且都在第一巡結束。直接執行這個檔案會印出每一局的台數、四家的金額變動與預期的統計，可以拿來驗收規則引擎的累計。

## 留給新專案決定的事

四批規格的 design.md 各有一節「Open Questions」，以及候選功能與候選規則的附錄，都刻意沒有寫進規格。開始實作前建議先看過，至少決定下面幾件：

- 由誰當裁判。原版是桌長的用戶端，規格只要求有一個不洩漏隱藏資訊的裁判。
- 偏好設定存在哪裡。免安裝遊玩時，玩家沒有自己的設定檔。
- 要不要匯入既有的玩家資料。格式與注意事項見 `legacy-reference.md` 附錄 G.2。
- 決策有沒有時限，掛機怎麼處理。
- 要不要採用原作者 0.95 版之後的其他規則與制度：四種和局、VIP 等級制度，以及 `legacy-reference.md` 附錄 F 列出的 0.95 行為（例如下家不能槓上家打出的牌、四暗刻 5 台）。
- 聽牌宣告的細節。立直與天聽已經納入基線，但有幾處照原版寫的地方可以再議：宣告不限門清、宣告者看得到其他三家的牌、過水中不能宣告、過水的解除條件、相公只告知本人。理由見 `add-qkmj-riichi-baseline-specs` 的 design.md「Open Questions」。完全不要聽牌宣告的話，要移除兩份 `ready-declaration` 並把動作選擇列改回五項。
- 四圈統計的細節。四圈統計已經納入基線，但有幾處照原版寫的地方可以再議：統計畫面出現後要先按 TAB 才能確認（要不要一出現就把焦點放在「[ ]」，或讓輸入列是空的時候按 Enter 也算確認）；「胡牌」欄不含自摸（要不要改成包含自摸的總次數）；要不要加入真正的終局（打完一將就結束、排名、換位），基線的牌局沒有終點；要不要把每一將的統計保存下來供日後查詢，原版只顯示一次。理由見 `add-qkmj-four-round-stats-baseline-specs` 的 design.md「Open Questions」。
- 授權與致謝。原版沒有授權條款。

要改動基線時，請在新專案用 MODIFIED delta 修改對應的 requirement，不要私下偏離規格；這樣哪些地方與原版不同、為什麼不同，都會留下紀錄。
