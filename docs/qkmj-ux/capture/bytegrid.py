#!/usr/bin/env python3
"""在 pty 裡執行原版用戶端，把它輸出的每個高位元組（0x80–0xFF）換成一個寬度 1 的
Unicode 字元（U+0180–U+01FF），鍵盤輸入則反向轉回位元組。

原版以「一個位元組佔一格」來算欄位：一個 Big5 中文字是 2 個位元組，佔 2 格。
UTF-8 終端（包含 tmux）把框線、□、▉ 等字元算成 1 格，直接轉碼顯示會錯位。
經過這個濾器之後，tmux 的格點就等於原版的位元組格點，capture-pane 取得的每一列
再用 grid.py 轉回 Big5 文字。

用法：bytegrid.py [--log 原始輸出檔] -- 指令 [參數...]
"""
import codecs
import fcntl
import os
import pty
import select
import sys
import termios
import tty

OFFSET = 0x100  # 位元組 b（0x80–0xFF）對應 U+0100+b


def to_placeholders(data):
    out = bytearray()
    for b in data:
        if b < 0x80:
            out.append(b)
        else:
            out += chr(OFFSET + b).encode('utf-8')
    return bytes(out)


def main():
    args = sys.argv[1:]
    log = None
    if args and args[0] == '--log':
        log = open(args[1], 'ab', buffering=0)
        args = args[2:]
    if args and args[0] == '--':
        args = args[1:]
    if not args:
        sys.exit(__doc__)

    master, slave = pty.openpty()
    try:
        size = fcntl.ioctl(0, termios.TIOCGWINSZ, b'\0' * 8)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, size)
    except OSError:
        pass

    pid = os.fork()
    if pid == 0:
        os.setsid()
        fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
        for fd in (0, 1, 2):
            os.dup2(slave, fd)
        os.close(master)
        os.close(slave)
        os.execvp(args[0], args)
    os.close(slave)

    saved = None
    try:
        saved = termios.tcgetattr(0)
        tty.setraw(0)
    except termios.error:
        pass

    decoder = codecs.getincrementaldecoder('utf-8')('replace')
    try:
        while True:
            ready, _, _ = select.select([0, master], [], [])
            if master in ready:
                try:
                    data = os.read(master, 65536)
                except OSError:
                    data = b''
                if not data:
                    break
                if log:
                    log.write(data)
                os.write(1, to_placeholders(data))
            if 0 in ready:
                data = os.read(0, 4096)
                if not data:
                    break
                out = bytearray()
                for ch in decoder.decode(data):
                    code = ord(ch)
                    if OFFSET + 0x80 <= code <= OFFSET + 0xFF:
                        out.append(code - OFFSET)
                    else:
                        out += ch.encode('utf-8')
                os.write(master, bytes(out))
    finally:
        if saved is not None:
            termios.tcsetattr(0, termios.TCSADRAIN, saved)
    _, status = os.waitpid(pid, 0)
    sys.exit(os.waitstatus_to_exitcode(status))


if __name__ == '__main__':
    main()
