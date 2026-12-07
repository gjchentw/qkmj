#!/usr/bin/env python3
"""從執行檔重新導出聽牌宣告規格所依據的數值，逐項與 design.md 附錄 B、E、G 比對。

對象是 openspec change「add-qkmj-riichi-baseline-specs」的 design.md（封存在
openspec/changes/archive/2026-12-08-add-qkmj-riichi-baseline-specs/）。每一項都印出導出的值；全部相符時結束碼為 0，
有任何一項不符時結束碼為 1。執行檔只讀不寫。

導出的方式有三種：

  讀資料   依符號表找到全域變數，直接讀出初始值（台型表、動作名稱、立直棒字元）。
  模擬執行 用一個只認得少數指令的 i386 模擬器實際跑函式，記下它呼叫了誰、帶什麼參數、
           寫了哪些記憶體。座標與顏色就是繪圖函式收到的參數，不是靠人讀組合語言。
  比對     0.95p3 與 0.95p4 同為 i386，把位址換成符號之後逐道指令比對；0.95p6 是 SPARC，
           比對每個函式呼叫的對象、用到的全域變數、欄位位移與比較的常數。

需要 Python 的 capstone 套件，與 aout_dis.py 放在同一個目錄。建議在容器裡執行：

  docker run --rm -v "$PWD:/repo:ro" -w /repo debian:bookworm-slim bash -c \\
    'apt-get update -qq && apt-get install -y -qq python3 python3-capstone >/dev/null &&
     python3 docs/qkmj-rules/tools/verify_riichi.py'

用法：verify_riichi.py [-v]      -v 另外印出模擬執行時記下的呼叫
"""
import os
import re
import struct
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aout_dis import Aout  # noqa: E402

from capstone import x86_const as X  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
LEGACY = os.path.join(ROOT, 'legacy')
VERBOSE = '-v' in sys.argv[1:]

MASK = 0xffffffff
STACK = 0x7fff0000            # 模擬器的堆疊放在這個位址以下
RETURN = 0xdeadbeef           # 假的返回位址，用來認出函式結束
WINDOW = 0x60000000           # 假的視窗指標，從這裡開始每個視窗差 0x100
ALIAS = {'_wattr_on': '_wattron', '_wattr_off': '_wattroff'}     # 不同版本的 curses 函式庫用不同的名稱
SUBREG = {'al': ('eax', 0xff), 'bl': ('ebx', 0xff), 'cl': ('ecx', 0xff), 'dl': ('edx', 0xff),
          'ax': ('eax', 0xffff), 'bx': ('ebx', 0xffff), 'cx': ('ecx', 0xffff), 'dx': ('edx', 0xffff),
          'si': ('esi', 0xffff), 'di': ('edi', 0xffff)}


def signed(value, size=4):
    bits = 8 * size
    value &= (1 << bits) - 1
    return value - (1 << bits) if value >> (bits - 1) else value


class Unsupported(Exception):
    pass


