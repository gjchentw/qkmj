#!/usr/bin/env bash
# 原版 QKMJ 畫面擷取腳本，在 qkmj-capture 容器內執行。
#
#   capture.sh all        依序執行 account、lobby、session、play
#   capture.sh account    登入流程
#   capture.sh lobby      大廳指令
#   capture.sh session    牌桌的開設與進出
#   capture.sh play       打牌畫面（固定牌牆的示範牌局），最後產生字寬錯位的對照
#   capture.sh auto [N]   四家依簡單規則自動打 N 局（預設 1 局）；牌是隨機的，結果每次不同
#   capture.sh riichi     聽牌宣告的畫面（0.95p5，要在 qkmj-capture-p5 容器內執行，見 Dockerfile.p5）
#   capture.sh rounds     四圈統計的畫面（0.95p5，同樣在 qkmj-capture-p5 容器內執行；要打完一將，約 4 分鐘）
#
# 每個用戶端跑在一個 80×24 的 tmux 視窗裡，按鍵用 send-keys 送出，畫面用
# capture-pane -p 取回。用戶端的輸出先經過 bytegrid.py，讓 tmux 的格點等於原版的
# 位元組格點（見 README.md），存檔前再用 grid.py 轉成 UTF-8 文字。
#
# 輸出（OUT，預設 /out）：
#   <名稱>.txt          24 列的畫面文字；ASCII 字元 1 欄，其他字元 2 欄
#   attrs/<名稱>.txt    該畫面中反白、粗體、有顏色的區段
#   cursors.tsv         每個快照當下的游標位置（列,欄，從 0 起算）
#   logs/               自動出牌的動作紀錄
set -u

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
OUT=${OUT:-/out}
WORK=${WORK:-/tmp/qkcap}
PORT=${PORT:-7001}
QKMJ=${QKMJ:-/opt/qkmj/qkmjclient/qkmj}
MJGPS=${MJGPS:-/opt/qkmj/qkmjserver/mjgps}
FIXEDWALL=${FIXEDWALL:-/opt/qkmj/fixedwall.so}
# 每個用戶端都要帶的環境變數。0.95p5 的執行檔內含舊版 curses，要指定 TERMINFO 與 TERM（見 Dockerfile.p5）
CLIENT_ENV=${CLIENT_ENV:-}
RECORD=/var/qkrecord
# 伺服器的工作目錄。fork 版把紀錄檔固定寫在 $RECORD；0.95 版寫在工作目錄，所以讓它在 $RECORD 裡執行
MJGPS_CWD=${MJGPS_CWD:-$(dirname "$MJGPS")}
S=qk
PASS=mj1234

tm() { tmux -L qkcap "$@"; }

die() {
  echo "capture.sh: $*" >&2
  exit 1
}

# ---------- 伺服器與視窗 ----------

start_server() {
  pkill -x mjgps 2>/dev/null
  rm -rf "$RECORD" "$WORK"
  mkdir -p "$RECORD" "$WORK" "$OUT/attrs" "$OUT/logs"
  printf '%s\n' '這是站方公告的第一列' '這是站方公告的第二列' \
    | iconv -f UTF-8 -t CP950 > "$RECORD/news.txt"
  (cd "$MJGPS_CWD" && exec "$MJGPS" "$PORT") > "$WORK/mjgps.log" 2>&1 &
  sleep 1
  pgrep -x mjgps > /dev/null || die "mjgps 沒有啟動，見 $WORK/mjgps.log"
  tm kill-server 2>/dev/null
  while tm list-sessions > /dev/null 2>&1; do   # 等舊的 tmux 伺服器真的結束
    sleep 0.1
  done
  tm -u -f /dev/null new-session -d -s "$S" -x 80 -y 24 -n idle 'sleep 86400'
  tm set-option -g status off
  tm set-option -g remain-on-exit on
  tm set-option -g default-size 80x24
}

# begin 前綴：開始一個情境，先清掉這個情境上一次留下的快照
begin() {
  echo "== $1 =="
  start_server
  rm -f "$OUT/$1"-*.txt "$OUT/attrs/$1"-*.txt
  [ -f "$OUT/cursors.tsv" ] || printf '快照\t游標(列,欄)\t狀態\n' > "$OUT/cursors.tsv"
  sed -i "/^$1-/d" "$OUT/cursors.tsv"
}

stop_all() {
  tm kill-server 2>/dev/null
  pkill -x mjgps 2>/dev/null
  # 各座位的快照誰先存完每次不一定，游標紀錄依快照名稱排序，重新擷取時才好比對
  if [ -f "$OUT/cursors.tsv" ]; then
    { head -n 1 "$OUT/cursors.tsv"; tail -n +2 "$OUT/cursors.tsv" | LC_ALL=C sort; } > "$OUT/cursors.tsv.tmp"
    mv "$OUT/cursors.tsv.tmp" "$OUT/cursors.tsv"
  fi
}

