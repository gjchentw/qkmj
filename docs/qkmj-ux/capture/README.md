# 原版 QKMJ 畫面擷取環境

這個目錄的工具在 Docker 容器裡建置並執行原版 QKMJ（本 repo 的 0.94 fork），把它的畫面存成文字快照，放在 [`../legacy-screens/`](../legacy-screens/README.md)。快照是 `qkmj-ux/*` 規格的校對依據，新專案也可以拿來做畫面比對測試。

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

## 檔案

| 檔案 | 用途 |
|---|---|
| `Dockerfile`、`Dockerfile.dockerignore` | 擷取用的映像檔：原版用戶端與伺服器、tmux、luit、python3 |
| `capture.sh` | 進入點。每個情境是一個函式，裡面是一連串的按鍵與存檔 |
| `bytegrid.py` | 把原版的輸出逐位元組對應成寬度 1 的字元 |
| `grid.py` | 把擷取結果轉成文字與屬性清單、把文字轉成可以送出的按鍵、重播輸出紀錄 |
| `autoplay.py` | 自動出牌引擎：`simple` 是任務指定的簡單規則，`plan` 依計畫檔打牌 |
| `play_plan.py` | 示範牌局的計畫（六局） |
| `fixedwall.c` | 固定牌牆用的函式庫 |
| `scenario_map.tsv`、`map_scenarios.py` | 規格情境與原版依據的對照表，以及檢查與輸出的腳本 |
| `check_screens.py` | 用快照核對 `screen-matrix` 的座標與 `client-shell` 的游標位置 |

## 限制

- 思考時間、登入時間這類與時鐘有關的內容，每次擷取都會不同；`logs/play.log` 裡不同座位之間動作的先後也可能不同。其餘內容是固定的：連續擷取兩次，只有 `/find` 顯示的上次連線時間與打牌畫面的計時不一樣。
- 用戶端結束時會立刻還原終端畫面，最後一則訊息一閃就不見了。標示為「結束前的最後畫面」的快照，是把用戶端的輸出紀錄重播到結束之前得到的，不是結束後終端上留下的內容。
- 擷取視窗固定是 80×24、彩色。無色模式、公告分頁這類擷取不到的畫面，在對照表裡標為「依原始碼」。
