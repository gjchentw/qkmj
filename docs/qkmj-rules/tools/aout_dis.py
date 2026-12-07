#!/usr/bin/env python3
"""讀取 legacy/ 下的 a.out 執行檔：還原、列符號、反組譯函式、找字串。

legacy/QKMJ/ 底下的執行檔每個換列位元組（0A）前面都被多插了一個 0D。這支工具只在
記憶體中把 0D 0A 換回 0A，不會改動檔案；還原之後用 a.out 標頭檢查各段長度加上符號表、
字串表是否剛好等於檔案長度，不吻合就不繼續。

支援兩種格式：i386 的 a.out（FreeBSD、NetBSD、BSDI、Linux，小端序）與 SunOS 的
SPARC a.out（大端序）。需要 Python 的 capstone 套件。建議在容器裡執行，例如：

  docker run --rm -v "$PWD:/repo:ro" -w /repo debian:bookworm-slim bash -c \\
    'apt-get update -qq && apt-get install -y -qq python3 python3-capstone >/dev/null &&
     python3 docs/qkmj-rules/tools/aout_dis.py legacy/QKMJ/qkmj95p4/qkmj95p4-freebsd dis _check_listen'

用法：
  aout_dis.py <執行檔> info              標頭、各段的位址與符號數
  aout_dis.py <執行檔> syms [關鍵字]     列出符號（位址、型別、名稱）
  aout_dis.py <執行檔> dis <函式>        反組譯一個函式，位址換回符號與 Big5 字串
  aout_dis.py <執行檔> strings <關鍵字> [--full]  找出含有關鍵字的 Big5 字串
"""
import bisect
import re
import struct
import sys

from capstone import CS_ARCH_SPARC, CS_ARCH_X86, CS_MODE_32, CS_MODE_BIG_ENDIAN, Cs

JUNK = ('gcc2_compiled.', '___gnu_compiled_c')