# client N [環境變數=值 ...]：在視窗 N 啟動一個原版用戶端
client() {
  local n=$1
  shift
  mkdir -p "$WORK/home$n"
  tm kill-window -t "$S:$n" 2>/dev/null
  tm new-window -d -t "$S:$n" -n "c$n" \
    "env HOME=$WORK/home$n $CLIENT_ENV $* python3 $HERE/bytegrid.py --log $WORK/raw$n.log -- $QKMJ 127.0.0.1 $PORT"
}

# rc N 行...：在啟動視窗 N 的用戶端之前，寫好它的偏好設定檔（原版為 ~/.qkmjrc）
rc() {
  local n=$1
  shift
  mkdir -p "$WORK/home$n"
  printf '%s\n' "$@" | iconv -f UTF-8 -t CP950 > "$WORK/home$n/.qkmjrc"
}

# ---------- 按鍵與畫面 ----------

key() {
  local n=$1
  shift
  tm send-keys -t "$S:$n" "$@"
}

# type N 文字：逐字送出（中文會轉成 Big5 位元組）
type() {
  tm send-keys -t "$S:$1" -l -- "$(python3 "$HERE/grid.py" keys "$2")"
}

# line N 文字：送出文字後按 Enter
line() {
  type "$1" "$2"
  key "$1" Enter
}

screen() { tm capture-pane -p -t "$S:$1" | python3 "$HERE/grid.py" text; }
cursor() { tm display-message -p -t "$S:$1" '#{cursor_y},#{cursor_x}'; }

# wait_for N 樣式 [秒數]：等畫面出現符合 grep -E 樣式的文字
wait_for() {
  local n=$1 pattern=$2 limit=${3:-8} i=0
  while [ "$i" -lt $((limit * 10)) ]; do
    if screen "$n" | grep -Eq -- "$pattern"; then
      return 0
    fi
    sleep 0.1
    i=$((i + 1))
  done
  echo "---- 視窗 $n 目前的畫面 ----" >&2
  screen "$n" >&2
  die "視窗 $n 等不到「$pattern」"
}

# settle N：等畫面連續兩次相同
settle() {
  local n=$1 prev='' cur i=0
  while [ "$i" -lt 40 ]; do
    cur=$(tm capture-pane -p -t "$S:$n"; cursor "$n")
    if [ "$cur" = "$prev" ]; then
      return 0
    fi
    prev=$cur
    sleep 0.15
    i=$((i + 1))
  done
}

# snap N 名稱 [狀態說明]：存下畫面、屬性與游標位置
snap() {
  local n=$1 name=$2 note=${3:-}
  settle "$n"
  screen "$n" > "$OUT/$name.txt"
  tm capture-pane -e -p -t "$S:$n" | python3 "$HERE/grid.py" attrs > "$OUT/attrs/$name.txt"
  [ -s "$OUT/attrs/$name.txt" ] || rm -f "$OUT/attrs/$name.txt"
  printf '%s\t%s\t%s\n' "$name" "$(cursor "$n")" "$note" >> "$OUT/cursors.tsv"
  echo "  saved $name.txt"
}

# lastframe N 名稱 [狀態說明]：用戶端已經結束時，重播它的原始輸出到結束前的最後一個畫面再存檔。
# 原版在結束前才顯示最後一則訊息，接著立刻離開替代畫面，所以使用者實際上幾乎看不到這個畫面。
lastframe() {
  local n=$1 name=$2 note=${3:-} i=0
  while [ "$i" -lt 50 ] && [ "$(tm display-message -p -t "$S:$n" '#{pane_dead}')" != 1 ]; do
    sleep 0.1
    i=$((i + 1))
  done
  [ "$(tm display-message -p -t "$S:$n" '#{pane_dead}')" = 1 ] || die "視窗 $n 的用戶端沒有結束"
  tm kill-window -t "$S:9" 2>/dev/null
  tm new-window -d -t "$S:9" -n replay \
    "stty raw -echo; python3 $HERE/grid.py replay --before-exit $WORK/raw$n.log; sleep 86400"
  sleep 0.5
  snap 9 "$name" "$note"
  tm kill-window -t "$S:9"
}

# ---------- 登入 ----------

# enter_lobby N：等進場訊息出現。0.95 版會先停在站方公告（「請按 <ENTER> 繼續」），要多按一次 Enter
enter_lobby() {
  wait_for "$1" '請打 /HELP 查看簡單指令說明|請按 <ENTER> 繼續'
  if screen "$1" | grep -q '請按 <ENTER> 繼續'; then
    key "$1" Enter
    wait_for "$1" '請打 /HELP 查看簡單指令說明'
  fi
}

