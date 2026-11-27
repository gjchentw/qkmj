# 原版 QKMJ（本 repo 的 0.94 fork）畫面擷取環境。
# 只用來擷取參考畫面，不是遊戲的執行環境；repo 內的原始碼不會被改動。
#
# 在 repo 根目錄執行：
#   docker build -f docs/qkmj-ux/capture/Dockerfile -t qkmj-capture .
FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc make libc6-dev libncurses-dev libcrypt-dev \
        tmux luit python3 procps \
    && rm -rf /var/lib/apt/lists/*

# 以本機的原始碼建置，不從 GitHub clone
COPY qkmjclient /opt/qkmj/qkmjclient
COPY qkmjserver /opt/qkmj/qkmjserver

# 建置調整一（只動映像檔裡的副本）：拿掉 qkmjclient 內附的 ncurses 1.9.9e 標頭檔，改用系統的。
# 內附的 curses.h 把 attr_t 定成 unsigned long，attrset 是直接寫 WINDOW 結構的巨集；
# 在 64 位元環境搭配 ncurses 6 時會把視窗的背景字元蓋成 NUL，畫面上所有空白都會消失。
# 建置調整二：新版 gcc 預設 -fno-common，原版的 qkmj.h 在每個 .c 都定義同一組全域變數，
# 要加 -fcommon 才連結得起來。另外加 -fsigned-char：原版是在 char 有號的 x86 上寫的，
# ARM 的 char 預設無號，不加的話行為可能不同（x86 上這個選項沒有影響）。
RUN cd /opt/qkmj/qkmjclient \
    && rm -f curses.h eti.h form.h menu.h panel.h term.h termcap.h unctrl.h \
    && make clean && make OPTS="-DNON_WINDOWS=1 -fcommon -fsigned-char -w"
# 建置調整三：glibc 2.32 起沒有 sys_errlist，在副本裡換成 strerror；CFLAGS 去掉 -mtune 等與平台有關的選項。
# 建置調整四：genpasswd 的鹽值陣列 saltc[2] 沒有結尾字元，crypt() 會連同堆疊上的雜訊一起讀。
# 舊版 glibc 只看前兩個字元所以沒事；新版 libxcrypt 會拒絕，註冊時存進去的密碼變成失敗標記「*0」，
# 之後既有帳號永遠登不進去。在副本裡把陣列加大並補上結尾字元。
RUN cd /opt/qkmj/qkmjserver && make clean \
    && LC_ALL=C sed -i 's/sys_errlist\[errno\]/strerror(errno)/g' mjgps.c \
    && LC_ALL=C sed -i 's/char saltc\[2\];/char saltc[3]={0,0,0};/' mjgps.c \
    && grep -q 'saltc\[3\]' mjgps.c \
    && make mjgps CFLAGS="-O2 -w -fcommon -fsigned-char"

COPY docs/qkmj-ux/capture /capture
# 固定牌牆用的 LD_PRELOAD 函式庫（見 fixedwall.c）
RUN gcc -shared -fPIC -O2 -o /opt/qkmj/fixedwall.so /capture/fixedwall.c -ldl \
    && mkdir -p /var/qkrecord /out
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8
WORKDIR /opt/qkmj
CMD ["/capture/capture.sh", "all"]
