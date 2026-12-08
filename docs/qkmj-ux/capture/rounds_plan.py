"""四圈統計的示範牌局（0.95p5）：打完一將的固定牌牆、每個座位要做的動作、
四圈統計畫面上要示範的按鍵，以及存快照的時機。

寫法與 play_plan.py、riichi_plan.py 相同（欄位說明見這兩個檔），另外用到引擎為
四圈統計增加的功能：

  tai            這一局胡牌畫面上的總台數；引擎逐一核對四個座位的畫面
  money          這一局金額統計上每個座位的金額變動；引擎逐一核對四個座位的畫面
  confirm_first  這個座位先在金額統計按 Enter：它等其他座位也到了金額統計才按，
                 其他座位等它按完才按
  talking        這些座位留在對話模式（引擎平常會替停在對話模式的座位按 TAB）
  stats          這一局打完一將：四個座位在金額統計按 Enter 之後出現四圈統計畫面。
                 expect 是表格的預期內容，steps 是畫面上依序要做的事（見 STEPS）

多出來的事件：confirmed 某個座位在金額統計（或流局畫面）按了 Enter 之後。
snaps 的項目除了 keys 還可以寫 type：存檔前先送出這段文字（不含 Enter）。

座位：1 小明（桌長）、2 小華、3 阿土、4 大頭，輪轉順序 1 → 2 → 3 → 4。
原版的莊家從 1 號座位開始往下輪，與門風無關；每一局的 door 都是 0。

一將要換十六次莊。每一局都用同一套牌，只換座位，一兩巡就結束：

  胡牌者的起手  一萬 二萬 三萬 四萬 五萬 六萬 二筒 三筒 四筒 九筒 九筒 九筒 北風 北風 七索 八索
                （聽六索、九索）
  其他三家      湊不成搭子的散牌，手上沒有字牌
  摸到的牌      東風、南風、西風（沒有人能吃碰，摸到就打），然後是九索

MATCH 的每一列是一局：（莊家, 胡牌者, 放槍者）；放槍者是 None 表示自摸。
直接執行這個檔案會印出每一局的結果與預期的四圈統計。
"""

ALL = [1, 2, 3, 4]
NAMES = {1: '小明', 2: '小華', 3: '阿土', 4: '大頭'}
WINDS = '東南西北'
BASE, TAI = 500, 200          # 0.95p5 開桌時的底與台

READY = '一萬 二萬 三萬 四萬 五萬 六萬 二筒 三筒 四筒 九筒 九筒 九筒 北風 北風 七索 八索'
JUNK = [
    '一萬 四萬 七萬 一索 四索 一筒 四筒 七筒 二萬 五萬 八萬 二索 五索 五筒 八筒 九萬',
    '三萬 六萬 九萬 三索 六索 九索 三筒 六筒 九筒 七萬 一索 四索 一筒 七筒 八萬 二索',
    '二萬 五萬 八萬 二索 五索 八索 二筒 五筒 八筒 三萬 六萬 九萬 三索 六索 三筒 六筒',
]
WINNING = '九索'
SAFE = ['東風', '南風', '西風', '紅中']

MATCH = [
    # 東風圈：四局都是閒家胡莊家打出的第一張牌
    (1, 4, 1), (2, 3, 2), (3, 4, 3), (4, 3, 4),
    # 南風圈：後三局小明自摸
    (1, 4, 1), (2, 1, None), (3, 1, None), (4, 1, None),
    # 西風圈
    (1, 3, 1), (2, 4, 2), (3, 1, 3), (4, 2, None),
    # 北風圈：4 號座位做莊時先胡小明打出的牌（連莊，不公布統計），下一局阿土自摸（公布）
    (1, 3, 1), (2, 4, 2), (3, 2, None), (4, 4, 1), (4, 3, None),
]


def turn_order(dealer):
    return [(dealer - 1 + k) % 4 + 1 for k in range(4)]


def tai_items(dealer, cont, winner, payer):
    """這副牌在各種胡法下成立的台型（依 0.95p5 的胡牌畫面）。"""
    items = []
    if winner == dealer:
        items.append(('莊家', 1))
    items.append(('門清自摸', 3) if payer is None else ('門清', 1))
    if winner != dealer:
        # 閒家還沒打過牌就胡：自摸是地胡，胡別人的牌是人胡
        items.append(('地胡', 16) if payer is None else ('人胡', 16))
    if winner == dealer and cont:
        items.append(('連%d拉%d' % (cont, cont), 2 * cont))
    return items