# register N 名稱：以新名稱註冊並進入大廳
register() {
  local n=$1 name=$2
  wait_for "$n" '請輸入你的名字：'
  line "$n" "$name"
  wait_for "$n" '你要使用這個名稱嗎'
  line "$n" y
  wait_for "$n" '請輸入你的密碼：'
  line "$n" "$PASS"
  wait_for "$n" '請再輸入一次確認：'
  line "$n" "$PASS"
  enter_lobby "$n"
}

# login N 名稱：以已註冊的名稱登入
login() {
  local n=$1 name=$2
  wait_for "$n" '請輸入你的名字：'
  line "$n" "$name"
  wait_for "$n" '請輸入你的密碼：'
  line "$n" "$PASS"
  wait_for "$n" '請打 /HELP 查看簡單指令說明'
}

# cmd N 指令 [等待的樣式]：在輸入欄送出一列，並等畫面穩定
cmd() {
  line "$1" "$2"
  if [ -n "${3:-}" ]; then
    wait_for "$1" "$3"
  fi
  settle "$1"
}

# ---------- 情境：登入流程 ----------

scenario_account() {
  begin account

  client 1
  wait_for 1 '請輸入你的名字：'
  snap 1 account-01-name-prompt '問答：詢問名稱'

  key 1 Enter
  settle 1
  snap 1 account-02-name-empty '問答：名稱空白後再問一次'

  type 1 '小明'
  settle 1
  snap 1 account-03-name-typed '問答：已輸入名稱'
  key 1 Enter
  wait_for 1 '你要使用這個名稱嗎'
  snap 1 account-04-new-user-confirm '問答：新名稱確認'

  key 1 Enter
  wait_for 1 '請重新輸入你的名稱：'
  snap 1 account-05-rename-prompt '問答：不使用此名稱'

  line 1 '小明'
  wait_for 1 '你要使用這個名稱嗎'
  line 1 y
  wait_for 1 '請輸入你的密碼：'
  type 1 "$PASS"
  settle 1
  snap 1 account-06-password-masked '問答：密碼遮蔽'
  key 1 Enter
  wait_for 1 '請再輸入一次確認：'
  line 1 'other'
  wait_for 1 '兩次密碼不同'
  snap 1 account-07-password-mismatch '問答：兩次密碼不同'
  line 1 "$PASS"
  wait_for 1 '請再輸入一次確認：'
  type 1 "$PASS"
  settle 1
  snap 1 account-08-password-confirm '問答：再輸入一次確認'
  key 1 Enter
  wait_for 1 '請打 /HELP 查看簡單指令說明'
  snap 1 account-09-registered '大廳：註冊完成後的進場訊息'

  # 既有帳號：密碼錯誤、重複登入
  client 2
  wait_for 2 '請輸入你的名字：'
  line 2 '小明'
  wait_for 2 '請輸入你的密碼：'
  snap 2 account-10-password-prompt '問答：既有帳號詢問密碼'
  line 2 'wrong'
  wait_for 2 '密碼錯誤'
  snap 2 account-11-wrong-password '問答：密碼錯誤'
  line 2 '小明'
  wait_for 2 '請輸入你的密碼：'
  line 2 "$PASS"
  wait_for 2 '重覆進入'
  snap 2 account-12-duplicate-login '問答：重複登入'
  line 2 y
  wait_for 2 '請打 /HELP 查看簡單指令說明'
  snap 2 account-13-duplicate-login-yes '大廳：回答 y 之後進入大廳'
  lastframe 1 account-14-killed-by-duplicate '結束前的最後畫面：舊連線被中斷'

  # 重複登入時回答否
  client 3
  wait_for 3 '請輸入你的名字：'
  line 3 '小明'
  wait_for 3 '請輸入你的密碼：'
  line 3 "$PASS"
  wait_for 3 '重覆進入'
  key 3 Enter
  lastframe 3 account-15-duplicate-login-no '結束前的最後畫面：重複登入回答否'

  # 連續三次密碼錯誤
  client 4
  local i
  for i in 1 2 3; do
    if [ "$i" = 1 ]; then
      wait_for 4 '請輸入你的名字：'
    else
      wait_for 4 '密碼錯誤'
    fi
    line 4 '小明'
    wait_for 4 '請輸入你的密碼：'
    line 4 "bad$i"
  done
  lastframe 4 account-16-three-wrong-passwords '結束前的最後畫面：連續三次密碼錯誤'

  # 名稱長度上限與含空白的名稱
  client 5
  wait_for 5 '請輸入你的名字：'
  type 5 'abcdefghijklmno'
  settle 5
  snap 5 account-17-name-max-length '問答：名稱輸入 15 個字元'
  key 5 C-u
  type 5 'a b'
  key 5 Enter
  lastframe 5 account-18-name-with-space '結束前的最後畫面：名稱含空白'

  # 偏好設定檔：只有名稱時，名稱提示會先填好；名稱與密碼都有時直接登入
  rc 7 'login 阿花'
  client 7
  wait_for 7 '請輸入你的名字：阿花'
  snap 7 account-19-rc-name-prefilled '問答：偏好設定只有名稱，名稱提示已先填好'
  key 7 Enter
  wait_for 7 '你要使用這個名稱嗎'
  line 7 y
  wait_for 7 '請輸入你的密碼：'
  line 7 "$PASS"
  wait_for 7 '請再輸入一次確認：'
  line 7 "$PASS"
  wait_for 7 '請打 /HELP 查看簡單指令說明'
  line 7 '/quit'
  # 設定檔不放「beep off」：原版讀到這一行時會用到一個沒有回傳值的函式，
  # 在這個擷取環境會直接當掉（qkmjclient/qkmj.c 的 read_qkmjrc）。
  rc 8 'Login 阿花' "PASSWORD $PASS" 'note 設定檔裡的附註' 'color red'
  client 8
  wait_for 8 '請打 /HELP 查看簡單指令說明'
  cmd 8 '/serv' '您已建立新桌'
  snap 8 account-20-rc-auto-login '大廳：偏好設定有名稱與密碼，不詢問直接登入；不認得的設定被略過'
  cmd 2 '/free' '共 1 桌'
  snap 2 account-21-rc-note '大廳：別人看到偏好設定裡的附註'

  # 伺服器沒開
  pkill -x mjgps
  sleep 0.5
  client 6
  lastframe 6 account-22-server-down '結束前的最後畫面：連不上伺服器'

  stop_all
}

