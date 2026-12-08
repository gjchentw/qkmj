#!/usr/bin/env python3
"""從執行檔重新導出四圈統計規格所依據的數值，逐項與 design.md 附錄 B、C 比對。

對象是 openspec change「add-qkmj-four-round-stats-baseline-specs」的 design.md。每一項都印出導出的值；
全部相符時結束碼為 0，有任何一項不符時結束碼為 1。執行檔只讀不寫。

做法與 verify_riichi.py 相同，也重用它的模擬器與輔助函式：

  模擬執行 實際跑 0.95p4（保有符號表）的函式，記下它呼叫了誰、帶什麼參數、寫了哪些記憶體。
           畫面的座標、字串與顏色就是繪圖函式收到的參數；圈風怎麼更新、什麼時候顯示統計，
           則是餵進不同的牌局狀態之後觀察到的結果。
  讀指令   design.md 附錄 B 表中每一列的位址、計數加一的位置、字串被引用的次數與原始位元組，
           直接從指令與資料讀出來。
  比對     0.95p5（Linux，沒有符號表）用字串的引用位置找到對應的程式（顯示統計、胡牌處理的
           開頭與結尾、模式 7 的按鍵、每局開始的歸零），逐一比對每次呼叫之前壓進堆疊的常數與
           字串、以常數寫入或比較全域變數的指令，並檢查兩個版本的函式與變數能一對一對應。
           兩個編譯器的寫法不同之處（例如除法編譯成乘法、設定文字屬性的函式多一個參數）
           會分別列出。

另外把模擬執行畫出來的畫面，與規格（qkmj-ux/screen-matrix「四圈統計畫面」）裡的示意圖逐列比對。

需要 Python 的 capstone 套件，與 aout_dis.py、verify_riichi.py 放在同一個目錄。建議在容器裡執行：

  docker run --rm -v "$PWD:/repo:ro" -w /repo debian:bookworm-slim bash -c \\
    'apt-get update -qq && apt-get install -y -qq python3 python3-capstone >/dev/null &&
     python3 docs/qkmj-rules/tools/verify_rounds.py'

用法：verify_rounds.py [-v]      -v 另外印出模擬執行時記下的呼叫
"""
import glob
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_riichi as V  # noqa: E402
from verify_riichi import (LEGACY, MASK, ROOT, VERBOSE, WINDOW, Machine, big5, check, color_pairs,  # noqa: E402
                           load, results, section, signed, sym, window_name, window_reads)

from capstone import CS_ARCH_X86, CS_MODE_32, Cs  # noqa: E402
from capstone import x86_const as X  # noqa: E402

P4 = 'QKMJ/qkmj95p4/qkmj95p4-freebsd'
P5 = 'qkmj95p5-linux'
BOLD = 0x200000                 # 這個 curses 函式庫的粗體屬性；色彩配對 n 是 n << 8
SEATS = (1, 2, 3, 4)


class Machine2(Machine):
    """在 verify_riichi 的模擬器上加三樣東西：cdq 與 idiv（算時分秒）、經由跳躍表的間接跳躍
    （return_cursor 依模式分支），以及呼叫與記憶體寫入的先後順序（events）。"""

    def __init__(self, a, func, args=(), reads=None, on_call=None):
        self.events = []                # ('call', 名稱, 參數) 或 ('write', 位址, 值)，依發生順序
        self.user_call = on_call
        Machine.__init__(self, a, func, args, reads, self._call)

    def _call(self, name, args):
        self.events.append(('call', name, list(args)))
        return self.user_call(name, args) if self.user_call else None

    def store(self, addr, value, size):
        before = len(self.writes)
        Machine.store(self, addr, value, size)
        if len(self.writes) > before:
            self.events.append(('write',) + self.writes[-1])

    def decode_from(self, addr):
        """線性反組譯會被夾在函式中間的跳躍表打亂；跳到還沒解出來的位址時，從那裡重新解。"""
        lo, hi = self.a.func_range(self.func)
        for ins in self.a.md.disasm(self.a.raw[self.a.off(addr):self.a.off(hi)], addr):
            if ins.address in self.code:
                break
            self.code[ins.address] = ins

    def run(self, start=None, stop=None, limit=200000):
        if start is not None:
            self.pc = start
        while True:
            if self.pc not in self.code:
                self.decode_from(self.pc)
            hit = []

            def pause(machine, ins):
                indirect = ins.mnemonic == 'jmp' and ins.operands[0].type == X.X86_OP_MEM
                if ins.mnemonic in ('cdq', 'idiv') or indirect:
                    hit.append(ins)
                    return True
                return bool(stop and stop(machine, ins))

            Machine.run(self, stop=pause, limit=limit)
            if not hit:
                return self
            ins = hit[0]
            if ins.mnemonic == 'cdq':
                self.reg['edx'] = MASK if signed(self.reg['eax']) < 0 else 0
            elif ins.mnemonic == 'idiv':
                divisor = signed(self.get(ins, ins.operands[0]), ins.operands[0].size)
                value = signed((self.reg['edx'] << 32) | self.reg['eax'], 8)
                quotient = abs(value) // abs(divisor) * (1 if (value < 0) == (divisor < 0) else -1)
                self.reg['eax'] = quotient & MASK
                self.reg['edx'] = (value - quotient * divisor) & MASK
            else:
                self.pc = self.load(self.address(ins, ins.operands[0]), 4)
                continue
            self.pc = ins.address + ins.size


def at(address):
    return lambda machine, ins: ins.address == address


def width(text):
    return sum(1 if ord(ch) < 128 else 2 for ch in text)


def window_origin(a, name):
    """init_variable 呼叫 newwin 的參數：視窗左上角的（列, 欄）。"""
    code = a.instructions('_init_variable')
    for i, ins in enumerate(code):
        if ins.mnemonic == 'call' and a.sym_for(ins.operands[0].imm & MASK) == '_newwin' \
                and a.sym_for(code[i + 1].operands[0].mem.disp & MASK) == name:
            pushed = [p.operands[0].imm for p in code[i - 4:i]]          # 依序是 x、y、欄數、列數
            return pushed[1], pushed[0]
    return None


def callers(a, name):
    """程式段裡所有呼叫某個函式的位置。"""
    target, out = sym(a, name), []
    for start, func in a.text_syms:
        if not func.startswith('_') or func.startswith('__'):
            continue
        try:
            code = a.instructions(func)
        except Exception:
            continue
        for ins in code:
            if ins.mnemonic == 'call' and ins.operands and ins.operands[0].type == X.X86_OP_IMM \
                    and ins.operands[0].imm & MASK == target:
                out.append('%s+%#x' % (func, ins.address - start))
    return out


def push_refs(raw, base_off, base_vma, vma):
    """「push 某個位址」這道指令出現在哪些位址。"""
    pattern, out = b'\x68' + struct.pack('<I', vma), []
    i = raw.find(pattern)
    while i >= 0:
        out.append(i - base_off + base_vma)
        i = raw.find(pattern, i + 1)
    return out


# ---------------------------------------------------------------- 畫面：show_result

SAMPLE = {                       # 規格示意圖用的資料：座位 -> （名稱, 輸贏金額, 放槍, 胡牌, 自摸）
    1: ('小明', 12300, 3, 5, 2),
    2: ('小華', -4500, 5, 3, 1),
    3: ('阿土伯', 0, 2, 4, 0),
    4: ('player4', -7800, 4, 2, 3),
}
ELAPSED = 5025                   # 1 小時 23 分 45 秒


class Screen:
    """把繪圖呼叫還原成「在哪裡、用什麼屬性、寫了什麼」。"""

    def __init__(self, a, names):
        self.a, self.names = a, names
        self.attr = 0
        self.cursor = {}
        self.texts = []           # (視窗, 列, 欄, 文字, 色彩配對, 是否粗體)
        self.cleared = []
        self.other = []

    def string(self, pointer):
        return self.names.get(pointer) or big5(self.a, pointer, 120)

    def write(self, win, text):
        y, x = self.cursor.get(win, (0, 0))
        self.texts.append((window_name(self.a, win), y, x, text, (self.attr >> 8) & 0xff, bool(self.attr & BOLD)))
        self.cursor[win] = (y, x + width(text))

    def printf(self, win, args):
        fmt, values, out = big5(self.a, args[0], 120), list(args[1:]), []
        for piece in re.split(r'(%[-+0-9]*l?[sd])', fmt):
            if piece.startswith('%') and len(piece) > 1:
                value = values.pop(0)
                spec = piece.replace('l', '')
                out.append(spec % (self.string(value) if spec.endswith('s') else signed(value)))
            else:
                out.append(piece)
        self.write(win, ''.join(out))

    def feed(self, events):
        for event in events:
            if event[0] == 'write':
                if WINDOW <= event[1] < WINDOW + 0x1000 and event[1] & 0xff == 0x10:
                    self.attr = event[2] & MASK                 # 直接改視窗的屬性欄，等於 wattrset
                continue
            _, name, args = event
            win = args[0]
            if name == '_wattron':
                self.attr |= args[1]
            elif name == '_wattroff':
                self.attr &= ~args[1]
            elif name == '_wmove':
                self.cursor[win] = (signed(args[1]), signed(args[2]))
            elif name == '_waddnstr':
                self.write(win, self.string(args[1]))
            elif name == '_wmvaddstr':
                self.cursor[win] = (signed(args[1]), signed(args[2]))
                self.write(win, self.string(args[3]))
            elif name == '_wprintw':
                self.printf(win, args[1:])
            elif name == '_mvwprintw':
                self.cursor[win] = (signed(args[1]), signed(args[2]))
                self.printf(win, args[3:])
            elif name == '_clear_screen_area':
                self.cleared.append((window_name(self.a, win),) + tuple(signed(v) for v in args[1:5]))
            else:
                self.other.append(name)
        return self


def stats_reads(a, record, elapsed=ELAPSED, data=SAMPLE):
    """show_result 會讀的全域變數：時間、座位上的玩家、每個座位的四個計數。"""
    reads = dict(window_reads(a))
    reads.update({sym(a, '_game_over'): 1000000 + elapsed, sym(a, '_game_start'): 1000000})
    names = {}
    for seat, (name, money, lose, win, self_draw) in data.items():
        reads[sym(a, '_table') + 4 * seat] = seat                      # 座位 seat 上坐的是第 seat 號玩家
        names[sym(a, '_player') + 0x44 * seat + 0x10] = name
        base = sym(a, '_pool') + record * seat
        reads.update({base + 0xa0: money, base + 0xa4: lose, base + 0xa8: win, base + 0xac: self_draw})
    return reads, names