class Aout:
    def __init__(self, path):
        raw = open(path, 'rb').read()
        self.path = path
        self.restored = False
        self.sparc = raw[:4] == b'\x81\x03\x01\x0b'
        self.endian = '>' if self.sparc else '<'
        if not self._consistent(raw):
            fixed = raw.replace(b'\r\n', b'\n')
            if not self._consistent(fixed):
                raise SystemExit('%s：不是可辨識的 a.out，或還原後各段長度仍與檔案長度不符' % path)
            raw = fixed
            self.restored = True
        self.raw = raw
        header = struct.unpack(self.endian + '8I', raw[:32])
        self.a_text, self.a_data, self.a_bss, self.a_syms, self.entry = header[1:6]
        self.text_vma = 0x2000 if self.sparc else 0x1000      # 標頭算在程式段裡，檔案位移 0 對應這個位址
        self.data_vma = self.text_vma + self.a_text
        self.bss_vma = self.data_vma + self.a_data
        self.end = self.bss_vma + self.a_bss
        symoff = self.a_text + self.a_data + header[6] + header[7]
        stroff = symoff + self.a_syms
        self.syms = []
        for i in range(self.a_syms // 12):
            strx, typ, _other, _desc, value = struct.unpack(
                self.endian + 'IBBHI', raw[symoff + 12 * i: symoff + 12 * i + 12])
            if typ & 0xe0:
                continue                                       # 除錯用的符號
            end = raw.find(b'\0', stroff + strx)
            self.syms.append((value, typ, raw[stroff + strx:end].decode('latin-1')))
        self.by_name = {}
        for value, _typ, name in self.syms:
            self.by_name.setdefault(name, value)
        self.text_syms = sorted({(v, n) for v, t, n in self.syms
                                 if (t & 0x1e) == 4 and self.text_vma <= v < self.data_vma
                                 and n not in JUNK and not n.endswith('.o')})
        self.addr_syms = sorted({(v, n) for v, t, n in self.syms
                                 if (t & 0x1e) in (4, 6, 8) and v >= self.text_vma
                                 and n not in JUNK and not n.endswith('.o')})
        self.exact = {v for v, _ in self.addr_syms}
        self.md = Cs(CS_ARCH_SPARC, CS_MODE_BIG_ENDIAN) if self.sparc else Cs(CS_ARCH_X86, CS_MODE_32)

    def _consistent(self, raw):
        if len(raw) < 32:
            return False
        h = struct.unpack(self.endian + '8I', raw[:32])
        stroff = h[1] + h[2] + h[6] + h[7] + h[4]
        if stroff + 4 > len(raw):
            return False
        strsz = struct.unpack(self.endian + 'I', raw[stroff:stroff + 4])[0]
        return stroff + strsz == len(raw)

    # ---- 位址 ----

    def off(self, vma):
        return vma - self.text_vma            # 程式段與資料段在檔案裡是連續的

    def in_file(self, vma):
        return self.text_vma <= vma < self.bss_vma

    def sym_for(self, vma):
        """不大於 vma 的最近一個符號，寫成「名稱」或「名稱+位移」。"""
        i = bisect.bisect_right(self.addr_syms, (vma, '\xff')) - 1
        if i < 0:
            return None
        value, name = self.addr_syms[i]
        if vma - value > 0x4000:
            return None
        return name if value == vma else '%s+%#x' % (name, vma - value)

    def cstr(self, vma, limit=160):
        """位址上的 Big5 字串；不是可列印的字串時回傳 None。"""
        if not self.in_file(vma):
            return None
        start = self.off(vma)
        end = self.raw.find(b'\0', start, start + limit)
        if end < 0 or end - start < 2:
            return None
        try:
            text = self.raw[start:end].decode('cp950')
        except UnicodeDecodeError:
            return None
        if all(ch >= ' ' or ch in '\n\t\x1b' for ch in text):
            return text
        return None

    def word(self, vma):
        return struct.unpack(self.endian + 'I', self.raw[self.off(vma):self.off(vma) + 4])[0]

    def func_range(self, name):
        start = self.by_name[name]
        i = bisect.bisect_right(self.text_syms, (start, '\xff'))
        end = self.text_syms[i][0] if i < len(self.text_syms) else self.data_vma
        return start, end

    # ---- 反組譯 ----

    def branch_target(self, ins):
        """分支指令的目標位址；不是分支回傳 None，目標不是常數（跳躍表）回傳 -1。"""
        m = ins.mnemonic
        if self.sparc:
            if m == 'jmp':
                return -1
            if not (m.startswith('b') or m.startswith('fb')):
                return None
        elif not m.startswith('j'):
            return None
        hit = re.search(r'(?:^|, )(0x[0-9a-f]+|\d+)$', ins.op_str)
        return int(hit.group(1), 0) if hit else -1

    def instructions(self, name):
        """函式的指令，到函式結尾的返回指令為止（之後是放在程式段裡的字串）。

        結尾是第一個「位址不小於目前看過最遠的分支目標」的返回指令。函式裡有跳躍表時
        無法得知分支目標，改取範圍內最後一個返回指令。"""
        start, end = self.func_range(name)
        out = list(self.md.disasm(self.raw[self.off(start):self.off(end)], start))
        far, indirect, first, last = start, False, None, None
        for i, ins in enumerate(out):
            target = self.branch_target(ins)
            if target == -1:
                indirect = True
            elif target is not None:
                far = max(far, target)
            if ins.mnemonic in ('ret', 'retl'):
                last = i + 1 if self.sparc else i      # SPARC 延遲槽裡的那一道指令也算在內
                if first is None and ins.address >= far:
                    first = last
        cut = last if indirect else first
        if cut is None:
            cut = last
        return out if cut is None else out[:cut + 1]

    def annotate(self, ins, state):
        """把指令裡的位址換成符號名稱與字串。state 用來記住 SPARC 暫存器裡的位址。"""
        notes = []

        def address(value):
            if not (self.text_vma <= value < self.end):
                return
            name = self.sym_for(value)
            if name:
                notes.append(name)
            is_branch = ins.mnemonic.startswith(('j', 'call', 'b'))
            if not is_branch:
                text = self.cstr(value)
                if text:
                    notes.append(repr(text))

        if not self.sparc:
            for m in re.finditer(r'0x[0-9a-f]+', ins.op_str):
                address(int(m.group(0), 16))
            return notes

        # SPARC：位址分成 sethi（高 22 位元）與之後的 or、add 或存取指令（低 10 位元）兩步。
        # state 記住每個暫存器目前裝的位址；暫存器被別的指令改寫之後就不再可信。
        mnem, ops = ins.mnemonic, ins.op_str
        pending = state.get('call')
        if pending is not None:                         # 呼叫在延遲槽之後才生效
            if pending == 0:
                for reg in [r for r in state if r[:2] in ('%o', '%g')]:
                    del state[reg]
                del state['call']
            else:
                state['call'] = pending - 1
        dest = None
        hit = re.search(r'(%\w+)$', ops)
        stores = ('st', 'stb', 'sth', 'std', 'cmp', 'tst')
        if hit and mnem not in stores and self.branch_target(ins) is None and mnem != 'call':
            dest = hit.group(1)
        if mnem == 'sethi':
            m = re.match(r'(0x[0-9a-f]+|\d+), (%\w+)', ops)
            if m:
                state[m.group(2)] = int(m.group(1), 0) << 10
            return notes
        if mnem == 'call':
            for m2 in re.finditer(r'0x[0-9a-f]+', ops):
                address(int(m2.group(0), 16))
            state['call'] = 1
            return notes
        if mnem in ('save', 'restore'):
            state.clear()
            return notes
        value = None
        if mnem in ('or', 'add'):
            m = re.match(r'(%\w+), (0x[0-9a-f]+|\d+), (%\w+)$', ops)
            if m and m.group(1) in state:
                value = state[m.group(1)] + int(m.group(2), 0)
                # or 一定是在補位址的低位；add 也可能只是迴圈變數加常數，所以只在剛好
                # 落在符號起點時才當成位址（state 是照指令順序記的，不追蹤分支）
                if mnem == 'or' or value in self.exact:
                    address(value)
                else:
                    value = None
        elif mnem in ('ld', 'ldub', 'ldsb', 'lduh', 'ldsh', 'st', 'stb', 'sth'):
            m = re.search(r'\[(%\w+)\+(0x[0-9a-f]+|\d+)\]', ops)
            if m and m.group(1) in state:
                address(state[m.group(1)] + int(m.group(2), 0))
        if dest:
            if value is not None:
                state[dest] = value
            else:
                state.pop(dest, None)
        return notes

    def dis(self, name):
        state = {}
        lines = []
        for ins in self.instructions(name):
            notes = self.annotate(ins, state)
            lines.append('%6x: %-7s %-38s %s' % (
                ins.address, ins.mnemonic, ins.op_str, ('; ' + ' | '.join(notes)) if notes else ''))
        return lines

    def strings(self, keyword):
        data = self.raw[:self.a_text + self.a_data]
        for m in re.finditer(rb'[^\0]{2,}', data):
            try:
                text = m.group(0).decode('cp950')
            except UnicodeDecodeError:
                continue
            if keyword in text:
                yield self.text_vma + m.start(), text


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    a = Aout(sys.argv[1])
    command = sys.argv[2]
    if command == 'info':
        print('格式：%s a.out%s' % ('SPARC（大端序）' if a.sparc else 'i386（小端序）',
                                 '，已在記憶體中還原 0D 0A' if a.restored else ''))
        print('程式段 %#x–%#x，資料段 %#x–%#x，未初始化資料到 %#x，進入點 %#x' % (
            a.text_vma, a.data_vma, a.data_vma, a.bss_vma, a.end, a.entry))
        print('符號 %d 個，其中程式段的函式 %d 個' % (len(a.syms), len(a.text_syms)))
    elif command == 'syms':
        keyword = sys.argv[3] if len(sys.argv) > 3 else ''
        for value, typ, name in sorted(a.syms):
            if keyword in name and name not in JUNK:
                print('%8x %02x %s' % (value, typ, name))
    elif command == 'dis':
        for line in a.dis(sys.argv[3]):
            print(line)
    elif command == 'strings':
        full = '--full' in sys.argv
        for vma, text in a.strings(sys.argv[3]):
            shown = text if full or len(text) <= 200 else text[:200] + '…（共 %d 字，加 --full 看全文）' % len(text)
            print('%6x: %r' % (vma, shown))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