class Machine:
    """只夠執行本檔要檢查的函式的 i386 模擬器。

    呼叫不會真的進入被呼叫的函式，只記下名稱與堆疊上的參數，回傳值由 on_call 決定
    （預設 0）。讀取沒有寫過的記憶體時，先查 reads（用來設定全域變數），再讀執行檔裡的
    初始值，都沒有就是 0。"""

    def __init__(self, a, func, args=(), reads=None, on_call=None):
        self.a = a
        self.func = func
        self.code = {ins.address: ins for ins in a.instructions(func)}
        self.reg = dict.fromkeys(('eax', 'ebx', 'ecx', 'edx', 'esi', 'edi', 'ebp'), 0)
        self.reg['esp'] = STACK - 0x1000
        self.mem = {}
        self.reads = dict(reads or {})
        self.on_call = on_call
        self.calls = []                 # (名稱, [堆疊上的前六個參數])
        self.writes = []                # (位址, 值)：堆疊以外的寫入
        self.flags = (0, 0)
        self.pc = a.by_name[func]
        self.store(self.reg['esp'], RETURN, 4)
        for k, value in enumerate(args):
            self.store(self.reg['esp'] + 4 + 4 * k, value, 4)

    # ---- 記憶體與運算元 ----

    def load(self, addr, size):
        addr &= MASK
        if addr in self.mem:
            data = bytes(self.mem.get(addr + i, 0) for i in range(size))
            return int.from_bytes(data, 'little')
        if addr in self.reads:
            return self.reads[addr] & ((1 << (8 * size)) - 1)
        if self.a.in_file(addr):
            start = self.a.off(addr)
            return int.from_bytes(self.a.raw[start:start + size], 'little')
        return 0

    def store(self, addr, value, size):
        addr &= MASK
        for i, byte in enumerate((value & ((1 << (8 * size)) - 1)).to_bytes(size, 'little')):
            self.mem[addr + i] = byte
        if not (STACK - 0x100000 <= addr < STACK):
            self.writes.append((addr, signed(value, size)))

    def address(self, ins, op):
        value = op.mem.disp
        if op.mem.base:
            value += self.reg[ins.reg_name(op.mem.base)]
        if op.mem.index:
            value += self.reg[ins.reg_name(op.mem.index)] * op.mem.scale
        return value & MASK

    def get(self, ins, op):
        if op.type == X.X86_OP_REG:
            name = ins.reg_name(op.reg)
            if name in self.reg:
                return self.reg[name]
            parent, mask = SUBREG[name]
            return self.reg[parent] & mask
        if op.type == X.X86_OP_IMM:
            return op.imm & ((1 << (8 * op.size)) - 1)
        return self.load(self.address(ins, op), op.size)

    def put(self, ins, op, value):
        if op.type == X.X86_OP_REG:
            name = ins.reg_name(op.reg)
            if name in self.reg:
                self.reg[name] = value & MASK
            else:
                parent, mask = SUBREG[name]
                self.reg[parent] = (self.reg[parent] & ~mask & MASK) | (value & mask)
        else:
            self.store(self.address(ins, op), value, op.size)

    # ---- 執行 ----

    def branch(self, cond):
        a, b = self.flags
        ua, ub = a & MASK, b & MASK
        table = {'e': a == b, 'ne': a != b, 'g': a > b, 'ge': a >= b, 'l': a < b, 'le': a <= b,
                 'a': ua > ub, 'ae': ua >= ub, 'b': ua < ub, 'be': ua <= ub, 's': a - b < 0, 'ns': a - b >= 0}
        if cond not in table:
            raise Unsupported('j' + cond)
        return table[cond]

    def run(self, start=None, stop=None, limit=200000):
        """執行到函式返回，或 stop(機器, 指令) 回傳真為止。"""
        if start is not None:
            self.pc = start
        for _ in range(limit):
            ins = self.code.get(self.pc)
            if ins is None:
                raise Unsupported('%s 跳到函式以外的 %#x' % (self.func, self.pc))
            if stop and stop(self, ins):
                return self
            self.pc = ins.address + ins.size
            m, ops = ins.mnemonic, ins.operands
            if m == 'push':
                self.reg['esp'] -= 4
                self.store(self.reg['esp'], signed(self.get(ins, ops[0]), ops[0].size), 4)
            elif m == 'pop':
                self.put(ins, ops[0], self.load(self.reg['esp'], 4))
                self.reg['esp'] += 4
            elif m == 'mov':
                self.put(ins, ops[0], self.get(ins, ops[1]))
            elif m == 'movsx':
                self.put(ins, ops[0], signed(self.get(ins, ops[1]), ops[1].size))
            elif m == 'movzx':
                self.put(ins, ops[0], self.get(ins, ops[1]))
            elif m == 'lea':
                self.put(ins, ops[0], self.address(ins, ops[1]))
            elif m in ('add', 'sub', 'and', 'or', 'xor', 'shl', 'sar', 'shr', 'imul') and len(ops) == 2:
                size = ops[0].size
                x, y = self.get(ins, ops[0]), signed(self.get(ins, ops[1]), ops[1].size)
                value = {'add': lambda: x + y, 'sub': lambda: x - y, 'and': lambda: x & y, 'or': lambda: x | y,
                         'xor': lambda: x ^ y, 'shl': lambda: x << (y & 31), 'shr': lambda: x >> (y & 31),
                         'sar': lambda: signed(x, size) >> (y & 31), 'imul': lambda: signed(x, size) * y}[m]()
                self.put(ins, ops[0], value)
                self.flags = (signed(value, size), 0)
            elif m in ('inc', 'dec', 'neg'):
                size = ops[0].size
                x = self.get(ins, ops[0])
                value = {'inc': x + 1, 'dec': x - 1, 'neg': -x}[m]
                self.put(ins, ops[0], value)
                self.flags = (signed(value, size), 0)
            elif m == 'cmp':
                self.flags = (signed(self.get(ins, ops[0]), ops[0].size), signed(self.get(ins, ops[1]), ops[1].size))
            elif m == 'test':
                self.flags = (signed(self.get(ins, ops[0]) & self.get(ins, ops[1]), ops[0].size), 0)
            elif m == 'cwde':
                self.reg['eax'] = signed(self.reg['eax'], 2) & MASK
            elif m == 'leave':
                self.reg['esp'] = self.reg['ebp']
                self.reg['ebp'] = self.load(self.reg['esp'], 4)
                self.reg['esp'] += 4
            elif m == 'ret':
                if self.load(self.reg['esp'], 4) != RETURN:
                    raise Unsupported('%s 返回時堆疊不平衡' % self.func)
                return self
            elif m == 'nop':
                pass
            elif m == 'call':
                if ops[0].type != X.X86_OP_IMM:
                    raise Unsupported('間接呼叫')
                name = self.a.sym_for(ops[0].imm & MASK)
                name = ALIAS.get(name, name)
                args = [self.load(self.reg['esp'] + 4 * k, 4) for k in range(6)]
                self.calls.append((name, args))
                result = self.on_call(name, args) if self.on_call else None
                self.reg['eax'] = (result or 0) & MASK
            elif m == 'jmp':
                if ops[0].type != X.X86_OP_IMM:
                    raise Unsupported('間接跳躍')
                self.pc = ops[0].imm & MASK
            elif m.startswith('j'):
                if self.branch(m[1:]):
                    self.pc = ops[0].imm & MASK
            else:
                raise Unsupported('%s：%s %s' % (self.func, m, ins.op_str))
        raise Unsupported('%s 執行超過 %d 道指令' % (self.func, limit))

    def called(self, name):
        return [args for n, args in self.calls if n == name]


# ---------------------------------------------------------------- 比對結果的收集

results = Counter()


def section(title):
    print('\n== %s' % title)


def check(label, derived, expected=True):
    ok = derived == expected
    results['相符' if ok else '不符'] += 1
    if ok:
        shown = '' if derived is True else '：%s' % (derived,)
        print('  [相符] %s%s' % (label, shown))
    else:
        print('  [不符] %s：導出 %r，文件寫的是 %r' % (label, derived, expected))
    return ok


def trace(machine):
    if VERBOSE:
        for name, args in machine.calls:
            print('         %s(%s)' % (name, ', '.join('%#x' % v for v in args[:5])))


# ---------------------------------------------------------------- 讀取執行檔

def load(path):
    a = Aout(os.path.join(LEGACY, path))
    a.md.detail = not a.sparc
    return a


def big5(a, vma, limit=40):
    start = a.off(vma)
    end = a.raw.find(b'\0', start, start + limit)
    return a.raw[start:end if end >= 0 else start + limit].decode('cp950', 'replace')


def table_entries(a, name, size, indexes):
    base = a.by_name[name]
    return [big5(a, base + size * i, size) for i in indexes]