def render(texts, origin, rows=range(2, 17)):
    """把寫在牌桌視窗上的文字排到畫面上，輸出純 ASCII 模式的樣子（規格示意圖的畫法）。"""
    ascii_mode = {'│': '||', '─': '--', '═': '=='}
    ascii_mode.update(dict.fromkeys('┌┐└┘├┤┼┴╞╤╡', '++'))
    grid = [[' '] * 80 for _ in range(24)]
    for _, y, x, text, _, _ in texts:
        col = x + origin[1]
        for ch in text:
            grid[y + origin[0]][col] = ch
            if width(ch) == 2:
                grid[y + origin[0]][col + 1] = None
            col += width(ch)
    out = {}
    for y in rows:
        out[y] = ''.join(ascii_mode.get(ch, ch) for ch in grid[y] if ch is not None).rstrip()
    return out


def spec_picture():
    """規格「四圈統計畫面」裡的示意圖：{列: 內容}。先找主規格，再找進行中與封存的 change。"""
    pattern = 'qkmj-ux/screen-matrix/spec.md'
    paths = [os.path.join(ROOT, 'openspec', 'specs', pattern)]
    paths += sorted(glob.glob(os.path.join(ROOT, 'openspec', 'changes', '*', 'specs', pattern)))
    paths += sorted(glob.glob(os.path.join(ROOT, 'openspec', 'changes', 'archive', '*', 'specs', pattern)), reverse=True)
    for path in paths:
        if not os.path.exists(path):
            continue
        text = open(path, encoding='utf-8').read()
        hit = re.search(r'^### Requirement: 四圈統計畫面\n.*?```text\n(.*?)```', text, re.S | re.M)
        if hit:
            rows = {}
            for line in hit.group(1).splitlines()[2:]:
                rows[int(line[:2])] = line[4:].rstrip()
            return os.path.relpath(path, ROOT), rows
    return None, {}


def pool_record(a):
    """pool 每個座位那筆資料的大小：opening 清除計數時，相鄰兩個座位寫入位址的差。"""
    wind, dealer, cont = info_fields(a)
    m = Machine2(a, '_opening', [], {wind: 1, dealer: 1, cont: 0})

    def cleared(machine):
        return [addr for addr, value in machine.writes if value == 0]

    m.run(stop=lambda machine, ins: len(cleared(machine)) >= 8)
    return cleared(m)[4] - cleared(m)[0]


def info_fields(a):
    base = sym(a, '_info')
    return base + 4, base + 8, base + 0xc          # 圈風、莊家、連莊數


def part_screen(a, record):
    section('牌桌視窗的位置（init_variable 呼叫 newwin 的參數）')
    origin = window_origin(a, '_table_win')
    check('牌桌視窗左上角的（列, 欄）；螢幕欄號 = 視窗欄號 + 2', origin, (0, 2))

    section('附錄 B：時間的算法（show_result 開頭）')
    for elapsed, expect in ((5025, '1:23:45'), (754, '0:12:34'), (36059, '10:00:59'), (59, '0:00:59')):
        reads, names = stats_reads(a, record, elapsed)
        m = Machine2(a, '_show_result', [], reads).run()
        shown = [t[3] for t in Screen(a, names).feed(m.events).texts if re.fullmatch(r'\d+:\d\d:\d\d', t[3])]
        check('相差 %d 秒時顯示的時間' % elapsed, shown, [expect])
    divisors = [ins.operands[1].imm for ins in a.instructions('_show_result')
                if ins.mnemonic == 'mov' and ins.operands[1].type == X.X86_OP_IMM and ins.operands[1].imm in (3600, 60)]
    check('用到的除數（3600 得時，60 得分與秒）', divisors, [3600, 60])
    fmt = [big5(a, args[1]) for args in m.called('_wprintw')]
    check('時間的格式字串', fmt, ['%d:%02d:%02d'])

    section('附錄 C：畫面（模擬執行 show_result，資料用規格示意圖的例子）')
    reads, names = stats_reads(a, record)
    m = Machine2(a, '_show_result', [], reads).run()
    V.trace(m)
    screen = Screen(a, names).feed(m.events)
    check('只畫在牌桌視窗上', {t[0] for t in screen.texts} | {c[0] for c in screen.cleared}, {'_table_win'})
    my_sit = sym(a, '_my_sit')
    check('沒有讀自己的座位（表格不隨座位旋轉）',
          [hex(ins.address) for ins in a.instructions('_show_result')
           if any(op.type == X.X86_OP_MEM and op.mem.disp & MASK == my_sit for op in ins.operands)], [])
    check('清空的範圍（起點列, 起點欄, 列數, 欄數）', [c[1:] for c in screen.cleared], [(0, 0, 18, 54)])
    check('換成畫面座標：列 0–17、欄 2–55', (origin[0], origin[0] + 17, origin[1], origin[1] + 53), (0, 17, 2, 55))

    def at_window(y, x):
        return [(text, pair, bold) for _, ty, tx, text, pair, bold in screen.texts if (ty, tx) == (y, x)]

    box_top = '┌' + '─' * 22 + '┐'
    box_head = '│' + ' ' * 44 + '│'
    box_double = '╞══╤═════╤════╤══╤══╤══╡'
    box_row = '│    │          │        │    │    │    │'
    box_single = '├──┼─────┼────┼──┼──┼──┤'
    box_bottom = '└──┴─────┴────┴──┴──┴──┘'
    plain = (0, False)
    check('標題：視窗 (2,7)、配對 3、粗體', at_window(2, 7), [('以下是這四圈的統計資料,所花時間為 ', 3, True)])
    check('標題的寬度（欄）', width('以下是這四圈的統計資料,所花時間為 '), 34)
    check('時間：接在標題後（視窗欄 41）、配對 7、粗體', at_window(2, 41), [('1:23:45', 7, True)])
    check('上框線：視窗 (4,3)、一般屬性', at_window(4, 3), [(box_top,) + plain])
    check('欄位名稱列的外框：視窗 (5,3)', at_window(5, 3), [(box_head,) + plain])
    check('雙線分隔：視窗 (6,3)', at_window(6, 3), [(box_double,) + plain])
    check('資料列的框：視窗 (7,3)(9,3)(11,3)(13,3)', [at_window(y, 3) for y in (7, 9, 11, 13)], [[(box_row,) + plain]] * 4)
    check('單線分隔：視窗 (8,3)(10,3)(12,3)', [at_window(y, 3) for y in (8, 10, 12)], [[(box_single,) + plain]] * 3)
    check('下框線：視窗 (14,3)', at_window(14, 3), [(box_bottom,) + plain])
    check('每一列框線的寬度都是 48 欄', {width(s) for s in (box_top, box_head, box_double, box_row, box_single, box_bottom)}, {48})
    check('欄位名稱：視窗 (5,5)、配對 6、粗體', at_window(5, 5),
          [('座位  使用者代號  輸贏金額  放槍  胡牌  自摸', 6, True)])
    check('座位名稱：視窗 (7,5)(9,5)(11,5)(13,5)、配對 5、粗體',
          [at_window(5 + 2 * i, 5) for i in SEATS], [[(s, 5, True)] for s in ('東家', '南家', '西家', '北家')])
    check('玩家名稱：視窗 (5+2i,11)、配對 2、粗體',
          [at_window(5 + 2 * i, 11) for i in SEATS], [[(SAMPLE[i][0], 2, True)] for i in SEATS])
    check('輸贏金額：視窗 (5+2i,24)、配對 1、粗體',
          [at_window(5 + 2 * i, 24) for i in SEATS], [[('%+6d' % SAMPLE[i][1], 1, True)] for i in SEATS])
    for column, field, label in ((34, 2, '放槍'), (40, 3, '胡牌'), (46, 4, '自摸')):
        check('%s次數：視窗 (5+2i,%d)、配對 1、粗體' % (label, column),
              [at_window(5 + 2 * i, column) for i in SEATS], [[('%2d' % SAMPLE[i][field], 1, True)] for i in SEATS])
    formats = sorted({big5(a, args[3]) for args in m.called('_mvwprintw')})
    check('數字的格式字串', formats, ['%+6ld', '%2d'])
    check('畫完之後屬性回到一般', (screen.attr >> 8 & 0xff, bool(screen.attr & BOLD)), plain)
    check('畫面上寫的字共幾段（標題、時間、11 列框線、欄位名稱、4 列各 6 段）', len(screen.texts), 2 + 11 + 1 + 24)

    pairs = color_pairs(a)
    names_of = {1: '紅', 2: '綠', 3: '黃', 4: '藍', 5: '洋紅', 6: '青', 7: '白'}
    used = sorted({t[4] for t in screen.texts if t[4]})
    check('用到的色彩配對都是「前景色 n、黑底」', [(n, pairs[n]) for n in used], [(n, (n, 0)) for n in used])
    check('換成顏色', [(n, names_of[n]) for n in used], [(1, '紅'), (2, '綠'), (3, '黃'), (5, '洋紅'), (6, '青'), (7, '白')])

    section('規格的示意圖（純 ASCII 模式）與模擬執行畫出來的畫面')
    path, picture = spec_picture()
    prompt = ('_table_win', 16, 18, '[ ] <- 在此按鍵繼續', 0, False)      # 提示由 process_make 寫，位置在後面檢查
    drawn = render(screen.texts + [prompt], origin)
    check('找到規格裡的示意圖', bool(picture))
    print('         來源：%s' % path)
    for y in sorted(drawn):
        check('第 %2d 列' % y, drawn[y], picture.get(y, ''))
    return origin


# ---------------------------------------------------------------- 計數、圈風與顯示條件：process_make

BASE, PER_TAI, TAI = 500, 200, 3          # 模擬時用的底、每台金額與台數


def make(a, winner, owner, state, in_serv=0, my_sit=2, extra=None):
    """模擬執行整個 process_make：winner 胡牌、牌的來源是 owner，state 是（圈風, 莊家, 連莊數）。"""
    wind, dealer, cont = info_fields(a)
    info = sym(a, '_info')
    reads = dict(window_reads(a))
    reads.update({wind: state[0], dealer: state[1], cont: state[2], info + 0x10: BASE, info + 0x14: PER_TAI,
                  sym(a, '_current_card') + 4: owner, sym(a, '_in_serv'): in_serv, sym(a, '_my_sit'): my_sit,
                  sym(a, '_card_comb') + 0xcc: TAI})
    for seat in SEATS:
        reads[sym(a, '_table') + 4 * seat] = seat
    reads.update(extra or {})
    return Machine2(a, '_process_make', [winner, 5], reads).run()


def pool_writes(a, m, record, offsets=(0xa0, 0xa4, 0xa8, 0xac)):
    out = {}
    for addr, value in m.writes:
        seat, offset = divmod(addr - sym(a, '_pool'), record)
        if seat in SEATS and offset in offsets:
            out[(seat, hex(offset))] = value
    return out


def final_state(a, m, state):
    values = dict(zip(info_fields(a), state))
    for addr, value in m.writes:
        if addr in values:
            values[addr] = value
    return tuple(values[f] for f in info_fields(a))


def call_names(m):
    return [e[1] for e in m.events if e[0] == 'call']


def strings_of(a, m, name, index):
    return [big5(a, args[index], 60) for args in m.called(name)]