# ---------- 情境：大廳指令 ----------

# 四位玩家的名稱；老王註冊後離線，用來示範查詢不在線上的人
P1='小明'; P2='小華'; P3='阿土'; P4='大頭'; P5='老王'

four_players() {
  client 1 ${HOST_ENV:-}; register 1 "$P1"
  client 2; register 2 "$P2"
  client 3; register 3 "$P3"
  client 4; register 4 "$P4"
}

scenario_lobby() {
  begin lobby
  client 5; register 5 "$P5"
  line 5 '/quit'
  lastframe 5 lobby-01-quit '結束前的最後畫面：/quit'
  four_players

  snap 4 lobby-02-entered '大廳：登入後的進場訊息（第 5 位註冊者）'

  cmd 1 '/help' '/QUIT'
  snap 1 lobby-03-help '大廳：/help'

  key 1 C-l
  cmd 1 '/dance' '沒有這個指令'
  cmd 1 '大家好'
  cmd 1 '/Free' '共 0 桌'
  cmd 1 '/TABLE'
  snap 1 lobby-04-unknown-talk-empty-table '大廳：未知指令、不在牌桌時的一般文字、沒有牌桌時的 /free 與 /table'

  cmd 1 '/player' '共 4 人'
  cmd 1 '/list'
  cmd 1 '/lurker' '共 4 人'
  snap 1 lobby-05-player-lurker '大廳：/player、/list、/lurker'

  # 小華開桌並設定附註，阿土加入
  cmd 2 '/note Welcome!'
  cmd 2 '/serv' '您已建立新桌'
  cmd 3 "/join $P2" '您已加入此桌'
  settle 2

  cmd 1 '/table' '共 1 桌'
  cmd 1 '/free'
  cmd 1 '/lurker'
  snap 1 lobby-06-table-free-lurker '大廳：有一桌 2 人時的 /table、/free、/lurker'

  cmd 1 '/stat' '已玩局數'
  cmd 1 "/stat $P2"
  cmd 1 '/stat 路人'
  snap 1 lobby-07-stat '大廳：/stat、/stat 名稱、查無此人'

  cmd 1 "/find $P2"
  cmd 1 "/find $P3"
  cmd 1 "/find $P4"
  cmd 1 "/find $P5" '上次連線時間'
  cmd 1 '/find 路人'
  cmd 1 '/find' '你要找誰呢'
  snap 1 lobby-08-find '大廳：/find 的各種結果'

  cmd 1 "/who $P2" '此桌使用者'
  cmd 1 "/who $P4"
  cmd 1 '/who' '你要查看那一桌'
  snap 1 lobby-09-who '大廳：/who 桌長、/who 不是桌長的人、/who 不帶名稱'
  cmd 2 '/who' '此桌使用者'
  snap 2 lobby-10-who-own-table '等桌：桌長查自己這桌'

  # 私訊：不同桌、對象不存在、同桌
  cmd 1 "/msg $P4 等等開桌"
  cmd 1 '/msg 路人 在嗎'
  cmd 1 '/msg'
  settle 4
  snap 1 lobby-11-msg-sender '大廳：私訊的送出者'
  snap 4 lobby-12-msg-receiver '大廳：私訊的接收者'
  cmd 2 "/msg $P3 我聽三萬"
  cmd 2 '同桌的一般對話'
  settle 3
  snap 2 lobby-13-msg-same-table-sender '等桌：對同桌的人私訊，以及同桌對話'
  snap 3 lobby-14-msg-same-table-receiver '等桌：同桌的人收到的內容'

  # 邀請
  cmd 2 "/invite $P1"
  cmd 2 '/invite'
  cmd 2 '/invite 路人'
  settle 1
  snap 2 lobby-15-invite-sender '等桌：/invite 的送出者'
  cmd 1 "/invite $P4"
  settle 4
  snap 1 lobby-16-invite-receiver '大廳：收到邀請；自己不在牌桌時送出 /invite'
  snap 4 lobby-17-invite-from-idle '大廳：收到不在牌桌的人送出的邀請'

  # 提醒開關與附註
  key 1 C-l
  cmd 1 '/beep'
  cmd 1 '/beep off'
  cmd 1 '/beep on'
  cmd 1 '/note 三缺一'
  cmd 1 '/broadcast 一般玩家的廣播'
  cmd 1 '/kill 大頭'
  cmd 1 '/sit'
  cmd 1 '/preserve1'
  cmd 1 '/login'
  cmd 1 '/exec ls'
  cmd 1 '/show'
  settle 4
  snap 1 lobby-18-beep-note-admin-legacy '大廳：/beep、/note、管理指令與不沿用的指令'

  # 修改密碼
  type 1 '/passwd'
  settle 1
  snap 1 lobby-19-input-typed '大廳：輸入欄已輸入指令'
  key 1 Enter
  wait_for 1 '請輸入你原來的密碼：'
  snap 1 lobby-20-passwd-old '問答：/passwd 詢問原密碼'
  line 1 'wrong'
  wait_for 1 '密碼錯誤,更改失敗!'
  snap 1 lobby-21-passwd-wrong '按 Enter 繼續：原密碼錯誤'
  key 1 Enter
  settle 1
  line 1 '/passwd'
  wait_for 1 '請輸入你原來的密碼：'
  line 1 "$PASS"
  wait_for 1 '請輸入你要更改的密碼：'
  snap 1 lobby-22-passwd-new '問答：/passwd 詢問新密碼'
  line 1 'abc'
  wait_for 1 '請再輸入一次確認：'
  line 1 'abd'
  wait_for 1 '兩次密碼不同,更改失敗!'
  snap 1 lobby-23-passwd-mismatch '按 Enter 繼續：兩次新密碼不同'
  key 1 Enter
  settle 1
  line 1 '/passwd'
  wait_for 1 '請輸入你原來的密碼：'
  line 1 "$PASS"
  wait_for 1 '請輸入你要更改的密碼：'
  line 1 "$PASS"
  wait_for 1 '請再輸入一次確認：'
  line 1 "$PASS"
  wait_for 1 '密碼已更改!'
  snap 1 lobby-24-passwd-changed '按 Enter 繼續：密碼已更改'
  key 1 Enter
  settle 1

  # 輸入欄的寬度上限與訊息自動換列
  type 1 '1234567890123456789012345678901234567890123456789012345678901234567890'
  settle 1
  snap 1 lobby-25-input-full '大廳：輸入欄打到寬度上限'
  key 1 C-u
  cmd 2 '輸入欄的上限以位元組計算所以中文字打到最後可能只留下半個字這裡用一段很長的文字來示範'
  snap 2 lobby-26-input-cut-half-char '等桌：輸入欄上限是 63 個位元組，最後一個中文字被切成一半'

  # 10 個位元組的名稱加上 63 個字元的對話，超過訊息區的 74 欄
  client 6
  register 6 '長名字先生'
  cmd 6 '123456789012345678901234567890123456789012345678901234567890123'
  cmd 6 '下一則訊息'
  snap 6 lobby-27-message-wrap '大廳：超過訊息區寬度的訊息換到下一列'

  # 輸入欄的編輯鍵
  key 1 C-l
  type 1 'abcdef'
  key 1 Left Left Left
  settle 1
  snap 1 lobby-28-edit-left '對話模式：輸入 abcdef 後按三次左鍵'
  type 1 'X'
  settle 1
  snap 1 lobby-29-edit-insert '對話模式：在游標處插入 X'
  key 1 C-a
  settle 1
  snap 1 lobby-30-edit-home '對話模式：Ctrl-A 跳到開頭'
  key 1 C-d
  settle 1
  snap 1 lobby-31-edit-delete '對話模式：Ctrl-D 刪除游標處的字'
  key 1 C-e
  key 1 BSpace
  settle 1
  snap 1 lobby-32-edit-end-backspace '對話模式：Ctrl-E 跳到結尾後按 Backspace'
  key 1 C-u
  settle 1
  snap 1 lobby-33-edit-clear '對話模式：Ctrl-U 清空'
  type 1 '碰碰胡'
  key 1 BSpace
  settle 1
  snap 1 lobby-34-backspace-half-char '對話模式：輸入「碰碰胡」後按一次 Backspace，只刪掉半個字'
  key 1 C-u

  # 輸入歷史
  cmd 1 '/free' '共 1 桌'
  cmd 1 '/lurker'
  key 1 Up
  settle 1
  snap 1 lobby-35-history-up '對話模式：按上鍵叫出上一筆輸入'
  key 1 C-p
  settle 1
  snap 1 lobby-36-history-up-twice '對話模式：再按 Ctrl-P 叫出更早的一筆'
  key 1 Down
  settle 1
  snap 1 lobby-37-history-down '對話模式：按下鍵回到較新的一筆'
  key 1 C-u
  key 1 Tab
  settle 1
  snap 1 lobby-38-tab-in-lobby '大廳：按 TAB 沒有作用'

  line 4 '/exit'
  lastframe 4 lobby-39-exit '結束前的最後畫面：/exit'

  stop_all
}

