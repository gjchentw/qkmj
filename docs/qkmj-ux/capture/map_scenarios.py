#!/usr/bin/env python3
"""檢查 scenario_map.tsv 與九份 UX 規格的情境一一對應，並印出 Markdown 對照表。

  map_scenarios.py            只檢查，印出總結；有遺漏、多餘或找不到的快照時結束碼為 1
  map_scenarios.py --markdown 印出對照表（legacy-screens/scenario-map.md 由此產生）
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCREENS = os.environ.get('SCREENS', os.path.join(HERE, '..', 'legacy-screens'))
ROOT = os.path.join(HERE, '..', '..', '..', 'openspec')
SPECS = os.path.join(ROOT, 'changes', 'add-qkmj-uiux-baseline-specs', 'specs', 'qkmj-ux')
if not os.path.isdir(SPECS):      # 封存之後規格會搬到 openspec/specs
    SPECS = os.path.join(ROOT, 'specs', 'qkmj-ux')

ORDER = ['terminal-environment', 'tile-glyphs', 'table-screen', 'input-controls', 'hand-presentation',
         'preferences', 'session', 'client-shell', 'screen-matrix']
KINDS = ('快照', '原始碼', '新要求')


def spec_scenarios():
    """[(規格, requirement, 情境)]，依規格檔中的順序。"""
    found = []
    for spec in ORDER:
        requirement = ''
        for line in open(os.path.join(SPECS, spec, 'spec.md'), encoding='utf-8'):
            m = re.match(r'### Requirement: (.*)', line)
            if m:
                requirement = m.group(1).strip()
            m = re.match(r'#### Scenario: (.*)', line)
            if m:
                found.append((spec, requirement, m.group(1).strip()))
    return found


def load_map():
    rows = {}
    for line in open(os.path.join(HERE, 'scenario_map.tsv'), encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        parts = line.rstrip('\n').split('\t')
        parts += [''] * (6 - len(parts))
        spec, requirement, scenario, kind, snaps, note = parts[:6]
        rows[(spec, requirement, scenario)] = (kind, snaps.split(), note)
    return rows


def main():
    scenarios = spec_scenarios()
    mapping = load_map()
    problems = []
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

    counts = {kind: sum(1 for key in scenarios if mapping.get(key, ('',))[0] == kind) for kind in KINDS}
    summary = '九份規格共 %d 個情境：%d 個有原版快照，%d 個依原始碼，%d 個是原版沒有對應的新要求' % (
        len(scenarios), counts['快照'], counts['原始碼'], counts['新要求'])

    if '--markdown' in sys.argv:
        print('# 規格情境與原版依據的對照\n')
        print('這份表由 docs/qkmj-ux/capture/map_scenarios.py 依 scenario_map.tsv 產生，請不要直接修改。'
              '快照的讀法見 README.md。\n')
        print(summary + '。')
        print('\n- **快照**：有原版畫面可以對照。說明欄若寫「原版的反例」，表示快照呈現的是規格要求不得沿用的原版行為。')
        print('- **原始碼**：擷取不到這個情境，依原始碼行為撰寫，說明欄附上原始碼位置。')
        print('- **新要求**：重製版的新要求，原版沒有對應的行為。')
        last = None
        for spec, requirement, scenario in scenarios:
            if spec != last:
                print('\n## %s\n' % spec)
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