def part_make(a, record):
    section('附錄 B：胡牌時的計數（模擬執行整個 process_make）')
    m = make(a, 3, 1, (2, 2, 0))
    first = m.events[0]
    clock = first[1]
    check('進入時先把現在的時間存進 game_over（第一個呼叫的第一個參數）', a.sym_for(first[2][0]), '_game_over')
    words = [w for w in strings_of(a, m, '_wprintw', 1) if w in ('自摸', '胡牌', '放槍')]
    check('3 號胡 1 號打出的牌：胡牌畫面寫的字', words, ['胡牌', '放槍'])
    check('　計數（座位, 欄位）：3 號的 0xa8 加一、1 號的 0xa4 加一', pool_writes(a, m, record, (0xa4, 0xa8, 0xac)),
          {(3, '0xa8'): 1, (1, '0xa4'): 1})
    pay = TAI * PER_TAI + BASE
    check('　輸贏金額（欄位 0xa0）加上本局的金額變動', pool_writes(a, m, record, (0xa0,)),
          {(1, '0xa0'): -pay, (2, '0xa0'): 0, (3, '0xa0'): pay, (4, '0xa0'): 0})

    m = make(a, 2, 2, (2, 4, 2))
    words = [w for w in strings_of(a, m, '_wprintw', 1) if w in ('自摸', '胡牌', '放槍')]
    check('2 號自摸（牌的來源就是自己）：胡牌畫面寫的字', words, ['自摸'])
    check('　計數：只有 2 號的 0xac 加一', pool_writes(a, m, record, (0xa4, 0xa8, 0xac)), {(2, '0xac'): 1})
    money = pool_writes(a, m, record, (0xa0,))
    dealer_pay = (TAI + 1 + 2 * 2) * PER_TAI + BASE
    check('　輸贏金額：三家各付，莊家（4 號、連莊 2）多付', money,
          {(1, '0xa0'): -pay, (2, '0xa0'): 2 * pay + dealer_pay, (3, '0xa0'): -pay, (4, '0xa0'): -dealer_pay})
    check('　四家相加為零', sum(money.values()), 0)

    L = V.Layout(a)
    L.record = record
    touched = {}
    for ins in a.instructions('_process_make'):
        field = V.pool_field(a, L, ins)
        if field in (0xa0, 0xa4, 0xa8, 0xac) and ins.mnemonic in ('inc', 'add'):
            touched[hex(ins.address)] = (ins.mnemonic, hex(field))
    check('改動四個計數的指令（位址: 指令, 欄位）', touched,
          {'0xe19f': ('inc', '0xac'), '0xe21b': ('inc', '0xa8'), '0xe231': ('inc', '0xa4'), '0xe611': ('add', '0xa0')})
    check('process_make 的起點', hex(sym(a, '_process_make')), '0xdfb8')
    draw = {hex(V.pool_field(a, L, ins)) for ins in a.instructions('_process_draw_game')
            if V.pool_field(a, L, ins) in (0xa0, 0xa4, 0xa8, 0xac)}
    check('流局（process_draw_game）不碰這四個計數', draw, set())
    draw_code = a.instructions('_process_draw_game')
    moved = [(ins.mnemonic, a.sym_for(op.mem.disp & MASK), hex(ins.address)) for ins in draw_code for op in ins.operands
             if absolute(op) and op.mem.disp & MASK in info_fields(a)]
    check('流局只把連莊數加一，不換莊（所以流局不會打完一將）', moved, [('inc', '_info+0xc', '0xfbdf')])

    section('附錄 B：更新圈風與莊家、顯示統計的條件（模擬執行整個 process_make）')
    cases = (
        ('北風圈 4 號莊，閒家（3 號）胡', 3, 1, (4, 4, 0), (1, 1, 0), True),
        ('北風圈 4 號莊、連莊 2，閒家（1 號）自摸', 1, 1, (4, 4, 2), (1, 1, 0), True),
        ('北風圈 4 號莊，莊家胡', 4, 2, (4, 4, 0), (4, 4, 1), False),
        ('北風圈 2 號莊，閒家胡', 3, 2, (4, 2, 1), (4, 3, 0), False),
        ('東風圈 4 號莊，閒家胡', 1, 4, (1, 4, 0), (2, 1, 0), False),
        ('南風圈 3 號莊，閒家自摸', 2, 2, (2, 3, 3), (2, 4, 0), False),
        ('東風圈 1 號莊，莊家自摸', 1, 1, (1, 1, 0), (1, 1, 1), False),
    )
    for label, winner, owner, state, expect, shown in cases:
        m = make(a, winner, owner, state)
        check('%s：之後的（圈風, 莊家, 連莊數）與是否顯示統計' % label,
              (final_state(a, m, state), '_show_result' in call_names(m)), (expect, shown))

    m = make(a, 3, 1, (4, 4, 0))
    names = call_names(m)
    V.trace(m)
    check('胡牌畫面與金額統計各等一次 Enter，都用同一句提示', strings_of(a, m, '_wait_a_key', 0), ['請按 <ENTER> 繼續......'] * 2)
    order = [n for n in names if n in ('_wait_a_key', '_wmvaddstr', '_show_result')]
    check('順序：Enter、金額統計、Enter、顯示統計', order, ['_wait_a_key', '_wmvaddstr', '_wait_a_key', '_show_result'])
    check('金額統計的標題', strings_of(a, m, '_wmvaddstr', 3), ['金 額 統 計'])
    tail = m.events[max(i for i, e in enumerate(m.events) if e[:2] == ('call', '_show_result')) + 1:]
    written = {a.sym_for(e[1]): e[2] for e in tail if e[0] == 'write'}
    check('顯示統計之後寫入的全域變數', written,
          {'_select_x': 19, '_select_y': 16, '_current_select': 1, '_max_select': 1, '_input_mode': 2, '_current_mode': 7})
    screen = Screen(a, {}).feed(tail)
    check('繼續提示：視窗、(列, 欄)、文字、屬性', screen.texts, [('_table_win', 16, 18, '[ ] <- 在此按鍵繼續', 0, False)])
    check('　提示的寬度（欄）', width('[ ] <- 在此按鍵繼續'), 19)
    check('　顯示統計時不送出確認', [n for n in call_names(m) if n in ('_write_msg', '_broadcast_msg')], [])
    host = make(a, 3, 1, (4, 4, 0), in_serv=1, my_sit=2)
    wait_hit = sym(a, '_wait_hit')
    check('　開桌者顯示統計時也不記下自己已確認', [addr - wait_hit for addr, _ in host.writes if 0 <= addr - wait_hit <= 4], [])

    m = make(a, 3, 2, (4, 2, 1))
    sent = [big5(a, args[1], 10) for args in m.called('_write_msg')]
    check('不顯示統計時，加入者直接送出確認（訊息代號）', sent, ['450'])
    host = make(a, 3, 2, (4, 2, 1), in_serv=1, my_sit=2)
    check('不顯示統計時，開桌者記下自己已確認（wait_hit 的第幾格, 值）',
          [(addr - wait_hit, value) for addr, value in host.writes if 0 <= addr - wait_hit <= 4], [(2, 1)])
    check('顯示統計的函式只有一個呼叫處', callers(a, '_show_result'), ['_process_make+0x871'])
    return clock


# ---------------------------------------------------------------- 歸零：opening

RESET_END = 0x1886               # opening 裡歸零那一段之後的第一道指令（design.md 附錄 B）


def part_opening(a, record, clock):
    section('附錄 B：歸零（模擬執行 opening 的開頭）')
    wind, dealer, cont = info_fields(a)
    for state, expect in (((1, 1, 0), True), ((1, 1, 1), False), ((2, 1, 0), False), ((1, 2, 0), False), ((4, 4, 3), False)):
        m = Machine2(a, '_opening', [], {wind: state[0], dealer: state[1], cont: state[2]}).run(stop=at(RESET_END))
        zeroed = pool_writes(a, m, record)
        timed = [a.sym_for(args[0]) for name, args in m.calls if name == clock]
        full = {(seat, hex(off)): 0 for seat in SEATS for off in (0xa0, 0xa4, 0xa8, 0xac)}
        check('（圈風, 莊家, 連莊數）= %s：%s' % (state, '四個座位的四個計數清為零，記下開始時間' if expect else '不歸零'),
              (zeroed, timed), (full, ['_game_start']) if expect else ({}, []))
    m = Machine2(a, '_opening', [], {wind: 1, dealer: 1, cont: 0}).run(stop=at(RESET_END))
    check('歸零之前先呼叫 new_game', call_names(m)[0], '_new_game')
    check('記下開始時間與記下胡牌時間用的是同一個函式', clock in call_names(m))

    section('附錄 B：每局開始不改輸入模式')
    mode = sym(a, '_input_mode')
    touching = [hex(ins.address) for ins in a.instructions('_opening')
                if any(op.type == X.X86_OP_MEM and op.mem.disp & MASK == mode for op in ins.operands)]
    check('opening 裡存取 input_mode 的指令', touching, [])
    writes = V.global_writes(a, '_init_playing_screen')
    check('init_playing_screen 設定的（input_mode, current_mode）', (writes.get('_input_mode'), writes.get('_current_mode')), (2, 3))


# ---------------------------------------------------------------- 按鍵：process_key

KEYS = {'TAB': 9, 'Enter': 0x0d, 'KEY_ENTER': 0x157, 'Space': 0x20, '上': 0x103, '下': 0x102, '左': 0x104, '右': 0x105,
        'A': 0x41, '3': 0x33, ',': 0x2c, 'q': 0x71, 'Backspace': 8, 'Delete': 0x7f, 'Esc': 0x1b, 'Ctrl-L': 0x0c}


def press(a, mode, key, current=7, playing=0, in_serv=0, my_sit=2):
    """模擬執行 process_key：讀到一個按鍵，之後沒有按鍵。"""
    reads = dict(window_reads(a))
    reads.update({sym(a, '_input_mode'): mode, sym(a, '_current_mode'): current, sym(a, '_help_mode'): 0,
                  sym(a, '_playing'): playing, sym(a, '_in_serv'): in_serv, sym(a, '_my_sit'): my_sit,
                  sym(a, '_current_select'): 1, sym(a, '_max_select'): 1})
    polled = []

    def on_call(name, args):
        if name == '_Check_for_data':
            polled.append(1)
            return 1 if len(polled) == 1 else 0
        return KEYS[key] if name == '_wgetch' else 0

    return Machine2(a, '_process_key', [], reads, on_call).run()


def callers_by_bytes(a, func, callee):
    """函式的機器碼裡呼叫某個函式的位址（以 E8 加相對位移尋找，不靠線性反組譯）。"""
    lo, hi = a.func_range(func)
    data, wanted, out = a.raw[a.off(lo):a.off(hi)], sym(a, callee), []
    i = data.find(b'\xe8')
    while 0 <= i <= len(data) - 5:
        if (lo + i + 5 + struct.unpack_from('<i', data, i + 1)[0]) & MASK == wanted:
            out.append(hex(lo + i))
        i = data.find(b'\xe8', i + 1)
    return out