def payments(dealer, cont, winner, payer, tai):
    """每個座位的金額變動。莊家付錢時多算 1 台，再加連莊數的兩倍。"""
    def price(seat):
        extra = 1 + 2 * cont if seat == dealer else 0
        return BASE + (tai + extra) * TAI
    change = {seat: 0 for seat in ALL}
    for seat in ([s for s in ALL if s != winner] if payer is None else [payer]):
        change[seat] = -price(seat)
        change[winner] += price(seat)
    return change


def build(number, dealer, cont, winner, payer):
    """一局的計畫。摸到九索的人：自摸時是胡牌者，否則是放槍者；
    放槍者是莊家時，九索就是莊家的第 17 張。"""
    order = turn_order(dealer)
    drawer = winner if payer is None else payer
    steps = order.index(drawer)
    if drawer == dealer and payer is None:
        steps = 4                          # 莊家自摸：打過一巡之後才摸到
    junk = iter(JUNK)
    hand = {
        'door': 0,
        'flowers_last': True,
        'deal': {seat: READY if seat == winner else next(junk) for seat in ALL},
        'draws': ' '.join(SAFE[:steps] + [WINNING]),
        'seed': 100 + number,
        'discards': {order[k % 4]: [SAFE[k]] for k in range(steps)},
        'claims': {winner: ['胡']},
        'snaps': [],
    }
    if payer is not None:
        hand['discards'][payer] = [WINNING]
    items = tai_items(dealer, cont, winner, payer)
    hand['tai_items'] = items
    hand['tai'] = sum(tai for _, tai in items)
    hand['money'] = payments(dealer, cont, winner, payer, hand['tai'])
    return hand


def simulate():
    """依 MATCH 走一遍，回傳每一局的資料與預期的四圈統計。"""
    wind, dealer, cont = 1, 1, 0
    rows, hands = [], []
    stats = {seat: {'name': NAMES[seat], 'money': 0, 'lose': 0, 'win': 0, 'self': 0} for seat in ALL}
    for number, (plan_dealer, winner, payer) in enumerate(MATCH, 1):
        assert (wind, dealer, cont) != (1, 1, 0) or number == 1, '第 %d 局之前就打完一將了' % number
        assert plan_dealer == dealer, '第 %d 局的莊家應該是 %d 號座位' % (number, dealer)
        hand = build(number, dealer, cont, winner, payer)
        hands.append(hand)
        rows.append({'number': number, 'wind': wind, 'dealer': dealer, 'cont': cont,
                     'winner': winner, 'payer': payer, 'hand': hand})
        for seat in ALL:
            stats[seat]['money'] += hand['money'][seat]
        if payer is None:
            stats[winner]['self'] += 1
        else:
            stats[winner]['win'] += 1
            stats[payer]['lose'] += 1
        if winner == dealer:
            cont += 1
        else:
            dealer, cont = dealer + 1, 0
            if dealer == 5:
                dealer, wind = 1, wind % 4 + 1
    assert (wind, dealer, cont) == (1, 1, 0), '最後一局沒有打完一將'
    assert sum(s['money'] for s in stats.values()) == 0
    for field in ('money', 'lose', 'win', 'self'):
        values = [stats[seat][field] for seat in ALL]
        assert len(set(values)) == 4, '四家的 %s 要彼此不同：%s' % (field, values)
    for seat in ALL:
        counts = [stats[seat][f] for f in ('lose', 'win', 'self')]
        assert len(set(counts)) == 3, '%d 號座位的三種次數要彼此不同：%s' % (seat, counts)
    return rows, hands, stats


ROWS, HANDS, EXPECT = simulate()

# ---- 一將當中存的快照：各圈結束、北風圈莊家連莊時都沒有出現四圈統計畫面 ----

for _number, _name, _note in [
    (4, 'rounds-101-east-round-end', '東風圈最後一局（閒家胡牌）：小明在金額統計按 Enter 之後，沒有出現四圈統計畫面'),
    (8, 'rounds-102-south-round-end', '南風圈最後一局（閒家自摸）：小明在金額統計按 Enter 之後，沒有出現四圈統計畫面'),
    (12, 'rounds-103-west-round-end', '西風圈最後一局（閒家自摸）：小明在金額統計按 Enter 之後，沒有出現四圈統計畫面'),
    (16, 'rounds-104-north-dealer-win', '北風圈 4 號座位做莊，莊家胡牌：小明在金額統計按 Enter 之後，沒有出現四圈統計畫面'),
]:
    HANDS[_number - 1]['confirm_first'] = 1
    HANDS[_number - 1]['snaps'].append({'on': ('confirmed', 1), 'name': _name, 'note': _note})

