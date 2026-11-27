# 把 QKMJ 基線規格搬到新專案

這份說明給要在新專案重製 QKMJ 的人。這個 repo 只產出規格與參考資料，不在這裡開發；照下面的步驟把它們搬過去，就可以從新專案的第一個提案開始。

## 要搬的東西

兩批規格已經封存（2026-11-27），主規格在 `openspec/specs/`。複製下列路徑。目的地的相對路徑請保持一樣，文件之間的連結與核對腳本才找得到彼此。

| 來源 | 內容 | 必要性 |
|---|---|---|
| `openspec/specs/qkmj-ux/` | 9 份 UI/UX 規格 | 必要 |
| `openspec/specs/qkmj-rules/` | 7 份規則規格 | 必要 |
| `docs/qkmj-ux/legacy-screens/` | 232 個原版畫面快照、游標位置、屬性，以及兩份核對表 | 必要，是畫面的參考答案 |
| `docs/qkmj-ux/legacy-reference.md` | 牌面代碼與配色、按鍵、台型、相對於原版的調整、候選功能、產品背景 | 建議 |
| `docs/qkmj-ux/legacy-docs/` | 原作者的三份說明文件（UTF-8） | 建議 |
| `docs/qkmj-ux/capture/` | 擷取與核對用的工具 | 只需要 `check_screens.py`、`map_scenarios.py`、`scenario_map.tsv` 就能在新專案重跑核對；其餘工具要搭配這個 repo 的原版原始碼才能用 |
| `docs/qkmj-rules/` | 規則規格對原始碼的追溯表、59 手台數樣本與原版的計算結果 | 建議 |
| `openspec/changes/archive/` 底下的兩個 change | 兩批規格的 proposal 與 design.md（設計理由、待決問題、候選規則） | 選擇性，當背景資料 |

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

第 3 步應該列出 9 個 `qkmj-ux/*` 與 7 個 `qkmj-rules/*` 規格，全部通過。第 4 步應該印出「208 個情境」與「327 項相符，0 項不符」。

## 第一個提案：技術選型

規格只規定玩家看得到的結果，沒有指定語言、介面函式庫、終端控制方式或網路傳輸。`qkmj-ux/terminal-environment` 要求在動手實作之前留下選型決策紀錄。建議新專案的第一個提案就做這件事，用下表逐項評估每個候選技術：

| 準則 | 要回答的問題 | 相關的規格與資料 |
|---|---|---|
| Unicode 寬度正確性 | 框線、□、▉、▇、◇、★ 在各種終端都能剛好佔 2 欄嗎？做不到時怎麼退到純 ASCII？ | `terminal-environment`、`screen-matrix`「原版格線與 2 欄字元規則」；反例見 `legacy-screens/evidence-ambiguous-width.txt` |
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
| 5 | 接上規則引擎：摸牌、出牌、宣告、補花、胡牌、結算、流局的呈現 | `hand-presentation`，以及全部的 `qkmj-rules/*` | `play-1xx` 到 `play-5xx` 的完整牌局，動作順序見 `legacy-screens/logs/play.log` |

規則引擎本身不需要畫面，可以與第 1 到 4 項平行進行。建議的順序是 `game-model` → `hand-lifecycle` 與 `turn-cycle` → `claim-arbitration` → `scoring` → `match-progression` → `economy`。台數可以用 `docs/qkmj-rules/scoring-samples.md` 的 59 手樣本驗收。

## 拿快照當測試時要注意

- 快照的欄位規則是「ASCII 字元 1 欄，其他字元 2 欄」，比對時要用同一條規則換算欄號。
- 思考時間與登入時間每次都不同，比對時要略過。
- 快照是原版的畫面，包含原版的缺陷。規格要求不得沿用的地方，重製版的畫面應該與快照不同。這些地方列在 `legacy-screens/README.md` 的「原版的缺陷，規格要求不得沿用」，在 `scenario-map.md` 裡標為「原版的反例」。最容易踩到的幾個：
  - 加入牌桌的玩家，快照裡自己的名稱前面有「^B」「^C」「^D」，重製版不該有。
  - 對家的加槓標記，快照畫在 (2,42−6k)，規格要求畫在 (2,44−6k)。
  - 亮牌時對家的暗槓，快照翻開最左邊那張，規格要求翻開中間那張。
  - 按 Ctrl-L 之後的快照沒有顏色，規格要求重繪後顏色完整。
- 示範牌局的牌牆與每個座位的動作寫在 `capture/play_plan.py`，可以照同樣的順序餵給新的規則引擎，產生一樣的牌局。原版有幾個會弄亂牌局狀態的錯誤，示範牌局刻意避開，其中一個影響牌牆的順序：桌長摸到花時會多耗掉一張牌（第 1 局牌牆裡小明摸到「冬」之後的那張九筒）。照規格實作的引擎不會跳過那張牌，重現第 1 局時要把它從牌牆拿掉。

## 留給新專案決定的事

兩批規格的 design.md 各有一節「Open Questions」，以及候選功能與候選規則的附錄，都刻意沒有寫進規格。開始實作前建議先看過，至少決定下面幾件：

- 由誰當裁判。原版是桌長的用戶端，規格只要求有一個不洩漏隱藏資訊的裁判。
- 偏好設定存在哪裡。免安裝遊玩時，玩家沒有自己的設定檔。
- 要不要匯入既有的玩家資料。格式與注意事項見 `legacy-reference.md` 附錄 G.2。
- 決策有沒有時限，掛機怎麼處理。
- 要不要採用原作者 0.95 版之後的規則與制度：四種和局、立直、打完四圈的統計、VIP 等級制度。
- 授權與致謝。原版沒有授權條款。

要改動基線時，請在新專案用 MODIFIED delta 修改對應的 requirement，不要私下偏離規格；這樣哪些地方與原版不同、為什麼不同，都會留下紀錄。
