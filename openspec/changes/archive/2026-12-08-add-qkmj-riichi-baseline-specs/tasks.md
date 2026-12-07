# Tasks

> 本 change 的「實作」是核對與整理規格文件，不修改 `qkmjclient/`、`qkmjserver/`、`mjgps/`、`legacy/` 或根目錄 `Dockerfile`。執行檔的還原、反組譯與執行一律在容器或暫存目錄進行，用的是副本。

## 1. 把逆向分析做成可以重跑的工具與追溯文件

- [x] 1.1 新增 `docs/qkmj-rules/tools/aout_dis.py`：讀取 `legacy/QKMJ/` 下的 a.out 執行檔，在記憶體中把 `0D 0A` 還原成 `0A`，解析符號表，反組譯指定的函式並把位址換回符號名稱與 Big5 字串；在檔頭註明需要 capstone 與建議的容器指令；驗證：對 `qkmj95p4-freebsd` 執行 `syms listen` 列出 `_check_listen`、`_process_listen`，`dis _check_listen` 的輸出中有五段對 `_check_make` 的呼叫
- [x] 1.2 新增 `docs/qkmj-rules/tools/verify_riichi.py`：從執行檔重新導出 design.md 附錄 B、E、G 的每一個數值並逐項比對，包括台型表第 53、54 項的名稱與台數、`check_number` 為 6、`check_name` 的六個字、`mj_item[60..63]` 的四個字元、四個視窗的大小與左上角、`show_cardbar` 四種情況的列欄常數與色彩配對、色彩配對的建立方式、四個版本中的「320%c」與立直棒字元；驗證：執行後印出每一項的結果，全部相符時結束碼為 0，repo 內的執行檔 `git status` 沒有變更
- [x] 1.3 新增 `docs/qkmj-rules/riichi-trace.md`：把 `qkmj-rules/ready-declaration` 與 `qkmj-ux/ready-declaration` 的每條 requirement，以及本 change 修改的 12 條 requirement，對到 0.95p4 的函式、位址與關鍵指令的說明，並標出規格刻意與原版不同的地方；驗證：兩份新規格的每條 requirement 在表中都有一列
- [x] 1.4 反組譯 `qkmj95p6-sunos`（SPARC）的 `check_listen`、`process_listen`、`check_newcard`、`check_card`、`write_check`、`check_tai53`、`check_tai54`，逐一與 0.95p4 的邏輯比對；驗證：`riichi-trace.md` 有一節列出每個函式「相同」或差異的內容，有差異時規格已修正或標明版本

## 2. 實際執行 0.95p5 擷取聽牌宣告的畫面

- [x] 2.1 新增 `docs/qkmj-ux/capture/Dockerfile.p5`（i386）：把 `legacy/qkmj95p5-linux` 複製到映像檔裡，在副本中清掉 ELF 標頭第 7 到 15 個位元組，設定 `TERMINFO`；伺服器先試 fork 版的 `mjgps`，登入不了就改建置 `legacy/QKMJ/gb/mjgps.c`；驗證：容器內四個 0.95p5 用戶端都能註冊、開桌、加入並進入打牌畫面。兩種伺服器都無法讓 0.95p5 進入打牌畫面時，把原因寫進 `docs/qkmj-ux/capture/README.md`，並把 2.2 到 2.4 改為在 `legacy-screens/README.md` 註明「依反組譯」
- [x] 2.2 讓 0.95p5 的牌牆可以固定：查出它洗牌用的亂數函式（0.95 有 `shuffle`、`generate_one_card`），調整 `fixedwall.c` 或另寫一個攔截函式庫；驗證：同一份牌牆檔連續執行兩次，四家的起手牌相同
- [x] 2.3 在 `capture.sh` 加入 `riichi` 情境並擷取快照到 `docs/qkmj-ux/legacy-screens/riichi-*.txt`：按 5 後「聽」反白、再按 5 取消、出牌後宣告無效、宣告成立時四個座位的畫面（立直棒的四種畫法）、宣告者畫面上其他三家的牌、別家摸牌時的牌面、系統代為摸打、已宣告者可以胡的提示、門清立直的胡牌畫面、碰牌後宣告而不計立直的胡牌畫面、天聽的胡牌畫面、放棄胡牌之後不再提示；驗證：每個檔案 24 列，`cursors.tsv` 與 `attrs/` 有對應的紀錄
- [x] 2.4 在 `docs/qkmj-ux/legacy-screens/README.md` 新增一節說明 0.95p5 的快照：怎麼產生、與 0.94 快照在聽牌以外的差異（例如牌背字元、台型用字），以及哪些情境擷取不到而依反組譯；驗證：2.3 列出的每個情境在這一節都有快照檔名或註記

