#!/usr/bin/env python3
"""bytegrid.py 的搭配工具。

  grid.py text   把 capture-pane -p 的輸出（標準輸入）轉成 UTF-8 文字，固定輸出 24 列
  grid.py attrs  把 capture-pane -e -p 的輸出轉成「有屬性的區段」清單
  grid.py keys   把參數中的 UTF-8 文字轉成可交給 send-keys -l 的佔位字元
  grid.py replay [--before-exit] [--iconv] 檔案
                 把 bytegrid.py --log 記下的原始輸出重播到標準輸出（終端要先設成 raw）。
                 --before-exit 只播到程式結束前的最後一個畫面；
                 --iconv 不用佔位字元，改成整串直接從 Big5 轉 UTF-8（用來示範錯位）

輸出的文字檔以原版的欄位規則閱讀：ASCII 字元 1 欄，其他字元 2 欄。
拆不成 Big5 字的單一高位元組以「?」表示（1 欄）。
"""
import re
import sys

OFFSET = 0x100
ROWS = 24
SGR = re.compile(r'\x1b\[([0-9;]*)m')
COLORS = ['黑', '紅', '綠', '黃', '藍', '洋紅', '青', '白']


def cell_bytes(line):
    """一列佔位字元 → 每格一個位元組值的 list。"""
    cells = []
    for ch in line:
        code = ord(ch)
        if OFFSET + 0x80 <= code <= OFFSET + 0xFF:
            cells.append(code - OFFSET)
        elif code < 0x80:
            cells.append(code)
        else:
            cells.append(ord('?'))
    return cells


def decode_cells(cells):
    """位元組 list → [(起始欄, 寬度, 字元)]。"""
    out = []
    i = 0
    while i < len(cells):
        b = cells[i]
        if b < 0x80:
            out.append((i, 1, chr(b)))
            i += 1
            continue
        if i + 1 < len(cells):
            try:
                out.append((i, 2, bytes(cells[i:i + 2]).decode('cp950')))
                i += 2
                continue
            except UnicodeDecodeError:
                pass
        out.append((i, 1, '?'))
        i += 1
    return out


def cmd_text():
    lines = sys.stdin.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    lines = (lines + [''] * ROWS)[:ROWS]
    for line in lines:
        text = ''.join(ch for _, _, ch in decode_cells(cell_bytes(line)))
        print(text.rstrip())


def describe(state):
    reverse, bold, fg, bg = state
    parts = []
    if reverse:
        parts.append('反白')
    if bold:
        parts.append('粗體')
    if fg not in (None, 7):          # 原版的一般文字是白字黑底，白字視為預設
        parts.append(COLORS[fg] + '字')
    if bg not in (None, 0):          # 原版把整個畫面設成黑底，黑底視為預設
        parts.append(COLORS[bg] + '底')
    return '、'.join(parts)


def parse_sgr_line(line):
    """capture-pane -e 的一列 → (每格的位元組值, 每格的屬性)。
    屬性是 (反白, 粗體, 前景色, 背景色)，顏色是 0–7 或 None。"""
    reverse, bold, fg, bg = False, False, None, None
    cells, attrs = [], []
    pos = 0

    def take(text):
        for b in cell_bytes(text):
            cells.append(b)
            attrs.append((reverse, bold, fg, bg))

    for m in SGR.finditer(line):
        take(line[pos:m.start()])
        pos = m.end()
        codes = [int(c) for c in m.group(1).split(';') if c] or [0]
        for c in codes:
            if c == 0:
                reverse, bold, fg, bg = False, False, None, None
            elif c == 1:
                bold = True
            elif c == 22:
                bold = False
            elif c == 7:
                reverse = True
            elif c == 27:
                reverse = False
            elif 30 <= c <= 37:
                fg = c - 30
            elif 90 <= c <= 97:
                fg = c - 90
            elif c == 39:
                fg = None
            elif 40 <= c <= 47:
                bg = c - 40
            elif c == 49:
                bg = None
    take(line[pos:])
    return cells, attrs


def attr_runs(cells, attrs):
    """把一列切成屬性相同的區段，只回傳有屬性且不是空白的： [(起始欄, 結束欄, 說明, 文字)]。"""
    runs = []
    run = None
    for col, width, ch in decode_cells(cells):
        attr = describe(attrs[col])
        if run and run[2] == attr and run[1] == col:
            run = (run[0], col + width, attr, run[3] + ch)
            continue
        if run and run[2] and run[3].strip():
            runs.append(run)
        run = (col, col + width, attr, ch)
    if run and run[2] and run[3].strip():
        runs.append(run)
    return [(a, b - 1, attr, text) for a, b, attr, text in runs]


def cmd_attrs():
    lines = sys.stdin.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    for row, line in enumerate(lines[:ROWS]):
        cells, attrs = parse_sgr_line(line)
        for first, last, attr, text in attr_runs(cells, attrs):
            print('(%d,%d)-(%d,%d)\t%s\t%s' % (row, first, row, last, attr, text))


def cmd_keys(args):
    out = []
    for b in ' '.join(args).encode('cp950'):
        out.append(chr(b) if b < 0x80 else chr(OFFSET + b))
    sys.stdout.write(''.join(out))


def cmd_replay(args):
    before_exit = '--before-exit' in args
    use_iconv = '--iconv' in args
    path = [a for a in args if not a.startswith('--')][0]
    data = open(path, 'rb').read()
    if before_exit:
        # 結束時 ncurses 先把游標移到最下面一列並清掉該列，再離開替代畫面
        end = data.rfind(b'\x1b[?1049l')
        if end >= 0:
            start = data.rfind(b'\x1b[39;49m\r', 0, end)
            data = data[:start if start >= 0 else end]
    if use_iconv:
        out = data.decode('cp950', 'ignore').encode('utf-8')
    else:
        out = bytearray()
        for b in data:
            if b < 0x80:
                out.append(b)
            else:
                out += chr(OFFSET + b).encode('utf-8')
    sys.stdout.buffer.write(bytes(out))
    sys.stdout.buffer.flush()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'text':
        cmd_text()
    elif mode == 'attrs':
        cmd_attrs()
    elif mode == 'keys':
        cmd_keys(sys.argv[2:])
    elif mode == 'replay':
        cmd_replay(sys.argv[2:])
    else:
        sys.exit(__doc__)
