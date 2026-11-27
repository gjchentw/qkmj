"""Compute legacy (0.94) tai for sample hands and compare with the spec.

Usage:
    python3 docs/qkmj-rules/tools/run_scoring_samples.py             # comparison list
    python3 docs/qkmj-rules/tools/run_scoring_samples.py --markdown  # table for scoring-samples.md

The script copies qkmjclient/ into a temporary directory and compiles
chkmake.c there together with scoring_harness.c; nothing in the repo is modified.
"""
import os
import shutil
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(TOOLS, '..', '..', '..'))
HERE = tempfile.mkdtemp(prefix='qkmj-scoring-')
CLIENT = os.path.join(HERE, 'qkmjclient')
shutil.copytree(os.path.join(REPO, 'qkmjclient'), CLIENT)
shutil.copy(os.path.join(TOOLS, 'scoring_harness.c'), os.path.join(HERE, 'harness.c'))

TAI = ['莊家', '門清', '自摸', '斷麼九', '一杯口', '杠上開花', '海底摸月', '河底撈魚', '搶杠',
       '東風', '南風', '西風', '北風', '紅中', '白板', '青發', '花牌',
       '東風東', '南風南', '西風西', '北風北', '春夏秋冬', '梅蘭菊竹', '全求人', '平胡',
       '混全帶麼', '三色同順', '一條龍', '二杯口', '三暗刻', '三杠子', '三色同刻',
       '門清自摸', '碰碰胡', '混一色', '純全帶麼', '混老頭', '小三元', '四暗刻', '四杠子',
       '大三元', '小四喜', '清一色', '字一色', '七搶一', '五暗刻', '清老頭',
       '大四喜', '八仙過海', '天胡', '地胡', '人胡', '連Ｎ拉Ｎ']

NAMES = {}
for i, n in enumerate(['一', '二', '三', '四', '五', '六', '七', '八', '九'], 1):
    NAMES[i] = n + '萬'
    NAMES[10 + i] = n + '索'
    NAMES[20 + i] = n + '筒'
NAMES.update({31: '東風', 32: '南風', 33: '西風', 34: '北風', 41: '紅中', 42: '白板', 43: '青發'})
FLOWERS = ['春', '夏', '秋', '冬', '梅', '蘭', '菊', '竹']
WIND = {1: '東', 2: '南', 3: '西', 4: '北'}


def tiles(text):
    out = []
    for tok in text.split():
        suit = tok[-1]
        for d in tok[:-1]:
            d = int(d)
            if suit == 'm':
                out.append(d)
            elif suit == 's':
                out.append(10 + d)
            elif suit == 'p':
                out.append(20 + d)
            elif suit == 'z':
                out.append(30 + d if d <= 4 else 36 + d)
            else:
                raise ValueError(tok)
    return out


def one(text):
    t = tiles(text)
    assert len(t) == 1, text
    return t[0]


def meld(kind, text):
    c = one(text)
    if kind == 'pong':
        return [2, c, c, c, 0, 0]
    if kind == 'chow':
        return [8, c, c + 1, c + 2, 0, 0]
    if kind == 'kang':
        return [3, c, c, c, c, 0]
    if kind == 'ankan':
        return [11, c, c, c, c, 0]
    if kind == 'kakan':
        return [12, c, c, c, c, 0]
    raise ValueError(kind)


MELD_NAME = {'pong': '碰', 'chow': '吃', 'kang': '明槓', 'ankan': '暗槓', 'kakan': '加槓'}

BASE = '234m 567p 345s 67s 99p'      # 13 concealed tiles, waits on 5s / 8s
PLAIN = '123m 456m 789s 234p 67p 66z'  # 16 concealed tiles, pair of 白板
TANYAO = '234m 567m 345p 67p 88s'    # 13 concealed tiles, all 2-8

# Defaults: prevailing wind East, dealer seat 1, winner seat 2 (door wind North),
# discard from seat 3, not the first round, not after a kang, wall not exhausted.
S = []