# 最後一局：大頭（莊家）出牌後切到對話模式，打了兩個字沒有送出，用來看統計畫面出現時
# 輸入欄裡打到一半的字。小明先在金額統計按 Enter，這時只有他的畫面換成四圈統計。
HANDS[16]['talking'] = [4]
HANDS[16]['confirm_first'] = 1
HANDS[16]['snaps'] += [
    {'on': ('deal',), 'view': ALL, 'name': 'rounds-105-last-hand-deal-seat{seat}',
     'note': '一將的最後一局發完牌：北風圈、4 號座位做莊、連一（{seat} 號座位）'},
    {'on': ('discarded', 4), 'keys': ['Tab'], 'type': '打完', 'name': 'rounds-106-typing-during-hand',
     'note': '最後一局：大頭出牌後按 TAB 切到對話模式，打了兩個字，還沒送出'},
    {'on': ('win', None), 'name': 'rounds-107-last-hand-win-seat{seat}',
     'note': '最後一局的胡牌畫面：阿土自摸（{seat} 號座位）'},
    {'on': ('settle', None), 'name': 'rounds-108-last-hand-settle-seat{seat}',
     'note': '最後一局的金額統計（{seat} 號座位）；按 Enter 之後出現四圈統計畫面'},
    {'on': ('confirmed', 1), 'view': [1, 2], 'name': 'rounds-109-first-to-confirm-seat{seat}',
     'note': '小明先在金額統計按 Enter：他的畫面換成四圈統計，還沒按的小華仍在金額統計（{seat} 號座位）'},
]

# ---- 四圈統計畫面上的步驟 ----
#
# 每一步是一個 dict，引擎依下列順序處理其中出現的欄位：
#   seat       這一步操作的座位
#   mark       在畫面第 3 列寫上「####」。這是擷取工具直接寫到終端上的記號，用戶端不知道；
#              之後記號消失就表示用戶端重繪了整個畫面
#   keys       依序送出的按鍵（tmux 的按鍵名稱）
#   type       送出一段文字（不含 Enter）
#   expect     這個座位接著應該處於的狀態：stats 對話模式、stats-continue 繼續模式、
#              stats-confirmed 已確認
#   unchanged  畫面的文字與游標要和這一步之前完全相同
#   marked     記號應該還在（True）或已經消失（False）
#   wait       （座位, 文字）：等這段文字出現在那個座位的畫面上
#   deal       等四個座位都發完新的一局
#   snap       要存快照的座位；name、note 的寫法與 snaps 相同
STEPS = [
    {'snap': ALL, 'name': 'rounds-201-stats-seat{seat}',
     'note': '四圈統計畫面剛出現：對話模式，游標在輸入欄（{seat} 號座位）。'
             '大頭的輸入欄還留著上一局打到一半的「打完」'},

    # 小華：沒按 TAB 就按 Enter、TAB 來回切換、繼續模式按其他鍵
    {'seat': 2, 'keys': ['Enter'], 'expect': 'stats', 'unchanged': True,
     'snap': [2], 'name': 'rounds-202-enter-without-tab',
     'note': '對話模式、輸入欄是空的，直接按 Enter：沒有送出確認，畫面不變'},
    {'seat': 2, 'keys': ['Tab'], 'expect': 'stats-continue',
     'snap': [2], 'name': 'rounds-203-continue-mode',
     'note': '按 TAB 進入繼續模式：游標在「[ ]」的中間'},
    {'seat': 2, 'keys': ['a', '3', 'Up', 'Down', 'Left', 'Right'], 'expect': 'stats-continue', 'unchanged': True,
     'snap': [2], 'name': 'rounds-204-continue-other-keys',
     'note': '繼續模式按 a、3 與四個方向鍵：沒有作用'},
    {'seat': 2, 'keys': ['Tab'], 'expect': 'stats',
     'snap': [2], 'name': 'rounds-205-back-to-talk',
     'note': '繼續模式再按 TAB：回到對話模式，還沒送出確認'},

    # 小華：重繪。對話模式的 Ctrl-L 會重繪；繼續模式的 Ctrl-L 沒有作用
    {'seat': 2, 'mark': True, 'keys': ['C-l'], 'expect': 'stats', 'marked': False,
     'snap': [2], 'name': 'rounds-206-redraw',
     'note': '對話模式按 Ctrl-L：整個畫面重繪，四圈統計畫面完整重現'},
    {'seat': 2, 'keys': ['Tab'], 'expect': 'stats-continue'},
    {'seat': 2, 'mark': True, 'keys': ['C-l'], 'expect': 'stats-continue', 'marked': True,
     'snap': [2], 'name': 'rounds-207-continue-ctrl-l',
     'note': '繼續模式按 Ctrl-L：沒有重繪。第 3 列的「####」是擷取工具事先寫到終端上的記號，還留在畫面上'},
    {'seat': 2, 'keys': ['Tab'], 'expect': 'stats'},
    {'seat': 2, 'keys': ['C-l'], 'expect': 'stats', 'marked': False},
    {'seat': 2, 'keys': ['Tab'], 'expect': 'stats-continue'},

    # 大頭：把統計畫面出現前打到一半的話打完、送出。小明在對話模式、小華在繼續模式看到這句話
    {'seat': 4, 'type': '一將了', 'expect': 'stats',
     'snap': [4], 'name': 'rounds-208-talk-typed',
     'note': '對話模式：大頭在四圈統計畫面上把話打完（共 5 個中文字），還沒送出'},
    {'seat': 4, 'keys': ['Enter'], 'expect': 'stats', 'wait': (1, '<大頭> 打完一將了'),
     'snap': [4, 1, 2], 'name': 'rounds-209-talk-sent-seat{seat}',
     'note': '大頭送出對話：訊息區多了這句話，統計畫面不變（{seat} 號座位；小華在繼續模式，游標仍在「[ ]」）'},

    # 確認：小明按 TAB 再按 Enter；小華（已在繼續模式）按 Space；阿土第三個確認
    {'seat': 1, 'keys': ['Tab'], 'expect': 'stats-continue'},
    {'seat': 1, 'keys': ['Enter'], 'expect': 'stats-confirmed',
     'snap': [1], 'name': 'rounds-210-confirmed-enter',
     'note': '小明在繼續模式按 Enter：提示換成「開始新的牌局...」，游標回到輸入欄'},
    {'seat': 2, 'keys': ['Space'], 'expect': 'stats-confirmed',
     'snap': [2], 'name': 'rounds-211-confirmed-space',
     'note': '小華在繼續模式按 Space：效果與 Enter 相同'},
    {'seat': 3, 'keys': ['Tab'], 'expect': 'stats-continue'},
    {'seat': 3, 'keys': ['Enter'], 'expect': 'stats-confirmed',
     'snap': [1, 3, 4], 'name': 'rounds-212-three-confirmed-seat{seat}',
     'note': '三人已確認、大頭還沒確認：已確認的人停在「開始新的牌局...」，下一局還沒開始（{seat} 號座位）'},

    # 大頭講過話，最後才確認；下一局開始
    {'seat': 4, 'keys': ['Tab'], 'expect': 'stats-continue'},
    {'seat': 4, 'keys': ['Enter'], 'deal': True,
     'snap': ALL, 'name': 'rounds-301-new-hand-seat{seat}',
     'note': '全員確認後新的一將第一局：東風圈、1 號座位做莊、連零；確認後仍在對話模式（{seat} 號座位）'},
]

