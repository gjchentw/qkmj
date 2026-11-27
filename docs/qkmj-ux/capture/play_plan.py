"""示範牌局的計畫：固定的牌牆、每個座位要做的動作，以及存快照的時機。

座位：1 小明（桌長）、2 小華、3 阿土、4 大頭，輪轉順序 1 → 2 → 3 → 4。

每一局的欄位：
  door     開門：0–3，表示 (door mod 4)+1 號座位的門風是東
  deal     四個座位各 16 張起手牌（發牌時原版會自己排序）
  draws    第 65 張起的牌牆順序：莊家的第 17 張、開局補花補進的牌、之後依序摸到的牌
  seed     沒有指定的牌用這個種子洗牌後接在後面
  discards 每個座位依序要打的牌；用完之後一律打新牌
  claims   每個座位依序要做的宣告；出現的選項不含下一個宣告時選「無」
           可寫成 {'do': '吃', 'eat': 2}（選第 3 種吃法）或 {'do': '杠', 'move': True}
           （用方向鍵把游標移過去再按 Enter）
  stop     設為 True 時，引擎等這一局發完牌、存完 deal 的快照就結束
  snaps    存快照的時機。on 是（事件, 座位, 第幾次），座位 None 表示任何座位；
           view 是要存哪些座位的畫面（省略時存觸發事件的座位）；
           keys 是存檔前先送給該座位的按鍵。檔名與說明中的 {seat} 會換成畫面所屬的座位。

事件：deal 發完牌、draw 出現摸牌提示、turn 輪到出牌、discarded 出牌完成、
check 出現動作選擇、check-moved 游標移到要選的動作、eat 出現吃法選擇、
eat-moved 游標移到要選的吃法、claimed 宣告成立、win 胡牌畫面、settle 金額統計、
exhausted 海底流局。
"""

ALL = [1, 2, 3, 4]