def add(sid, title, hand, win, expect, melds=(), flowers=(), tsumo=False, note='', **ctx):
    S.append(dict(id=sid, title=title, hand=hand, win=win, expect=expect, melds=list(melds),
                  flowers=list(flowers), tsumo=tsumo, note=note, ctx=ctx))


add('A01', '門清，胡別人的牌', PLAIN, '8p', {'門清': 1})
add('A02', '門清自摸', PLAIN, '8p', {'門清自摸': 3}, tsumo=True)
add('A03', '自摸（有碰牌）', '123m 456m 234p 67p 99s', '8p', {'自摸': 1}, melds=[('pong', '2s')], tsumo=True)
add('A04', '莊家連二莊胡牌', PLAIN, '8p', {'莊家': 1, '門清': 1, '連Ｎ拉Ｎ': 4}, dealer=2, cont=2)
add('A05', '斷麼九', TANYAO, '8p', {'斷麼九': 1}, melds=[('pong', '2s')])
add('A06', '平胡', '234m 567m 345p 678s 23s 99p', '4s', {'平胡': 2, '門清': 1})
add('A07', '一杯口', '223344m 567p 789s 45s 66z', '6s', {'一杯口': 1, '門清': 1})
add('A08', '二杯口', '223344m 556677p 78s 66z', '9s', {'二杯口': 2, '門清': 1})
add('A09', '三色同順（門清）', '234m 234s 234p 678m 56s 66z', '7s', {'三色同順': 2, '門清': 1})
add('A10', '三色同順（吃過牌）', '234m 234s 678m 56s 66z', '7s', {'三色同順': 1}, melds=[('chow', '2p')])
add('A11', '一條龍（門清）', '123456789m 234p 56s 66z', '7s', {'一條龍': 2, '門清': 1})
add('A12', '一條龍（吃過牌）', '123m 789m 234p 56s 66z', '7s', {'一條龍': 1}, melds=[('chow', '4m')])
add('A13', '碰碰胡', '888m 333p 77s 99m', '7s', {'碰碰胡': 4}, melds=[('pong', '2s'), ('pong', '5p')])
add('A14', '三暗刻', '111m 444p 777s 234m 56p 99s', '7p', {'三暗刻': 2, '門清': 1})
add('A15', '四暗刻', '111m 444p 777s 222p 56s 99m', '7s', {'四暗刻': 6, '門清': 1})
add('A16', '五暗刻（自摸）', '111m 444p 777s 222p 99s 55m', '9s', {'五暗刻': 8, '門清自摸': 3}, tsumo=True)
add('A17', '三杠子', '234m 56p 99s', '7p', {'三杠子': 2},
    melds=[('kang', '2s'), ('ankan', '8p'), ('kakan', '5m')])
add('A18', '四杠子', '56p 99s', '7p', {'四杠子': 6},
    melds=[('kang', '2s'), ('kang', '3p'), ('ankan', '8p'), ('kakan', '5m')])
add('A19', '三色同刻', '333s 333p 678m 45s 66z', '6s', {'三色同刻': 2}, melds=[('pong', '3m')])
add('A20', '混一色', '345m 678m 222z 23m 99m', '4m', {'混一色': 4}, melds=[('pong', '2m')])
add('A21', '清一色', '345m 678m 789m 23m 99m', '4m', {'清一色': 8}, melds=[('pong', '2m')])
add('A22', '混全帶麼（門清）', '123m 789m 12p 789s 111s 22z', '3p', {'混全帶麼': 2, '門清': 1})
add('A23', '混全帶麼（吃過牌）', '789m 12p 789s 111s 22z', '3p', {'混全帶麼': 1}, melds=[('chow', '1m')])
add('A24', '純全帶麼', '123m 789m 12p 789s 111s 99p', '3p', {'純全帶麼': 4, '門清': 1})
add('A25', '混老頭', '999s 222z 11p 66z', '1p', {'混老頭': 4}, melds=[('pong', '1m'), ('pong', '9p')])
add('A26', '混老頭（碰出的是字牌）', '999s 999p 11p 66z', '1p', {'混老頭': 4},
    melds=[('pong', '1m'), ('pong', '2z')])