HANDS[16]['stats'] = {'expect': EXPECT, 'steps': STEPS}

# ---- 新的一將第一局：發完牌、按 TAB 回到打牌模式之後就結束 ----

_next = build(len(MATCH) + 1, 1, 0, 4, 1)
_next['stop'] = True
_next['snaps'] = [
    {'on': ('deal',), 'view': [1, 2], 'name': 'rounds-302-new-hand-play-mode-seat{seat}',
     'note': '新的一局按 TAB 之後進入打牌模式（{seat} 號座位）'},
]
HANDS.append(_next)


def describe():
    lines = []
    for row in ROWS:
        hand = row['hand']
        who = NAMES[row['winner']]
        how = '自摸' if row['payer'] is None else '胡%s' % NAMES[row['payer']]
        tai = '、'.join('%s %d' % item for item in hand['tai_items'])
        money = ' '.join('%+6d' % hand['money'][seat] for seat in ALL)
        lines.append('第 %2d 局 %s風圈 %d 號莊 連%d  %s%s  %2d 台（%s）  %s'
                     % (row['number'], WINDS[row['wind'] - 1], row['dealer'], row['cont'],
                        who, how, hand['tai'], tai, money))
    lines.append('')
    lines.append('預期的四圈統計：')
    lines.append('座位  名稱  輸贏金額  放槍  胡牌  自摸')
    for seat in ALL:
        s = EXPECT[seat]
        lines.append('%s家  %s  %+8d  %4d  %4d  %4d'
                     % (WINDS[seat - 1], s['name'], s['money'], s['lose'], s['win'], s['self']))
    return '\n'.join(lines)


if __name__ == '__main__':
    print(describe())