# ---------- 情境：牌桌的開設與進出 ----------

scenario_session() {
  begin session
  four_players
  client 5; register 5 "$P5"

  cmd 1 '/serv' '您已建立新桌'
  snap 1 session-01-serv '等桌：開桌後的三行說明'
  cmd 1 '/serv' '請先離開此桌'
  cmd 1 "/join $P2" '請先離開目前桌'
  snap 1 session-02-serv-join-at-table '等桌：已在牌桌時再開桌或加入'

  cmd 3 '/join 路人' '查無此桌'
  cmd 3 '/join'
  cmd 3 '/leave'
  cmd 3 '/kick 小明' '此命令只有桌長可用'
  snap 3 session-03-join-not-found '大廳：查無此桌、/join 不帶名稱、閒置時 /leave 與 /kick'

  cmd 2 "/join $P1" '您已加入此桌'
  settle 1
  snap 2 session-04-join-member '等桌：加入者看到的訊息'
  snap 1 session-05-join-host '等桌：桌長看到有人加入'

  cmd 2 "/kick $P1" '此命令只有桌長可用'
  snap 2 session-06-kick-by-member '等桌：一般成員使用 /kick'
  cmd 1 '/kick' '要把誰踢出去呢'
  cmd 1 "/kick $P1" '自己不能踢自己'
  cmd 1 '/kick 路人' '此桌沒有這個人'
  cmd 1 "/kick $P2" '被踢出此桌'
  settle 2
  snap 1 session-07-kick-host '等桌：桌長使用 /kick 的各種結果'
  snap 2 session-08-kicked '大廳：被踢的人'

  cmd 2 "/join $P1" '您已加入此桌'
  cmd 3 "/join $P1" '您已加入此桌'
  settle 1
  cmd 2 '/leave' '您已離開牌桌'
  settle 1
  snap 2 session-09-leave-member '大廳：一般成員離開'
  snap 1 session-10-leave-seen-by-host '等桌：桌長看到成員離開'
  snap 3 session-11-leave-seen-by-member '等桌：其他成員看到有人離開'

  cmd 2 "/join $P1" '您已加入此桌'
  settle 1
  cmd 1 '/leave' '您已關閉牌桌'
  settle 2
  settle 3
  snap 1 session-12-close-host '大廳：桌長關桌'
  snap 2 session-13-close-member '大廳：桌長關桌時的成員'
  cmd 5 '/table' '共 0 桌'
  snap 5 session-14-table-after-close '大廳：關桌後的 /table'

  # 湊滿四人：畫面切到打牌畫面；第五人加入時人數已滿
  cmd 1 '/serv' '您已建立新桌'
  cmd 2 "/join $P1" '您已加入此桌'
  cmd 3 "/join $P1" '您已加入此桌'
  settle 1
  snap 1 session-15-three-seated '等桌：三人入座'
  line 4 "/join $P1"
  wait_for 4 '東家：'
  wait_for 1 '東家：'
  sleep 1
  cmd 5 "/join $P1" '此桌人數已滿'
  cmd 5 '/table' '共 1 桌'
  cmd 5 '/free'
  cmd 5 "/who $P1"
  cmd 5 '/lurker'
  snap 5 session-16-table-full '大廳：人數已滿，以及滿桌時的 /table、/free、/who、/lurker'

  # 打牌中一般成員離開：其他人回到大廳畫面，牌桌保留
  key 4 Tab
  cmd 4 '/leave' '您已離開牌桌'
  wait_for 1 '離開此桌'
  settle 2
  snap 4 session-17-leave-during-play '大廳：打牌中自己離開'
  snap 1 session-18-leave-during-play-host '等桌：打牌中有成員離開，桌長回到大廳畫面'
  snap 2 session-19-leave-during-play-member '等桌：打牌中有成員離開，其他成員回到大廳畫面'

  # 打牌中桌長離開：牌桌解散
  line 4 "/join $P1"
  wait_for 4 '東家：'
  wait_for 1 '東家：'
  sleep 1
  key 1 Tab
  cmd 1 '/leave' '您已關閉牌桌'
  wait_for 2 '開桌者已離開牌桌'
  snap 1 session-20-close-during-play-host '大廳：打牌中桌長關桌'
  snap 2 session-21-close-during-play-member '大廳：打牌中桌長關桌時的成員'

  stop_all
}