def effects(a, m):
    """按鍵造成的結果：寫入的全域變數，以及讀鍵以外的呼叫。"""
    written = {}
    for addr, value in m.writes:
        written[a.sym_for(addr)] = value
    return written, [n for n in call_names(m) if n not in ('_Check_for_data', '_wgetch')]


def part_keys(a):
    section('附錄 B：對話模式的 TAB（模擬執行 process_key）')
    check('TAB 要回到的模式是 7、牌局不在進行中：切到模式 7', effects(a, press(a, 2, 'TAB', current=7)),
          ({'_input_mode': 7}, ['_return_cursor']))
    check('TAB 要回到的模式是打牌（3）、牌局不在進行中：沒有作用', effects(a, press(a, 2, 'TAB', current=3)), ({}, []))
    check('TAB 要回到的模式是打牌（3）、牌局進行中：切到打牌', effects(a, press(a, 2, 'TAB', current=3, playing=1)),
          ({'_input_mode': 3}, ['_return_cursor']))

    section('附錄 B：模式 7 的按鍵（模擬執行 process_key）')
    check('TAB：回到對話，TAB 要回到的模式仍是 7', effects(a, press(a, 7, 'TAB')),
          ({'_input_mode': 2, '_current_mode': 7}, ['_return_cursor']))
    confirm = {'_input_mode': 2, '_current_mode': 3, '_info+0x4': 1, '_info+0x8': 1, '_info+0xc': 0}
    drawing = ['_wmove', '_waddnstr', '_wmove', '_waddnstr', '_mywrefresh', '_wmove', '_waddnstr', '_mywrefresh', '_return_cursor']
    for key in ('Enter', 'KEY_ENTER', 'Space'):
        check('%s：確認（加入者送出訊息）' % key, effects(a, press(a, 7, key)), (confirm, ['_write_msg'] + drawing))
    m = press(a, 7, 'Enter')
    check('　送出的訊息代號', [big5(a, args[1], 10) for args in m.called('_write_msg')], ['450'])
    screen = Screen(a, {}).feed(m.events)
    blank = ' ' * 30
    check('　畫面：視窗 (16,16) 與 (17,16) 各寫 30 個空白，再在 (16,20) 寫字', screen.texts,
          [('_table_win', 16, 16, blank, 0, False), ('_table_win', 17, 16, blank, 0, False),
           ('_table_win', 16, 20, '開始新的牌局...', 0, False)])
    check('　「開始新的牌局...」的寬度（欄）', width('開始新的牌局...'), 15)
    host = press(a, 7, 'Enter', in_serv=1, my_sit=3)
    written, called = effects(a, host)
    wait_hit = sym(a, '_wait_hit')
    check('　開桌者確認：記下自己已確認（wait_hit 的第幾格, 值），不送訊息',
          ([(addr - wait_hit, value) for addr, value in host.writes if 0 <= addr - wait_hit <= 4], '_write_msg' in called),
          ([(3, 1)], False))
    for key in ('上', '下'):
        check('%s：選項只有一個，選到的仍是第 1 項' % key, effects(a, press(a, 7, key)),
              ({'_current_select': 1}, ['_return_cursor']))
    for key in ('左', '右', 'A', '3', ',', 'q', 'Backspace', 'Delete', 'Esc'):
        check('%s：沒有作用' % key, effects(a, press(a, 7, key)), ({}, []))
    check('Ctrl-L：在模式 7 也沒有作用（原版要先按 TAB 回到對話模式才能重繪）', effects(a, press(a, 7, 'Ctrl-L')), ({}, []))
    check('　對話模式（統計畫面剛出現時）按 Ctrl-L：重繪', effects(a, press(a, 2, 'Ctrl-L', current=7)),
          ({}, ['_redraw_screen']))
    check('　process_key 裡呼叫 redraw_screen 的地方', [c for c in callers_by_bytes(a, '_process_key', '_redraw_screen')],
          ['0x4ff0'])


def part_cursor(a, origin):
    section('附錄 B：游標（模擬執行 return_cursor）')
    reads = dict(window_reads(a))
    inputwin = WINDOW + 0x800
    reads.update({sym(a, '_inputwin'): inputwin, sym(a, '_help_mode'): 0, sym(a, '_select_x'): 19, sym(a, '_select_y'): 16,
                  sym(a, '_current_select'): 1})
    mode = sym(a, '_input_mode')
    m = Machine2(a, '_return_cursor', [], {**reads, mode: 7}).run()
    moves = [(window_name(a, args[0]), args[1], args[2]) for args in m.called('_wmove')]
    check('模式 7：游標移到（視窗, 列, 欄）', moves, [('_table_win', 16, 19)])
    check('　換成畫面座標', (16 + origin[0], 19 + origin[1]), (16, 21))
    m = Machine2(a, '_return_cursor', [], {**reads, mode: 2}).run()
    check('對話模式：游標在輸入欄的視窗', [args[0] == inputwin for args in m.called('_wmove')][-1:], [True])


# ---------------------------------------------------------------- 附錄 B 的每一個位址

def find_bytes(a, func, pattern):
    """函式的機器碼裡，某串位元組出現在哪些位址（不靠線性反組譯，夾著跳躍表的函式也能用）。"""
    lo, hi = a.func_range(func)
    data, out = a.raw[a.off(lo):a.off(hi)], []
    i = data.find(pattern)
    while i >= 0:
        out.append(lo + i)
        i = data.find(pattern, i + 1)
    return out


def target(ins):
    return ins.operands[0].imm & MASK if ins.operands and ins.operands[0].type == X.X86_OP_IMM else None


def writes_to(ins, address):
    return ins.mnemonic == 'mov' and absolute(ins.operands[0]) and ins.operands[0].mem.disp & MASK == address


def mode7_span(view, text='開始新的牌局...'):
    """模式 7 的按鍵處理：從「模式是不是 7」的比較，到寫出「開始新的牌局...」之後的第三個呼叫。"""
    ref = view.refs(view.string_vma(text))[0]
    code = view.disasm(view.function_start(ref), ref + 0x40)
    begin = max(i for i, ins in enumerate(code) if ins.address < ref and ins.mnemonic == 'cmp'
                and ins.operands[1].type == X.X86_OP_IMM and ins.operands[1].imm == 7)
    after = [i for i, ins in enumerate(code) if ins.address > ref and is_call(ins)]
    return code[begin:after[2] + 1]