def tai_entry(a, index):
    """台型表的一筆：名稱 20 位元組、台數、旗標，共 28 位元組。"""
    base = a.off(a.by_name['_tai']) + 28 * index
    name = a.raw[base:base + 20].split(b'\0')[0].decode('cp950')
    score = struct.unpack(a.endian + 'i', a.raw[base + 20:base + 24])[0]
    return name, score


def sym(a, name):
    return a.by_name[name]


class Layout:
    """0.95p4 中與聽牌有關的全域變數位址，以及每位玩家那筆資料的大小。"""

    def __init__(self, a):
        self.a = a
        self.pool = sym(a, '_pool')
        self.my_sit = sym(a, '_my_sit')
        self.check_flag = sym(a, '_check_flag')
        self.card_comb = sym(a, '_card_comb')
        self.record = None          # pool 每筆的大小，由 process_listen 導出

    def field(self, seat, offset):
        return self.pool + seat * self.record + offset

    def flag(self, seat, index):
        return self.check_flag + seat * 32 + 4 * index


# ---------------------------------------------------------------- 附錄 B

def appendix_b(a, L, primary):
    section('附錄 B：每位玩家的資料（process_listen、opening 等）')

    def listen(seat, my_sit, first_round=0, in_serv=1):
        reads = {L.my_sit: my_sit, sym(a, '_in_serv'): in_serv}
        for i in range(1, 5):
            reads[sym(a, '_table') + 4 * i] = 1
        if L.record:
            reads[L.field(seat, 0x80)] = first_round
        return Machine(a, '_process_listen', [seat], reads).run()

    # 兩個座位各跑一次，寫入位址的差就是一筆的大小
    w1 = [addr for addr, value in listen(1, 3).writes if value == 1]
    w2 = [addr for addr, value in listen(2, 3).writes if value == 1]
    L.record = w2[0] - w1[0]
    check('pool 每筆的大小', hex(L.record), '0xb0')
    check('process_listen 把「已宣告聽牌」設為 1 的欄位位移', hex(w1[0] - L.pool - L.record), '0x98')
    following = sorted(v for v, t, n in a.syms if v > L.pool)[0]
    check('pool 共有幾筆（下一個符號的位址 ÷ 每筆大小）', (following - L.pool) // L.record, 5)

    m = listen(2, 3, first_round=1)
    wrote = {addr - L.field(2, 0): value for addr, value in m.writes if L.field(2, 0) <= addr < L.field(3, 0)}
    check('第一輪旗標（0x80）為 1 時宣告成立：寫入的欄位', {hex(k): v for k, v in wrote.items()},
          {'0x98': 1, '0x9c': 1})
    m = listen(2, 3, first_round=0)
    wrote = {addr - L.field(2, 0): value for addr, value in m.writes if L.field(2, 0) <= addr < L.field(3, 0)}
    check('第一輪旗標為 0 時宣告成立：寫入的欄位', {hex(k): v for k, v in wrote.items()}, {'0x98': 1})
    check('別人宣告時：呼叫的函式', [n for n, _ in m.calls], ['_show_cardbar', '_return_cursor'])
    check('別人宣告時：不設定 showout', sym(a, '_showout') in dict(m.writes), False)

    m = listen(2, 2, in_serv=1)
    trace(m)
    check('自己宣告時：showout 設為', dict(m.writes).get(sym(a, '_showout')), 1)
    stub = [args for n, args in m.calls if n.startswith('__DYNAMIC')][0]
    check('自己宣告時：送出的訊息格式與參數', (a.cstr(stub[1]), stub[2]), ('320%c', 2))
    check('自己宣告時（桌長）：訊息經由', [n for n, _ in m.calls if n in ('_broadcast_msg', '_write_msg')],
          ['_broadcast_msg'])
    check('自己宣告時：畫出哪些座位的暗手（show_allcard 的參數）',
          [(args[0], args[1]) for args in m.called('_show_allcard')], [(1, 0), (3, 0), (4, 0)])
    check('自己宣告時：畫出哪些座位的槓（show_kang 的參數）',
          [args[0] for args in m.called('_show_kang')], [1, 3, 4])
    m = listen(2, 2, in_serv=0)
    check('自己宣告時（加入者）：訊息經由', [n for n, _ in m.calls if n in ('_broadcast_msg', '_write_msg')],
          ['_write_msg'])

    section('附錄 B：欄位的設定與清除')
    check('opening 每局開始寫入的欄位', field_writes(a, L, '_opening'),
          {'0x80': 1, '0x84': 0, '0x88': 0, '0x98': 0, '0x9c': 0})
    check('opening 把 showout 設為', global_writes(a, '_opening').get('_showout'), 0)
    check('process_key 清除第一輪旗標', field_writes(a, L, '_process_key').get('0x80'), 0)
    check('generate_epk 清除第一輪旗標', field_writes(a, L, '_generate_epk').get('0x80'), 0)
    check('write_check 設定過水旗標', field_writes(a, L, '_write_check').get('0x84'), 1)
    check('send_one_card 清除過水旗標', field_writes(a, L, '_send_one_card').get('0x84'), 0)
    check('send_one_card 清除之前先看已宣告旗標', '0x98' in field_compares(a, L, '_send_one_card'))
    check('user_throw_card 寫入「本局第一張打出的牌」（0x88）', '0x88' in field_touches(a, L, '_user_throw_card'))

    # check_make：過水旗標為 1 時直接回傳 0，不做任何判定
    m = Machine(a, '_check_make', [2, 5, 0], {L.field(2, 0x84): 1}).run()
    check('過水中的 check_make：回傳值與呼叫的函式', (m.reg['eax'], [n for n, _ in m.calls]), (0, []))

    section('附錄 B：摸牌後的處理（check_newcard）')
    for listened, can_win, expect_calls, expect_clear in (
            (0, 0, ['_check_flower', '_clear_check_flag', '_check_kang', '_check_make'], True),
            (0, 1, ['_check_flower', '_clear_check_flag', '_check_kang', '_check_make', '_init_check_mode', '_beep1'], False),
            (1, 0, ['_check_flower', '_clear_check_flag', '_check_make', '_user_throw_card'], False),
            (1, 1, ['_check_flower', '_clear_check_flag', '_check_make', '_init_check_mode', '_beep1'], False)):
        reads = {L.my_sit: 2, L.field(2, 0x98): listened, sym(a, '_current_card'): 5}
        m = Machine(a, '_check_newcard', [], reads,
                    on_call=lambda name, args: can_win if name == '_check_make' else 0).run()
        label = '%s、摸到的牌%s胡' % ('已宣告' if listened else '未宣告', '能' if can_win else '不能')
        check(label + '：呼叫的函式', [n for n, _ in m.calls], expect_calls)
        cleared = dict(m.writes).get(L.field(2, 0x84)) == 0
        check(label + '：清除過水旗標', cleared, expect_clear)
    # 過水中摸到「原本能胡」的牌：check_make 因為過水旗標回傳 0（見上），走的是「不能胡」那一條，
    # 所以不提供自摸，過水卻在這次摸牌解除；只有這張牌帶來槓的選項時旗標才留著。
    for kang, expect_clear in ((0, True), (1, False)):
        reads = {L.my_sit: 2, L.field(2, 0x84): 1, sym(a, '_current_card'): 5}
        m = Machine(a, '_check_newcard', [], reads,
                    on_call=lambda name, args: kang if name == '_check_kang' else 0).run()
        check('過水中、未宣告、摸到的牌%s槓：提供自摸' % ('能' if kang else '不能'),
              dict(m.writes).get(L.flag(2, 4), 0) != 0, False)
        check('過水中、未宣告、摸到的牌%s槓：清除過水旗標' % ('能' if kang else '不能'),
              dict(m.writes).get(L.field(2, 0x84)) == 0, expect_clear)

    section('附錄 B：天聽只記在宣告者自己的程式（指令的先後）')
    order = call_order(a, L, '_process_key', ('_user_throw_card', '_check_listen', '_process_listen'), (0x80,))
    check('process_key 依位址：出牌、判定聽牌、宣告成立、清除第一輪旗標', order[:4],
          ['_user_throw_card', '_check_listen', '_process_listen', '清除 0x80'])
    check('process_msg 收到別人出牌時清除第一輪旗標', field_writes(a, L, '_process_msg').get('0x80'), 0)
    check('process_msg 收到宣告時呼叫 process_listen',
          '_process_listen' in call_order(a, L, '_process_msg', ('_process_listen',)))
    m = listen(2, 3, first_round=0)
    check('別人的程式：出牌先到、第一輪旗標已是 0，process_listen 不設天聽（0x9c）',
          L.field(2, 0x9c) in dict(m.writes), False)

    section('附錄 B：別人出牌後的選項（check_card）')
    for listened, expect in ((0, ['_clear_check_flag', '_check_eat', '_check_pong', '_check_kang', '_check_make']),
                             (1, ['_clear_check_flag', '_check_make'])):
        m = Machine(a, '_check_card', [2, 5], {L.field(2, 0x98): listened}, on_call=lambda name, args: 1).run()
        check('%s：呼叫的函式' % ('已宣告' if listened else '未宣告'), [n for n, _ in m.calls], expect)
        slots = sorted((addr - L.flag(2, 0)) // 4 for addr, value in m.writes if L.flag(2, 0) <= addr < L.flag(3, 0))
        check('%s：寫入 check_flag 的第幾項' % ('已宣告' if listened else '未宣告'), slots,
              [4] if listened else [1, 2, 3, 4])

    section('附錄 B：其他全域資料')
    m1 = Machine(a, '_clear_check_flag', [1]).run()
    m2 = Machine(a, '_clear_check_flag', [2]).run()
    check('check_flag 每個座位的大小', m2.writes[0][0] - m1.writes[0][0], 32)
    check('clear_check_flag 清除的項', [(addr - L.flag(1, 0)) // 4 for addr, _ in m1.writes], [1, 2, 3, 4])
    check('check_number（init_variable 設定）', global_writes(a, '_init_variable').get('_check_number'), 6)
    check('check_name 的六個字', table_entries(a, '_check_name', 3, range(6)), ['無', '吃', '碰', '槓', '胡', '聽'])
    check('tai[53]', tai_entry(a, 53), ('立直', 1))
    check('tai[54]', tai_entry(a, 54), ('天聽', 8))
    check('mj_item[60..63]', table_entries(a, '_mj_item', 5, range(60, 64)), ['▂', '▊', '▄', '▎'])
    check('mj_item[50]', table_entries(a, '_mj_item', 5, [50]), ['摸牌'])
    check('draw_kind[6]', table_entries(a, '_draw_kind', 20, [6]), ['四 立 直'])

    section('附錄 B、C：台型（check_tai53、check_tai54）')
    comb = 3
    stride = card_comb_stride(a, L)
    check('card_comb 每筆的大小', stride, 608)
    base = L.card_comb + comb * stride

    def slot(index):                    # 每種台型的台數存在 0xd0 + 4 × 編號
        return base + 0xd0 + 4 * index

    check('位移 0xd4、0x150 對應的台型', [tai_entry(a, (o - 0xd0) // 4)[0] for o in (0xd4, 0x150)], ['門清', '門清自摸'])
    for listened, menqing, zimo, expect in ((0, 1, 0, {}), (1, 0, 0, {}), (1, 1, 0, {53: 1}), (1, 0, 1, {53: 1})):
        reads = {L.field(2, 0x98): listened, slot(1): menqing, slot(32): zimo}
        m = Machine(a, '_check_tai53', [2, comb], reads).run()
        wrote = {(addr - base - 0xd0) // 4: value for addr, value in m.writes}
        check('立直：已宣告=%d、門清=%d、門清自摸=%d 時寫入的台數' % (listened, menqing, zimo), wrote, expect)
    for tenting, expect in ((0, {}), (1, {53: 0, 54: 8})):
        m = Machine(a, '_check_tai54', [2, comb], {L.field(2, 0x9c): tenting}).run()
        wrote = {(addr - base - 0xd0) // 4: value for addr, value in m.writes}
        check('天聽：天聽旗標=%d 時寫入的台數' % tenting, wrote, expect)

    section('附錄 C：胡牌畫面台型列表的順序（process_make）')
    check('process_make 依位址：略過第 52 項、印出台型、迴圈到第 54 項、之後才印「連Ｎ拉Ｎ」',
          marker_order(a, '_process_make'), ['略過 0x34', '台型', '迴圈到 0x36', '連拉'])

    section('附錄 C：聽牌的判定（check_listen）')
    tested = []
    m = Machine(a, '_check_listen', [], {L.my_sit: 2},
                on_call=lambda name, args: tested.append(args[1]) or 0).run()
    expect = list(range(1, 10)) + list(range(11, 20)) + list(range(21, 30)) + list(range(31, 35)) + list(range(41, 44))
    check('沒有任何一種能胡時：依序測試的牌', tested, expect)
    check('　回傳值', m.reg['eax'], 0)
    check('　測試的種數', len(tested), 34)
    m = Machine(a, '_check_listen', [], {L.my_sit: 2}, on_call=lambda name, args: int(args[1] == 13)).run()
    check('三筒（13）能胡時：回傳值與測試的次數', (m.reg['eax'], len(m.calls)), (1, 12))


def memory_operand(ins):
    for op in ins.operands:
        if op.type == X.X86_OP_MEM:
            return op
    return None


def pool_field(a, L, ins):
    """指令存取的是 pool 的哪個欄位；不是就回傳 None。有兩種寫法：
    位移本身就是「pool 位址 + 欄位」，或是兩個暫存器（pool 位址與座位位移）加上欄位。"""
    op = memory_operand(ins)
    if op is None:
        return None
    disp = op.mem.disp & MASK
    if L.pool <= disp < L.pool + L.record:
        return disp - L.pool
    stack = {ins.reg_name(r) for r in (op.mem.base, op.mem.index) if r} & {'ebp', 'esp'}
    if op.mem.base and op.mem.index and op.mem.scale == 1 and not stack and 0 < disp < L.record:
        return disp
    return None


def field_writes(a, L, func):
    """函式裡以常數寫入 pool 欄位的指令：{欄位: 值}，只取聽牌相關的欄位。"""
    out = {}
    for ins in a.instructions(func):
        off = pool_field(a, L, ins)
        ops = ins.operands
        if off in (0x80, 0x84, 0x88, 0x98, 0x9c) and ins.mnemonic == 'mov' and ops[0].type == X.X86_OP_MEM \
                and ops[1].type == X.X86_OP_IMM:
            out[hex(off)] = ops[1].imm
    return out


def call_order(a, L, func, names, fields=()):
    """函式裡呼叫指定函式、或把 pool 的指定欄位清為 0 的指令，依位址排列。"""
    out, state = [], {}
    for ins in a.instructions(func):
        notes = a.annotate(ins, state)
        if ins.mnemonic == 'call':
            if notes and notes[0] in names:
                out.append(notes[0])
            continue
        ops = ins.operands
        if ins.mnemonic == 'mov' and pool_field(a, L, ins) in fields and ops[0].type == X.X86_OP_MEM \
                and ops[1].type == X.X86_OP_IMM and ops[1].imm == 0:
            out.append('清除 %#x' % pool_field(a, L, ins))
    return out


def marker_order(a, func):
    """process_make 印出台型列表的那一段：四個標記第一次出現的先後（依位址）。"""
    seen, state = [], {}

    def mark(label):
        if label not in seen:
            seen.append(label)

    for ins in a.instructions(func):
        notes = a.annotate(ins, state)
        if ins.mnemonic == 'cmp' and ins.op_str.endswith(', 0x34'):
            mark('略過 0x34')
        elif ins.mnemonic == 'cmp' and ins.op_str.endswith(', 0x36'):
            mark('迴圈到 0x36')
        elif any("%-10s%2d 台" in n for n in notes):
            mark('台型')
        elif any('連%s拉%s' in n for n in notes):
            mark('連拉')
    return seen


def field_compares(a, L, func):
    return {hex(pool_field(a, L, ins)) for ins in a.instructions(func)
            if ins.mnemonic == 'cmp' and pool_field(a, L, ins) is not None}


def field_touches(a, L, func):
    return {hex(pool_field(a, L, ins)) for ins in a.instructions(func) if pool_field(a, L, ins) is not None}


def global_writes(a, func):
    """函式裡以常數寫入全域變數的指令：{名稱: 值}（同一個變數取最後一次）。"""
    out = {}
    for ins in a.instructions(func):
        ops = ins.operands
        if ins.mnemonic == 'mov' and len(ops) == 2 and ops[0].type == X.X86_OP_MEM and ops[1].type == X.X86_OP_IMM \
                and not ops[0].mem.base and not ops[0].mem.index:
            out[a.sym_for(ops[0].mem.disp & MASK)] = ops[1].imm
    return out


def card_comb_stride(a, L):
    m1 = Machine(a, '_check_tai54', [2, 1], {L.field(2, 0x9c): 1}).run()
    m2 = Machine(a, '_check_tai54', [2, 2], {L.field(2, 0x9c): 1}).run()
    return m2.writes[0][0] - m1.writes[0][0]


# ---------------------------------------------------------------- 附錄 E

WINDOWS = ('_table_win', '_info_win', '_play_commentwin', '_playing_win')


def window_reads(a):
    """讓每個視窗指標讀出一個認得出來的假位址。"""
    return {sym(a, name): WINDOW + 0x100 * i for i, name in enumerate(WINDOWS)}


def window_name(a, value):
    index = (value - WINDOW) // 0x100
    return WINDOWS[index] if 0 <= index < len(WINDOWS) and (value - WINDOW) % 0x100 == 0 else hex(value)


def color_pairs(a):
    """從 init_variable 第一個 init_pair 呼叫之前開始模擬，到不再呼叫 init_pair 為止。
    回傳 {配對編號: (前景, 背景)}；同一個編號以最後一次為準。"""
    code = a.instructions('_init_variable')
    calls = [i for i, ins in enumerate(code) if ins.mnemonic == 'call']
    first = next(i for i in calls if a.sym_for(code[i].operands[0].imm & MASK) == '_init_pair')
    start = code[calls[calls.index(first) - 1] + 1].address          # 上一個呼叫之後的第一道指令

    def stop(machine, ins):
        if ins.mnemonic == 'leave':
            return True
        return ins.mnemonic == 'call' and a.sym_for(ins.operands[0].imm & MASK) != '_init_pair'

    m = Machine(a, '_init_variable')
    m.reg['ebp'] = STACK - 0x800
    m.run(start=start, stop=stop)
    return {signed(args[0], 2): (signed(args[1], 2), signed(args[2], 2)) for args in m.called('_init_pair')}


def appendix_e(a, L, primary):
    section('附錄 E：視窗（init_variable 呼叫 newwin 的參數）')
    code = a.instructions('_init_variable')
    windows = {}
    for i, ins in enumerate(code):
        if ins.mnemonic == 'call' and a.sym_for(ins.operands[0].imm & MASK) == '_newwin':
            pushed = [p.operands[0].imm for p in code[i - 4:i]]          # 依序是 x、y、欄數、列數
            target = a.sym_for(code[i + 1].operands[0].mem.disp & MASK)
            windows[target] = (pushed[3], pushed[2], pushed[1], pushed[0])
    for name, expect in (('_table_win', (18, 54, 0, 2)), ('_info_win', (24, 18, 0, 58)),
                         ('_play_commentwin', (4, 54, 19, 2)), ('_playing_win', (1, 43, 23, 11))):
        check('%s（列數, 欄數, 左上角列, 左上角欄）' % name, windows.get(name), expect)
    table_y, table_x = windows['_table_win'][2:]
    info_y, info_x = windows['_info_win'][2:]

    section('附錄 E：色彩配對（init_variable 呼叫 init_pair 的參數）')
    pairs = color_pairs(a)
    if primary:
        check('建立的配對數（編號 0 到 63；0 最後另外設成白字黑底）', (len(pairs), pairs[0]), (64, (7, 0)))
        check('配對 1 到 63 的編號都是「背景 × 8 + 前景」',
              all(pairs[n] == (n % 8, n // 8) for n in range(1, 64)))
        check('配對 1 的（前景, 背景）；1 是紅、0 是黑', pairs[1], (1, 0))
        check('配對 8 的（前景, 背景）', pairs[8], (0, 1))
    else:
        check('這個版本逐一建立配對，其中黑字紅底與紅字黑底的編號',
              ([n for n, c in pairs.items() if c == (0, 1)], [n for n, c in pairs.items() if c == (1, 0)]),
              ([16], [1, 17]))

    section('附錄 E：動作列（close_check_mode、init_check_mode）')
    writes = global_writes(a, '_init_variable')
    check('動作列的起點 check_y、check_x', (writes.get('_check_y'), writes.get('_check_x')), (13, 1))
    for listened in (0, 1):
        reads = dict(window_reads(a))
        reads.update({L.my_sit: 2, L.field(2, 0x98): listened, sym(a, '_play_mode'): 2})
        m = Machine(a, '_close_check_mode', [], reads).run()
        trace(m)
        digits, names, reverse = [], [], False
        pending = {}
        for name, args in m.calls:
            if name.startswith('__DYNAMIC') and a.cstr(args[1]) == '%d':
                pending[args[0]] = str(args[2])                 # sprintf(buf, "%d", i)
            elif name == '_wattron':
                reverse = args[1] == 0x40000
            elif name == '_wattroff':
                reverse = False
            elif name == '_wmvaddstr':
                text = pending.get(args[3]) or big5(a, args[3], 4)
                item = (args[1], args[2], text, reverse)
                (digits if args[1] == 13 else names).append(item)
        label = '已宣告' if listened else '未宣告'
        check('%s：第 13 列（視窗列, 視窗欄, 字, 反白）' % label, digits,
              [(13, 3 * i + 1, str(i), False) for i in range(6)])
        check('%s：第 14 列' % label, names,
              [(14, 3 * i + 1, text, listened == 1 and i == 5) for i, text in enumerate('無吃碰槓胡聽')])
        check('%s：畫在哪個視窗' % label, {window_name(a, args[0]) for args in m.called('_wmvaddstr')}, {'_info_win'})
    check('換成畫面欄號：第 i 項在', ['%d' % (info_x + 3 * i + 1) for i in range(6)], ['59', '62', '65', '68', '71', '74'])

    # init_check_mode：把可用的項目反白；第 5 項（宣告待確認）也在迴圈裡
    reads = dict(window_reads(a))
    reads.update({L.my_sit: 2, sym(a, '_check_number'): 6, sym(a, '_current_check'): 4, sym(a, '_input_mode'): 3,
                  L.flag(2, 2): 1, L.flag(2, 5): 1})
    m = Machine(a, '_init_check_mode', [], reads).run()
    shown = [(args[1], args[2], big5(a, args[3], 4)) for args in m.called('_wmvaddstr') if big5(a, args[3], 4).strip()]
    check('可以碰、宣告待確認時反白的項目', shown, [(14, 1, '無'), (14, 7, '碰'), (14, 16, '聽')])
    check('　反白用的屬性', [hex(args[1]) for args in m.called('_wattron')], ['0x40000'])
    check('　游標的欄（選到第 4 項時）', dict(m.writes).get(sym(a, '_check_x')), 13)

    section('附錄 E：立直棒（show_cardbar）')
    glyph_at = {sym(a, '_mj_item') + 5 * i: i for i in range(60, 64)}
    black_on_red, red_on_black = (0, 1), (1, 0)                # （前景, 背景）
    formulas = {
        0: ('自己', lambda n, i: (15, 10 + 2 * (16 - n + i)), 60, 8, black_on_red),
        1: ('下家', lambda n, i: (n + 1 - i, 48), 61, 1, red_on_black),
        2: ('對家', lambda n, i: (2, 10 + 2 * (n - i)), 62, 1, red_on_black),
        3: ('上家', lambda n, i: (i + 16 - n, 4), 63, 8, black_on_red),
    }
    screen = {
        0: lambda n, i: (15, 12 + 2 * (16 - n + i)),
        1: lambda n, i: (17 - (16 - n + i), 50),
        2: lambda n, i: (2, 44 - 2 * (16 - n + i)),
        3: lambda n, i: (16 - n + i, 6),
    }
    my_sit = 2
    for rel, (who, formula, item, pair, colour) in formulas.items():
        seat = (my_sit - 1 + rel) % 4 + 1
        good_window = good_screen = True
        attrs, glyphs, extra = set(), set(), []
        for n in (16, 13, 10, 7, 4, 1):
            reads = dict(window_reads(a))
            reads.update({L.my_sit: my_sit, sym(a, '_screen_mode'): 2, L.field(seat, 0x20): n})
            m = Machine(a, '_show_cardbar', [seat], reads).run()
            if n == 16:
                trace(m)
            moves = [(args[1], args[2]) for args in m.called('_wmove')]
            drawn = [args[1] for args in m.called('_waddnstr')]
            attrs |= {args[1] for args in m.called('_wattron')}
            glyphs |= {glyph_at.get(g, a.cstr(g)) for g in drawn[:n]}
            extra = [(moves[k], a.cstr(drawn[k])) for k in range(n, len(drawn))]
            good_window &= moves[:n] == [formula(n, i) for i in range(n)]
            good_screen &= [(r + table_y, c + table_x) for r, c in moves[:n]] == [screen[rel](n, i) for i in range(n)]
        check('%s：牌桌視窗內的位置符合附錄 E 的式子（暗手 16、13、10、7、4、1 張）' % who, good_window)
        check('%s：換成畫面座標符合規格的式子' % who, good_screen)
        check('%s：字元是 mj_item 的第幾項' % who, sorted(glyphs), [item])
        check('%s：顏色（前景, 背景）；0 是黑、1 是紅' % who, [pairs.get(v >> 8) for v in attrs], [colour])
        if primary:
            check('%s：色彩配對的編號' % who, [v >> 8 for v in attrs], [pair])
        if rel == 0:
            check('自己：畫完之後另外寫的字（視窗位置, 字）', extra, [((15, 43), 'A ')])
        else:
            check('%s：沒有另外寫字' % who, extra, [])
    reads = dict(window_reads(a))
    reads.update({L.my_sit: my_sit, sym(a, '_screen_mode'): 1, L.field(2, 0x20): 16})
    m = Machine(a, '_show_cardbar', [2], reads).run()
    check('不在打牌畫面（screen_mode 為 1）時什麼都不畫', m.calls, [])

    section('附錄 E：別家摸到的牌以牌面畫出（show_newcard 的第 4 種顯示）')
    for rel, who, expect in ((1, '下家', (0, 50)), (2, '對家', (0, 9)), (3, '上家', (17, 0))):
        seat = (my_sit - 1 + rel) % 4 + 1
        reads = dict(window_reads(a))
        reads.update({L.my_sit: my_sit, sym(a, '_current_card'): 5})
        m = Machine(a, '_show_newcard', [seat, 4], reads).run()
        args = m.called('_show_card')[0]                      # show_card(視窗, 牌, 欄, 列, 方向)
        check('%s：視窗、牌、（列, 欄）' % who, (window_name(a, args[0]), args[1], (args[3], args[2])),
              ('_table_win', 5, expect))
        check('　換成畫面座標', (args[3] + table_y, args[2] + table_x), {1: (0, 52), 2: (0, 11), 3: (17, 2)}[rel])


# ---------------------------------------------------------------- 附錄 G

LISTEN_FUNCS = ('_check_listen', '_process_listen', '_show_cardbar', '_check_tai53', '_check_tai54')
COMPARED = ('_check_listen', '_process_listen', '_check_newcard', '_check_card', '_write_check',
            '_check_tai53', '_check_tai54')
BARS = b''.join(ch.encode('cp950').ljust(5, b'\0') for ch in '▂▊▄▎')


def signature(a, func):
    """不受處理器影響的特徵：呼叫的對象、用到的全域變數、欄位位移、字串、比較的常數。"""
    calls, names, disps, strings, consts = Counter(), set(), set(), set(), set()
    state = {}
    for ins in a.instructions(func):
        notes = a.annotate(ins, state)
        is_call = ins.mnemonic == 'call'
        if is_call:
            name = notes[0] if notes else '?'
            calls['libc' if name.startswith('__DYNAMIC') else name] += 1
            continue
        if a.branch_target(ins) is not None:
            continue
        quoted = [n for n in notes if n[:1] in '\'"']
        if quoted:
            strings.update(quoted)
        else:
            for note in notes:
                name, _, offset = note.partition('+')
                names.add(name)
                if offset:
                    disps.add(int(offset, 16))
        if a.sparc:
            hit = re.search(r'\[(%\w+)\+(0x[0-9a-f]+|\d+)\]', ins.op_str)
            if hit and hit.group(1) not in ('%fp', '%sp') and not notes:
                disps.add(int(hit.group(2), 0))
            hit = re.match(r'(%\w+), (0x[0-9a-f]+|\d+)$', ins.op_str) if ins.mnemonic == 'cmp' else None
            if hit:
                consts.add(int(hit.group(2), 0))
        else:
            hit = re.search(r'\[([^\]]+)\]', ins.op_str)
            if hit and 'ebp' not in hit.group(1) and 'esp' not in hit.group(1):
                tail = re.search(r'\+ (0x[0-9a-f]+|\d+)$', hit.group(1))
                if tail and int(tail.group(1), 0) < a.text_vma:
                    disps.add(int(tail.group(1), 0))
            hit = re.search(r', (0x[0-9a-f]+|\d+)$', ins.op_str) if ins.mnemonic == 'cmp' else None
            if hit:
                consts.add(int(hit.group(1), 0))
    consts.discard(0)
    return {'呼叫': dict(sorted(calls.items())), '全域變數': sorted(names), '欄位位移': sorted(disps),
            '字串': sorted(strings), '比較的常數': sorted(consts)}


def appendix_g(p4, p3):
    section('附錄 G：版本之間的比對')
    p3sun = load('QKMJ/qkmj95p3/qkmj95p3-sun')
    p6 = load('QKMJ/qkmj95p6-sunos')
    p5 = open(os.path.join(LEGACY, 'qkmj95p5-linux'), 'rb').read()
    p5crlf = open(os.path.join(LEGACY, 'QKMJ', 'qkmj95p5-linux'), 'rb').read().replace(b'\r\n', b'\n')
    check('legacy/QKMJ/qkmj95p5-linux 還原 0D 0A 之後與 legacy/qkmj95p5-linux 相同', p5crlf == p5)

    def functions(a):
        return {name for _, name in a.text_syms}

    for label, a in (('0.95p3', p3), ('0.95p4', p4), ('0.95p6', p6)):
        check('%s 有符號表，聽牌相關的函式都在' % label, all(f in functions(a) for f in LISTEN_FUNCS))
    check('0.95p5（Linux）沒有符號表', b'_check_listen' in p5 or b'check_listen' in p5, False)

    different = [f for f in COMPARED if signature(p4, f) != signature(p6, f)]
    if VERBOSE or different:
        for f in COMPARED:
            print('         %s' % f)
            print('           0.95p4 %s' % signature(p4, f))
            print('           0.95p6 %s' % signature(p6, f))
    check('0.95p6（SPARC）與 0.95p4 特徵不同的函式', different, [])

    for label, data in (('0.95p3', p3.raw), ('0.95p4', p4.raw), ('0.95p5', p5), ('0.95p6', p6.raw)):
        check('%s：有訊息格式「320%%c」' % label, b'320%c\0' in data)
        check('%s：有立直棒的四個字元（連續四筆，每筆 5 位元組）' % label, BARS in data)
    for label, a in (('0.95p3', p3), ('0.95p4', p4), ('0.95p6', p6)):
        check('%s：台型表第 53、54 項' % label, (tai_entry(a, 53), tai_entry(a, 54)), (('立直', 1), ('天聽', 8)))
    first = p5.find('立直'.encode('cp950').ljust(20, b'\0') + struct.pack('<i', 1))
    second = p5.find('天聽'.encode('cp950').ljust(20, b'\0') + struct.pack('<i', 8))
    check('0.95p5：台型表有「立直」1 台，下一筆（28 位元組之後）是「天聽」8 台', first > 0 and second - first == 28)

    mark = '相公'.encode('cp950')
    check('內建的規則說明裡有「相公」：0.95p3、0.95p4、0.95p5、0.95p6',
          [mark in data for data in (p3.raw, p4.raw, p5, p6.raw)], [False, True, True, True])
    check('0.95p3 的 SunOS 版已有說明的函式', '_show_help' in functions(p3sun) and mark in p3sun.raw)

    ctype = {'_isalnum', '_isalpha', '_isascii', '_iscntrl', '_isdigit', '_isgraph', '_islower', '_isprint',
             '_ispunct', '_isspace', '_isupper', '_isxdigit', '_toascii'}
    check('0.95p6 SunOS 版比 0.95p3 SunOS 版少的函式', sorted(functions(p3sun) - functions(p6)), [])
    check('0.95p6 SunOS 版比 0.95p3 SunOS 版多的函式都是字元分類函式', functions(p6) - functions(p3sun), ctype)
    check('0.95p4 FreeBSD 版比 0.95p3 FreeBSD 版少的函式', sorted(functions(p3) - functions(p4)), [])
    check('0.95p4 FreeBSD 版比 0.95p3 FreeBSD 版多的函式', sorted(functions(p4) - functions(p3)),
          ['_MD5Final', '_MD5Init', '_MD5Update', '_ansitoattr', '_begin_help', '_crypt_md5', '_draw_playing_title',
           '_get_help_node', '_init_help', '_mywrefresh', '_print_page', '_show_help', '_wattroff', '_wattron'])


def main():
    p4 = load('QKMJ/qkmj95p4/qkmj95p4-freebsd')
    print('對象：legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd（%s）' % ('已在記憶體中還原 0D 0A' if p4.restored else '原樣'))
    L = Layout(p4)
    appendix_b(p4, L, True)
    appendix_e(p4, L, True)

    # 0.95p3 的編譯器與 curses 函式庫都和 0.95p4 不同，指令無法逐道比對，
    # 所以用同一組輸入再模擬執行一次，檢查行為是否相同。
    p3 = load('QKMJ/qkmj95p3/qkmj95p3-freebsd')
    before = results['不符']
    print('\n' + '=' * 72)
    print('附錄 G：對 legacy/QKMJ/qkmj95p3/qkmj95p3-freebsd 重跑附錄 B、E 的檢查')
    print('=' * 72)
    L3 = Layout(p3)
    appendix_b(p3, L3, False)
    appendix_e(p3, L3, False)
    print('\n' + '=' * 72)
    check('0.95p3 重跑附錄 B、E 的檢查，不符的項數', results['不符'] - before, 0)
    appendix_g(p4, p3)
    print('\n相符 %d 項，不符 %d 項' % (results['相符'], results['不符']))
    sys.exit(1 if results['不符'] else 0)


if __name__ == '__main__':
    main()