# ---------- 情境：自動出牌 ----------

# seat_four：小明開桌，其他三人依序加入，等四個畫面都切到打牌畫面。
# 0.94 的訊息是「您已建立新桌」「您已加入此桌」，0.95 是「開桌: 底/台」「<名稱> 加入此桌」。
# 0.95 進入打牌畫面時還留在對話模式（游標在輸入欄），這裡替每個座位按 TAB 切到打牌模式。
seat_four() {
  local n
  cmd 1 '/serv' '您已建立新桌|開桌: 底/台'
  cmd 2 "/join $P1" '加入此桌'
  cmd 3 "/join $P1" '加入此桌'
  line 4 "/join $P1"
  for n in 1 2 3 4; do
    wait_for "$n" '東家：'
  done
  sleep 1
  for n in 1 2 3 4; do
    settle "$n"
    if [ "$(cursor "$n" | cut -d, -f1)" = 23 ]; then
      key "$n" Tab
      settle "$n"
    fi
  done
}

# 四家依簡單規則自動打 N 局，停在最後一局的結果畫面
scenario_auto() {
  local hands=${1:-1} n
  begin auto
  four_players
  seat_four
  python3 "$HERE/autoplay.py" simple "$hands" | tee "$OUT/logs/auto.log"
  [ "${PIPESTATUS[0]}" = 0 ] || die "自動出牌中斷，見 $OUT/logs/auto.log"
  for n in 1 2 3 4; do
    snap "$n" "auto-result-seat$n" "簡單規則自動打 $hands 局後停住的畫面（$n 號座位）"
  done
  stop_all
}

