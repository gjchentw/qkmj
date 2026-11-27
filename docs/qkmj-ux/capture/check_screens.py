#!/usr/bin/env python3
"""用 legacy-screens/ 的快照核對 screen-matrix 規格的座標與字串，以及 client-shell 的游標位置。

  check_screens.py            只印出不符的項目與總結，有不符的項目時結束碼為 1
  check_screens.py --markdown 印成 Markdown 表格（legacy-screens/matrix-check.md 由此產生）

快照的欄位規則與原版相同：ASCII 字元佔 1 欄，其他字元佔 2 欄。座標寫成（列,欄），從 0 起算。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCREENS = os.environ.get('SCREENS', os.path.join(HERE, '..', 'legacy-screens'))
ROOT = os.path.join(HERE, '..', '..', '..', 'openspec')
SPEC = os.path.join(ROOT, 'changes', 'add-qkmj-uiux-baseline-specs',
                    'specs', 'qkmj-ux', 'screen-matrix', 'spec.md')
if not os.path.exists(SPEC):      # 封存之後規格會搬到 openspec/specs
    SPEC = os.path.join(ROOT, 'specs', 'qkmj-ux', 'screen-matrix', 'spec.md')

DASH50 = '-' * 50

_cache = {}


def cells(name):
    """快照 → 24 列，每列 80 格；全形字的右半格是 None。"""
    if name not in _cache:
        rows = []
        lines = open(os.path.join(SCREENS, name + '.txt'), encoding='utf-8').read().split('\n')
        for line in (lines + [''] * 24)[:24]:
            row = []
            for ch in line:
                row.append(ch)
                if ord(ch) >= 0x80:
                    row.append(None)
            row += [' '] * (80 - len(row))
            rows.append(row)
        _cache[name] = rows
    return _cache[name]


def width(text):
    return sum(1 if ord(ch) < 0x80 else 2 for ch in text)


def at(name, row, col, w):
    """取出（列,欄）起 w 欄的文字；起點落在全形字右半格時回傳「<半格>」。"""
    line = cells(name)[row]
    if line[col] is None:
        return '<半格>'
    return ''.join(ch for ch in line[col:col + w] if ch is not None)


def lines_of(name, col=2, right=76):
    """每一列從指定欄起到右邊界前的文字，用來比對訊息區的內容。
    大廳畫面的訊息區到欄 75，打牌畫面到欄 55。"""
    out = []
    for row in cells(name):
        text = ''.join(ch for ch in row[col:right] if ch is not None)
        out.append(text.rstrip())
    return out


def attrs(name):
    """attrs/<名稱>.txt → [(列, 起始欄, 結束欄, 屬性)]。"""
    path = os.path.join(SCREENS, 'attrs', name + '.txt')
    runs = []
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            m = re.match(r'\((\d+),(\d+)\)-\(\d+,(\d+)\)\t([^\t]*)\t', line)
            if m:
                runs.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)))
    return runs


def attr_at(name, row, col):
    for r, first, last, attr in attrs(name):
        if r == row and first <= col <= last:
            return attr
    return ''


def cursor(name):
    for line in open(os.path.join(SCREENS, 'cursors.tsv'), encoding='utf-8'):
        parts = line.rstrip('\n').split('\t')
        if parts[0] == name:
            row, col = parts[1].split(',')
            return int(row), int(col)
    return None


def spec_block(requirement):
    """規格中某條 requirement 底下第一個 text 區塊的各列。"""
    text = open(SPEC, encoding='utf-8').read()
    start = text.index('### Requirement: ' + requirement)
    block = text.index('```text\n', start) + len('```text\n')
    return text[block:text.index('```', block)].rstrip('\n').split('\n')


results = []     # (規格, requirement, 快照, 檢查內容, 是否相符, 實際內容)
current = ['', '']


def section(spec, requirement):
    current[0], current[1] = spec, requirement


def record(name, what, ok, actual=''):
    results.append((current[0], current[1], name, what, ok, actual))


def text(name, row, col, expected):
    actual = at(name, row, col, width(expected))
    record(name, '(%d,%d) 「%s」' % (row, col, expected), actual == expected, actual)


def blank(name, row, col, w=2):
    actual = at(name, row, col, w)
    record(name, '(%d,%d) 起 %d 欄是空白' % (row, col, w), actual.strip() == '', actual)


def column(name, col, rows, expected):
    rows = list(rows)
    bad = [r for r in rows if at(name, r, col, width(expected)) != expected]
    record(name, '欄 %d 的第 %s 列都是「%s」' % (col, span(rows), expected), not bad,
           '不符的列：%s' % bad if bad else '')


def has_attr(name, row, col, expected):
    actual = attr_at(name, row, col)
    record(name, '(%d,%d) 的屬性含「%s」' % (row, col, expected), expected in actual, actual or '無')


def no_attr(name, row, col, unwanted):
    actual = attr_at(name, row, col)
    record(name, '(%d,%d) 沒有「%s」' % (row, col, unwanted), unwanted not in actual, actual or '無')


def cursor_at(name, row, col):
    actual = cursor(name)
    record(name, '游標在 (%d,%d)' % (row, col), actual == (row, col), str(actual))


def pattern(name, row, col, w, regex):
    actual = at(name, row, col, w)
    record(name, '(%d,%d) 起 %d 欄符合 %s' % (row, col, w, regex),
           re.fullmatch(regex, actual) is not None, actual)


def line(name, expected, col=2):
    """訊息區有一列的內容剛好是 expected。"""
    record(name, '有一列是「%s」' % expected, expected in lines_of(name, col))


def line_matching(name, regex):
    found = any(re.fullmatch(regex, t) for t in lines_of(name))
    record(name, '有一列符合 %s' % regex, found)


def contains(name, chars):
    body = open(os.path.join(SCREENS, name + '.txt'), encoding='utf-8').read()
    missing = [ch for ch in chars if ch not in body]
    record(name, '畫面中出現 %s' % ' '.join(chars), not missing,
           '缺少：%s' % ''.join(missing) if missing else '')


def max_width(name, limit):
    body = open(os.path.join(SCREENS, name + '.txt'), encoding='utf-8')
    widest = max(width(t.rstrip('\n').rstrip()) for t in body)
    record(name, '每一列都不超過 %d 欄' % limit, widest <= limit, '最寬 %d 欄' % widest)


def consecutive(name, expected_lines, what, right=76):
    """訊息區有連續幾列與 expected_lines 完全相同。"""
    got = lines_of(name, 2, right)
    ok = any(got[i:i + len(expected_lines)] == expected_lines for i in range(len(got)))
    record(name, what, ok)


def source(what):
    record('—', what, None)


def span(rows):
    if len(rows) > 2 and rows == list(range(rows[0], rows[-1] + 1)):
        return '%d–%d' % (rows[0], rows[-1])
    return '、'.join(str(r) for r in rows)


# ======================================================================
# screen-matrix
# ======================================================================
SM = 'screen-matrix'
DEAL1 = 'play-101-deal-seat1'
LOBBY = 'account-09-registered'

section(SM, '原版格線與 2 欄字元規則')
max_width(DEAL1, 78)
text(DEAL1, 18, 56, '┼')
text(DEAL1, 18, 76, '┤')
max_width(LOBBY, 78)

section(SM, '使用的字元')
contains('play-104-discard-seat2', '─│┌┐└┘├┤┼┴')
contains(DEAL1, '□▉▇０５８＄：【】')
contains('play-104-discard-seat2', '（）')
contains(LOBBY, '◇★')

section(SM, '純 ASCII 模式的字元對照')
source('新專案的功能，原版沒有對應的畫面')

section(SM, '大廳畫面框架')
column(LOBBY, 0, list(range(0, 22)) + [23], '│')
column(LOBBY, 76, list(range(0, 22)) + [23], '│')
text(LOBBY, 22, 0, '├' + '─' * 37 + '┤')
text(LOBBY, 23, 2, '【對話】')
cursor_at(LOBBY, 23, 11)

section(SM, '打牌畫面框架')
FRAME_ROWS = [0, 2] + list(range(4, 12)) + list(range(13, 18)) + list(range(19, 24))
column(DEAL1, 0, FRAME_ROWS, '│')
column(DEAL1, 56, FRAME_ROWS, '│')
column(DEAL1, 76, FRAME_ROWS, '│')
text(DEAL1, 18, 0, '├' + '─' * 27 + '┼' + '─' * 9 + '┤')
text(DEAL1, 1, 56, '├────┼────┤')
text(DEAL1, 3, 56, '├────┴────┤')
text(DEAL1, 12, 56, '├' + '─' * 9 + '┤')
text(DEAL1, 0, 66, '│')
text(DEAL1, 2, 66, '│')
text(DEAL1, 23, 2, '【對話】 ')

section(SM, '訊息區的位置與捲動')
blank(LOBBY, 0, 2, 74)
text(LOBBY, 1, 2, '連往 QKMJ Server 127.0.0.1 7001')
blank(DEAL1, 19, 2, 54)
text(DEAL1, 20, 2, '<小華> 大家好，請多指教')
text('play-604-talk-sent-seat1', 21, 2, '<小明> 打牌中聊天')
text('play-610-stat-in-play', 19, 2, DASH50)
text('play-610-stat-in-play', 22, 2, '◇金額:33200 排名:無 上線次數:1 已玩局數:4')
text('lobby-27-message-wrap', 12, 2, '<長名字先生> ' + ('1234567890' * 7)[:61])
text('lobby-27-message-wrap', 13, 2, '23')
text('session-18-leave-during-play-host', 1, 2, '大頭 離開此桌，目前人數剩下 3 人')
blank('session-18-leave-during-play-host', 2, 2, 74)

section(SM, '輸入欄與提示的位置')
text('account-01-name-prompt', 23, 11, '請輸入你的名字：')
cursor_at('account-01-name-prompt', 23, 27)
text('account-03-name-typed', 23, 27, '小明')
cursor_at('account-03-name-typed', 23, 31)
text('lobby-25-input-full', 23, 11, ('1234567890' * 7)[:63])
blank('lobby-25-input-full', 23, 74, 2)
text('play-611-input-full', 23, 11, ('1234567890' * 5)[:42])
blank('play-611-input-full', 23, 54, 2)
text('play-122-win-seat1', 23, 11, '請按 <ENTER> 繼續......')
cursor_at('play-122-win-seat1', 23, 34)

section(SM, '公告分頁視窗')
source('fork 版伺服器把公告當一般訊息送出，不會觸發分頁；依原始碼 qkmjclient/screen.c:757–783')

section(SM, '資訊欄')
text(DEAL1, 0, 58, '東風東局')
text(DEAL1, 0, 68, '連 ０ 莊')
text(DEAL1, 2, 58, '門風：東')
text(DEAL1, 2, 68, '剩５８張')
text('play-201-deal-seat1', 0, 58, '東風南局')
text('play-401-deal-seat1', 0, 71, '２')
text('play-101-deal-seat3', 2, 64, '西')
source('連莊數 10 以上寫在 (0,70)、剩餘張數不足兩位時補「０」：依原始碼 qkmjclient/screen.c:664–670、844–875')

section(SM, '玩家名單')
text(DEAL1, 4, 58, '東家：小明')
text(DEAL1, 6, 58, '南家：小華')
text(DEAL1, 8, 58, '西家：阿土')
text(DEAL1, 10, 58, '北家：大頭')
text(DEAL1, 4, 74, '莊')
has_attr(DEAL1, 4, 74, '反白')
text(DEAL1, 5, 62, '＄40000')
text('play-201-deal-seat1', 6, 74, '莊')
has_attr('play-201-deal-seat1', 6, 74, '反白')
blank('play-201-deal-seat1', 4, 74, 2)
text('play-201-deal-seat1', 5, 62, '＄38900')

section(SM, '動作選擇列')
CHECK = 'play-108-discard-seat4'
text(CHECK, 13, 60, '0  1  2  3  4')
text(CHECK, 14, 60, '無 吃 碰 杠 胡')
has_attr(CHECK, 14, 60, '反白')
has_attr(CHECK, 14, 66, '反白')
no_attr(CHECK, 14, 63, '反白')
no_attr(CHECK, 14, 69, '反白')
no_attr(CHECK, 14, 72, '反白')
no_attr('play-109-pong-seat4', 14, 60, '反白')
no_attr('play-109-pong-seat4', 14, 66, '反白')

section(SM, '最近出牌框')
BOX = 'play-104-discard-seat2'
text(BOX, 15, 58, '┌───────┐')
text(BOX, 16, 58, '│上家打（四索）│')
text(BOX, 17, 58, '└───────┘')
text(BOX, 16, 68, '四索')
has_attr(BOX, 16, 68, '綠字')
text('play-104-discard-seat1', 16, 60, '玩')
text('play-104-discard-seat3', 16, 60, '對')
text('play-104-discard-seat4', 16, 60, '下')
blank('play-111-check-concealed-kong', 15, 58, 18)
blank('play-111-check-concealed-kong', 16, 58, 18)
blank('play-109-pong-seat4', 16, 58, 18)

section(SM, '吃法選擇框')
EAT = 'play-105-eat-choice'
text(EAT, 15, 58, '┌───────┐')
text(EAT, 16, 58, '│ 234 345 456  │')
text(EAT, 16, 61, '234')
text(EAT, 16, 65, '345')
text(EAT, 16, 69, '456')
text(EAT, 17, 58, '└───────┘')
blank('play-107-chow-seat2', 16, 58, 18)

section(SM, '牌面的直式與橫式')
text(DEAL1, 16, 12, '八')
text(DEAL1, 17, 12, '萬')
has_attr(DEAL1, 16, 12, '紅字')
text(DEAL1, 0, 14, '▉')
text(DEAL1, 1, 14, '▉')
has_attr(DEAL1, 0, 14, '綠字')
text(DEAL1, 2, 52, '▇▇')
has_attr(DEAL1, 2, 52, '綠字')
text('play-110-draw-prompt-seat1', 16, 45, '摸')
text('play-110-draw-prompt-seat1', 17, 45, '牌')
has_attr('play-110-draw-prompt-seat1', 16, 45, '反白')
has_attr('play-110-draw-prompt-seat1', 17, 45, '反白')
text('play-110-draw-prompt-seat1', 15, 52, '六索')

section(SM, '牌桌框')
text(DEAL1, 4, 10, '□' + '─' * 17 + '□')
column(DEAL1, 10, range(5, 13), '│')
column(DEAL1, 46, range(5, 13), '│')
text(DEAL1, 13, 10, '□' + '─' * 17 + '□')
blank(DEAL1, 5, 12, 34)

section(SM, '牌河')
text('play-104-discard-seat1', 5, 12, '四')
text('play-104-discard-seat1', 6, 12, '索')
blank('play-107-chow-seat1', 5, 12, 2)
text('play-108-discard-seat1', 5, 12, '西')
text('play-302-river-seat1', 5, 44, '三')
text('play-302-river-seat1', 6, 44, '萬')
blank('play-302-river-seat1', 7, 12, 34)
text('play-303-river-seat1', 7, 12, '七')
text('play-303-river-seat1', 8, 12, '索')
text('play-303-river-seat1', 9, 12, '九')
text('play-303-river-seat1', 10, 12, '萬')
source('無色彩模式下第 2、4 排以粗體顯示：依原始碼 qkmjclient/qkmj.c:285–310；'
       '原版的變數 color 固定為 1（qkmj.c:223），無色模式實際上不會啟用')

section(SM, '自己的手牌與選牌代號')
text(DEAL1, 15, 12, 'A B C D E F G H I J K L M N O P ')
text(DEAL1, 15, 45, 'Q')
text(DEAL1, 16, 12, '八八九九九四九一一七南北北紅白白')
blank(DEAL1, 16, 44, 1)
text(DEAL1, 16, 45, '青')
text(DEAL1, 17, 45, '發')
PONG1 = 'play-608-pong-after-talk'
blank(PONG1, 15, 16, 2)
text(PONG1, 15, 18, 'A B C D E F G H I J K L M ')
text(PONG1, 15, 45, 'N')
text(PONG1, 16, 18, '一二三四五六七八九北紅白白')
text(PONG1, 16, 45, '青')
text('play-120-second-pong-seat4', 15, 24, 'A B C D E F G H I J ')
text('play-120-second-pong-seat4', 15, 45, 'K')

section(SM, '自己的牌組')
text('play-107-chow-seat2', 15, 10, '┌─┐')
text('play-107-chow-seat2', 16, 10, '五四六')
text('play-107-chow-seat2', 17, 10, '索索索')
text('play-109-pong-seat4', 15, 10, '┌─┐')
text('play-109-pong-seat4', 16, 10, '西西西')
text('play-113-concealed-kong-seat1', 15, 10, '┌杠┐')
has_attr('play-113-concealed-kong-seat1', 15, 12, '反白')
text('play-113-concealed-kong-seat1', 16, 10, '▉九▉')
text('play-113-concealed-kong-seat1', 17, 10, '▉萬▉')
text('play-115-exposed-kong-seat3', 15, 10, '┌杠┐')
text('play-115-exposed-kong-seat3', 16, 10, '紅紅紅')
text('play-117-added-kong-seat4', 15, 10, '┌杠┐')
has_attr('play-117-added-kong-seat4', 15, 12, '反白')
text('play-117-added-kong-seat4', 16, 10, '西西西')
text('play-120-second-pong-seat4', 15, 16, '┌─┐')
text('play-120-second-pong-seat4', 16, 16, '五五五')

section(SM, '對家的牌區')
blank(DEAL1, 0, 10, 4)
text(DEAL1, 0, 14, '▉' * 16)
text(DEAL1, 1, 14, '▉' * 16)
blank(DEAL1, 0, 46, 6)
text('play-109-pong-seat2', 0, 42, '西西西')
text('play-109-pong-seat2', 1, 42, '風風風')
text('play-109-pong-seat2', 2, 42, '└─┘')
text('play-115-exposed-kong-seat1', 0, 42, '紅紅紅')
text('play-115-exposed-kong-seat1', 2, 42, '└杠┘')
has_attr('play-115-exposed-kong-seat1', 2, 44, '反白')
text('play-115-exposed-kong-seat1', 0, 14, '▉' * 13)
blank('play-115-exposed-kong-seat1', 0, 40, 2)
text('play-113-concealed-kong-seat3', 0, 42, '▉▉▉')
text('play-113-concealed-kong-seat3', 2, 42, '└杠┘')
text('play-117-added-kong-seat2', 2, 42, '杠─┘')
text('play-120-second-pong-seat2', 0, 36, '五五五西西西')
text('play-120-second-pong-seat2', 2, 36, '└─┘')

section(SM, '下家的牌區')
column(DEAL1, 52, range(2, 18), '▇▇')
blank(DEAL1, 0, 52, 4)
blank(DEAL1, 1, 52, 4)
CHOW1 = 'play-107-chow-seat1'
text(CHOW1, 17, 52, '五索')
text(CHOW1, 16, 52, '四索')
text(CHOW1, 15, 52, '六索')
text(CHOW1, 15, 50, '┌')
text(CHOW1, 16, 50, '│')
text(CHOW1, 17, 50, '└')
column(CHOW1, 52, range(2, 15), '▇▇')
text('play-115-exposed-kong-seat2', 16, 50, '杠')
has_attr('play-115-exposed-kong-seat2', 16, 50, '反白')
text('play-115-exposed-kong-seat2', 15, 52, '紅中')
text('play-113-concealed-kong-seat4', 15, 52, '▇▇')
text('play-113-concealed-kong-seat4', 16, 52, '▇▇')
text('play-113-concealed-kong-seat4', 16, 50, '杠')
text('play-120-second-pong-seat3', 12, 50, '┌五筒')
text('play-120-second-pong-seat3', 13, 50, '│五筒')
text('play-120-second-pong-seat3', 14, 50, '└五筒')

section(SM, '上家的牌區')
column(DEAL1, 2, range(0, 16), '▇▇')
blank(DEAL1, 16, 2, 4)
blank(DEAL1, 17, 2, 4)
CHOW3 = 'play-107-chow-seat3'
text(CHOW3, 0, 2, '五索┐')
text(CHOW3, 1, 2, '四索│')
text(CHOW3, 2, 2, '六索┘')
column(CHOW3, 2, range(3, 16), '▇▇')
text('play-115-exposed-kong-seat4', 1, 2, '紅中杠')
has_attr('play-115-exposed-kong-seat4', 1, 6, '反白')
text('play-113-concealed-kong-seat2', 0, 2, '▇▇┐')
text('play-113-concealed-kong-seat2', 1, 2, '▇▇杠')
text('play-113-concealed-kong-seat2', 2, 2, '▇▇┘')
text('play-120-second-pong-seat1', 3, 2, '五筒┐')
text('play-120-second-pong-seat1', 4, 2, '五筒│')
text('play-120-second-pong-seat1', 5, 2, '五筒┘')

section(SM, '其他玩家的新牌位置')
text('play-101-deal-seat4', 0, 52, '▇▇')
text('play-101-deal-seat2', 17, 2, '▇▇')
text('play-101-deal-seat3', 0, 11, '▉')
text('play-101-deal-seat3', 1, 11, '▉')
blank('play-104-discard-seat4', 0, 52, 4)
blank('play-104-discard-seat2', 17, 2, 4)
blank('play-104-discard-seat3', 0, 11, 2)
WIN1 = 'play-122-win-seat1'
text(WIN1, 0, 11, '九')
text(WIN1, 1, 11, '索')
text(WIN1, 0, 14, '東東四三二八七六五四三二一')
text('play-122-win-seat2', 1, 2, '九萬')
text('play-122-win-seat2', 0, 2, '▇▇')
text('play-122-win-seat4', 16, 52, '九萬')
text('play-122-win-seat4', 15, 52, '▇▇')
text('play-122-win-seat3', 0, 42, '九▉▉')
source('原版對家的暗槓在亮牌時翻開的是最左邊那張（上一項），上家與下家翻開的是中間那張；'
       '見 qkmjclient/screen.c:231–256，規格統一為中間那張')

section(SM, '花牌區')
text(DEAL1, 14, 20, '春')
has_attr(DEAL1, 14, 20, '粗體')
text(DEAL1, 3, 32, '秋')
text(DEAL1, 9, 8, '梅')
text(DEAL1, 12, 8, '竹')
text(DEAL1, 11, 48, '夏')
text('play-119-flower-drawn-seat1', 14, 26, '冬')
text('play-118-flower-after-kong-seat4', 14, 28, '梅蘭')
text('play-118-flower-after-kong-seat4', 14, 34, '竹')
text('play-118-flower-after-kong-seat2', 3, 26, '蘭梅')
text('play-118-flower-after-kong-seat2', 3, 22, '竹')

section(SM, '方位羅盤')
text(DEAL1, 20, 64, '┌西┐')
text(DEAL1, 21, 64, '北')
text(DEAL1, 21, 68, '南')
text(DEAL1, 22, 64, '└東┘')
has_attr(DEAL1, 22, 66, '反白')
no_attr(DEAL1, 20, 66, '反白')
has_attr('play-202-draw-prompt-seat1', 20, 66, '反白')
no_attr('play-202-draw-prompt-seat1', 22, 66, '反白')
has_attr('play-202-draw-prompt-seat2', 21, 68, '反白')
has_attr('play-202-draw-prompt-seat4', 21, 64, '反白')
text('play-101-deal-seat3', 22, 64, '└西┘')

section(SM, '思考時間')
text(DEAL1, 19, 64, ' 0:00')
text(DEAL1, 21, 58, ' 0:00')
text(DEAL1, 21, 71, '0:00')
text(DEAL1, 23, 64, ' 0:00')
pattern('play-122-win-seat3', 19, 64, 5, r' \d:\d\d')
pattern('play-122-win-seat3', 21, 71, 4, r'\d:\d\d')

section(SM, '每局開始的重畫範圍')
NEXT = 'play-201-deal-seat1'
blank(NEXT, 5, 12, 34)
blank(NEXT, 15, 6, 6)
text(NEXT, 15, 12, 'A B C D E F G H I J K L M N O P ')
column(NEXT, 2, range(0, 16), '▇▇')
text(NEXT, 20, 2, '<小華> 大家好，請多指教')
text(NEXT, 19, 64, ' 0:00')
text(NEXT, 23, 64, ' 0:00')

section(SM, '胡牌畫面')
text(WIN1, 5, 12, '阿土 胡牌')
has_attr(WIN1, 5, 18, '綠字')
text(WIN1, 5, 31, '小明 放槍')
text(WIN1, 6, 12, '紅中       1 台')
has_attr(WIN1, 6, 12, '黃字')
text(WIN1, 7, 12, '花牌       1 台')
text(WIN1, 11, 38, '共  2 台')
has_attr(WIN1, 11, 38, '紅字')
text(WIN1, 12, 36, '莊家  3 台')
SELF = 'play-204-win-self-draw-seat1'
text(SELF, 5, 12, '小華 自摸')
blank(SELF, 5, 31, 14)
text(SELF, 6, 12, '莊家       1 台')
text(SELF, 11, 12, '三暗刻     2 台')
text(SELF, 7, 30, '門清自摸   3 台')
text(SELF, 11, 38, '共 10 台')
blank(SELF, 12, 12, 34)
text('play-402-win-seat1', 8, 12, '連２拉２   4 台')
text('play-502-win-seat1', 12, 27, '莊家 連３拉３ 10 台')

section(SM, '金額統計畫面')
MONEY = 'play-123-settle-seat1'
text(MONEY, 6, 24, '金 額 統 計')
has_attr(MONEY, 6, 24, '粗體')
text(MONEY, 8, 12, '東家：  40000 -    1100 =   38900')
text(MONEY, 9, 12, '南家：  40000 +       0 =   40000')
text(MONEY, 10, 12, '西家：  40000 +    1100 =   41100')
text(MONEY, 11, 12, '北家：  40000 +       0 =   40000')
blank(MONEY, 5, 12, 34)
text('play-205-settle-seat1', 9, 12, '南家：  40000 +    7500 =   47500')

section(SM, '海底流局畫面')
DRAWN = 'play-304-exhausted-seat1'
text(DRAWN, 8, 24, '海 底 流 局')
blank(DRAWN, 5, 12, 34)
blank(DRAWN, 8, 12, 12)
text(DRAWN, 23, 11, '請按 <ENTER> 繼續......')

section(SM, '名單類回應的格式')
consecutive('lobby-05-player-lurker', [
    '-------------    目前上線使用者    ---------------', '小明  小華  阿土  大頭', DASH50, '共 4 人'],
    '/PLAYER 的四列與規格相同')
consecutive('lobby-05-player-lurker', [
    '-------------   目前□置之使用者   ---------------', '小明  小華  阿土  大頭', DASH50, '共 4 人'],
    '/LURKER 的四列與規格相同')
consecutive('lobby-09-who', [
    '----------------   此桌使用者   ------------------', '小華  阿土', DASH50],
    '/WHO 桌長：桌長後 2 個空白')
consecutive('session-16-table-full', [
    '----------------   此桌使用者   ------------------', '小明  小華   阿土   大頭', DASH50],
    '/WHO 桌長：成員後 3 個空白')
consecutive('play-609-who-in-table', [
    '----------------   此桌使用者   ------------------', '小明  小華  阿土  大頭', DASH50],
    '在牌桌內的 /WHO：名稱後 2 個空白', right=56)
source('名稱列的換列門檻（50、53、49 欄）：線上人數不夠多，依原始碼 qkmjserver/mjgps.c 的 '
       'list_player、list_lurker、who 與 qkmjclient/command.c:127–162')

section(SM, '牌桌列表的格式')
consecutive('lobby-06-table-free-lurker', [
    '   桌長       人數  附註', DASH50, '   小華       ２    Welcome!', DASH50, '共 1 桌'],
    '/TABLE 的五列與規格相同')
consecutive('session-16-table-full', ['   桌長       人數  附註', DASH50, DASH50, '共 0 桌'],
            '/FREE 不列出滿 4 人的牌桌')
line('session-16-table-full', '   小明       ４')

section(SM, '查詢結果的格式')
consecutive('lobby-07-stat', [
    '◇目前上線人數: 4 人       注冊人數: 5 人', '◇名稱:小明', '◇金額:40000 排名:無 上線次數:1 已玩局數:0'],
    '/STAT 的三列與規格相同')
line('lobby-08-find', '◇大頭 □置中')
line('lobby-08-find', '◇小華 在 小華 桌內')
line('lobby-08-find', '◇沒有 路人 這個人')
line('lobby-08-find', '◇老王 不在線上')
line_matching('lobby-08-find', r'◇上次連線時間: \w{3} \w{3} [ \d]\d \d\d:\d\d:\d\d \d{4}')

section(SM, '說明畫面的內容')
consecutive('lobby-03-help', spec_block('說明畫面的內容'), '/HELP 的 20 列與規格的區塊逐字相同')

section(SM, '啟動與登入後的訊息')
consecutive(LOBBY, [
    '連往 QKMJ Server 127.0.0.1 7001',
    '歡迎來到 QKMJ 休閑麻將 Ver 0.94 特別板',
    '原作者 sywu (吳先祐 Shian-Yow Wu)',
    'Forked Source: https://github.com/gjchentw/qkmj',
    '★★★★★　歡迎 小明 來到ＱＫ麻將  ★★★★★',
    '這是站方公告的第一列',
    '這是站方公告的第二列',
    '◇目前上線人數: 1 人       注冊人數: 1 人',
    '◇名稱:小明',
    '◇金額:40000 排名:無 上線次數:1 已玩局數:0',
    '請打 /HELP 查看簡單指令說明，/Exit 離開'],
    '啟動訊息、歡迎、公告、人數、狀態與操作提示的順序與字串')

# ======================================================================
# client-shell：游標位置
# ======================================================================
CS = 'client-shell'

section(CS, '游標位置：問答')
cursor_at('account-01-name-prompt', 23, 27)
cursor_at('account-03-name-typed', 23, 31)
cursor_at('account-04-new-user-confirm', 23, 56)
cursor_at('account-06-password-masked', 23, 33)
cursor_at('lobby-20-passwd-old', 23, 31)

section(CS, '游標位置：對話（大廳畫面）')
cursor_at(LOBBY, 23, 11)
cursor_at('lobby-19-input-typed', 23, 18)
cursor_at('lobby-28-edit-left', 23, 14)
cursor_at('lobby-29-edit-insert', 23, 15)
cursor_at('lobby-30-edit-home', 23, 11)
cursor_at('lobby-35-history-up', 23, 18)
cursor_at('lobby-38-tab-in-lobby', 23, 11)

section(CS, '游標位置：對話（打牌畫面）')
cursor_at('play-602-talk-mode', 23, 11)
cursor_at('play-603-talk-typed', 23, 21)
cursor_at('play-605-check-while-talking', 23, 19)
cursor_at('play-607-talk-again', 23, 19)

section(CS, '游標位置：打牌模式')
cursor_at('play-102-throw-default', 15, 45)
cursor_at('play-103-throw-moved', 15, 38)
cursor_at('play-101-deal-seat2', 15, 45)
cursor_at('play-110-draw-prompt-seat1', 15, 45)
cursor_at('play-608-pong-after-talk', 15, 45)
cursor_at('play-613-back-to-play', 15, 45)

section(CS, '游標位置：動作選擇')
cursor_at('play-111-check-concealed-kong', 13, 60)
cursor_at('play-112-check-cursor-on-kong', 13, 69)
cursor_at('play-104-discard-seat2', 13, 60)
cursor_at('play-606-check-after-tab', 13, 60)

section(CS, '游標位置：吃法選擇')
cursor_at('play-105-eat-choice', 16, 61)
cursor_at('play-106-eat-choice-moved', 16, 69)

section(CS, '游標位置：按 Enter 繼續')
cursor_at('play-122-win-seat1', 23, 34)
cursor_at('play-123-settle-seat1', 23, 34)
cursor_at('play-304-exhausted-seat1', 23, 34)
cursor_at('lobby-21-passwd-wrong', 23, 29)
cursor_at('lobby-24-passwd-changed', 23, 22)


def main():
    markdown = '--markdown' in sys.argv
    checked = [r for r in results if r[4] is not None]
    failed = [r for r in checked if not r[4]]
    summary = '共 %d 項檢查，%d 項相符，%d 項不符；另有 %d 項沒有快照、依原始碼' % (
        len(checked), len(checked) - len(failed), len(failed), len(results) - len(checked))
    if markdown:
        print('# 用快照核對畫面矩陣與游標位置\n')
        print('這份表由 docs/qkmj-ux/capture/check_screens.py 產生，請不要直接修改。座標寫成（列,欄），從 0 起算；'
              'ASCII 字元佔 1 欄，其他字元佔 2 欄。\n')
        print(summary + '。')
        last = None
        for spec, req, name, what, ok, actual in results:
            if (spec, req) != last:
                print('\n## %s：%s\n' % (spec, req))
                print('| 快照 | 檢查內容 | 結果 |')
                print('|---|---|---|')
                last = (spec, req)
            what = what.replace('|', '\\|')
            if ok is None:
                print('| — | %s | 依原始碼 |' % what)
            else:
                mark = '相符' if ok else '不符：實際為「%s」' % actual
                print('| `%s` | %s | %s |' % (name, what, mark))
    else:
        for spec, req, name, what, ok, actual in failed:
            print('不符  %s／%s  %s  %s  實際：%r' % (spec, req, name, what, actual))
        print(summary)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