add('A27', '清老頭', '999p 11s 99s', '1s', {'清老頭': 8, '三色同刻': 2},
    melds=[('pong', '1m'), ('pong', '9m'), ('pong', '1p')])
add('A28', '紅中', BASE, '8s', {'紅中': 1}, melds=[('pong', '5z')])
add('A29', '小三元', '666z 77z 234m 789s 56p', '7p', {'小三元': 4}, melds=[('pong', '5z')])
add('A30', '大三元', '777z 234m 56p 99s', '7p', {'大三元': 8}, melds=[('pong', '5z'), ('pong', '6z')])
add('A31', '東風（圈風）', BASE, '8s', {'東風': 1}, melds=[('pong', '1z')])
add('A32', '北風（門風）', BASE, '8s', {'北風': 1}, melds=[('pong', '4z')])
add('A33', '東風東（圈風與門風都是東）', BASE, '8s', {'東風東': 2}, melds=[('pong', '1z')], door=1)
add('A34', '北風北（圈風與門風都是北）', BASE, '8s', {'北風北': 2}, melds=[('pong', '4z')], wind=4)
add('A35', '小四喜', '44z 234m 56p', '7p', {'小四喜': 8},
    melds=[('pong', '1z'), ('pong', '2z'), ('pong', '3z')])
add('A36', '大四喜', '56p 99s', '7p', {'大四喜': 16},
    melds=[('pong', '1z'), ('pong', '2z'), ('pong', '3z'), ('pong', '4z')])
add('A37', '字一色（門清）', '111z 222z 333z 555z 66z 77z', '6z',
    {'字一色': 8, '小三元': 4, '東風': 1, '門清': 1, '四暗刻': 6})
add('A38', '字一色（碰出兩組）', '333z 555z 66z 77z', '6z', {'字一色': 8, '小三元': 4, '東風': 1},
    melds=[('pong', '1z'), ('pong', '2z')])
add('A39', '花牌（門風為北，有冬、竹、春）', TANYAO, '8p', {'斷麼九': 1, '花牌': 2},
    melds=[('pong', '2s')], flowers=[0, 3, 7])
add('A40', '春夏秋冬', TANYAO, '8p', {'斷麼九': 1, '春夏秋冬': 2}, melds=[('pong', '2s')], flowers=[0, 1, 2, 3])
add('A41', '梅蘭菊竹', TANYAO, '8p', {'斷麼九': 1, '梅蘭菊竹': 2}, melds=[('pong', '2s')], flowers=[4, 5, 6, 7])
add('A42', '全求人', '5m', '5m', {'全求人': 2},
    melds=[('chow', '2m'), ('chow', '5p'), ('pong', '2s'), ('chow', '3s'), ('pong', '9p')])
add('A43', '杠上開花（暗槓後補牌自摸）', BASE, '8s', {'杠上開花': 1, '門清自摸': 3},
    melds=[('ankan', '2s')], tsumo=True, in_kang=1)
add('A44', '海底摸月', '123m 456m 234p 67p 99s', '8p', {'自摸': 1, '海底摸月': 1},
    melds=[('pong', '2s')], tsumo=True, card_point=128)
add('A45', '河底撈魚', '123m 456m 234p 67p 99s', '8p', {'河底撈魚': 1}, melds=[('pong', '2s')], card_point=128)
add('A46', '天胡', PLAIN, '8p', {'天胡': 16, '莊家': 1, '門清自摸': 3}, tsumo=True, dealer=2, first_round=1)
add('A47', '地胡', PLAIN, '8p', {'地胡': 16, '門清自摸': 3}, tsumo=True, first_round=1)
add('A48', '人胡', PLAIN, '8p', {'人胡': 16, '門清': 1}, first_round=1)
add('A49', '暗槓後胡別人的牌（門清）', BASE, '8s', {'門清': 1}, melds=[('ankan', '2s')])
add('A50', '補花後自摸（沒有槓）', '123m 456m 234p 67p 99s', '8p', {'自摸': 1, '杠上開花': 1},
    melds=[('pong', '2s')], tsumo=True, in_kang=1, note='原版在亮花時也設定同一個旗標')
