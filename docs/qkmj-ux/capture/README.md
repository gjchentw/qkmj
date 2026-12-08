# 原版 QKMJ 畫面擷取環境

這個目錄的工具在 Docker 容器裡建置並執行原版 QKMJ（本 repo 的 0.94 fork），把它的畫面存成文字快照，放在 [`../legacy-screens/`](../legacy-screens/README.md)。快照是 `qkmj-ux/*` 規格的校對依據，新專案也可以拿來做畫面比對測試。

聽牌宣告與四圈統計是 0.95 版才有的功能，另外有一個執行 0.95p5 執行檔的擷取環境，見「0.95p5 的擷取環境」一節。

這裡的工具只用來擷取參考畫面，不是遊戲的執行環境，也不會改動 repo 裡的原始碼。

## 怎麼執行

需要 Docker。以下指令都在 repo 根目錄執行。

```bash
# 建置映像檔（以本機的 qkmjclient/、qkmjserver/ 建置，不從 GitHub 下載原始碼）
docker build -f docs/qkmj-ux/capture/Dockerfile -t qkmj-capture .

# 重新擷取全部快照（約 3 分鐘），結果寫進 docs/qkmj-ux/legacy-screens/
docker run --rm -v "$PWD/docs/qkmj-ux/legacy-screens:/out" qkmj-capture

# 只跑一個情境：account、lobby、session 或 play
docker run --rm -v "$PWD/docs/qkmj-ux/legacy-screens:/out" qkmj-capture /capture/capture.sh lobby

# 四家依簡單規則自動打一局（牌是隨機的，結果每次不同，所以另外找地方放）
docker run --rm -v /tmp/qkmj-auto:/out qkmj-capture /capture/capture.sh auto 1

# 擷取之後重新產生兩份核對表
python3 docs/qkmj-ux/capture/map_scenarios.py --markdown > docs/qkmj-ux/legacy-screens/scenario-map.md
python3 docs/qkmj-ux/capture/check_screens.py --markdown > docs/qkmj-ux/legacy-screens/matrix-check.md
```

想親眼看原版畫面，可以在容器裡用 luit 轉碼執行用戶端：

```bash
docker run --rm -it qkmj-capture bash -c \
  '(cd /opt/qkmj/qkmjserver && ./mjgps 7001 > /dev/null 2>&1 &) ; sleep 1;
   luit -encoding Big5 -- /opt/qkmj/qkmjclient/qkmj 127.0.0.1 7001'
```

輸入欄會出現「請輸入你的名字：」。這樣看到的畫面框線會錯位，原因見下一節。

## 為什麼不直接用 luit 加 tmux 擷取

原版以「一個位元組佔一格」計算欄位：一個 Big5 中文字是 2 個位元組，佔 2 格；框線「│」、牌背「▉」也是 2 個位元組，原版同樣當成 2 格。

把原版的輸出轉成 UTF-8 之後（luit 或 iconv 都一樣），UTF-8 終端把框線、□、▉、▇ 這些「寬度不明確」的字元算成 1 格，tmux 也是。於是連續輸出的框線與牌背只剩一半寬，後面的內容落在不對的欄位。這樣擷取到的畫面是歪的，沒辦法用來核對座標。[`evidence-ambiguous-width.txt`](../legacy-screens/evidence-ambiguous-width.txt) 就是這種畫面。

所以擷取時多加一層 `bytegrid.py`：

1. `bytegrid.py` 在 pty 裡執行原版用戶端，把輸出的每個高位元組（0x80–0xFF）換成一個寬度 1 的替代字元（U+0180–U+01FF），鍵盤輸入則反向轉回位元組。跳脫序列都是 ASCII，不受影響。
2. tmux 看到的每個字元都是 1 格，所以 tmux 的格點就等於原版的位元組格點；`tmux display -p '#{cursor_y},#{cursor_x}'` 取得的游標位置也就是原版的座標。
3. `capture-pane -p` 取回畫面後，`grid.py text` 把每一列的替代字元還原成位元組，再依 Big5 兩個位元組一組解碼成 UTF-8 文字。

存下來的快照因此有一條固定的閱讀規則：**ASCII 字元佔 1 欄，其他每個字元都佔 2 欄**。這也是 `qkmj-ux/screen-matrix` 規格使用的格線規則。

## 建置時對原版做的調整

