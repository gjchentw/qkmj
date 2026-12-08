# Tasks

> 本 change 的「實作」是核對與整理規格文件，不修改 `qkmjclient/`、`qkmjserver/`、`mjgps/`、`legacy/` 或根目錄 `Dockerfile`。執行檔的反組譯與執行一律在容器或暫存目錄進行，用的是副本。

## 1. 把逆向分析做成可以重跑的工具與追溯文件

- [x] 1.1 新增 `docs/qkmj-rules/tools/verify_rounds.py`（重用 `verify_riichi.py` 的載入、反組譯與字串解碼函式）：從 `qkmj95p4-freebsd` 重新導出 design.md 附錄 B、C 的每一個數值並逐項比對，包括 `show_result` 每次移動游標的列欄、每個字串與它的原始位元組、色彩配對、清空的範圍、時間的除數與格式、`%+6ld` 與 `%2d` 的欄位；`process_make` 的三個計數與金額累加、顯示條件、繼續提示的座標、出現時的兩個模式值；`opening` 的歸零條件與四個欄位；`process_key` 模式 7 的按鍵分支與確認後的三個座標；`return_cursor` 模式 7 的游標算式；「開始新的牌局...」只有一處引用。驗證：執行後印出每一項的結果，全部相符時結束碼為 0，`git status` 顯示 `legacy/` 沒有變更
- [x] 1.2 在 `verify_rounds.py` 加入 0.95p5（`legacy/qkmj95p5-linux`）的比對：以字串的引用位置找到對應的三段程式（顯示統計、顯示條件與繼續提示、歸零），逐一比對呼叫順序與常數。驗證：輸出逐項列出「相同」或差異的內容；有差異時在 1.4 的文件記錄，並修正規格或標明版本
- [x] 1.3 查明搶槓、七搶一、八仙過海在 0.95p4 進入 `process_make` 時「牌的來源」是哪個座位，確認它們各自算進自摸還是胡牌與放槍。驗證：結果寫進 1.4 的文件；與 `qkmj-rules/match-progression`「四圈統計的累計」不同時，在該 requirement 加上「原版為……」
- [x] 1.4 新增 `docs/qkmj-rules/rounds-trace.md`：把本 change 新增的 11 條與修改的 12 條 requirement 各自對到 0.95p4 的函式、位址與說明，並標出規格刻意與原版不同的地方（統計由系統算一次、有人離開時依基線處理）。驗證：23 條 requirement 在表中都有一列，表中引用的位址都能用 1.1 的工具重現

## 2. 實際執行 0.95p5 擷取四圈統計畫面

- [x] 2.1 新增 `docs/qkmj-ux/capture/rounds_plan.py`：一份能打完一將的固定牌牆計畫，至少 17 局，其中至少一局自摸、至少一局莊家連莊，其餘由閒家胡莊家打出的第一張牌；四家的輸贏金額與三種次數彼此不同。驗證：`autoplay.py wall` 能從它產生牌牆檔，腳本印出預期的統計（每個座位的金額、放槍、胡牌、自摸）
- [x] 2.2 在 `autoplay.py` 加入四圈統計畫面的步驟：辨識畫面、按 TAB、按 Enter 或 Space、等到「開始新的牌局...」。驗證：用 2.1 的計畫連續執行兩次，兩次都走到新的一將的東風圈第一局，四家的統計數字與 2.1 的預期相同
- [x] 2.3 在 `capture.sh` 加入 `rounds` 情境，擷取快照到 `docs/qkmj-ux/legacy-screens/rounds-*.txt`：最後一局的金額統計、統計畫面剛出現（四個座位各一張）、沒按 TAB 就按 Enter、按 TAB 之後、在繼續模式按其他鍵、統計畫面上有人說話、按 Ctrl-L 重繪之後、一人按 Enter 確認之後、另一人按 Space 確認之後、三人已確認時、全員確認後的新一局。驗證：每個檔案 24 列，`cursors.tsv` 與 `attrs/` 有對應的紀錄
- [x] 2.4 在 `docs/qkmj-ux/legacy-screens/README.md` 與 `docs/qkmj-ux/capture/README.md` 各新增一節：`rounds` 情境怎麼執行、所花時間每次不同所以比對時要遮掉、哪些情境擷取不到而依反組譯。驗證：2.3 列出的每個情境在說明中都有快照檔名或註記；照說明的指令能重新產生快照。如果 `rounds` 情境最後做不出來，把原因寫在這裡，並把 2.3 的情境全部標為「依反組譯」

## 3. 用快照與反組譯核對規格

