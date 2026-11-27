# Tasks

> 本 change 的「實作」是核對與整理規格文件，不修改 `qkmjclient/`、`qkmjserver/`、`mjgps/` 或根目錄 `Dockerfile`。需要編譯原版程式碼來核對時，一律複製到暫存目錄進行。

## 1. 對照原始碼核對狀態轉移

- [x] 1.1 新增 `docs/qkmj-rules/legacy-trace.md`：逐一列出 `turn-cycle`、`claim-arbitration`、`hand-lifecycle`、`match-progression` 四份規格 Purpose 圖中的每條轉移，對應到原版的程式位置（轉成 UTF-8 後的 `檔案:行號`）或標明「本規格修正／補上」；驗證：每張圖的每條轉移都在表中有一列
- [x] 1.2 核對規格中每個「原版為……」與 design.md 附錄 A、C 的出處：用 `iconv -f CP950 -t UTF-8` 轉碼後打開該行，確認描述的行為確實存在；驗證：出處有誤的地方已修正，`legacy-trace.md` 末尾記錄核對結果
- [x] 1.3 核對 `game-model` 與 `hand-lifecycle` 中的張數：發牌後可摸張數 63、開局補花與摸到花牌時可摸張數的變化，對照 `qkmj.c` 的 `open_deal` 與 `show_num`；驗證：規格情境中的數字與原版算法一致，或已標為修正
- [x] 1.4 核對 `economy` 與兩版大廳伺服器：初始金額（`qkmjserver/mjgps.h`）、上桌門檻與錯誤訊息（`qkmjserver/mjgps.c` 的 `MIN_JOIN_MONEY` 與訊息 011、012、014）、已玩局數與金額更新（訊息 020）、排名算法（`list_stat`）、登入紀錄（訊息 102），以及 0.95p3 版的救濟規則（`legacy/QKMJ/gb/mjgps.c` 的 `welcome_user`）；驗證：`economy` 每條 requirement 在 `legacy-trace.md` 都有對應的原始碼位置，數值不一致的地方已修正
- [x] 1.5 逐條核對 design.md 附錄 D 與 `legacy/QKMJ/CHANGES`（轉成 UTF-8 後閱讀）：每一條影響規則或操作的修改都出現在附錄 D 的某一張表中；過水的要求與 `legacy/QKMJ/readme.txt` 4.3.3 及 CHANGES 的 0.95d、0.95f、0.95m 三條一致；驗證：核對結果記在 `legacy-trace.md`，漏列的項目已補上
- [x] 1.6 重做 design.md 附錄 F 的執行檔分析：在暫存目錄把 `legacy/QKMJ/server/mjgps-solaris_x86` 的 CRLF 還原成 LF，反組譯 `init_variable`、`welcome_user` 與 `process_message`，核對等級表的五欄數值、經驗值的加法（5、10、15）、開桌與加入牌桌的底／台檢查、救濟門檻與閒置時限；驗證：每個數值都與附錄 F 一致，不一致的地方已修正，repo 內的執行檔沒有被改動

## 2. 用原版核對台數

- [x] 2.1 新增 `docs/qkmj-rules/scoring-samples.md`：每個台型至少一手樣本牌（含牌組、胡的那張、自摸或放槍、圈風、門風、花牌、莊家與連莊數），並寫出依 `scoring` 規格預期的台型與總台數，另加 `scoring` 付款情境的兩個例子；驗證：`scoring` 規格表格中的每個台型都至少出現在一個樣本中
- [x] 2.2 在暫存目錄複製 `qkmjclient/`，加上只讀取樣本、呼叫 `check_make` 與 `full_check` 的測試入口，計算每個樣本的原版台數，結果記回 `scoring-samples.md`；驗證：每個樣本都有「原版結果」欄位，且 repo 內 `git status` 沒有 `qkmjclient/` 的變更
- [x] 2.3 處理規格與原版的差異：每個差異要嘛已列在 design.md 附錄 A 或 C，要嘛在規格中補上「原版為……」，要嘛修正規格；驗證：`scoring-samples.md` 中每個差異都標註了處理方式，`openspec validate add-qkmj-rules-baseline-specs --strict` 通過

## 3. 圖與格式檢查

- [x] 3.1 把七份規格中所有 mermaid 區塊抽出成暫存的 `.mmd` 檔，用 mermaid 的命令列工具（例如 `npx -y @mermaid-js/mermaid-cli -i <檔案> -o <檔案>.svg`）逐一轉成圖片；驗證：每個區塊都轉換成功，沒有語法錯誤，黃底標示的狀態都以 `Wait` 開頭
- [x] 3.2 技術中立檢查：執行 `grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(|訊息碼' openspec/changes/add-qkmj-rules-baseline-specs/specs`；驗證：沒有命中，或命中都在「原版為」「不得沿用」的語境中，判定結果記在 `docs/qkmj-rules/legacy-trace.md` 末尾
- [x] 3.3 執行 `openspec validate add-qkmj-rules-baseline-specs --strict`；驗證：輸出為 valid，沒有警告

## 4. 與 UX 規格的一致性

- [x] 4.1 對照 `qkmj-ux/hand-presentation`、`qkmj-ux/input-controls`、`qkmj-ux/table-screen` 中所有「規則引擎提供」或規則相關的敘述，確認都能對應到 `qkmj-rules/*` 的某條 requirement（對照方式見 design.md 的 D5）；驗證：對照結果記在 `legacy-trace.md`，對不上的地方已列入 design.md「UX 規格需要的對應調整」

## 5. 整合驗證

- [x] 5.1 遷移演練：在暫存目錄建立空專案並執行 `openspec init`，把 `add-qkmj-uiux-baseline-specs` 與 `add-qkmj-rules-baseline-specs` 複製到其 `openspec/changes/`，依序 archive，再執行 `openspec list --specs` 與 `openspec validate --specs --strict`；驗證：列出 9 個 `qkmj-ux/*` 與 7 個 `qkmj-rules/*` 規格、全部通過，Purpose 沒有 `TBD`，mermaid 區塊完整保留

## Workflow follow-up

- 審閱通過後，用 `/opsx:archive` 封存本 change，產生 `openspec/specs/qkmj-rules/**`。
- 封存後在本 repo 執行 `openspec validate --specs --strict`，確認主規格有效。
- 把 `openspec/specs/qkmj-rules/` 與 `docs/qkmj-rules/` 跟 UX 的遷移包一起複製到新專案。
