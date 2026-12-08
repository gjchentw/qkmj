# Spec Delta

## MODIFIED Requirements

### Requirement: 結算
亮牌之後，若本局以胡牌結束，系統 SHALL 依 `qkmj-rules/scoring` 計算並公開胡牌結果（胡牌者、自摸或支付者、成立的台型與台數、總台數）與每家的金額變化（原金額、變動、新金額）。流局時沒有任何金額變動。本局打完一將時，系統 SHALL 接著公開四圈統計（見 `qkmj-rules/match-progression`），然後才等待全員確認。

#### Scenario: 胡牌結算
- **WHEN** 2 號座位胡了 4 號座位打出的牌
- **THEN** 所有玩家看到 2 號座位的台型與總台數，以及 4 號座位付給 2 號座位的金額，其他兩家金額不變

#### Scenario: 流局不結算
- **WHEN** 本局流局
- **THEN** 沒有任何玩家的金額改變

#### Scenario: 打完一將
- **WHEN** 北風圈 4 號座位做莊，閒家胡牌
- **THEN** 所有玩家先看到這一局的胡牌結果與金額變化，再看到四圈統計，之後才進入等待全員確認