def part_addresses(a, record):
    section('附錄 B：表中每一列的位址（0.95p4）')
    p4 = P4View(a)
    names = ('_opening', '_show_result', '_return_cursor', '_process_make', '_process_draw_game', '_check_make')
    check('用到的函式的起點', {name[1:]: hex(sym(a, name)) for name in names},
          {'opening': '0x1800', 'show_result': '0x642c', 'return_cursor': '0x83bc', 'process_make': '0xdfb8',
           'process_draw_game': '0xfb8c', 'check_make': '0x1074c'})
    wind, dealer, cont = info_fields(a)
    mode, current, playing = sym(a, '_input_mode'), sym(a, '_current_mode'), sym(a, '_playing')
    L = V.Layout(a)
    L.record = record

    code = a.instructions('_process_make')
    index = {ins.address: i for i, ins in enumerate(code)}
    calls = [i for i, ins in enumerate(code) if is_call(ins)]
    first = calls[0]
    check('記下胡牌時間（兩個參數與呼叫）', (hex(code[first - 2].address), hex(code[first].address)), ('0xdfd6', '0xdfdd'))

    owner = sym(a, '_current_card') + 4
    compare = next(ins for ins in code if ins.mnemonic == 'cmp' and touches(ins, owner))
    fields = {V.pool_field(a, L, ins): ins for ins in code if ins.mnemonic in ('inc', 'add')
              and V.pool_field(a, L, ins) in (0xa0, 0xa4, 0xa8, 0xac)}
    check('自摸次數（從比較「牌的來源是不是胡牌者」到加一）', (hex(compare.address), hex(fields[0xac].address)),
          ('0xe17e', '0xe19f'))
    check('胡牌、放槍次數', (hex(fields[0xa8].address), hex(fields[0xa4].address)), ('0xe21b', '0xe231'))
    back = next(ins for ins in code[index[fields[0xa0].address]:]
                if ins.mnemonic.startswith('j') and ins.mnemonic != 'jmp' and target(ins) < ins.address)
    check('輸贏金額（四個座位的迴圈）', (hex(target(back)), hex(back.address)), ('0xe604', '0xe61c'))

    reset = next(i for i, ins in enumerate(code) if writes_to(ins, cont) and ins.operands[1].type == X.X86_OP_IMM)
    before = max(i for i in calls if i < reset)
    bump = next(ins for ins in code[reset:] if ins.mnemonic == 'inc' and touches(ins, cont))
    check('更新圈風與莊家', (hex(code[before + 1].address), hex(bump.address)), ('0xe78b', '0xe7e0'))
    waits = pushes_of(code, p4.string_vma('請按 <ENTER> 繼續......'))
    check('金額統計的 Enter（參數與呼叫）', (hex(code[waits[-1]].address), hex(code[waits[-1] + 1].address)),
          ('0xe7e6', '0xe7eb'))
    show = next(i for i in calls if target(code[i]) == sym(a, '_show_result'))
    cond = next(i for i in range(waits[-1], show) if code[i].mnemonic == 'cmp' and touches(code[i], cont))
    check('顯示條件', (hex(code[cond].address), hex(code[show - 1].address)), ('0xe806', '0xe827'))
    check('　三個比較（變數, 值）',
          [(a.sym_for(ins.operands[0].mem.disp & MASK), ins.operands[1].imm) for ins in code[cond:show] if ins.mnemonic == 'cmp'],
          [('_info+0xc', 0), ('_info+0x4', 1), ('_info+0x8', 1)])
    check('顯示統計的呼叫', hex(code[show].address), '0xe829')
    prompt = pushes_of(code, p4.string_vma('[ ] <- 在此按鍵繼續'))[0]
    check('繼續提示（從設定游標位置到寫出提示）',
          (hex(code[show + 1].address), hex(code[next(i for i in calls if i > prompt)].address)), ('0xe82e', '0xe87a'))
    check('出現時的模式', [hex(ins.address) for ins in code[show:] if writes_to(ins, mode) or writes_to(ins, current)],
          ['0xe88d', '0xe897'])
    cursor_vars = [sym(a, n) for n in ('_select_x', '_select_y', '_current_select', '_max_select')]
    check('設定游標位置的四個變數（select_x、select_y、current_select、max_select）',
          [hex(ins.address) for ins in code[show:] if any(writes_to(ins, v) for v in cursor_vars)],
          ['0xe82e', '0xe838', '0xe842', '0xe84c'])
    check('不顯示時（三個比較不成立時跳到的位址，到送出確認的呼叫）',
          (hex(target(code[show - 1])), hex(code[calls[-1]].address)), ('0xe8a8', '0xe8cb'))

    code = a.instructions('_show_result')
    begin = next(i for i, ins in enumerate(code) if touches(ins, sym(a, '_game_over')))
    end = next(i for i in range(begin, len(code)) if code[i].mnemonic == 'push')
    check('時間的算法', (hex(code[begin].address), hex(code[end - 1].address)), ('0x6435', '0x6464'))

    code = p4.disasm(sym(a, '_opening'), RESET_END + 0x10)
    first = next(i for i, ins in enumerate(code) if ins.mnemonic == 'cmp' and absolute(ins.operands[0]))
    after = target(code[first + 1])
    check('歸零（第一個條件、區塊的最後一道指令、區塊之後）',
          (hex(code[first].address), hex([ins for ins in code if ins.address < after][-1].address), hex(after)),
          ('0x1815', '0x1883', hex(RESET_END)))
    clock = max(i for i, ins in enumerate(code) if is_call(ins) and ins.address < after)
    check('　其中記下開始時間（兩個參數與呼叫）', (hex(code[clock - 2].address), hex(code[clock].address)), ('0x1877', '0x187e'))

    copy = find_bytes(a, '_process_key', b'\xa3' + struct.pack('<I', mode))                  # mov [input_mode], eax
    test = [x for x in find_bytes(a, '_process_key', b'\x83\x3d' + struct.pack('<I', playing) + b'\0') if x < copy[0]]
    check('對話模式的 TAB（「牌局是否進行中」的比較、把要回到的模式寫進輸入模式的指令）',
          (hex(test[-1]), [hex(c) for c in copy]), ('0x4cd8', ['0x4cf3']))

    code = mode7_span(p4)
    first = next(i for i, ins in enumerate(code) if writes_to(ins, mode))
    check('模式 7 的按鍵分支', (hex(code[0].address), hex([ins for ins in code[:first] if ins.mnemonic != 'nop'][-1].address)),
          ('0x511c', '0x5164'))
    space = next(i for i, ins in enumerate(code) if ins.mnemonic == 'cmp' and ins.operands[1].type == X.X86_OP_IMM
                 and ins.operands[1].imm == 0x20)
    check('確認（Space 跳到的位址，到最後的移回游標）', (hex(target(code[space + 1])), hex(code[-1].address)),
          ('0x51cc', '0x52c8'))
    check('「開始新的牌局...」唯一的引用處', [hex(r) for r in p4.refs(p4.string_vma('開始新的牌局...'))], ['0x52aa'])
    tab = next(i for i, ins in enumerate(code) if ins.mnemonic == 'cmp' and ins.operands[1].type == X.X86_OP_IMM
               and ins.operands[1].imm == 9)
    check('模式 7 按 TAB 跳到的位址（回到對話）', hex(target(code[tab + 1])), '0x516c')
    check('確認時把圈風、莊家、連莊數再設成 1、1、0 的三道指令',
          [hex(ins.address) for ins in code if any(writes_to(ins, f) for f in (wind, dealer, cont))],
          ['0x51e0', '0x51ea', '0x51f4'])

    base_off, (lo, hi) = a.off(a.text_vma), a.func_range('_process_msg')
    left = [r for off in find_strings(a.raw, '%s 離開此桌')
            for r in push_refs(a.raw, base_off, a.text_vma, off - base_off + a.text_vma) if lo <= r < hi]
    seven = find_bytes(a, '_process_msg', b'\x83\x3d' + struct.pack('<I', mode) + b'\x07')          # cmp [input_mode], 7
    two = find_bytes(a, '_process_msg', b'\xc7\x05' + struct.pack('<II', mode, 2))                  # mov [input_mode], 2
    stop = find_bytes(a, '_process_msg', b'\xc7\x05' + struct.pack('<II', playing, 0))               # mov [playing], 0
    after_left = [x for x in seven if x > left[0]][0]
    check('有人離開（design.md 附錄 D）：引用「%s 離開此桌」、結束牌局、比較輸入模式是不是 7、不是才設回對話',
          (hex(left[0]), hex([x for x in stop if x > left[0]][0]), hex(after_left), hex([x for x in two if x > after_left][0])),
          ('0xc16e', '0xc1a9', '0xc1b3', '0xc1bc'))

    lo, hi = a.func_range('_return_cursor')
    jump = next(ins for ins in p4.disasm(lo, hi) if ins.mnemonic == 'jmp' and ins.operands[0].type == X.X86_OP_MEM)
    table = jump.operands[0].mem.disp & MASK
    entries = [struct.unpack_from('<I', a.raw, a.off(table) + 4 * i)[0] for i in range(7)]
    check('return_cursor 依輸入模式 1–7 跳到的位址（跳躍表在 %#x）' % table, [hex(e) for e in entries],
          ['0x8468', '0x8468', '0x84c4', '0x84a8', '0x84d4', '0x84f4', '0x8514'])
    branch = until(p4, entries[6], lambda ins: is_call(ins) and target(ins) == sym(a, '_mywrefresh'))
    check('模式 7 的游標', (hex(branch[0].address), hex(branch[-1].address)), ('0x8514', '0x8538'))

    code = a.instructions('_init_playing_screen')
    check('進入打牌畫面時設定模式的兩道指令',
          [hex(ins.address) for ins in code if writes_to(ins, mode) or writes_to(ins, current)], ['0x6b34', '0x6b3e'])


# ---------------------------------------------------------------- 搶槓、七搶一、八仙過海的「牌的來源」

def locate(a, address):
    """位址落在哪個函式裡：'名稱+位移'。"""
    best = max((start, name) for start, name in a.text_syms
               if start <= address and name.startswith('_') and not name.startswith('__'))
    return '%s+%#x' % (best[1], address - best[0])


def writers(a, address):
    """程式段裡寫入某個全域變數的指令（mov [位址], 暫存器或常數），以機器碼的樣式尋找。"""
    packed = struct.pack('<I', address)
    patterns = [b'\xa3' + packed, b'\xc7\x05' + packed]
    patterns += [bytes([0x89, modrm]) + packed for modrm in (0x05, 0x0d, 0x15, 0x1d, 0x2d, 0x35, 0x3d)]
    lo = a.off(a.text_vma)
    hi = a.off(max(start for start, name in a.text_syms if name.startswith('_') and not name.startswith('__')))
    found = set()
    for pattern in patterns:
        i = a.raw.find(pattern, lo, hi)
        while i >= 0:
            found.add(i - lo + a.text_vma)
            i = a.raw.find(pattern, i + 1, hi)
    return [locate(a, address) for address in sorted(found)]


FLOWER_7, FLOWER_8 = 44, 48      # 台型編號：check_tai44 是七搶一，check_tai48 是八仙過海


def part_special(a, record):
    section('搶槓、七搶一、八仙過海：進入 process_make 時「牌的來源」是誰（tasks.md 1.3）')
    pool, owner, comb = sym(a, '_pool'), sym(a, '_current_card') + 4, sym(a, '_card_comb')
    check('寫入「牌的來源」的指令（出牌、收到訊息四處、七搶一、摸牌）', writers(a, owner),
          ['_user_throw_card+0x3b', '_process_msg+0x925', '_process_msg+0x170a', '_process_msg+0x17df',
           '_process_msg+0x199d', '_process_make+0x143', '_generate_one_card+0x1f'])

    def kang(source):
        """2 號碰過 9 號牌、手上沒有這張牌時，check_kang(2, 9) 的回傳值。"""
        seat = pool + record * 2
        reads = {owner: source, seat + 0x20: 5, seat + 0x38: 1, seat + 0x39: 2, seat + 0x3a: 9}
        return Machine2(a, '_check_kang', [2, 9], reads).run().reg['eax']

    check('搶槓：加槓只在「牌的來源」是自己時成立（check_kang：來源是自己, 來源是別人）', (kang(2), kang(3)), (1, 0))
    compare = [hex(ins.address) for ins in a.instructions('_check_kang') if touches(ins, owner)]
    check('　check_kang 比較「牌的來源」與自己的位置', compare, ['0xcb44'])
    check('　詢問搶槓的 check_rob_kang 記下 rob_kang，沒有改「牌的來源」（寫入 rob_kang 的指令）',
          writers(a, sym(a, '_rob_kang')),
          ['_process_msg+0x1b4a', '_check_rob_kang+0x138', '_compare_check+0x9b', '_check_tai8+0x26'])
    check('　check_rob_kang 的範圍', tuple(hex(v) for v in a.func_range('_check_rob_kang')), ('0xccb0', '0xce4c'))

    def win(tai, holder, source):
        """2 號胡牌、進入時牌的來源是 source；最高台數的組合帶有第 tai 號台型；holder 號另外持有一張花。"""
        extra = {comb + 0xd0 + 4 * tai: 1}
        if holder:
            extra[pool + record * holder + 0x75 + 7] = 1
        m = make(a, 2, source, (2, 3, 0), extra=extra)
        words = [w for w in strings_of(a, m, '_wprintw', 1) if w in ('自摸', '胡牌', '放槍')]
        rewritten = [value for addr, value in m.writes if addr == owner]
        shown = [args[0] for args in m.called('_show_newcard') if args[1] == 3]     # 第二個參數 3：亮出那一家新拿的牌
        money = {seat: value for (seat, _), value in pool_writes(a, m, record, (0xa0,)).items() if value}
        return rewritten, shown, words, pool_writes(a, m, record, (0xa4, 0xa8, 0xac)), sorted(money)

    for source, label in ((2, '自己摸牌時成立'), (1, '別人出牌時成立')):
        check('七搶一（4 號持有那一張花，%s）：來源改成 4 號並亮出他的牌；胡牌、放槍；金額有變動的座位' % label,
              win(FLOWER_7, 4, source), ([4], [4], ['胡牌', '放槍'], {(2, '0xa8'): 1, (4, '0xa4'): 1}, [2, 4]))
    code = a.instructions('_process_make')
    flag = next(ins for ins in code if ins.mnemonic == 'cmp' and ins.operands[0].type == X.X86_OP_MEM
                and ins.operands[0].mem.disp & MASK == comb + 0xd0 + 4 * FLOWER_7)
    skip = target(next(ins for ins in code if ins.address > flag.address))        # 沒有七搶一時跳過這一段
    last = [ins for ins in code if ins.address < skip][-1]
    check('　process_make 裡這一段的範圍（從檢查七搶一的台型到四個座位的迴圈結束）',
          (hex(flag.address), hex(last.address)), ('0xe0c8', '0xe11a'))
    check('八仙過海（自己摸牌時成立）：來源不變；自摸；三家都付',
          win(FLOWER_8, 0, 2), ([], [], ['自摸'], {(2, '0xac'): 1}, [1, 2, 3, 4]))
    check('八仙過海若在別人（1 號）出牌時成立：原版沒有另外處理，算胡牌，出牌者放槍',
          win(FLOWER_8, 0, 1), ([], [], ['胡牌', '放槍'], {(2, '0xa8'): 1, (1, '0xa4'): 1}, [1, 2]))

    flower_7, flower_8 = sym(a, '_flower_7'), sym(a, '_flower_8')

    def flags(holding):
        """check_make(2, …) 設定的（flower_7, flower_8）；holding 是 {座位: 持有的花牌編號}。
        讓 2 號處於過水中，跳過一般胡牌型的檢查，只看花牌那一段。"""
        reads = {pool + record * 2 + 0x84: 1}
        for seat, flowers in holding.items():
            for k in flowers:
                reads[pool + record * seat + 0x75 + k] = 1
        m = Machine2(a, '_check_make', [2, 9, 0], reads).run(stop=at(0x10ae8))
        written = dict(m.writes)
        return written.get(flower_7), written.get(flower_8)

    check('check_make：2 號持有 8 張花 →（flower_7, flower_8）', flags({2: range(8)}), (0, 1))
    check('check_make：2 號持有 7 張、3 號持有另一張', flags({2: range(7), 3: [7]}), (1, 0))
    check('check_make：2 號持有 7 張、第 8 張還沒有人摸到', flags({2: range(7)}), (0, 0))
    check('check_make：2 號 6 張、3 號 2 張', flags({2: range(6), 3: [6, 7]}), (0, 0))
    check('只有 check_make 會設定這兩個旗標（寫入 flower_7、flower_8 的指令）',
          (writers(a, flower_7), writers(a, flower_8)),
          (['_check_make+0x2de', '_check_make+0x381'], ['_check_make+0x2e8', '_check_make+0x33a']))
    base = sym(a, '_check_make')
    check('　花牌這一段的範圍（清除旗標到設定 flower_7）', (hex(base + 0x2de), hex(base + 0x381)), ('0x10a2a', '0x10acd'))