原版的原始碼在現在的 Linux 上不調整就建不起來，或是建起來行為不對。下列調整都只作用在映像檔裡的副本，寫在 `Dockerfile` 裡；它們修正的是建置環境造成的問題，不是原版的行為。

| 調整 | 不調整會怎樣 |
|---|---|
| 拿掉 `qkmjclient/` 內附的 ncurses 1.9.9e 標頭檔，改用系統的 | 內附的 `curses.h` 把 `attrset` 寫成直接改 `WINDOW` 結構的巨集，欄位大小與現在的 ncurses 6 不同。在 64 位元環境下會把視窗的背景字元蓋成 NUL，畫面上所有空白都消失（「連往 QKMJ Server」變成「連往QKMJServer」） |
| 用戶端加上 `-fcommon` | 新版 gcc 預設 `-fno-common`，`qkmj.h` 在每個 `.c` 都定義同一組全域變數，連結會失敗 |
| 用戶端與伺服器加上 `-fsigned-char` | 原版是在 `char` 有號的 x86 上寫的；ARM 的 `char` 預設無號。在 x86 上這個選項沒有影響 |
| 伺服器的 `sys_errlist[errno]` 換成 `strerror(errno)` | glibc 2.32 起沒有 `sys_errlist`，編譯會失敗 |
| 伺服器 `genpasswd` 的 `char saltc[2]` 改成 `char saltc[3]={0,0,0}` | 鹽值沒有結尾字元，`crypt()` 會連堆疊上的雜訊一起讀。舊版 glibc 只看前兩個字元；新版 libxcrypt 會拒絕，註冊時存進去的密碼變成失敗標記「*0」，之後既有帳號一律「密碼錯誤」 |

另外有一個沒有調整、只是避開的問題：偏好設定檔寫「`beep off`」時，原版會用到一個沒有回傳值的函式（`my_strupr`）的回傳值，在這個環境會直接當掉。所以示範用的設定檔沒有這一行。

## 固定牌牆

原版由桌長的用戶端洗牌，亂數種子是時間，每次發的牌都不同。為了讓吃、碰、槓、胡牌、流局這些畫面每次都能重現，`play` 情境讓桌長的用戶端掛上 `fixedwall.so`（`LD_PRELOAD`）。

原版每一局只在兩個地方用到亂數，而且都透過 `drand48()`：決定哪一家的門風是東，以及把 144 張牌逐張放進牌牆的隨機空位。`fixedwall.so` 攔下 `drand48()`，回傳剛好能排出指定牌牆的數值。遊戲邏輯完全沒有改動。

示範牌局寫在 `play_plan.py`：每一局的牌牆、每個座位要打哪些牌、要做哪些宣告，以及在什麼時機存快照。`autoplay.py` 只看畫面來判斷每個用戶端的狀態，再用 `send-keys` 送出按鍵。

## 0.95p5 的擷取環境

repo 裡沒有 0.95 版用戶端的原始碼，只有執行檔。`Dockerfile.p5` 把 `legacy/qkmj95p5-linux`（Linux、i386）放進一個 32 位元的映像檔直接執行，用來擷取聽牌宣告（`riichi-` 開頭的快照）與四圈統計（`rounds-` 開頭的快照）的畫面。在其他平台上，這個映像檔由 Docker 的模擬器執行。

```bash
docker build -f docs/qkmj-ux/capture/Dockerfile.p5 -t qkmj-capture-p5 .

# 擷取聽牌宣告的快照（約 2 分鐘），結果寫進 docs/qkmj-ux/legacy-screens/
docker run --rm -v "$PWD/docs/qkmj-ux/legacy-screens:/out" qkmj-capture-p5

# 擷取四圈統計的快照（約 2 分鐘）：打完一將 17 局，再打到新的一將第一局
docker run --rm -v "$PWD/docs/qkmj-ux/legacy-screens:/out" qkmj-capture-p5 /capture/capture.sh rounds
```

擷取的方法與 0.94 相同（tmux、`bytegrid.py`、固定牌牆、`autoplay.py`），`capture.sh` 與 `autoplay.py` 依映像檔設定的環境變數改用 0.95p5 的用戶端、伺服器與畫面配置。聽牌宣告的示範牌局寫在 `riichi_plan.py`，四圈統計的寫在 `rounds_plan.py`。