add('A51', '四暗刻（胡的牌與暗刻無關）', '111m 444p 777s 222p 56s 99m', '4s', {'四暗刻': 6, '門清': 1})
add('A52', '南風（圈風）', BASE, '8s', {'南風': 1}, melds=[('pong', '2z')], wind=2)
add('A53', '西風（門風）', BASE, '8s', {'西風': 1}, melds=[('pong', '3z')], door=3)
add('A54', '南風南（圈風與門風都是南）', BASE, '8s', {'南風南': 2}, melds=[('pong', '2z')], wind=2, door=2)
add('A55', '西風西（圈風與門風都是西）', BASE, '8s', {'西風西': 2}, melds=[('pong', '3z')], wind=3, door=3)
add('A56', '白板', BASE, '8s', {'白板': 1}, melds=[('pong', '6z')])
add('A57', '青發', BASE, '8s', {'青發': 1}, melds=[('pong', '7z')])
add('A58', '八張花都在同一家', TANYAO, '8p', {'斷麼九': 1, '春夏秋冬': 2, '梅蘭菊竹': 2},
    melds=[('pong', '2s')], flowers=[0, 1, 2, 3, 4, 5, 6, 7],
    note='規格另有八仙過海（集滿就可宣告）；這裡只看一般胡牌時花牌怎麼計')
add('B01', '平胡的條件（假設輪到的人與出牌者不同）', '234m 567m 345p 678s 23s 99p', '4s',
    {'平胡': 2, '門清': 1}, turn=4,
    note='實際牌局中不會出現這個狀態，只用來觀察原版其餘的平胡條件')


def build():
    rows = []
    for s in S:
        ctx = dict(sit=2, dealer=1, wind=1, cont=0, door=4, owner=3, turn=3, first_round=0, in_kang=0, card_point=100)
        if s['tsumo']:
            ctx['owner'] = 2
            ctx['turn'] = 2
        ctx.update(s['ctx'])
        hand = sorted(tiles(s['hand']))
        melds = [meld(k, t) for k, t in s['melds']]
        num = 16 - 3 * len(melds)
        assert len(hand) == num, (s['id'], len(hand), num)
        fl = [1 if i in s['flowers'] else 0 for i in range(8)]
        cards = hand + [0] * (17 - len(hand))
        mrows = melds + [[0] * 6] * (5 - len(melds))
        rows.append('  {"%s", %d,%d,%d,%d,%d,%d,%d,%d,%d,%d, %d, {%s}, %d, %d, {%s}, {%s}}' % (
            s['id'], ctx['sit'], ctx['dealer'], ctx['wind'], ctx['cont'], ctx['door'], ctx['owner'], ctx['turn'],
            ctx['first_round'], ctx['in_kang'], ctx['card_point'], num, ','.join(map(str, cards)), one(s['win']),
            len(melds), ','.join('{%s}' % ','.join(map(str, m)) for m in mrows), ','.join(map(str, fl))))
        s['resolved'] = ctx
    open(os.path.join(HERE, 'samples.inc'), 'w').write('struct sample samples[] = {\n' + ',\n'.join(rows) + '\n};\n')
    flags = ['-w', '-std=gnu89', '-fcommon', '-DNON_WINDOWS', '-Wno-return-mismatch',
             '-Wno-implicit-function-declaration', '-Wno-implicit-int', '-Wno-int-conversion', '-Wno-return-type']
    cmd = ['cc'] + flags + ['-I', CLIENT, '-I', HERE, os.path.join(CLIENT, 'chkmake.c'),
                            os.path.join(HERE, 'harness.c'), '-o', os.path.join(HERE, 'harness')]
    subprocess.run(cmd, check=True)
    out = subprocess.run([os.path.join(HERE, 'harness')], capture_output=True, text=True).stdout
    res = {}
    for ln in out.splitlines():
        p = ln.split()
        if p[1] == 'WIN':
            tai = {TAI[int(a.split(':')[0])]: int(a.split(':')[1]) for a in p[4:]}
            res[p[0]] = dict(state='WIN', total=int(p[3].split('=')[1]), tai=tai)
        else:
            res[p[0]] = dict(state=p[1], total=None, tai={})
    return res