## 3. 用快照與反組譯核對規格

- [x] 3.1 在 `docs/qkmj-ux/capture/check_screens.py` 加入聽牌宣告的檢查：六項動作列的欄位（59+3i）、「聽」的反白、四家立直棒的列欄與字元與顏色、宣告者畫面上其他三家的牌面位置、胡牌畫面上「立直」「天聽」的位置；並把原本針對 0.94 快照的動作列檢查標明為「0.94 的排法，規格已改採 0.95」；驗證：腳本結束碼為 0，`legacy-screens/matrix-check.md` 重新產生
- [x] 3.2 在 `docs/qkmj-ux/capture/scenario_map.tsv` 補上兩份新規格與被修改的 requirement 的所有情境，`map_scenarios.py` 的規格清單加入 `ready-declaration`，並讓它能同時讀取兩個命名空間；驗證：`map_scenarios.py` 結束碼為 0，`legacy-screens/scenario-map.md` 重新產生，每個新情境都標為快照、原始碼或新要求
- [x] 3.3 依 2.3 的快照與 1.4 的比對修正規格：座標、字元、顏色、字串與流程有出入的地方，改正 requirement 或寫成「原版為……」；驗證：`riichi-trace.md` 末尾列出每一處修正，沒有修正時寫明「無」
- [x] 3.4 把本 change 規格中的 mermaid 區塊抽出成暫存的 `.mmd` 檔，用 `npx -y @mermaid-js/mermaid-cli` 逐一轉成圖；驗證：全部轉換成功，另用一個故意寫錯的圖確認工具會回報錯誤
- [x] 3.5 技術中立檢查：執行 `grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(|訊息碼|a\.out|ELF' openspec/changes/add-qkmj-riichi-baseline-specs/specs`；驗證：沒有命中，或命中都在「原版」的語境中，結果記在 `riichi-trace.md`
- [x] 3.6 執行 `openspec validate add-qkmj-riichi-baseline-specs --strict`；驗證：輸出為 valid，沒有警告

## 4. 更新遷移文件

- [x] 4.1 更新 `docs/qkmj-ux/legacy-reference.md` 附錄 F 與 `docs/qkmj-rules/legacy-trace.md`：把「立直與天聽」從候選功能改成指向 `qkmj-rules/ready-declaration` 與 `qkmj-ux/ready-declaration`，並把 design.md 附錄 H 的觀察補進候選清單；驗證：文件中不再把立直列為「未納入」，新增的每一項都有出處
- [x] 4.2 更新 `docs/qkmj-ux/MIGRATION.md`：規格數量改為 18 份、建議的提案順序加入聽牌宣告（排在「接上規則引擎」之後）、拿快照當測試的注意事項加入「動作列的 0.94 快照與規格不同」；驗證：文件中的數量與 `openspec list --specs` 在演練專案中的輸出一致

## 5. 整合驗證

- [x] 5.1 封存演練：在暫存目錄建立空專案並執行 `openspec init`，複製目前的 `openspec/specs/` 與本 change，執行 archive，再執行 `openspec list --specs` 與 `openspec validate --specs --strict`；驗證：列出 18 份規格、全部通過；主規格中 12 條被修改的 requirement 各只出現一次，內容是修改後的版本；兩份新規格的 Purpose 沒有佔位文字
- [x] 5.2 一致性檢查：在演練專案的主規格中搜尋 `60+3i`、`（0–4）`、`0 到 4`、`0 1 2 3 4」`、`杠、胡）`；驗證：只剩 `screen-matrix`「動作選擇列」中說明 0.94 排法的那一句，其他地方都已是六項的寫法

## Workflow follow-up

- 審閱通過後，用 `/opsx:archive` 封存本 change，主規格成為 18 份。
- 封存後直接修正 `openspec/specs/qkmj-ux/screen-matrix/spec.md` Purpose 的總覽圖：第 13、14 列改成六項的畫法（delta 不能修改 Purpose），圖例加上「聽」。
- 封存後在本 repo 執行 `openspec validate --specs --strict`、`check_screens.py` 與 `map_scenarios.py`，確認主規格與快照仍然一致。