# ---------- 情境：打牌畫面 ----------

# 依 play_plan.py 的固定牌牆打四局，在計畫指定的時機存快照。
# 只有桌長的用戶端負責洗牌，所以只有 1 號用戶端掛上 fixedwall.so。
scenario_play() {
  begin play
  rm -f "$OUT"/evidence-*.txt "$OUT"/attrs/evidence-*.txt
  sed -i '/^evidence-/d' "$OUT/cursors.tsv"
  python3 "$HERE/autoplay.py" wall "$HERE/play_plan.py" > "$WORK/wall.txt" || die '牌牆計畫有誤'
  HOST_ENV="LD_PRELOAD=$FIXEDWALL QKMJ_WALL=$WORK/wall.txt"
  four_players
  HOST_ENV=''
  seat_four
  # 開打前小華先說一句話，之後每一局都可以看到訊息區保留這則訊息
  key 2 Tab
  cmd 2 '大家好，請多指教' '<小華> 大家好'
  key 2 Tab
  settle 1
  python3 "$HERE/autoplay.py" plan "$HERE/play_plan.py" > "$OUT/logs/play.log" 2>&1
  [ "$?" = 0 ] || die "示範牌局中斷，見 $OUT/logs/play.log"

  # 第 6 局剛發完牌，莊家是 3 號座位的阿土。以下示範打牌畫面的對話模式。
  key 1 Tab
  settle 1
  snap 1 play-602-talk-mode '對話模式：按 TAB 後游標在輸入欄開頭'
  type 1 '打牌中聊天'
  settle 1
  snap 1 play-603-talk-typed '對話模式：已輸入 5 個中文字'
  key 1 Enter
  wait_for 3 '<小明> 打牌中聊天'
  snap 1 play-604-talk-sent-seat1 '對話模式：送出後的訊息區（送出者）'
  snap 3 play-604-talk-sent-seat3 '打牌模式：同桌的人看到對話'

  # 小明正在打字時，阿土打出東風：小明可以碰，但仍留在對話模式
  type 1 '正在打字'
  key 3 Enter
  wait_for 1 '上家打|對家打|下家打'
  snap 1 play-605-check-while-talking '對話模式：打字時出現可宣告的選項，游標仍在輸入欄'
  key 1 Tab
  settle 1
  snap 1 play-606-check-after-tab '動作選擇：按 TAB 後游標到動作列'
  key 1 Tab
  settle 1
  snap 1 play-607-talk-again '對話模式：再按 TAB 回到輸入欄，游標在已輸入文字之後'
  key 1 Tab
  key 1 2
  wait_for 1 'N '
  snap 1 play-608-pong-after-talk '打牌模式：碰牌成立，輸入欄保留還沒送出的文字'

  # 輸入欄寬度、訊息區捲動、牌桌內的查詢
  key 1 Tab
  key 1 Enter
  cmd 1 '/who' '此桌使用者'
  snap 1 play-609-who-in-table '對話模式：在牌桌內輸入 /who'
  cmd 1 '/stat' '已玩局數'
  snap 1 play-610-stat-in-play '對話模式：打牌畫面的訊息區只有 4 列'
  type 1 '12345678901234567890123456789012345678901234567890'
  settle 1
  snap 1 play-611-input-full '對話模式：輸入欄打到寬度上限'
  key 1 Enter
  wait_for 2 '<小明> 1234567890'
  snap 2 play-612-long-talk-seat2 '打牌模式：收到佔滿輸入欄寬度的對話'
  key 1 C-l
  key 1 Tab
  settle 1
  snap 1 play-613-back-to-play '打牌模式：按 Ctrl-L 重繪並按 TAB 回到打牌模式'

  # 字寬錯位的對照：清掉 1 號用戶端的輸出紀錄後按 Ctrl-L，紀錄裡就只有重繪整個畫面的
  # 那一段 Big5 輸出。把這段輸出整串轉成 UTF-8，重播到一個一般的 UTF-8 視窗再擷取。
  : > "$WORK/raw1.log"
  key 1 C-l
  settle 1
  sleep 0.5
  cp "$WORK/raw1.log" "$WORK/redraw.raw"
  snap 1 evidence-byte-grid '對照用：逐位元組格點擷取的正確畫面'
  rm -f "$OUT/evidence-ambiguous-width.txt"
  tm kill-window -t "$S:9" 2>/dev/null
  tm new-window -d -t "$S:9" -n evidence \
    "stty raw -echo; python3 $HERE/grid.py replay --iconv $WORK/redraw.raw; sleep 86400"
  sleep 1
  tm capture-pane -p -t "$S:9" > "$OUT/evidence-ambiguous-width.txt"
  echo "  saved evidence-ambiguous-width.txt"

  stop_all
}