def fmt(d):
    return '、'.join('%s %d' % (k, v) for k, v in d.items()) if d else '（沒有台）'


def describe(s):
    parts = []
    hand = sorted(tiles(s['hand']))
    parts.append('暗手：' + ' '.join(NAMES[c] for c in hand))
    if s['melds']:
        parts.append('牌組：' + '、'.join('%s%s' % (MELD_NAME[k], NAMES[one(t)]) for k, t in s['melds']))
    if s['flowers']:
        parts.append('花牌：' + ''.join(FLOWERS[i] for i in s['flowers']))
    ctx = s['resolved']
    how = '自摸' if s['tsumo'] else '胡別人打出的'
    parts.append('%s%s' % (how, NAMES[one(s['win'])]))
    extra = []
    if ctx['wind'] != 1:
        extra.append('%s風圈' % WIND[ctx['wind']])
    if ctx['door'] != 4:
        extra.append('門風%s' % WIND[ctx['door']])
    if ctx['dealer'] == ctx['sit']:
        extra.append('胡牌者是莊家' + ('，連莊數 %d' % ctx['cont'] if ctx['cont'] else ''))
    if ctx['first_round']:
        extra.append('第一輪')
    if ctx['in_kang']:
        extra.append('剛槓過或剛補花')
    if ctx['card_point'] == 128:
        extra.append('可摸張數為 0')
    if extra:
        parts.append('情境：' + '、'.join(extra))
    return '；'.join(parts)


if __name__ == '__main__':
    res = build()
    report = []
    for s in S:
        r = res[s['id']]
        exp_total = sum(s['expect'].values())
        same = r['state'] == 'WIN' and r['tai'] == s['expect']
        report.append(dict(id=s['id'], title=s['title'], desc=describe(s), expect=s['expect'], expect_total=exp_total,
                           legacy_state=r['state'], legacy=r['tai'], legacy_total=r['total'], same=same, note=s['note']))
    if '--markdown' in sys.argv:
        print('| 編號 | 樣本 | 手牌與情境 | 依規格 | 原版 0.94 | 結果 |')
        print('|---|---|---|---|---|---|')
        for x in report:
            if x['legacy_state'] == 'WIN':
                leg = '%s（共 %d 台）' % (fmt(x['legacy']), x['legacy_total'])
            elif x['legacy_state'] == 'HANG':
                leg = '程式卡住，沒有結果'
            else:
                leg = '判定不是胡牌'
            print('| %s | %s | %s | %s（共 %d 台） | %s | %s |' % (
                x['id'], x['title'], x['desc'], fmt(x['expect']), x['expect_total'], leg,
                '相同' if x['same'] else '不同'))
        sys.exit(0)
    for x in report:
        mark = 'OK ' if x['same'] else 'DIFF'
        leg = fmt(x['legacy']) if x['legacy_state'] == 'WIN' else x['legacy_state']
        print('%s %s %-22s spec[%2d] %s | legacy[%s] %s' % (mark, x['id'], x['title'], x['expect_total'], fmt(x['expect']),
                                                            x['legacy_total'], leg))
    covered = set()
    for x in report:
        covered |= set(x['expect'])
    missing = [t for t in TAI if t not in covered and t not in ('搶杠', '七搶一', '八仙過海')]
    print('tai types without a sample:', missing)