HANDS = [
    # ---- 第 1 局：莊家小明。開局補花、吃（三種吃法）、碰、暗槓、明槓、加槓，
    #      最後阿土胡小明打出的九索（莊家放槍）。
    #      暗槓刻意安排在一般摸牌時：原版在莊家開局就暗槓時會把手牌弄亂（見 README.md）。
    {
        'door': 0,
        'deal': {
            1: '九萬 九萬 九萬 四索 紅中 九索 春 北風 北風 白板 白板 一筒 一筒 七筒 八萬 八萬',
            2: '二索 三索 五索 六索 西風 夏 七萬 七萬 七萬 南風 南風 三筒 三筒 六筒 六筒 白板',
            3: '紅中 紅中 紅中 一萬 二萬 三萬 四萬 五萬 六萬 二筒 三筒 四筒 七索 八索 東風 秋',
            4: '西風 西風 九筒 梅 竹 一索 一索 五筒 五筒 八索 八索 二萬 二萬 六萬 六萬 南風',
        },
        'draws': ' '.join([
            '南風',          # 莊家的第 17 張
            '青發',          # 小明補春
            '八筒',          # 小華補夏
            '東風',          # 阿土補秋
            '四筒', '七筒',  # 大頭補梅、竹
                             # 小明打四索 → 小華吃 → 小華打西風 → 大頭碰 → 大頭打九筒
            '九萬',          # 小明摸到第四張九萬 → 暗槓
            '二筒',          # 小明槓後補牌，打紅中 → 阿土明槓
            '青發',          # 阿土槓後補牌，打掉
            '西風',          # 大頭摸到第四張西風 → 加槓
            '蘭',            # 大頭槓後補到花
            '青發',          # 大頭補蘭，打掉
            '冬',            # 小明摸到花
            '九筒',          # 原版在桌長摸到花時會多耗掉一張牌，這張沒有人拿到（見 README.md）
            '五筒',          # 小明補冬，打五筒 → 大頭碰（第二組），大頭打七筒
            '六筒',          # 小明摸牌，打九索 → 阿土胡
        ]),
        'seed': 1,
        'discards': {1: ['四索', '紅中', '五筒', '九索'], 2: ['西風'], 4: ['九筒', '青發', '七筒']},
        'claims': {
            1: [{'do': '杠', 'move': True}],
            2: [{'do': '吃', 'eat': 2}],
            3: ['杠', '胡'],
            4: ['碰', '杠', '碰'],
        },
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-101-deal-seat{seat}',
             'note': '第 1 局發完牌、補完花（{seat} 號座位）'},
            {'on': ('turn', 1), 'name': 'play-102-throw-default',
             'note': '打牌模式：莊家第一手，選牌停在新牌位置'},
            {'on': ('turn', 1), 'keys': ['Left', 'Left', 'Left'], 'name': 'play-103-throw-moved',
             'note': '打牌模式：按三次左鍵後的選牌位置'},
            {'on': ('discarded', 1), 'view': ALL, 'name': 'play-104-discard-seat{seat}',
             'note': '小明打出四索（{seat} 號座位）；小華可以吃'},
            {'on': ('eat', 2), 'name': 'play-105-eat-choice',
             'note': '吃法選擇：三種吃法，游標在第一種'},
            {'on': ('eat-moved', 2), 'name': 'play-106-eat-choice-moved',
             'note': '吃法選擇：游標移到第三種'},
            {'on': ('claimed', 2), 'view': ALL, 'name': 'play-107-chow-seat{seat}',
             'note': '小華吃四索成立（{seat} 號座位）'},
            {'on': ('discarded', 2), 'view': ALL, 'name': 'play-108-discard-seat{seat}',
             'note': '小華打出西風（{seat} 號座位）；大頭可以碰'},
            {'on': ('claimed', 4), 'view': ALL, 'name': 'play-109-pong-seat{seat}',
             'note': '大頭碰西風成立（{seat} 號座位）'},
            {'on': ('draw', 1), 'view': ALL, 'name': 'play-110-draw-prompt-seat{seat}',
             'note': '大頭打出九筒後輪到小明摸牌（{seat} 號座位）'},
            {'on': ('check', 1), 'name': 'play-111-check-concealed-kong',
             'note': '動作選擇：小明摸到第四張九萬，游標在「無」'},
            {'on': ('check-moved', 1), 'name': 'play-112-check-cursor-on-kong',
             'note': '動作選擇：游標移到「杠」'},
            {'on': ('claimed', 1), 'view': ALL, 'name': 'play-113-concealed-kong-seat{seat}',
             'note': '小明暗槓成立，出現摸牌提示（{seat} 號座位）'},
            {'on': ('discarded', 1, 2), 'view': ALL, 'name': 'play-114-discard-seat{seat}',
             'note': '小明打出紅中（{seat} 號座位）；阿土可以碰或槓'},
            {'on': ('claimed', 3), 'view': ALL, 'name': 'play-115-exposed-kong-seat{seat}',
             'note': '阿土明槓紅中成立（{seat} 號座位）'},
            {'on': ('check', 4, 2), 'view': ALL, 'name': 'play-116-check-added-kong-seat{seat}',
             'note': '大頭摸到第四張西風，可以加槓（{seat} 號座位）'},
            {'on': ('claimed', 4, 2), 'view': ALL, 'name': 'play-117-added-kong-seat{seat}',
             'note': '大頭加槓成立（{seat} 號座位）'},
            {'on': ('turn', 4, 2), 'view': ALL, 'name': 'play-118-flower-after-kong-seat{seat}',
             'note': '大頭槓後補到蘭，再補一張（{seat} 號座位）'},
            {'on': ('draw', 1, 4), 'view': ALL, 'name': 'play-119-flower-drawn-seat{seat}',
             'note': '小明摸到冬，補花後再次出現摸牌提示（{seat} 號座位）'},
            {'on': ('claimed', 4, 3), 'view': ALL, 'name': 'play-120-second-pong-seat{seat}',
             'note': '大頭碰五筒，成為他的第二組牌組（{seat} 號座位）'},
            {'on': ('discarded', 1, 4), 'view': ALL, 'name': 'play-121-discard-seat{seat}',
             'note': '小明打出九索（{seat} 號座位）；阿土可以胡'},
            {'on': ('win', None), 'name': 'play-122-win-seat{seat}',
             'note': '胡牌畫面：阿土胡小明的九索（{seat} 號座位）'},
            {'on': ('settle', None), 'name': 'play-123-settle-seat{seat}',
             'note': '金額統計（{seat} 號座位）'},
        ],
    },
    # ---- 第 2 局：莊家換成小華。摸一輪後莊家自摸，台型共 7 項，用來看台型列表的第二欄。
    #      莊家的第 17 張刻意不放花：原版在加入者當莊家、第 17 張是花時會重複補花（見 README.md）。
    {
        'door': 1,
        'deal': {
            1: '一萬 一萬 六萬 七萬 八萬 九萬 一索 二索 四索 五索 七索 八索 一筒 二筒 四筒 五筒',
            2: '紅中 紅中 紅中 白板 白板 白板 五萬 五萬 五萬 二萬 三萬 四萬 二萬 三萬 三索 梅',
            3: '六萬 七萬 八萬 九萬 九萬 三索 四索 六索 九索 三筒 六筒 七筒 八筒 九筒 青發 夏',
            4: '一萬 四萬 六萬 一索 二索 五索 六索 八索 九索 二筒 三筒 五筒 七筒 九筒 青發 青發',
        },
        'draws': ' '.join([
            '北風',  # 莊家的第 17 張，第一手打掉
            '三索',  # 小華補梅
            '一筒',  # 阿土補夏
            '南風',  # 阿土摸牌，打掉
            '西風',  # 大頭摸牌，打掉
            '東風',  # 小明摸牌，打掉
            '四萬',  # 小華自摸
        ]),
        'seed': 2,
        'discards': {2: ['北風']},
        'claims': {2: ['胡']},
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-201-deal-seat{seat}',
             'note': '第 2 局發完牌（{seat} 號座位）；莊家換成小華'},
            {'on': ('draw', 3), 'view': ALL, 'name': 'play-202-draw-prompt-seat{seat}',
             'note': '莊家出牌後輪到阿土摸牌（{seat} 號座位）'},
            {'on': ('check', 2), 'name': 'play-203-check-self-draw',
             'note': '動作選擇：小華摸到四萬，可以胡'},
            {'on': ('win', None), 'name': 'play-204-win-self-draw-seat{seat}',
             'note': '胡牌畫面：莊家小華自摸，台型 7 項（{seat} 號座位）'},
            {'on': ('settle', None), 'name': 'play-205-settle-seat{seat}',
             'note': '金額統計：莊家自摸（{seat} 號座位）'},
        ],
    },
    # ---- 第 3 局：小華連莊（連１）。沒有人宣告，打到海底流局。
    {
        'door': 2,
        'deal': {
            1: '一萬 四萬 七萬 一索 四索 七索 一筒 四筒 七筒 東風 南風 西風 北風 紅中 白板 青發',
            2: '二萬 五萬 八萬 二索 五索 八索 二筒 五筒 八筒 東風 南風 西風 北風 紅中 白板 青發',
            3: '三萬 六萬 九萬 三索 六索 九索 三筒 六筒 九筒 東風 南風 西風 北風 紅中 白板 青發',
            4: '一萬 四萬 七萬 二索 五索 八索 三筒 六筒 九筒 東風 南風 西風 北風 紅中 白板 青發',
        },
        'draws': '',
        'seed': 3,
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-301-deal-seat{seat}',
             'note': '第 3 局發完牌（{seat} 號座位）；小華連莊，連莊數 1'},
            {'on': ('discarded', 2, 5), 'view': ALL, 'name': 'play-302-river-seat{seat}',
             'note': '牌河第一排排滿 17 張（{seat} 號座位）'},
            {'on': ('discarded', 2, 12), 'view': ALL, 'name': 'play-303-river-seat{seat}',
             'note': '牌河排到第三排（{seat} 號座位）'},
            {'on': ('exhausted', None), 'name': 'play-304-exhausted-seat{seat}',
             'note': '海底流局（{seat} 號座位）'},
        ],
    },
    # ---- 第 4 局：小華連莊（連２）。莊家自摸，台型列表最後多一項「連２拉２」。
    {
        'door': 3,
        'deal': {
            1: '一萬 一萬 四萬 四萬 八萬 九萬 一索 二索 七索 八索 一筒 一筒 五筒 五筒 東風 西風',
            2: '一萬 二萬 三萬 四索 五索 六索 七筒 八筒 九筒 二筒 三筒 四筒 五萬 六萬 南風 南風',
            3: '三萬 三萬 六萬 七萬 一索 一索 八索 八索 二筒 二筒 五筒 六筒 東風 東風 白板 青發',
            4: '二萬 二萬 八萬 八萬 九萬 九萬 三索 三索 九索 九索 六筒 六筒 北風 北風 紅中 白板',
        },
        'draws': ' '.join([
            '西風',  # 莊家的第 17 張，打掉
            '紅中',  # 阿土摸牌，打掉
            '青發',  # 大頭摸牌，打掉
            '白板',  # 小明摸牌，打掉
            '七萬',  # 小華自摸
        ]),
        'seed': 4,
        'discards': {2: ['西風']},
        'claims': {2: ['胡']},
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-401-deal-seat{seat}',
             'note': '第 4 局發完牌（{seat} 號座位）；流局後連莊數 2'},
            {'on': ('win', None), 'name': 'play-402-win-seat{seat}',
             'note': '胡牌畫面：連二的莊家小華自摸（{seat} 號座位）'},
            {'on': ('settle', None), 'name': 'play-403-settle-seat{seat}',
             'note': '金額統計：連二的莊家自摸（{seat} 號座位）'},
        ],
    },
    # ---- 第 5 局：小華連莊（連３）。大頭自摸，莊家要多付連莊的台數。
    {
        'door': 0,
        'deal': {
            1: '一萬 一萬 四萬 四萬 八萬 九萬 一索 二索 七索 八索 一筒 一筒 五筒 五筒 東風 西風',
            2: '二萬 二萬 八萬 八萬 九萬 九萬 三索 三索 九索 九索 六筒 六筒 北風 北風 紅中 白板',
            3: '三萬 三萬 六萬 七萬 一索 一索 八索 八索 二筒 二筒 五筒 六筒 東風 東風 白板 青發',
            4: '一萬 二萬 三萬 四索 五索 六索 七筒 八筒 九筒 二筒 三筒 四筒 五萬 六萬 南風 南風',
        },
        'draws': ' '.join([
            '西風',  # 莊家的第 17 張，打掉
            '紅中',  # 阿土摸牌，打掉
            '青發',  # 大頭摸牌，打掉（第一輪就自摸會算成地胡）
            '白板',  # 小明摸牌，打掉
            '青發',  # 小華摸牌，打掉
            '白板',  # 阿土摸牌，打掉
            '七萬',  # 大頭自摸
        ]),
        'seed': 5,
        'discards': {2: ['西風']},
        'claims': {4: ['胡']},
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-501-deal-seat{seat}',
             'note': '第 5 局發完牌（{seat} 號座位）；連莊數 3'},
            {'on': ('win', None), 'name': 'play-502-win-seat{seat}',
             'note': '胡牌畫面：大頭自摸，莊家連三（{seat} 號座位）'},
            {'on': ('settle', None), 'name': 'play-503-settle-seat{seat}',
             'note': '金額統計：閒家自摸、莊家連三（{seat} 號座位）'},
        ],
    },
    # ---- 第 6 局：莊家換成阿土。引擎只等到發完牌就停，之後由 capture.sh 手動操作：
    #      小明在對話模式打字時，阿土打出東風（小明可以碰）。
    {
        'door': 2,
        'deal': {
            1: '東風 東風 一萬 二萬 三萬 四索 五索 六索 七筒 八筒 九筒 白板 白板 青發 紅中 北風',
            2: '一萬 一萬 四萬 四萬 七萬 七萬 一索 一索 四筒 四筒 七索 七索 南風 南風 西風 西風',
            3: '二萬 三萬 五萬 六萬 八萬 九萬 二索 三索 五索 六索 八索 九索 二筒 三筒 五筒 六筒',
            4: '二萬 三萬 五萬 六萬 八萬 九萬 二索 三索 五索 六索 八索 九索 二筒 三筒 五筒 六筒',
        },
        'draws': '東風',   # 莊家的第 17 張；排序後在新牌位置，按 Enter 就打出
        'seed': 6,
        'stop': True,
        'snaps': [
            {'on': ('deal',), 'view': ALL, 'name': 'play-601-deal-seat{seat}',
             'note': '第 6 局發完牌（{seat} 號座位）；莊家換成阿土'},
        ],
    },
]
