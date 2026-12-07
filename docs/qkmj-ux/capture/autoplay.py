#!/usr/bin/env python3
"""四個原版用戶端的自動出牌引擎，操作 capture.sh 建立的 tmux 視窗（視窗 N 是 N 號座位）。

  autoplay.py simple [局數]    簡單規則：輪到摸牌就按 Enter、出牌時打新牌、
                               出現動作提示時可胡選 4、否則選 0。
                               打到最後一局的結果畫面（胡牌或海底流局）就停住，不按 Enter。
  autoplay.py plan 計畫檔      依計畫檔指定的動作打牌，並在指定的時機存快照
  autoplay.py wall 計畫檔      只輸出計畫檔的牌牆（fixedwall.so 的 QKMJ_WALL 檔案內容）

引擎只看畫面：用 capture-pane 取得每個視窗的文字、屬性與游標位置，判斷用戶端在
哪個狀態，再用 send-keys 送出按鍵。狀態的判斷方式見 classify()。

環境變數 QKMJ_VARIANT=095 時操作的是 0.95p5 的用戶端（動作列六項、可以宣告聽牌），
計畫檔的寫法見 riichi_plan.py。
"""
import importlib.util
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grid  # noqa: E402

TMUX = ['tmux', '-L', 'qkcap']
SESSION = 'qk'
SEATS = (1, 2, 3, 4)

# 用戶端的版本：094 是本 repo 的 fork，095 是 0.95p5（Dockerfile.p5 會設定這個環境變數）。
# 兩者在引擎用得到的地方有三個差別：動作列的項數與欄位、「槓」的用字、白板與青發的牌碼。
VARIANT = os.environ.get('QKMJ_VARIANT', '094')
if VARIANT == '095':
    ACTIONS = ['無', '吃', '碰', '槓', '胡', '聽']
    ACTION_COL = 59            # 第 i 項在欄 59+3i
    DRAGONS = ['紅中', '青發', '白板']
else:
    ACTIONS = ['無', '吃', '碰', '杠', '胡']
    ACTION_COL = 60            # 第 i 項在欄 60+3i
    DRAGONS = ['紅中', '白板', '青發']
LISTEN = 5                     # 動作列第 6 項「聽」（只有 0.95 有）
BAR = '▂'                      # 自己宣告聽牌後，第 15 列的選牌代號換成這個字元

# 牌名 → 原版的牌碼
CODES = {}
for _i, _n in enumerate('一二三四五六七八九', 1):
    CODES[_n + '萬'] = _i
    CODES[_n + '索'] = 10 + _i
    CODES[_n + '筒'] = 20 + _i
for _i, _n in enumerate(['東風', '南風', '西風', '北風'], 31):
    CODES[_n] = _i
for _i, _n in enumerate(DRAGONS, 41):
    CODES[_n] = _i
for _i, _n in enumerate('春夏秋冬梅蘭菊竹', 51):
    CODES[_n] = _i


def tmux(*args):
    return subprocess.run(TMUX + list(args), capture_output=True, text=True).stdout


def log(message):
    print(message, flush=True)