def part_restart(a):
    section('重新開賽：哪些地方把圈風、莊家、連莊數設回 1、1、0')
    p4 = P4View(a)
    wind = info_fields(a)[0]
    reset = [('_info+0x4', 1), ('_info+0x8', 1), ('_info+0xc', 0)]
    sites = {}
    for where in writers(a, wind):
        name, _, offset = where.partition('+')
        address = sym(a, name) + int(offset, 16)
        code = p4.disasm(address, address + 0x60)
        values = [(a.sym_for(ins.operands[0].mem.disp & MASK), ins.operands[1].imm) for ins in code[:3]
                  if ins.mnemonic == 'mov' and absolute(ins.operands[0]) and ins.operands[1].type == X.X86_OP_IMM]
        sites[where] = ('三個都設' if values == reset else '只改圈風',
                        next((a.sym_for(target(ins)) for ins in code if is_call(ins) and target(ins)), None))
    check('寫入圈風的每個地方：做了什麼、之後第一個呼叫', sites, RESTART_SITES)
    check('　其中接著呼叫 opening（開始新的一局）的兩處位址',
          [hex(sym(a, w.partition('+')[0]) + int(w.partition('+')[2], 16)) for w, (_, call) in sites.items() if call == '_opening'],
          ['0x9dee', '0xc286'])


RESTART_SITES = {
    '_init_variable+0x120': ('三個都設', None),                    # 程式啟動
    '_process_key+0x1a04': ('三個都設', '_write_msg'),             # 四圈統計畫面按鍵確認
    '_process_new_client+0x255': ('三個都設', '_generate_sit'),    # 開桌者：有人加入牌桌
    '_command_parser+0x3ce': ('三個都設', '_opening'),             # 開桌者：開始牌局
    '_process_msg+0x1596': ('三個都設', '_opening'),               # 加入者：收到開始牌局的通知
    '_process_make+0x81a': ('只改圈風', '_wait_a_key'),            # 胡牌後圈風超過 4 回到 1
}


# ---------------------------------------------------------------- 字串的引用與原始位元組

def find_strings(raw, text):
    pattern, out = text.encode('cp950') + b'\0', []
    i = raw.find(pattern)
    while i >= 0:
        out.append(i)
        i = raw.find(pattern, i + 1)
    return out


BOX_CODES = {                    # 框線字元在執行檔裡的兩個位元組
    '─': 'A277', '│': 'A278', '┌': 'A27A', '┐': 'A27B', '└': 'A27C', '┘': 'A27D',
    '├': 'A275', '┤': 'A274', '┼': 'A271', '┴': 'A272',
    '═': 'F9F9', '╞': 'F9E9', '╤': 'F9E7', '╡': 'F9EB',
}


def raw_string(a, pointer):
    start = a.off(pointer)
    return a.raw[start:a.raw.find(b'\0', start)]


def part_strings(a, p5, record):
    section('字串只在一個地方用到（0.95p4）')
    base_vma = a.text_vma
    base_off = a.off(base_vma)
    for text, owner in (('開始新的牌局...', '_process_key'), ('[ ] <- 在此按鍵繼續', '_process_make'),
                        ('以下是這四圈的統計資料,所花時間為 ', '_show_result')):
        found = find_strings(a.raw, text)
        refs = [r for off in found for r in push_refs(a.raw, base_off, base_vma, off - base_off + base_vma)]
        lo, hi = a.func_range(owner)
        check('「%s」：出現次數、被引用次數、引用處在 %s 裡' % (text.strip(), owner[1:]),
              (len(found), len(refs), [lo <= r < hi for r in refs]), (1, 1, [True]))

    section('show_result 用到的每個字串的原始位元組（0.95p5 有一模一樣的一串）')
    reads, _ = stats_reads(a, record)
    m = Machine2(a, '_show_result', [], reads).run()
    where = {'_wmvaddstr': 3, '_waddnstr': 1, '_mvwprintw': 3, '_wprintw': 1}
    pointers = []
    for event in m.events:
        if event[0] == 'call' and event[1] in where:
            pointer = event[2][where[event[1]]]
            if a.in_file(pointer) and pointer not in pointers:
                pointers.append(pointer)
    check('執行檔裡的字串共幾個（標題、時間格式、6 種框線、欄位名稱、4 個座位、2 個數字格式）', len(pointers), 15)
    codes = {}
    for pointer in pointers:
        data = raw_string(a, pointer)
        text = data.decode('cp950')
        check('%#x「%s」%d 位元組' % (pointer, text if len(text) < 30 else text[:12] + '…', len(data)),
              p5.raw.count(data + b'\0') >= 1)
        i = 0
        while i < len(data):
            if data[i] < 0x80:
                i += 1
                continue
            ch = data[i:i + 2].decode('cp950')
            if ch in BOX_CODES:
                codes.setdefault(ch, set()).add(data[i:i + 2].hex().upper())
            i += 2
    check('各個框線字元的兩個位元組', {ch: sorted(found) for ch, found in codes.items()},
          {ch: [code] for ch, code in BOX_CODES.items()})
    check('雙線的四個字元用的是 F9 開頭的代碼，其餘是 A2 開頭',
          sorted(ch for ch, found in codes.items() if all(code.startswith('F9') for code in found)), sorted('═╞╤╡'))

    def decodes(codec, code):
        try:
            return bytes.fromhex(code).decode(codec)
        except UnicodeDecodeError:
            return None

    check('這四個代碼不在基本的 Big5 字集裡（Python 的 big5 解不出來，cp950 可以）',
          [(decodes('big5', BOX_CODES[ch]), decodes('cp950', BOX_CODES[ch])) for ch in '═╞╤╡'],
          [(None, ch) for ch in '═╞╤╡'])


# ---------------------------------------------------------------- 0.95p5：沒有符號表的 ELF

class Elf:
    def __init__(self, path):
        self.raw = raw = open(path, 'rb').read()
        assert raw[:4] == b'\x7fELF' and raw[4] == 1, '不是 32 位元的 ELF'
        phoff, = struct.unpack_from('<I', raw, 0x1c)
        phentsize, phnum = struct.unpack_from('<HH', raw, 0x2a)
        self.segments = []
        for i in range(phnum):
            kind, offset, vaddr, _, filesz = struct.unpack_from('<5I', raw, phoff + i * phentsize)
            if kind == 1:
                self.segments.append((vaddr, offset, filesz))
        self.md = Cs(CS_ARCH_X86, CS_MODE_32)
        self.md.detail = True
        self.lowest = min(s[0] for s in self.segments)       # 常數落在這個範圍裡就當成位址
        self.highest = self.lowest + 0x1000000

    def off(self, vma):
        for vaddr, offset, size in self.segments:
            if vaddr <= vma < vaddr + size:
                return offset + vma - vaddr
        return None

    def vma(self, off):
        for vaddr, offset, size in self.segments:
            if offset <= off < offset + size:
                return vaddr + off - offset
        return None

    def in_file(self, vma):
        return self.off(vma) is not None

    def text(self, vma, limit=120):
        start = self.off(vma)
        end = self.raw.find(b'\0', start, start + limit)
        return self.raw[start:end if end >= 0 else start + limit].decode('cp950', 'replace')

    def string_vma(self, text):
        found = find_strings(self.raw, text)
        return self.vma(found[0]) if len(found) == 1 else None

    def refs(self, vma):
        base = self.segments[0]
        return push_refs(self.raw, base[1], base[0], vma)

    def function_start(self, vma):
        return self.vma(self.raw.rfind(b'\x55\x89\xe5', 0, self.off(vma)))

    def disasm(self, lo, hi):
        return list(self.md.disasm(self.raw[self.off(lo):self.off(hi)], lo))


class P4View:
    """讓 0.95p4 與 Elf 有同樣的介面。"""

    def __init__(self, a):
        self.a, self.raw = a, a.raw
        self.lowest, self.highest = a.text_vma, 0x100000
        self.in_file, self.off = a.in_file, a.off

    def text(self, vma, limit=120):
        return big5(self.a, vma, limit)

    def string_vma(self, text):
        found = find_strings(self.raw, text)
        base = self.a.text_vma
        return found[0] - self.a.off(base) + base if len(found) == 1 else None

    def refs(self, vma):
        return push_refs(self.raw, self.a.off(self.a.text_vma), self.a.text_vma, vma)

    def function_start(self, vma):
        return self.a.text_vma + self.raw.rfind(b'\x55\x89\xe5', 0, self.a.off(vma)) - self.a.off(self.a.text_vma)

    def disasm(self, lo, hi):
        return list(self.a.md.disasm(self.raw[self.off(lo):self.off(hi)], lo))


def is_text(view, value):
    """這個常數是不是指向一個看得懂的字串。"""
    if value < 0x1000 or not view.in_file(value):
        return False
    start = view.off(value)
    end = view.raw.find(b'\0', start, start + 120)
    data = view.raw[start:end] if end > start else b''
    if not data:
        return False
    try:
        text = data.decode('cp950')
    except UnicodeDecodeError:
        return False
    return all(ch.isprintable() for ch in text)


def absolute(op):
    return op.type == X.X86_OP_MEM and not op.mem.base and not op.mem.index


