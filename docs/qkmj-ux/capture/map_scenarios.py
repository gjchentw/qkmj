#!/usr/bin/env python3
"""檢查 scenario_map.tsv 與規格的情境一一對應，並印出 Markdown 對照表。

  map_scenarios.py            只檢查，印出總結；有遺漏、多餘或找不到的快照時結束碼為 1
  map_scenarios.py --markdown 印出對照表（legacy-screens/scenario-map.md 由此產生）

涵蓋兩個命名空間：
  qkmj-ux     十份規格的全部情境。
  qkmj-rules  ready-declaration（聽牌宣告）的全部情境，以及因為聽牌宣告或四圈統計而修改或
              新增的 requirement（RULES_REQUIREMENTS）。規則規格其餘的情境不在這張表裡，
              它們的依據在 docs/qkmj-rules/legacy-trace.md。

規格以 openspec/specs/ 的主規格為準；還沒封存的 change 裡有同一份規格的 delta 時，
把 ADDED、MODIFIED、REMOVED 的 requirement 疊上去，所以封存前後都可以執行。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCREENS = os.environ.get('SCREENS', os.path.join(HERE, '..', 'legacy-screens'))
ROOT = os.path.join(HERE, '..', '..', '..', 'openspec')
MAIN = os.path.join(ROOT, 'specs')
CHANGES = os.path.join(ROOT, 'changes')

UX = ['terminal-environment', 'tile-glyphs', 'table-screen', 'input-controls', 'hand-presentation',
      'preferences', 'session', 'client-shell', 'screen-matrix', 'ready-declaration']
# 規則規格只列與聽牌宣告、四圈統計有關的 requirement；None 表示整份規格。第三項是標題用的主題
RULES_REQUIREMENTS = [
    ('ready-declaration', None, ''),
    ('game-model', ['玩家動作', '公開資訊', '私有資訊', '隱藏資訊不得外洩'], '聽牌宣告、四圈統計'),
    ('hand-lifecycle', ['結算'], '四圈統計'),
    ('turn-cycle', ['計算自身選項'], '聽牌宣告'),
    ('claim-arbitration', ['出牌後的選項', '過水'], '聽牌宣告'),
    ('scoring', ['聽牌宣告台型'], '聽牌宣告'),
    ('match-progression', ['牌局沒有終點', '四圈統計的累計', '四圈統計的時間', '四圈統計的公布',
                           '中止時不公布四圈統計'], '四圈統計'),
]
ORDER = [('qkmj-ux/' + name, None) for name in UX] + \
        [('qkmj-rules/' + name, wanted) for name, wanted, _topic in RULES_REQUIREMENTS]
TOPICS = {'qkmj-rules/' + name: topic for name, _wanted, topic in RULES_REQUIREMENTS}
KINDS = ('快照', '原始碼', '新要求')


def parse(path):
    """規格檔 → [(所在的區段, requirement, [情境])]，依檔案中的順序。程式碼區塊裡的內容不算。"""
    found, section, fenced = [], '', False
    for line in open(path, encoding='utf-8'):
        if line.startswith('```'):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = re.match(r'## (.*)', line)
        if m:
            section = m.group(1).strip()
            continue
        m = re.match(r'### Requirement: (.*)', line)
        if m:
            found.append((section, m.group(1).strip(), []))
            continue
        m = re.match(r'#### Scenario: (.*)', line)
        if m and found:
            found[-1][2].append(m.group(1).strip())
    return found


def active_changes():
    if not os.path.isdir(CHANGES):
        return []
    return sorted(os.path.join(CHANGES, name) for name in os.listdir(CHANGES)
                  if name != 'archive' and os.path.isdir(os.path.join(CHANGES, name)))


def requirements(spec, problems):
    """某份規格目前有效的 requirement：[[名稱, [情境]]]。主規格疊上未封存 change 的 delta。"""
    reqs = []
    main = os.path.join(MAIN, spec, 'spec.md')
    if os.path.exists(main):
        reqs = [[name, scenarios] for _section, name, scenarios in parse(main)]
    for change in active_changes():
        delta = os.path.join(change, 'specs', spec, 'spec.md')
        if not os.path.exists(delta):
            continue
        for section, name, scenarios in parse(delta):
            index = next((i for i, req in enumerate(reqs) if req[0] == name), None)
            if section.startswith('ADDED'):
                if index is None:
                    reqs.append([name, scenarios])
                else:
                    problems.append('delta 新增的 requirement 主規格已經有了：%s／%s' % (spec, name))
            elif section.startswith('MODIFIED'):
                if index is None:
                    problems.append('delta 修改的 requirement 主規格裡沒有：%s／%s' % (spec, name))
                else:
                    reqs[index][1] = scenarios
            elif section.startswith('REMOVED') and index is not None:
                del reqs[index]
    if not reqs:
        problems.append('找不到規格：%s' % spec)
    return reqs


def spec_scenarios(problems):
    """[(規格, requirement, 情境)]，依 ORDER 與規格檔中的順序。"""
    found = []
    for spec, wanted in ORDER:
        reqs = requirements(spec, problems)
        names = [name for name, _ in reqs]
        for name in wanted or []:
            if name not in names:
                problems.append('規格裡沒有這條 requirement：%s／%s' % (spec, name))
        for name, scenarios in reqs:
            if wanted is None or name in wanted:
                found.extend((spec, name, scenario) for scenario in scenarios)
    return found


def load_map(problems):
    rows = {}
    for line in open(os.path.join(HERE, 'scenario_map.tsv'), encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        parts = line.rstrip('\n').split('\t')
        parts += [''] * (6 - len(parts))
        spec, requirement, scenario, kind, snaps, note = parts[:6]
        key = (spec, requirement, scenario)
        if key in rows:
            problems.append('對照表重複：%s／%s／%s' % key)
        rows[key] = (kind, snaps.split(), note)
    return rows


def main():
    problems = []
    scenarios = spec_scenarios(problems)
    mapping = load_map(problems)
    for key in scenarios:
        if key not in mapping:
            problems.append('對照表缺少：%s／%s／%s' % key)
    for key in mapping:
        if key not in scenarios:
            problems.append('規格裡沒有這個情境：%s／%s／%s' % key)
    for key, (kind, snaps, note) in mapping.items():
        if kind not in KINDS:
            problems.append('依據類別不對：%s／%s／%s' % key)
        if kind == '快照' and not snaps:
            problems.append('沒有列出快照：%s／%s／%s' % key)
        if kind != '快照' and not note:
            problems.append('沒有說明：%s／%s／%s' % key)
        for name in snaps:
            if not os.path.exists(os.path.join(SCREENS, name + '.txt')):
                problems.append('找不到快照 %s：%s／%s／%s' % ((name,) + key))

    def count(prefix, kind=None):
        return sum(1 for key in scenarios if key[0].startswith(prefix)
                   and (kind is None or mapping.get(key, ('',))[0] == kind))

    summary = ('共 %d 個情境（`qkmj-ux` 十份規格 %d 個，`qkmj-rules` 與聽牌宣告、四圈統計有關的 %d 個）：'
               '%d 個有原版快照，%d 個依原始碼或反組譯，%d 個是原版沒有對應的新要求' % (
                   len(scenarios), count('qkmj-ux/'), count('qkmj-rules/'),
                   count('', '快照'), count('', '原始碼'), count('', '新要求')))
    detail = '；'.join('`%s` %d、%d、%d' % ((prefix,) + tuple(count(prefix + '/', kind) for kind in KINDS))
                      for prefix in ('qkmj-ux', 'qkmj-rules'))

    if '--markdown' in sys.argv:
        print('# 規格情境與原版依據的對照\n')
        print('這份表由 docs/qkmj-ux/capture/map_scenarios.py 依 scenario_map.tsv 產生，請不要直接修改。'
              '快照的讀法見 README.md。\n')
        print(summary + '。依命名空間分開算（快照、原始碼、新要求）：' + detail + '。')
        print('\n- **快照**：有原版畫面可以對照。`riichi-`、`rounds-` 開頭的快照來自 0.95p5，其餘來自 0.94。'
              '說明欄若寫「原版的反例」，表示快照呈現的是規格要求不得沿用的原版行為。')
        print('- **原始碼**：擷取不到這個情境，依原始碼（0.94）或 0.95 版執行檔的反組譯撰寫，說明欄附上位置。'
              '反組譯的位址都指 0.95p4，細節見 docs/qkmj-rules/riichi-trace.md（聽牌宣告）'
              '與 docs/qkmj-rules/rounds-trace.md（四圈統計）。')
        print('- **新要求**：重製版的新要求，原版沒有對應的行為，或規格刻意不沿用原版的做法。')
        print('\n`qkmj-rules` 只列出聽牌宣告（`ready-declaration`），以及因為聽牌宣告或四圈統計而修改或新增的 '
              'requirement；規則規格其餘情境的依據見 docs/qkmj-rules/legacy-trace.md。')
        last = None
        for spec, requirement, scenario in scenarios:
            if spec != last:
                topic = TOPICS.get(spec)
                print('\n## %s%s\n' % (spec, '（只列與%s有關的 requirement）' % topic if topic else ''))
                print('| requirement | 情境 | 依據 | 快照與說明 |')
                print('|---|---|---|---|')
                last = spec
            kind, snaps, note = mapping.get((spec, requirement, scenario), ('', [], ''))
            cell = '、'.join('`%s`' % name for name in snaps)
            if note:
                cell = (cell + '；' if cell else '') + note
            print('| %s | %s | %s | %s |' % (requirement, scenario, kind, cell.replace('|', '\\|')))
    else:
        for problem in problems:
            print(problem)
        print(summary)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