class Screen:
    """一個視窗當下的畫面：24 列 × 80 格的位元組、屬性，以及游標位置。"""

    def __init__(self, seat):
        raw = tmux('capture-pane', '-e', '-p', '-t', '%s:%d' % (SESSION, seat))
        cur = tmux('display-message', '-p', '-t', '%s:%d' % (SESSION, seat),
                   '#{cursor_y},#{cursor_x},#{pane_dead}').strip().split(',')
        self.cursor = (int(cur[0]), int(cur[1]))
        self.dead = cur[2] == '1'
        lines = raw.split('\n')[:24]
        lines += [''] * (24 - len(lines))
        self.cells, self.attrs = [], []
        for line in lines:
            cells, attrs = grid.parse_sgr_line(line)
            cells += [0x20] * (80 - len(cells))
            attrs += [(False, False, None, None)] * (80 - len(attrs))
            self.cells.append(cells)
            self.attrs.append(attrs)
        self.signature = (raw, self.cursor)

    def text(self, row, col, width):
        return bytes(self.cells[row][col:col + width]).decode('cp950', 'replace')

    def row(self, row):
        return ''.join(ch for _, _, ch in grid.decode_cells(self.cells[row])).rstrip()

    def reverse(self, row, col):
        return self.attrs[row][col][0]

    def dump(self):
        return '\n'.join(self.row(r) for r in range(24))

    # ---- 畫面內容的判讀 ----

    def is_play_screen(self):
        return self.text(18, 0, 2) == '├'

    def result_area(self):
        return '\n'.join(self.text(r, 12, 34) for r in range(5, 13))

    def available_actions(self):
        """動作列中反白的項目（1–4）。"""
        return [i for i in range(1, 5) if self.reverse(14, ACTION_COL + 3 * i)]

    def listen_marked(self):
        """動作列的「聽」是否反白（宣告待確認，或宣告已經成立）。"""
        return VARIANT == '095' and self.reverse(14, ACTION_COL + 3 * LISTEN)

    def declared(self):
        """自己的宣告是否已經成立：第 15 列的選牌代號被立直棒取代。"""
        return any(self.text(15, col, 2) == BAR for col in range(12, 44, 2))

    def hand(self):
        """[(代號, 牌名)]，最後一個是新牌位置（如果有牌）。"""
        tiles = []
        for col in list(range(12, 44, 2)) + [45]:
            label = chr(self.cells[15][col])
            if not ('A' <= label <= 'Q'):
                continue
            name = (self.text(16, col, 2) + self.text(17, col, 2)).strip()
            if name and name != '摸牌':
                tiles.append((label, name))
        return tiles

    def eat_options(self):
        return self.text(16, 60, 14).split()

    def meld_frames(self):
        """自己牌組的框線（第 15 列的「┌」「─」「┐」與「杠」），宣告成立時會改變。"""
        return ''.join(ch for _, _, ch in grid.decode_cells(self.cells[15][:48]) if ch in '┌─┐杠槓')


def classify(scr):
    """從畫面判斷用戶端的狀態。

    dead      用戶端已經結束
    lobby     大廳畫面
    win / settle / exhausted
              輸入欄顯示「請按 <ENTER> 繼續」，牌河區分別是胡牌畫面、金額統計、海底流局
    talk      游標在輸入欄（對話模式）
    check     游標在第 13 列（動作選擇）
    eat       游標在第 16 列（吃法選擇）
    draw      新牌位置顯示「摸牌」
    throw     新牌位置有牌（選牌出牌）
    wait      新牌位置是空的，或是一張等著補牌的花（等待）
    """
    if scr.dead:
        return 'dead'
    if not scr.is_play_screen():
        return 'lobby'
    row, _ = scr.cursor
    if row == 23:
        if '請按 <ENTER>' in scr.row(23):
            area = scr.result_area()
            if '金 額 統 計' in area:
                return 'settle'
            if '海 底 流 局' in area:
                return 'exhausted'
            return 'win'
        return 'talk'
    if row == 13:
        return 'check'
    if row == 16:
        return 'eat'
    slot = scr.text(16, 45, 2)
    if slot == '摸':
        return 'draw'
    if slot in tuple('春夏秋冬梅蘭菊竹'):
        return 'wait'              # 剛摸到花，等補進來的牌
    if slot.strip():
        return 'throw'
    return 'wait'


def send(seat, *keys):
    tmux('send-keys', '-t', '%s:%d' % (SESSION, seat), *keys)


def snap(seat, name, note):
    """用 capture.sh 的 snap 存檔，格式與其他情境一致。"""
    subprocess.run(['bash', '-c', 'source "$0" --source-only; snap "$1" "$2" "$3"',
                    os.path.join(HERE, 'capture.sh'), str(seat), name, note], check=True)


# ---------- 牌牆 ----------

def build_wall(hand):
    """計畫中的一局 → 144 個牌碼。順序：1–4 號座位各 16 張、之後依 draws 的順序，
    沒指定的牌用固定的種子洗過後接在最後。"""
    order = []
    for seat in SEATS:
        tiles = hand['deal'][seat].split()
        if len(tiles) != 16:
            raise SystemExit('第 %d 號座位的起手牌是 %d 張，應該是 16 張' % (seat, len(tiles)))
        order += tiles
    order += hand.get('draws', '').split()
    codes = []
    for name in order:
        if name not in CODES:
            raise SystemExit('不認得的牌名：%s' % name)
        codes.append(CODES[name])
    rest = []
    for code in sorted(set(CODES.values())):
        total = 1 if code > 50 else 4
        used = codes.count(code)
        if used > total:
            name = [n for n, c in CODES.items() if c == code][0]
            raise SystemExit('%s 用了 %d 張，超過 %d 張' % (name, used, total))
        rest += [code] * (total - used)
    random.Random(hand.get('seed', 0)).shuffle(rest)
    if hand.get('flowers_last'):
        rest = [c for c in rest if c < 50] + [c for c in rest if c > 50]
    wall = codes + rest
    assert len(wall) == 144
    return wall