# ---------- 情境：聽牌宣告（0.95p5） ----------

# 依 riichi_plan.py 的固定牌牆打五局，在計畫指定的時機存快照。
# 聽牌宣告是 0.95 才有的功能，這個情境用的是 0.95p5 的執行檔與 0.95 版的伺服器，
# 路徑與畫面配置由 Dockerfile.p5 設定的環境變數決定。
scenario_riichi() {
  [ "${QKMJ_VARIANT:-}" = 095 ] || die 'riichi 情境要在 qkmj-capture-p5 容器內執行（見 Dockerfile.p5）'
  begin riichi
  python3 "$HERE/autoplay.py" wall "$HERE/riichi_plan.py" > "$WORK/wall.txt" || die '牌牆計畫有誤'
  HOST_ENV="LD_PRELOAD=$FIXEDWALL QKMJ_WALL=$WORK/wall.txt"
  four_players
  HOST_ENV=''
  seat_four
  python3 "$HERE/autoplay.py" plan "$HERE/riichi_plan.py" > "$OUT/logs/riichi.log" 2>&1
  [ "$?" = 0 ] || die "示範牌局中斷，見 $OUT/logs/riichi.log"
  stop_all
}

# ---------- 情境：四圈統計（0.95p5） ----------

# 依 rounds_plan.py 的固定牌牆打完一將（17 局），在四圈統計畫面上示範各種按鍵，
# 全員確認後停在新的一將第一局。四圈統計是 0.95 才有的功能，執行環境與 riichi 情境相同。
# 引擎會逐局核對胡牌畫面的台數與金額統計，並核對四個座位的統計表格與計畫算出的預期相同。
scenario_rounds() {
  [ "${QKMJ_VARIANT:-}" = 095 ] || die 'rounds 情境要在 qkmj-capture-p5 容器內執行（見 Dockerfile.p5）'
  begin rounds
  python3 "$HERE/autoplay.py" wall "$HERE/rounds_plan.py" > "$WORK/wall.txt" || die '牌牆計畫有誤'
  python3 "$HERE/rounds_plan.py" > "$OUT/logs/rounds-expected.txt"
  HOST_ENV="LD_PRELOAD=$FIXEDWALL QKMJ_WALL=$WORK/wall.txt"
  four_players
  HOST_ENV=''
  seat_four
  WORK="$WORK" python3 "$HERE/autoplay.py" plan "$HERE/rounds_plan.py" > "$OUT/logs/rounds.log" 2>&1
  [ "$?" = 0 ] || die "示範牌局中斷，見 $OUT/logs/rounds.log"
  stop_all
}

# ---------- 進入點 ----------

main() {
  local what=${1:-all}
  shift 2>/dev/null
  case "$what" in
    all)
      scenario_account
      scenario_lobby
      scenario_session
      scenario_play
      ;;
    account) scenario_account ;;
    lobby) scenario_lobby ;;
    session) scenario_session ;;
    auto) scenario_auto "$@" ;;
    play) scenario_play ;;
    riichi) scenario_riichi ;;
    rounds) scenario_rounds ;;
    *) die "不認得的情境：$what" ;;
  esac
}

# 加上 --source-only 可以只載入函式，方便在容器裡手動操作
if [ "${1:-}" != --source-only ]; then
  main "$@"
fi