讓 0.95p5 跑起來做的調整都只作用在映像檔裡的副本：

| 調整 | 不調整會怎樣 |
|---|---|
| 把執行檔 ELF 標頭第 7 到 15 個位元組清成 0 | 這幾個填充位元組裡有「FreeBSD」字樣，現在的核心因此不載入這個檔案 |
| 用戶端的環境變數設 `TERMINFO=/lib/terminfo`、`TERM=screen` | 執行檔內含舊版的 curses，找不到自己編譯時的 terminfo 目錄。`TERM` 用 `xterm` 時，它讀到的每個控制字串都少掉開頭兩個位元組，畫面全亂；用 `tmux-256color` 則直接結束（Error opening terminal） |
| 伺服器改用 `legacy/QKMJ/gb/mjgps.c` 建置 | repo 的 `qkmjserver/` 是 0.94 的協定：0.95p5 可以註冊、登入，但開桌與加入的訊息格式不同（加入者收到的位址少一個字元），進不了牌桌 |
| `gb2big5.py` 把伺服器原始碼從簡體字轉成 Big5 | 這份原始碼是給簡體中文使用者的版本，送給用戶端的大廳訊息是 GB 編碼，0.95p5 以 Big5 顯示會變成亂碼。只轉換字元，程式不變 |
| 伺服器的 `struct fd_set` 改成 `fd_set` | 現在的 glibc 裡 `fd_set` 是 typedef，編譯會失敗 |
| 伺服器的 `sys_errlist[errno]` 換成 `strerror(errno)`、`char saltc[2]` 改成 `char saltc[3]={0,0,0}` | 與 0.94 伺服器相同的兩個問題，見上一節 |
| 伺服器的 `nfds=fd_limit.rlim_cur` 改成 `nfds=FD_SETSIZE` | 原版把「可開啟檔案數的上限」當成 `select()` 的第一個參數。容器裡這個上限遠大於 `fd_set` 的大小，第一個連線進來伺服器就當掉 |

固定牌牆也要跟著調整：0.95 版洗牌的方法與 0.94 相同，同樣只透過 `drand48()`，但被洗的不是每局重新排好的一副牌，而是上一局洗完的牌牆（開桌時才排好一次）。`fixedwall.c` 加上 `-DQKMJ_095` 編譯時會記住上一局排出來的牌牆，第 2 局起才排得出指定的順序。另外 0.95 的白板與青發牌碼對調（42 是青發、43 是白板），`autoplay.py` 產生牌牆檔時會依版本換算。

0.95p5 與 0.94 的畫面差異列在 [`../legacy-screens/README.md`](../legacy-screens/README.md) 的「聽牌宣告的快照（0.95p5）」。

### 四圈統計的擷取（`rounds` 情境）

四圈統計畫面要打完一將（東、南、西、北四圈）才會出現。`rounds` 情境用固定牌牆把每一局都排在第一巡結束：閒家的手牌發下來就聽牌，莊家打出的第一張就是他要的牌，或是他摸到的第一張就自摸。一將 17 局大約 70 秒。每個情境對應的快照與看到的結果，見 [`../legacy-screens/README.md`](../legacy-screens/README.md) 的「四圈統計的快照（0.95p5）」。

- **計畫會算出預期的統計。** 執行 `python3 docs/qkmj-ux/capture/rounds_plan.py` 會印出每一局的莊家、胡牌者、台數與四家的金額變動，以及預期的統計；擷取時同樣的內容存成 `logs/rounds-expected.txt`。計畫載入時會自己檢查：莊家與圈風照規則走完一將、四家金額相加為零、每一欄的四個數字彼此不同。
- **引擎邊打邊核對。** 每一局結束時，引擎比對四個座位畫面上的台數與金額變動；統計畫面出現時，比對四個座位的表格與預期。任何一項不符就中斷，原因寫在 `logs/rounds.log`。
- **統計畫面上的操作寫成步驟。** 計畫的 `STEPS` 逐步列出哪個座位按什麼鍵（TAB、Enter、Space、Ctrl-L、打字）、按完應該在哪個狀態（對話、繼續、已確認）、要不要存快照。引擎確認狀態之後才存檔；全員確認後，再確認新的一局是東風圈、1 號座位做莊、連零。
- **怎麼知道有沒有重繪。** 重繪前後的畫面一樣，從快照看不出有沒有重畫過。引擎先直接對終端寫一個記號（(3,20) 的「####」，原版的程式不知道它在那裡），再送出 Ctrl-L：記號消失表示整個畫面重畫過，記號還在表示沒有反應。`rounds-207-continue-ctrl-l` 上的記號就是這樣留下來的。
- **怎麼知道有沒有響鈴。** 引擎記下每個座位從金額統計按 Enter 到統計畫面出現為止，用戶端的輸出裡有幾個響鈴字元，寫在 `logs/rounds.log`（這一批是「出現時響鈴 0 次」）。
- **所花時間每次不同。** 統計畫面的標題列寫著這一將花了多久（第 2 列欄 43–49），每次擷取可能差幾秒。`check_screens.py` 只檢查它的位置與格式。拿快照當參考答案時，要把這 7 欄遮掉。

