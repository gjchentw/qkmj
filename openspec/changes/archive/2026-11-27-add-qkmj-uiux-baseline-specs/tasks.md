# Tasks

> 本 change 的「實作」是整理與校對規格文件，不修改 `qkmjclient/`、`qkmjserver/`、`mjgps/` 或根目錄 `Dockerfile`。擷取畫面需要的建置調整只放在 `docs/qkmj-ux/capture/` 裡。

> **實作備註**（做法與下列任務的字面描述不同的地方）：
>
> - **擷取方式（1.1、1.2、3.2、3.3）**：luit 加 tmux 擷取到的畫面是歪的，因為轉成 UTF-8 之後 tmux 把框線與牌背算成 1 欄。實際擷取時改用 `bytegrid.py` 讓原版輸出的每個位元組在 tmux 裡各佔一格，再依 Big5 解碼成文字；按鍵仍用 `send-keys`，畫面仍用 `capture-pane -p`，游標仍用 `tmux display -p`。luit 保留在映像檔裡，用來人工觀看與驗證 1.1。
> - **打牌畫面（1.3、2.4、2.5）**：1.3 的簡單規則做成 `capture.sh auto`。但這個規則幾乎只會打到流局，所以 2.4、2.5 的快照改用固定牌牆的示範牌局（`fixedwall.c`、`play_plan.py`）產生，胡牌、金額統計、吃法選擇、暗槓都有實際的快照，沒有需要以原始碼代替的畫面。
> - **字寬錯位的對照（2.6）**：除了 `evidence-ambiguous-width.txt`，另外存了同一個畫面的正確版本 `evidence-byte-grid.txt`。
> - **對照表的位置（3.1、3.2）**：情境對照表與逐項核對表由腳本產生，放在 `legacy-screens/scenario-map.md` 與 `legacy-screens/matrix-check.md`，`legacy-screens/README.md` 連到它們並列出總結與發現的差異。
> - **參考文件的範圍（4.1）**：`legacy-reference.md` 除了附錄 B 到 F，也收進附錄 G（產品背景）。
> - **建置調整**：原版在現在的 Linux 上要調整五處才能正常執行（清單見 `docs/qkmj-ux/capture/README.md`），都只作用在映像檔裡的副本。

## 1. 建立原版畫面擷取環境

- [x] 1.1 新增 `docs/qkmj-ux/capture/Dockerfile`：以本機的 `qkmjclient/`、`qkmjserver/` 建置原版（不從 GitHub clone），另外安裝 `tmux` 與 `luit`；驗證：在容器內執行 `luit -encoding Big5 -- /opt/qkmj/qkmjclient/qkmj 127.0.0.1 7001`，在 UTF-8 終端看到正確的「請輸入你的名字：」
- [x] 1.2 新增 `docs/qkmj-ux/capture/capture.sh`：開 4 個 80×24 的 tmux 視窗連到同一台伺服器，用 `send-keys` 依序完成註冊、開桌、加入，並用 `capture-pane -p` 把每個畫面存成 UTF-8 文字檔；驗證：執行後產生的大廳快照包含「請打 /HELP 查看簡單指令說明，/Exit 離開」
- [x] 1.3 在 `capture.sh` 加入自動出牌模式：輪到摸牌就按 Enter、出牌時打新牌、出現動作提示時可胡選 4、否則選 0；驗證：四家自動打完一局，最後停在胡牌畫面或「海 底 流 局」畫面

## 2. 擷取原版參考快照

- [x] 2.1 擷取登入流程快照（名稱提示、新朋友確認、密碼遮蔽、密碼錯誤、重複登入）存到 `docs/qkmj-ux/legacy-screens/account-*.txt`；驗證：每個檔案為 24 列，提示字串與 `specs/qkmj-ux/session/spec.md` 的情境一致
- [x] 2.2 擷取大廳快照（進場訊息、/help、/table、/free、/player、/lurker、/stat、/find、/who、/msg、/invite、未知指令）存到 `legacy-screens/lobby-*.txt`；驗證：與 `session` 規格的每個情境逐一對得上
- [x] 2.3 擷取牌桌生命週期快照（開桌三行說明、加入通知、人數已滿、查無此桌、一般成員離開、桌長關桌、踢人、非桌長踢人）存到 `legacy-screens/session-*.txt`；驗證：與 `session` 規格的情境一致
- [x] 2.4 用自動出牌模式擷取打牌畫面快照（開局、輪到他人、摸牌提示、動作選擇反白、碰牌後的牌組框、補花、海底流局）存到 `legacy-screens/play-*.txt`；驗證：快照中六個區域的相對位置與 `table-screen` 規格一致
- [x] 2.5 重複執行自動牌局，擷取胡牌台數畫面、金額統計、吃法選擇與暗槓；在合理次數內擷取不到的情境，在 `legacy-screens/README.md` 註明「依原始碼行為」並附上原始碼位置；驗證：README 對每個情境都有快照檔或註記
- [x] 2.6 擷取一份錯位證據：把同一個打牌畫面的 Big5 輸出直接用 `iconv` 轉成 UTF-8 後在一般 UTF-8 終端顯示，存成 `legacy-screens/evidence-ambiguous-width.txt`，並在 README 說明右側區域位移的原因；驗證：檔案中框線明顯錯位，可對照 `terminal-environment` 的字寬要求