def load_plan(path):
    spec = importlib.util.spec_from_file_location('plan', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HANDS


def print_walls(hands):
    for hand in hands:
        print(' '.join(str(n) for n in [hand.get('door', 0)] + build_wall(hand)))


# ---------- 引擎 ----------

class Engine:
    def __init__(self, hands, total, simple):
        self.hands = hands          # 計畫（simple 模式是空的）
        self.total = total          # 要打幾局
        self.simple = simple
        self.hand_no = 0
        self.prev = {s: None for s in SEATS}       # 上一次看到的狀態
        self.acted = {s: None for s in SEATS}      # 上一次送出按鍵時的畫面與時間
        self.expect = {s: None for s in SEATS}     # 送出按鍵後等著發生的事件
        self.claim = {s: None for s in SEATS}      # 宣告當下的牌組框線與時間
        self.talk_since = {s: None for s in SEATS} # 從什麼時候起看到游標停在輸入欄
        self.counts = {}
        self.halt = False                          # 計畫的 stop_on 事件已經發生
        self.last_progress = time.time()

    # ---- 計畫的查詢 ----

    def plan(self):
        if self.hand_no < len(self.hands):
            return self.hands[self.hand_no]
        return {}

    def emit(self, event, seat):
        """事件發生：依計畫存快照。事件以（名稱, 座位, 第幾次）比對。"""
        key = (event, seat)
        self.counts[key] = self.counts.get(key, 0) + 1
        nth = self.counts[key]
        log('  [第 %d 局] %s seat=%s #%d' % (self.hand_no + 1, event, seat, nth))
        for entry in self.plan().get('snaps', []):
            on = entry['on']
            want_seat = on[1] if len(on) > 1 else None
            want_nth = on[2] if len(on) > 2 else 1
            if on[0] == event and want_seat in (None, seat) and want_nth == nth:
                if entry.get('keys'):
                    send(seat, *entry['keys'])
                    time.sleep(0.3)
                views = entry.get('view', seat)
                if isinstance(views, int):
                    views = [views]
                for view in views:
                    snap(view, entry['name'].format(seat=view),
                         entry.get('note', '').format(seat=view))
        stop = self.plan().get('stop_on')
        if stop and stop[0] == event and stop[1] in (None, seat) and (stop[2] if len(stop) > 2 else 1) == nth:
            self.halt = True

    # ---- 決定動作 ----

    def choose_claim(self, seat, scr):
        available = scr.available_actions()
        if self.simple:
            return (4 if 4 in available else 0), {}
        queue = self.plan().get('claims', {}).get(seat, [])
        if queue:
            item = queue[0] if isinstance(queue[0], dict) else {'do': queue[0]}
            index = ACTIONS.index(item['do'])
            # 「無」與「聽」不會反白：寫在計畫裡表示「出現 when 指定的選項時，故意選這一項」
            need = ACTIONS.index(item['when']) if 'when' in item else index
            if need in available:
                queue.pop(0)
                return index, item
        return 0, {}

    def choose_discard(self, seat, scr):
        """回傳要按的鍵、說明，以及這張牌所在的計畫佇列（沒有指定時是 None）。
        計畫裡沒有指定時打新牌（Enter）。"""
        queue = self.plan().get('discards', {}).get(seat, [])
        if not self.simple and queue:
            want = queue[0]['tile'] if isinstance(queue[0], dict) else queue[0]
            for label, name in scr.hand():
                if name == want:
                    return label.lower(), want, queue
            raise SystemExit('第 %d 號座位手上沒有 %s：\n%s' % (seat, want, scr.dump()))
        return 'Enter', '新牌', None

    # ---- 聽牌宣告（0.95） ----

    def leave_talk(self, seat, state):
        """0.95 剛進入打牌畫面時停在對話模式（capture.sh 的 seat_four 會先按 TAB），之後每一局
        都留在打牌模式；這裡只是保險。游標在輸入欄停了一陣子就按 TAB 切回打牌模式；
        只看一次不算，因為畫面重畫到一半時游標也可能暫時在那裡。回傳是否還在對話模式。"""
        if state != 'talk' or VARIANT != '095':
            self.talk_since[seat] = None
            return False
        now = time.time()
        if self.talk_since[seat] is None:
            self.talk_since[seat] = now
        elif now - self.talk_since[seat] > 0.6:
            log('  %d 號座位：按 TAB 回到打牌模式' % seat)
            send(seat, 'Tab')
            self.talk_since[seat] = None
            self.last_progress = now
            time.sleep(0.3)
        return True

    def press_listen(self, seat, marked):
        """按 5，等動作列的「聽」變成反白（marked 為真）或恢復正常。"""
        send(seat, '5')
        deadline = time.time() + 3
        while time.time() < deadline:
            if Screen(seat).listen_marked() == marked:
                time.sleep(0.2)
                return
            time.sleep(0.05)
        raise SystemExit('第 %d 號座位按 5 之後「聽」沒有%s：\n%s'
                         % (seat, '反白' if marked else '恢復正常', Screen(seat).dump()))

    # ---- 每個座位的一步 ----

    def step(self, seat):
        scr = Screen(seat)
        state = classify(scr)
        if self.leave_talk(seat, state):
            return state
        if VARIANT == '095' and state in ('draw', 'throw', 'wait') and scr.declared():
            return state                      # 已宣告聽牌：摸牌與出牌都由用戶端自己處理
        acted = self.acted[seat]
        if acted and acted[0] == scr.signature and time.time() - acted[1] < 1.5:
            return state                      # 剛送出的按鍵還沒有反應
        changed = state != self.prev[seat] or acted is not None
        self.prev[seat] = state
        self.acted[seat] = None

        expect, self.expect[seat] = self.expect[seat], None
        if expect == 'won':
            if state not in ('win', 'settle', 'exhausted'):
                self.expect[seat] = expect    # 已經宣告胡牌，等結果畫面出現
                return state
        elif expect == 'claimed':
            frames, since = self.claim[seat]
            if state in ('throw', 'draw') and scr.meld_frames() != frames:
                self.emit('claimed', seat)    # 牌組框線變了：宣告成立
            elif state in ('eat', 'check', 'win', 'settle', 'exhausted'):
                pass
            elif time.time() - since < 5:
                self.expect[seat] = expect    # 還在等仲裁結果，先不要動作
                return state
            else:
                log('  %d 號座位：宣告沒有成立' % seat)

        if state in ('dead', 'lobby'):
            raise SystemExit('第 %d 號座位離開了打牌畫面：\n%s' % (seat, scr.dump()))

        if state == 'draw':
            if changed:
                self.emit('draw', seat)
            self.act(seat, scr, 'Enter', '摸牌')
        elif state == 'throw':
            self.emit('turn', seat)
            key, what, queue = self.choose_discard(seat, scr)
            item = queue[0] if queue and isinstance(queue[0], dict) else {}
            listen = item.get('listen')
            if listen == 'demo':              # 示範：按 5、再按 5 取消，最後按 5 宣告
                self.press_listen(seat, True)
                self.emit('listen-pending', seat)
                self.press_listen(seat, False)
                self.emit('listen-cancelled', seat)
                self.press_listen(seat, True)
            elif listen is True:
                self.press_listen(seat, True)
                self.emit('listen-pending', seat)
            elif listen == 'keep' and not scr.listen_marked():
                raise SystemExit('第 %d 號座位的「聽」應該已經反白：\n%s' % (seat, scr.dump()))
            self.act(seat, scr, key, '打 ' + what + ('並宣告聽牌' if listen else ''))
            # 出牌只改自己的畫面，不必等別人，所以在這裡等它完成再往下走；
            # 這樣存快照時其他座位還沒有對這張牌做任何反應。
            deadline = time.time() + 3
            while time.time() < deadline and classify(Screen(seat)) == 'throw':
                time.sleep(0.05)
            if classify(Screen(seat)) == 'throw':
                log('  %d 號座位：出牌沒有反應，下一輪再試' % seat)
            else:
                if queue:
                    queue.pop(0)
                self.acted[seat] = None
                self.prev[seat] = None
                if listen:
                    time.sleep(0.5)           # 宣告成立與否在出牌之後才決定
                    after = Screen(seat)
                    self.emit('listened' if after.declared() else 'listen-failed', seat)
                self.emit('discarded', seat)
        elif state == 'check':
            if not scr.available_actions():
                return state                  # 游標已經移過去，但反白還沒畫完
            self.emit('check', seat)
            choice, item = self.choose_claim(seat, scr)
            names = [ACTIONS[i] for i in scr.available_actions()]
            if item.get('move'):
                for _ in range(choice):
                    send(seat, '.')
                time.sleep(0.3)
                self.emit('check-moved', seat)
                self.act(seat, scr, 'Enter', '可選 %s，移到「%s」後按 Enter' % (names, ACTIONS[choice]))
            else:
                self.act(seat, scr, str(choice), '可選 %s，選「%s」' % (names, ACTIONS[choice]))
            if choice in (1, 2, 3):
                self.expect[seat] = 'claimed'
                self.claim[seat] = (scr.meld_frames(), time.time())
                self.eat_choice = item.get('eat', 0)
            elif choice == 4:
                self.expect[seat] = 'won'
            elif item:                        # 計畫指定的「無」或「聽」
                deadline = time.time() + 3
                while time.time() < deadline and classify(Screen(seat)) == 'check':
                    time.sleep(0.05)
                time.sleep(0.3)
                self.acted[seat] = None
                self.prev[seat] = None
                self.emit('listen-pending' if choice == LISTEN else 'passed', seat)
        elif state == 'eat':
            self.emit('eat', seat)
            options = scr.eat_options()
            pick = getattr(self, 'eat_choice', 0)
            for _ in range(pick):
                send(seat, '.')
            if pick:
                time.sleep(0.3)
                self.emit('eat-moved', seat)
            self.act(seat, scr, 'Enter', '吃法 %s，選第 %d 種' % (options, pick + 1))
            self.expect[seat] = 'claimed'
            self.claim[seat] = (scr.meld_frames(), time.time())
        elif state in ('win', 'settle', 'exhausted'):
            if changed:
                self.emit(state, seat)
            last = self.hand_no == self.total - 1
            if last and self.simple:
                self.stopped.add(seat)        # 最後一局停在結果畫面
            else:
                self.act(seat, scr, 'Enter', '按 Enter 繼續（%s）' % state)
                if state in ('settle', 'exhausted'):
                    self.confirmed.add(seat)
        return state

    def act(self, seat, scr, key, what):
        log('  %d 號座位：%s' % (seat, what))
        send(seat, key)
        self.acted[seat] = (scr.signature, time.time())
        self.last_progress = time.time()

    # ---- 主迴圈 ----

    def wait_deal(self):
        """等新的一局發完牌：沒有人停在結果畫面，而且有人可以動作。"""
        deadline = time.time() + 20
        while time.time() < deadline:
            screens = {s: Screen(s) for s in SEATS}
            states = {s: classify(screens[s]) for s in SEATS}
            for s in SEATS:
                self.leave_talk(s, states[s])
            if 'talk' in states.values():
                time.sleep(0.1)
                continue
            busy = [s for s in SEATS if states[s] in ('win', 'settle', 'exhausted')]
            ready = [s for s in SEATS if states[s] in ('draw', 'throw', 'check')]
            clean = all('金 額 統 計' not in screens[s].result_area()
                        and '海 底 流 局' not in screens[s].result_area() for s in SEATS)
            if not busy and ready and clean:
                time.sleep(0.5)
                return
            time.sleep(0.1)
        raise SystemExit('等不到新的一局')

    def run(self):
        while self.hand_no < self.total:
            self.wait_deal()
            log('== 第 %d 局 ==' % (self.hand_no + 1))
            self.counts = {}
            self.confirmed = set()
            self.stopped = set()
            self.prev = {s: None for s in SEATS}
            self.acted = {s: None for s in SEATS}
            self.expect = {s: None for s in SEATS}
            self.last_progress = time.time()
            self.emit('deal', None)
            if self.plan().get('stop'):
                return
            while len(self.confirmed) < 4 and len(self.stopped) < 4 and not self.halt:
                for seat in SEATS:
                    if seat not in self.confirmed and seat not in self.stopped and not self.halt:
                        self.step(seat)
                if time.time() - self.last_progress > 30:
                    for seat in SEATS:
                        log('---- %d 號座位 ----\n%s' % (seat, Screen(seat).dump()))
                    raise SystemExit('30 秒沒有進展')
                time.sleep(0.03)
            if self.halt:
                return
            self.hand_no += 1
        if self.stopped:
            kinds = sorted({classify(Screen(s)) for s in SEATS})
            log('停在結果畫面：%s' % '、'.join(kinds))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'simple':
        total = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        Engine([], total, True).run()
    elif mode == 'plan':
        hands = load_plan(sys.argv[2])
        Engine(hands, len(hands), False).run()
    elif mode == 'wall':
        print_walls(load_plan(sys.argv[2]))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