下列情境擷取不到，規格依 0.95p4 的反組譯（[`../../qkmj-rules/rounds-trace.md`](../../qkmj-rules/rounds-trace.md)），在對照表裡標為「原始碼」：

- 輸贏金額剛好是零、兩位數的次數、超過 6 欄的金額、一小時以上的時間。要排出這些數值，一將得打上很多局或很久。
- 確認時清空的確切範圍。快照只看得出提示消失。
- 北風圈 4 號座位做莊時流局，以及搶槓、七搶一、八仙過海各算進哪一種次數。示範牌局沒有流局、槓與花牌的胡法。
- 新的一將的統計從零開始。示範牌局在新的一將第一局發完牌就結束，沒有打第二將。
- 有人離開時不公布統計、重新開賽後從零累計。

無色彩模式與純 ASCII 模式下的統計畫面是重製版的新要求，原版沒有對應的畫面。

## 檔案

| 檔案 | 用途 |
|---|---|
| `Dockerfile`、`Dockerfile.dockerignore` | 擷取用的映像檔：原版用戶端與伺服器、tmux、luit、python3 |
| `Dockerfile.p5`、`Dockerfile.p5.dockerignore` | 0.95p5 的擷取用映像檔（i386）：0.95p5 的執行檔、0.95 版伺服器、tmux、python3 |
| `gb2big5.py` | 把 0.95 版伺服器的原始碼從簡體字轉成 Big5 |
| `capture.sh` | 進入點。每個情境是一個函式，裡面是一連串的按鍵與存檔 |
| `bytegrid.py` | 把原版的輸出逐位元組對應成寬度 1 的字元 |
| `grid.py` | 把擷取結果轉成文字與屬性清單、把文字轉成可以送出的按鍵、重播輸出紀錄 |
| `autoplay.py` | 自動出牌引擎：`simple` 是任務指定的簡單規則，`plan` 依計畫檔打牌，並依計畫操作四圈統計畫面 |
| `play_plan.py` | 示範牌局的計畫（六局） |
| `riichi_plan.py` | 聽牌宣告的示範牌局（五局，0.95p5） |
| `rounds_plan.py` | 四圈統計的示範牌局（一將 17 局，加上新的一將第一局，0.95p5）。直接執行會印出每一局的預期金額與預期的統計 |
| `fixedwall.c` | 固定牌牆用的函式庫 |
| `scenario_map.tsv`、`map_scenarios.py` | 規格情境與原版依據的對照表，以及檢查與輸出的腳本 |
| `check_screens.py` | 用快照核對 `screen-matrix` 的座標、`client-shell` 的游標位置、`ready-declaration`（聽牌宣告）的畫面，以及四圈統計的畫面、按鍵與流程 |

## 限制

- 思考時間、登入時間這類與時鐘有關的內容，每次擷取都會不同；`logs/play.log` 裡不同座位之間動作的先後也可能不同。其餘內容是固定的：連續擷取兩次，只有 `/find` 顯示的上次連線時間、打牌畫面的計時與四圈統計畫面的所花時間（第 2 列欄 43–49）可能不一樣。
- 用戶端結束時會立刻還原終端畫面，最後一則訊息一閃就不見了。標示為「結束前的最後畫面」的快照，是把用戶端的輸出紀錄重播到結束之前得到的，不是結束後終端上留下的內容。
- 擷取視窗固定是 80×24、彩色。無色模式、公告分頁這類擷取不到的畫面，在對照表裡標為「依原始碼」。
