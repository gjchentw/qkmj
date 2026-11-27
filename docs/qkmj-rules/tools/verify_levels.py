"""Re-derive the VIP level system from the 0.95p4+ server binary.

Usage: python3 docs/qkmj-rules/tools/verify_levels.py   (needs objdump with i386 ELF support)

Reads the repo copy (never writes to it), restores CRLF -> LF into a scratch
copy, disassembles with objdump and extracts the constants documented in
design.md appendix F.
"""
import os
import re
import subprocess
import sys

import tempfile

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SRC = os.path.join(REPO, 'legacy', 'QKMJ', 'server', 'mjgps-solaris_x86')
OUT = os.path.join(tempfile.mkdtemp(prefix='qkmj-verify-'), 'mjgps-x86.elf')

raw = open(SRC, 'rb').read()
fixed = raw.replace(b'\r\n', b'\n')
open(OUT, 'wb').write(fixed)
print('repo size', len(raw), 'restored size', len(fixed), 'CRLF pairs removed', len(raw) - len(fixed))

syms = {}
for ln in subprocess.run(['objdump', '-t', OUT], capture_output=True, text=True).stdout.splitlines():
    p = ln.split()
    if len(p) >= 4 and re.fullmatch('[0-9a-f]{8}', p[0]) and not p[-1].startswith('.'):
        syms[p[-1]] = (int(p[0], 16), int(p[-2], 16) if re.fullmatch('[0-9a-f]{8}', p[-2]) else 0)


def dis(name):
    a, size = syms[name]
    out = subprocess.run(['objdump', '-d', '--no-show-raw-insn', f'--start-address={a:#x}',
                          f'--stop-address={a + size:#x}', OUT], capture_output=True, text=True).stdout
    return out.splitlines()


LEVEL = syms['level'][0]
RECORD = syms['record'][0]
print('level @ %#x size %d, record @ %#x size %d' % (LEVEL, syms['level'][1], RECORD, syms['record'][1]))

# rodata for strings
RO_VMA, RO_OFF, RO_SIZE = 0x0805305c, 0xb05c, 0xb1a


def cstr(va):
    if not (RO_VMA <= va < RO_VMA + RO_SIZE):
        return None
    off = va - RO_VMA + RO_OFF
    e = fixed.find(b'\0', off)
    return fixed[off:e].decode('cp950', 'replace')


# 1. level table from init_variable
names = {}
vals = {}
lines = dis('init_variable')
pending = None
for ln in lines:
    m = re.search(r'pushl\s+\$0x([0-9a-f]+)', ln)
    if m:
        v = int(m.group(1), 16)
        if LEVEL <= v < LEVEL + 3600 and pending is not None:
            names[(v - LEVEL) // 36] = pending
            pending = None
        else:
            s = cstr(v)
            pending = s if s else None
    m = re.search(r'movl\s+\$0x([0-9a-f]+), 0x([0-9a-f]+)\b', ln)
    if m:
        v, addr = int(m.group(1), 16), int(m.group(2), 16)
        if LEVEL <= addr < LEVEL + 3600:
            idx, off = divmod(addr - LEVEL, 36)
            vals.setdefault(idx, {})[off] = v
    m = re.search(r'movl\s+\$0x([0-9a-f]+), 0x([0-9a-f]+)', ln)
    if m and int(m.group(2), 16) == syms['login_limit'][0]:
        print('login_limit =', int(m.group(1), 16))

print('\nlevel  name    exp     col3     base   tai')
table = {}
for idx in sorted(set(names) | set(vals)):
    v = vals.get(idx, {})
    row = (names.get(idx, '?'), v.get(0x14, 0), v.get(0x18), v.get(0x1c), v.get(0x20))
    table[idx] = row
    print(f'{idx:5d}  {row[0]:6s} {row[1]:7d} {row[2]!s:>8} {row[3]!s:>6} {row[4]!s:>5}')

expected = {
    0: ('一般', 0, 20000, 500, 200),
    1: ('錫卡', 5000, 30000, 600, 300),
    2: ('鐵卡', 10000, 50000, 1000, 500),
    3: ('銅卡', 20000, 100000, 1400, 700),
    4: ('銀卡', 50000, 250000, 2000, 1000),
    5: ('金卡', 100000, 500000, 3000, 1500),
    99: ('管理者', 0, 20000, 3000, 1500),
}
ok = table == expected
print('level table matches appendix F:', ok)

# 2. experience gain in process_message
pm = dis('process_message')
adds = [int(m.group(1), 16) for ln in pm
        for m in [re.search(r'addl\s+\$0x([0-9a-f]+), 0x%x\b' % (RECORD + 0x2c), ln)] if m]
print('exp increments (lose, same, win):', adds)
ok &= adds == [5, 10, 15]
incs = [ln for ln in pm if re.search(r'incl\s+0x%x\b' % (RECORD + 0x3c), ln)]
print('game_count incremented in the same handler:', len(incs) == 1)
ok &= len(incs) == 1

# 3. open-table clamps and join check constants
floor = [ln for ln in pm if re.search(r'cmpl\s+\$0x(1f3|c7), 0x1b[48]\(', ln)]
print('open-table minimum checks (base<500 -> 500, tai<200 -> 200):', len(floor))
ok &= len(floor) == 2
old = [ln for ln in pm if re.search(r'cmpl\s+\$0x(1f4|c8), 0x1b[48]\(', ln)]
print('old-client join restricted to 500/200:', len(old) == 2)
ok &= len(old) == 2
lvl4 = [ln for ln in pm if re.search(r'cmpl\s+\$0x4, 0x60\(', ln)]
print('join rule uses level <= 4 branch (next level limits):', len(lvl4) >= 1)
ok &= len(lvl4) >= 1

# 4. welcome_user: bailout and demotion
wu = dis('welcome_user')
has_floor = any(re.search(r'movl\s+\$0x4e20, -0x114\(%ebp\)', ln) for ln in wu)
has_margin = any('0xffffec78' in ln.lower() for ln in wu)
print('bailout: floor 20000 forced:', has_floor, '; threshold floor-5000:', has_margin)
ok &= has_floor and has_margin
dec = [ln for ln in wu if re.search(r'decl\s+0x%x\b' % (RECORD + 0x30), ln)]
print('demotion decrements level by one:', len(dec) == 1)
ok &= len(dec) == 1
up = [ln for ln in wu if re.search(r'cmpl\s+\$0x5, -0x110\(%ebp\)', ln)]
print('promotion loop covers levels 1..5:', len(up) == 1)
ok &= len(up) == 1

# 5. idle limits in gps_processing
gp = dis('gps_processing')
idle = sorted({int(m.group(1), 16) for ln in gp for m in [re.search(r'cmpl\s+\$0x([0-9a-f]+), -0x114\(%ebp\)', ln)] if m})
print('idle limits (seconds):', idle)
ok &= idle == [600, 1800]

print('\nALL CHECKS PASS' if ok else '\nMISMATCH')
sys.exit(0 if ok else 1)