- [x] 3.1 在 `docs/qkmj-ux/capture/check_screens.py` 加入四圈統計的檢查：標題與時間的位置與格式（不比對時間的數值）、第 4 到 14 列每一列的框線、欄位名稱、座位名稱、玩家名稱、金額與次數的欄位與 2.1 的預期值、繼續提示、確認後的文字與清空範圍、繼續模式的游標 (16,21)、各段文字的顏色、右欄與訊息區沒有被改動。驗證：腳本結束碼為 0，`legacy-screens/matrix-check.md` 重新產生
- [x] 3.2 在 `docs/qkmj-ux/capture/scenario_map.tsv` 補上本 change 新增與修改的 requirement 的所有情境，並讓 `map_scenarios.py` 讀取 `qkmj-rules` 中與四圈統計有關的 requirement。驗證：`map_scenarios.py` 結束碼為 0，`legacy-screens/scenario-map.md` 重新產生，每個新情境都標為快照、原始碼或新要求
- [x] 3.3 依 2.3 的快照與 1.2、1.3 的結果修正規格：座標、字元、顏色、提示的屬性、統計畫面期間右欄的內容、出現時有沒有提醒，有出入的地方改正 requirement 或寫成「原版為……」。驗證：`rounds-trace.md` 末尾列出每一處修正，沒有修正時寫明「無」
- [x] 3.4 把本 change 規格中的 mermaid 區塊（`client-shell` 的三個）抽出成暫存的 `.mmd` 檔，用 `npx -y @mermaid-js/mermaid-cli` 逐一轉成圖。驗證：全部轉換成功，另用一個故意寫錯的圖確認工具會回報錯誤
- [x] 3.5 技術中立檢查：執行 `grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(|訊息碼|a\.out|ELF' openspec/changes/add-qkmj-four-round-stats-baseline-specs/specs`。驗證：沒有命中，或命中都在「原版」的語境中，結果記在 `rounds-trace.md`
- [x] 3.6 執行 `openspec validate add-qkmj-four-round-stats-baseline-specs --strict`。驗證：輸出為 valid，沒有警告

## 4. 更新遷移文件

- [x] 4.1 更新 `docs/qkmj-ux/legacy-reference.md` 附錄 F：把「打完四圈的統計畫面」從候選改成指向規格；把「每局開始顯示『開始新的牌局...』」改正為只在四圈統計畫面確認後出現；為 design.md 附錄 D 的觀察補上位址。驗證：文件中不再把四圈統計列為未納入，修改的每一項都有出處
- [x] 4.2 更新 `docs/qkmj-ux/MIGRATION.md`：「留給新專案決定的事」移除打完四圈的統計，改列 design.md 的 Open Questions；快照數量、情境數與檢查項數改成 3.1、3.2 的輸出；「拿快照當測試時要注意」加入所花時間要遮掉。驗證：文件中的數字與 `check_screens.py`、`map_scenarios.py` 的輸出一致
- [x] 4.3 更新 `docs/qkmj-rules/legacy-trace.md`：在說明處加上指向 `rounds-trace.md` 的一句，並在「牌局沒有終點」的對照列補上四圈統計。驗證：連結的檔案存在，該列的內容與修改後的 requirement 一致

## 5. 整合驗證

- [x] 5.1 封存演練：在暫存目錄複製目前的 `openspec/`，執行 archive，再執行 `openspec list --specs` 與 `openspec validate --specs --strict`。驗證：列出 18 份規格、全部通過；12 條被修改的 requirement 在主規格中各只出現一次，內容是修改後的版本；11 條新增的 requirement 都在
- [x] 5.2 一致性檢查：在演練專案的主規格中搜尋「五種輸入模式」「四種輸入模式」「其他三種之間」「打牌畫面的四種模式」，並逐一確認規格裡以「見「…」」引用的 requirement 名稱都存在。驗證：四個舊寫法都沒有殘留，沒有指向不存在的 requirement

## Workflow follow-up

- 審閱通過後，用 `/opsx:archive` 封存本 change，主規格仍是 18 份。
- 封存後直接修改三處 Purpose 裡的圖（delta 不能修改 Purpose）：`qkmj-rules/match-progression` 的狀態圖加上「打完一將時公布四圈統計」；`qkmj-rules/hand-lifecycle` 的狀態圖在結算到等待確認的轉移標上四圈統計；`qkmj-ux/screen-matrix` 的疊加區域圖加上「四圈統計，蓋住牌桌區 列 0–17 欄 2–55」。
- 封存後在本 repo 執行 `openspec validate --specs --strict`、`check_screens.py` 與 `map_scenarios.py`，確認主規格與快照仍然一致。