def signature(view, code):
    """一段程式不受位址影響的特徵，依位址排列：
      ('call', 目標, 之前壓進堆疊的東西)
      ('mov' 或 'cmp', 全域變數, 常數)        以常數寫入或比較全域變數
      ('inc' 或 'dec', 全域變數)              全域變數加一減一（先讀進暫存器、加一、再寫回去也算）
      ('sub', 全域變數, 全域變數)             兩個全域變數相減
      ('寫入', 全域變數)                      把暫存器的值寫進全域變數
      ('cmp 暫存器', 常數)                    暫存器與常數比較
    壓進堆疊的常數若指向字串就換成字串；全域變數與呼叫目標留著位址，交給 match 對應。"""
    out, pushed, loaded, bumped = [], [], {}, {}
    for ins in code:
        ops, m = ins.operands, ins.mnemonic
        reg = [ins.reg_name(op.reg) if op.type == X.X86_OP_REG else None for op in ops] + [None, None]
        imm = [op.type == X.X86_OP_IMM for op in ops] + [False, False]
        if m == 'push':
            op = ops[0]
            if imm[0]:
                value = op.imm & MASK
                if is_text(view, value):
                    pushed.append(('字串', view.text(value)))
                elif view.lowest <= value < view.highest:
                    pushed.append(('位址', value))
                else:
                    pushed.append(('常數', signed(value)))
            elif absolute(op):
                pushed.append(('變數', op.mem.disp & MASK))
            else:
                pushed.append(('其他',))
        elif m == 'call':
            out.append(('call', ops[0].imm & MASK if imm[0] else None, tuple(pushed)))
            pushed, loaded, bumped = [], {}, {}
        elif len(ops) == 2 and m == 'mov' and reg[0] and absolute(ops[1]):
            loaded[reg[0]] = ops[1].mem.disp & MASK
            bumped.pop(reg[0], None)
        elif m == 'inc' and reg[0]:
            if reg[0] in loaded:
                bumped[reg[0]] = loaded[reg[0]]
        elif len(ops) == 2 and m == 'mov' and absolute(ops[0]) and reg[1]:
            if bumped.get(reg[1]) == ops[0].mem.disp & MASK:
                out.append(('inc', ops[0].mem.disp & MASK))
            else:
                out.append(('寫入', ops[0].mem.disp & MASK))
        elif len(ops) == 2 and m == 'sub' and reg[0] and absolute(ops[1]):
            out.append(('sub', loaded.get(reg[0]), ops[1].mem.disp & MASK))
        elif len(ops) == 2 and m in ('mov', 'cmp') and absolute(ops[0]) and imm[1]:
            out.append((m, ops[0].mem.disp & MASK, signed(ops[1].imm & MASK)))
        elif m in ('inc', 'dec') and absolute(ops[0]):
            out.append((m, ops[0].mem.disp & MASK))
        elif len(ops) == 2 and m == 'cmp' and reg[0] and imm[1]:
            out.append(('cmp 暫存器', signed(ops[1].imm & MASK)))
    return out


class Mapping:
    """0.95p4 的位址 ↔ 0.95p5 的位址，必須一對一。"""

    def __init__(self):
        self.forward, self.backward, self.conflicts = {}, {}, []
        self.extra_null = set()          # 0.95p5 呼叫時多帶一個 0 的函式（0.95p4 的位址）

    def same(self, left, right):
        if left is None or right is None:
            return left is right
        if self.forward.setdefault(left, right) != right or self.backward.setdefault(right, left) != left:
            self.conflicts.append((hex(left), hex(right)))
            return False
        return True


def same_push(mapping, p, q):
    if '其他' in (p[0], q[0]):               # 一邊把視窗先放進暫存器再壓進堆疊，另一邊直接壓變數
        return {p[0], q[0]} <= {'其他', '變數'}
    if p[0] != q[0]:
        return False
    return mapping.same(p[1], q[1]) if p[0] in ('位址', '變數') else p == q


def match(mapping, left, right):
    """逐項比對兩段特徵；回傳第一個不同的地方（沒有就是 None）。"""
    if len(left) != len(right):
        return '項數不同：%d 與 %d' % (len(left), len(right))
    for index, (x, y) in enumerate(zip(left, right)):
        ok = x[0] == y[0] and len(x) == len(y)
        if ok and x[0] == 'call':
            px, py = x[2], y[2]
            if len(py) == len(px) + 1 and py[0] == ('常數', 0):
                py = py[1:]
                mapping.extra_null.add(x[1])
            ok = len(px) == len(py) and mapping.same(x[1], y[1]) and all(same_push(mapping, p, q) for p, q in zip(px, py))
        elif ok and x[0] in ('mov', 'cmp'):
            ok = x[2] == y[2] and mapping.same(x[1], y[1])
        elif ok and x[0] in ('inc', 'dec', '寫入'):
            ok = mapping.same(x[1], y[1])
        elif ok and x[0] == 'sub':
            ok = mapping.same(x[1], y[1]) and mapping.same(x[2], y[2])
        elif ok:
            ok = x == y
        if not ok:
            return '第 %d 項不同：%r 與 %r' % (index, x, y)
    return None


def until(view, start, stop, limit=0x3000):
    """從 start 解到第一個符合 stop 的指令為止（含）。"""
    code = []
    for ins in view.disasm(start, start + limit):
        code.append(ins)
        if stop(ins):
            break
    return code


def pushes_of(code, vma):
    return [i for i, ins in enumerate(code) if ins.mnemonic == 'push' and ins.operands[0].type == X.X86_OP_IMM
            and ins.operands[0].imm & MASK == vma]


def span(code):
    return hex(code[0].address), hex(code[-1].address)


def is_call(ins):
    return ins.mnemonic == 'call'


def touches(ins, address):
    return any(absolute(op) and op.mem.disp & MASK == address for op in ins.operands)


def zeroed(code):
    """迴圈裡被清為零的位址（不含隨座位變動的那一項）：位移加上內容是常數的暫存器。"""
    constant, out = {}, []
    for ins in code:
        ops = ins.operands
        if ins.mnemonic != 'mov' or len(ops) != 2 or ops[1].type != X.X86_OP_IMM:
            continue
        if ops[0].type == X.X86_OP_REG:
            constant[ins.reg_name(ops[0].reg)] = ops[1].imm & MASK
        elif ops[0].type == X.X86_OP_MEM and ops[1].imm == 0 and (ops[0].mem.base or ops[0].mem.index):
            mem = ops[0].mem
            regs = [ins.reg_name(r) for r in (mem.base, mem.index) if r]
            out.append((mem.disp + sum(constant.get(r, 0) for r in regs)) & MASK)
    return out


def scaling(code):
    """算「座位 × 每筆資料大小」的那幾道指令。"""
    return [(ins.mnemonic, ins.op_str) for ins in code if ins.mnemonic in ('lea', 'shl')]


P5_SHOW = ('0x804f944', '0x804fed4')         # 0.95p5 的對應位置（design.md 附錄 B）
P5_CONDITION = ('0x80583ba', '0x80583e1', '0x8058459')
P5_RESET = ('0x8049995', '0x80499f9', '0x80499fe')
P5_KEYS = ('0x804e650', '0x804e800')
P5_TAIL = ('0x80582cc', '0x8058490')