## 3. 用快照校對規格

- [x] 3.1 逐份對照 9 份規格與快照，修正字串、相對位置與流程；原版與規格不同的地方，改寫成「原版為……」或補進 design.md 附錄 E；驗證：`legacy-screens/README.md` 的對照表中，每個規格情境都對應到一個快照或「依原始碼」註記
- [x] 3.2 用快照逐格核對 `screen-matrix`：把每個快照的字元位置換算成「非 ASCII 字元佔 2 欄」的欄號，與規格中的座標、長度、字串比對；驗證：`screen-matrix` 的每條 requirement 至少對到一個快照中的實際位置，差異已修正規格或記錄在 `legacy-screens/README.md`
- [x] 3.3 核對 `client-shell` 的游標位置：在 `capture.sh` 的每個狀態（問答、大廳、打牌模式選牌、動作選擇、吃法選擇、按 Enter 繼續）以 `tmux display -p '#{cursor_y},#{cursor_x}'` 記錄游標；驗證：每個狀態的游標都與規格的游標位置表一致，或已修正規格
- [x] 3.4 把 `screen-matrix` 與 `client-shell` 中的 mermaid 區塊抽出成暫存的 `.mmd` 檔，用 mermaid 的命令列工具逐一轉成圖片；驗證：每個區塊都轉換成功，沒有語法錯誤
- [x] 3.5 技術中立檢查：執行 `grep -rnE 'curses|TCP|socket|telnet|Big5|cp950|select\(' openspec/changes/add-qkmj-uiux-baseline-specs/specs`，確認每個命中都在「原版」「不得沿用」或「誤用」的語境中；驗證：把命中清單與判定結果記在 `legacy-screens/README.md` 末尾
- [x] 3.6 執行 `openspec validate add-qkmj-uiux-baseline-specs --strict`；驗證：輸出為 valid、沒有警告

## 4. 整理遷移文件

- [x] 4.1 把 design.md 附錄 B 到 F 整理成 `docs/qkmj-ux/legacy-reference.md`（UTF-8），加上快照的連結（附錄 A 已移入 `screen-matrix`）；驗證：文件中每個附錄都有對應的快照連結或原始碼位置
- [x] 4.2 把 `legacy/qkmj.hlp`、`legacy/QKMJ/readme.txt`、`legacy/qkmj.faq` 轉成 UTF-8，存到 `docs/qkmj-ux/legacy-docs/`（去除 ANSI 控制碼，原檔保留不動）；驗證：`file docs/qkmj-ux/legacy-docs/*` 顯示為 UTF-8 text，且原檔的 `git diff` 為空
- [x] 4.3 撰寫 `docs/qkmj-ux/MIGRATION.md`：複製哪些路徑、新專案第一個提案建議做「技術選型決策」（附上 `terminal-environment` 的評估準則表），以及建議的後續提案順序（文字牌與靜態牌桌畫面 → 按鍵與模式 → 登入與大廳 → 牌桌生命週期 → 接上規則引擎的牌局事件）；驗證：依 5.2 的演練步驟可以照著做完

## 5. 整合驗證

- [x] 5.1 確認 proposal 列出的 9 個能力與 `specs/qkmj-ux/` 下的資料夾一一對應，且每份規格都有 `## Purpose`；驗證：`ls openspec/changes/add-qkmj-uiux-baseline-specs/specs/qkmj-ux` 列出 9 個資料夾，`grep -L '^## Purpose' -r .../specs` 沒有輸出
- [x] 5.2 遷移演練：在暫存目錄建立空專案並執行 `openspec init`，把本 change 資料夾複製到其 `openspec/changes/`，在那裡執行 archive，再執行 `openspec list --specs` 與 `openspec validate --specs --strict`；驗證：列出 9 個 `qkmj-ux/*` 規格、全部通過，且 Purpose 沒有 `TBD` 佔位文字

## Workflow follow-up

- 審閱通過後，用 `/opsx:archive` 封存本 change，產生 `openspec/specs/qkmj-ux/**`。
- 封存後在本 repo 執行 `openspec validate --specs --strict`，確認主規格有效。
- 依 `docs/qkmj-ux/MIGRATION.md` 把 `openspec/specs/qkmj-ux/` 與 `docs/qkmj-ux/` 複製到新專案。