def part_p5(a, p5, record):
    p4 = P4View(a)
    mapping = Mapping()
    title = '以下是這四圈的統計資料,所花時間為 '
    prompt = '[ ] <- 在此按鍵繼續'
    row = '%s家：%8ld %c %6ld =%8ld'
    again = '開始新的牌局...'
    views = (('0.95p4', p4), ('0.95p5', p5))
    wind, dealer, cont = info_fields(a)
    ret = lambda ins: ins.mnemonic == 'ret'  # noqa: E731

    section('0.95p5 與 0.95p4 逐一比對：顯示統計（show_result）')
    starts, spans = {}, {}
    for label, view in views:
        refs = view.refs(view.string_vma(title))
        check('%s：標題字串只被引用一次' % label, len(refs), 1)
        starts[label] = view.function_start(refs[0])
        spans[label] = until(view, starts[label], ret)
    check('0.95p4 用這個方法找到的函式就是 show_result', hex(starts['0.95p4']), hex(sym(a, '_show_result')))
    check('0.95p4 的範圍', span(spans['0.95p4']), ('0x642c', '0x6960'))
    check('0.95p5 的範圍', span(spans['0.95p5']), P5_SHOW)
    left, right = signature(p4, spans['0.95p4']), signature(p5, spans['0.95p5'])
    check('呼叫的順序、每次呼叫前壓進堆疊的常數與字串', match(mapping, left, right), None)
    check('　比對的項數與其中的呼叫次數', (len(right), sum(1 for x in right if x[0] == 'call')),
          (len(left), sum(1 for x in left if x[0] == 'call')))
    check('　兩個版本都是 game_over 減 game_start', ('sub', sym(a, '_game_over'), sym(a, '_game_start')) in left)
    head = until(p5, starts['0.95p5'], is_call)
    magic = [ins.operands[1].imm & MASK for ins in head if ins.mnemonic == 'mov' and ins.operands[1].type == X.X86_OP_IMM
             and ins.operands[1].imm & MASK > 0x10000]
    shifts = [ins.operands[1].imm for ins in head if ins.mnemonic == 'sar']
    check('　0.95p5 把除以 3600 與除以 60 編譯成乘法：乘數與右移的位數', ([hex(v) for v in magic], shifts),
          (['0x91a2b3c5', '0x88888889'], [11, 31, 5]))
    check('　這兩個乘數算出來的確是除以 3600 與除以 60（0 到 100 小時逐秒驗算）',
          all((n * magic[0]) >> 43 == n // 3600 and (n * magic[1]) >> 37 == n // 60 for n in range(360000)))
    check('　0.95p5 的秒數同樣是除以 60 的餘數',
          [ins.operands[1].imm for ins in head if ins.mnemonic == 'mov' and ins.operands[1].type == X.X86_OP_IMM
           and ins.operands[1].imm == 60], [60])

    section('0.95p5 與 0.95p4 逐一比對：胡牌處理的開頭（process_make）')
    make_start = {}
    for label, view in views:
        make_start[label] = view.function_start(view.refs(view.string_vma(prompt))[0])
        spans[label] = until(view, make_start[label], is_call)
    check('0.95p4 用繼續提示找到的函式就是 process_make', hex(make_start['0.95p4']), hex(sym(a, '_process_make')))
    check('0.95p5 用同樣的方法找到的函式起點', hex(make_start['0.95p5']), '0x8057a00')
    left, right = signature(p4, spans['0.95p4']), signature(p5, spans['0.95p5'])
    check('第一個呼叫都是把現在的時間存進 game_over', match(mapping, left, right), None)
    check('　0.95p4 的這個呼叫', [(x[0], a.sym_for(x[2][-1][1])) for x in left], [('call', '_game_over')])

    section('0.95p5 與 0.95p4 逐一比對：金額統計之後到顯示統計（process_make 的結尾）')
    whole = {}
    for label, view in views:
        code = view.disasm(make_start[label], make_start[label] + 0x3000)
        end_push = pushes_of(code, view.string_vma(prompt))[0]
        begin = [i for i in pushes_of(code, view.string_vma(row)) if i < end_push][-1]
        end = next(i for i in range(end_push, len(code)) if code[i].mnemonic == 'leave')
        spans[label], whole[label] = code[begin:end + 1], code[:end + 1]
    check('0.95p4 的範圍', span(spans['0.95p4']), ('0xe71b', '0xe8d9'))
    check('0.95p5 的範圍', span(spans['0.95p5']), P5_TAIL)
    left, right = signature(p4, spans['0.95p4']), signature(p5, spans['0.95p5'])
    check('更新圈風與莊家、顯示條件、繼續提示、模式、送出確認', match(mapping, left, right), None)
    check('　比對的項數', len(right), len(left))
    condition = {}
    for label, view in views:
        code = spans[label]
        there = label == '0.95p5'
        cont_here = mapping.forward.get(cont) if there else cont
        cursor = mapping.forward.get(sym(a, '_return_cursor')) if there else sym(a, '_return_cursor')
        show = next(i for i, ins in enumerate(code) if is_call(ins) and target(ins) == starts[label])
        first = [ins for ins in code[:show] if ins.mnemonic == 'cmp' and touches(ins, cont_here)][-1]
        last = next(ins for ins in code[show:] if is_call(ins) and target(ins) == cursor)
        condition[label] = (hex(first.address), hex(code[show].address), hex(last.address))
    check('　0.95p4：顯示條件的第一個比較、呼叫顯示統計、寫完提示後移回游標', condition['0.95p4'], ('0xe806', '0xe829', '0xe8a1'))
    check('　0.95p5：同樣的三個位置', condition['0.95p5'], P5_CONDITION)

    section('0.95p5 與 0.95p4 逐一比對：模式 7 的按鍵與確認（process_key）')
    mode4 = sym(a, '_input_mode')
    for label, view in views:
        spans[label] = mode7_span(view)
    check('0.95p4 的範圍', span(spans['0.95p4']), ('0x511c', '0x52c8'))
    check('0.95p5 的範圍', span(spans['0.95p5']), P5_KEYS)
    left, right = signature(p4, spans['0.95p4']), signature(p5, spans['0.95p5'])
    check('兩段都從「模式是不是 7」開始（0.95p4 比的是存著模式的暫存器，0.95p5 直接比 input_mode）',
          (left[0], right[0]), (('cmp 暫存器', 7), ('cmp', mapping.forward.get(mode4), 7)))
    check('按鍵的鍵碼與順序、確認時寫入的值、畫面上的字與座標', match(mapping, left[1:], right[1:]), None)
    check('　比對的項數', len(right), len(left))
    check('　兩個版本比較的鍵碼（依出現順序：Space、TAB、Enter、上、下、數字鍵盤的 Enter）',
          [['%#04x' % x[1] for x in side if x[0] == 'cmp 暫存器' and x[1] > 0] for side in (left[1:], right[1:])],
          [['0x20', '0x09', '0x0d', '0x103', '0x102', '0x157']] * 2)

    section('0.95p5 與 0.95p4 逐一比對：歸零（opening 的開頭）')
    start5 = mapping.forward.get(sym(a, '_game_start'))
    check('前面的比對已經對出 0.95p5 的 game_start', start5 is not None)
    refs = p5.refs(start5)
    check('0.95p5 只有一個地方把 game_start 的位址交給函式', len(refs), 1)
    spans['0.95p4'] = until(p4, sym(a, '_opening'), lambda ins: is_call(ins) and ins.address > sym(a, '_opening') + 0x20)
    spans['0.95p5'] = until(p5, p5.function_start(refs[0]), lambda ins: is_call(ins) and ins.address > refs[0])
    left, right = signature(p4, spans['0.95p4']), signature(p5, spans['0.95p5'])
    check('歸零的條件（圈風 1、莊家 1、連莊數 0）與記下開始時間', match(mapping, left, right), None)
    check('　0.95p4 的特徵', [(x[0], a.sym_for(x[1]), x[2]) for x in left if x[0] in ('mov', 'cmp')],
          [('mov', '_playing', 1), ('cmp', '_info+0x4', 1), ('cmp', '_info+0x8', 1), ('cmp', '_info+0xc', 0)])
    reset = {}
    for label, view in views:
        code = spans[label]
        first = next(i for i, ins in enumerate(code) if ins.mnemonic == 'cmp' and absolute(ins.operands[0]))
        after = target(code[first + 1])
        rest = view.disasm(code[-1].address, after)
        reset[label] = (hex(code[first].address), hex(code[-1].address), hex(rest[-1].address))
    check('　0.95p4：第一個條件、記下開始時間的呼叫、區塊的最後一道指令', reset['0.95p4'], ('0x1815', '0x187e', '0x1883'))
    check('　0.95p5：同樣的三個位置', reset['0.95p5'], P5_RESET)
    pool4 = sym(a, '_pool')
    fields4, fields5 = zeroed(spans['0.95p4']), zeroed(spans['0.95p5'])
    check('　0.95p4 清除的是 pool 的 0xa0、0xa4、0xa8、0xac', [hex(f - pool4) for f in fields4], ['0xa0', '0xa4', '0xa8', '0xac'])
    check('　0.95p5 清除的也是相鄰的四個欄位', [f - fields5[0] for f in fields5], [0, 4, 8, 12])
    check('　兩個版本算「座位 × 每筆資料大小」的指令相同（×11 再 ×16 = 0xb0）',
          (scaling(spans['0.95p5']), 11 * 16), (scaling(spans['0.95p4']), record))

    section('0.95p5 與 0.95p4 逐一比對：計數加一與金額累加的位置（process_make）')

    def field_ops(code, base):
        out = []
        for ins in code:
            if ins.mnemonic in ('inc', 'add') and ins.operands[0].type == X.X86_OP_MEM:
                offset = (ins.operands[0].mem.disp - base) & MASK
                if offset in (0, 4, 8, 12) and (ins.operands[0].mem.base or ins.operands[0].mem.index):
                    out.append((ins.mnemonic, offset))
        return out

    order = [('inc', 12), ('inc', 8), ('inc', 4), ('add', 0)]
    L = V.Layout(a)
    L.record = record
    ops4 = [(ins.mnemonic, V.pool_field(a, L, ins) - 0xa0) for ins in whole['0.95p4']
            if ins.mnemonic in ('inc', 'add') and V.pool_field(a, L, ins) in (0xa0, 0xa4, 0xa8, 0xac)]
    check('0.95p4：依序是自摸加一、胡牌加一、放槍加一、金額累加', ops4, order)
    check('0.95p5：相同', field_ops(whole['0.95p5'], fields5[0]), order)

    section('0.95p5 與 0.95p4 逐一比對：胡牌處理從開頭到自摸加一（含七搶一改寫牌的來源）')
    owner = sym(a, '_current_card') + 4
    head4 = whole['0.95p4'][:next(i for i, ins in enumerate(whole['0.95p4']) if V.pool_field(a, L, ins) == 0xac) + 1]
    head5 = whole['0.95p5'][:next(i for i, ins in enumerate(whole['0.95p5'])
                                  if ins.mnemonic == 'inc' and ins.operands[0].type == X.X86_OP_MEM
                                  and (ins.operands[0].mem.disp - fields5[0]) & MASK == 12) + 1]
    check('0.95p4 的範圍', span(head4), ('0xdfb8', '0xe19f'))
    left, right = signature(p4, head4), signature(p5, head5)
    check('呼叫的順序與常數、寫入的全域變數', match(mapping, left, right), None)
    check('　比對的項數', len(right), len(left))
    at_owner = left.index(('寫入', owner))
    check('　0.95p4 寫入「牌的來源」之後緊接著亮出那一家的牌（show_newcard 的第二個參數是 3）',
          (a.sym_for(left[at_owner + 1][1]), left[at_owner + 1][2][0]), ('_show_newcard', ('常數', 3)))
    check('　0.95p5 對應的位置也是寫入對應的變數', right[at_owner], ('寫入', mapping.forward.get(owner)))
    used = sorted({(op.mem.disp - fields5[0]) & MASK for ins in until(p5, starts['0.95p5'], ret) for op in ins.operands
                   if op.type == X.X86_OP_MEM and (op.mem.disp - fields5[0]) & MASK < 16})
    check('0.95p5 的顯示統計讀的就是這四個欄位', used, [0, 4, 8, 12])

    section('0.95p5 與 0.95p4 的對應是一對一')
    check('對應互相矛盾的地方', mapping.conflicts, [])
    check('0.95p5 呼叫時多帶一個 0 的函式（設定與取消文字屬性；新版函式庫多一個保留參數）',
          sorted(a.sym_for(t) for t in mapping.extra_null), ['_wattroff', '_wattron'])
    named = {a.sym_for(left): hex(right) for left, right in mapping.forward.items()}
    if VERBOSE:
        for name in sorted(named):
            print('         %-24s %s' % (name, named[name]))
    wanted = ('_show_result', '_table_win', '_game_over', '_game_start', '_input_mode', '_current_mode', '_select_x', '_select_y',
              '_current_select', '_max_select', '_in_serv', '_info+0x4', '_info+0x8', '_info+0xc', '_wait_a_key',
              '_return_cursor', '_write_msg', '_wmove', '_waddnstr', '_mvwprintw', '_wprintw', '_clear_screen_area',
              '_playing', '_new_game', '_current_card+0x4', '_check_make', '_show_newcard')
    check('對出來的名稱中缺少的', [n for n in wanted if n not in named], [])
    check('對出來的函式與變數共幾個', len(named) >= len(wanted))
    show5 = mapping.forward.get(sym(a, '_show_result'))
    callers5 = []
    vaddr, offset, size = p5.segments[0]
    i = p5.raw.find(b'\xe8', offset)
    while 0 <= i < offset + size - 4:
        rel, = struct.unpack_from('<i', p5.raw, i + 1)
        if (vaddr + i - offset + 5 + rel) & MASK == show5:
            callers5.append(hex(vaddr + i - offset))
        i = p5.raw.find(b'\xe8', i + 1)
    check('0.95p5 呼叫顯示統計的地方只有一處', callers5, [P5_CONDITION[1]])


def main():
    a = load(P4)
    p5 = Elf(os.path.join(LEGACY, P5))
    print('對象：legacy/%s（%s）與 legacy/%s' % (P4, '已在記憶體中還原 0D 0A' if a.restored else '原樣', P5))
    record = pool_record(a)
    check('pool 每個座位那筆資料的大小', hex(record), '0xb0')
    origin = part_screen(a, record)
    clock = part_make(a, record)
    part_opening(a, record, clock)
    part_keys(a)
    part_cursor(a, origin)
    part_addresses(a, record)
    part_special(a, record)
    part_restart(a)
    part_strings(a, p5, record)
    part_p5(a, p5, record)
    print('\n相符 %d 項，不符 %d 項' % (results['相符'], results['不符']))
    sys.exit(1 if results['不符'] else 0)


if __name__ == '__main__':
    main()
