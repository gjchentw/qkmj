# qkmj-rules/hand-lifecycle Specification

## Purpose

定義一局麻將從洗牌到開始下一局的狀態機：分配門風、發牌、開局補花、莊家第一手、結束方式、亮牌、結算，以及等待全員確認。摸打的細節見 `qkmj-rules/turn-cycle`，台數與付款見 `qkmj-rules/scoring`。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "洗牌" as Shuffle
  state "分配門風" as Winds
  state "發牌" as Deal
  state "開局補花" as InitFlowers
  state "莊家第一手（turn-cycle）" as DealerFirst
  state "摸打循環（turn-cycle）" as Turns
  state "本局結束" as HandEnd
  state "亮牌" as Reveal
  state "結算（scoring）" as Settle
  state "WaitReady 等待全員確認" as WaitReady
  [*] --> Shuffle
  Shuffle --> Winds
  Winds --> Deal : / 公開 圈風、莊家、連莊數、各家門風
  Deal --> InitFlowers : / 私有 自己的牌，公開 各家張數
  InitFlowers --> DealerFirst : / 公開 花牌，私有 補到的牌
  InitFlowers --> HandEnd : 有人宣告八仙過海或七搶一
  DealerFirst --> Turns
  Turns --> HandEnd : 胡牌或流局
  HandEnd --> Reveal
  Reveal --> Settle : / 公開 四家暗手與暗槓牌面
  Settle --> WaitReady : / 公開 胡牌結果與金額變化；打完一將時再公開四圈統計
  WaitReady --> [*] : 全員確認 / 交給 match-progression
  class WaitReady wait
```

## Requirements

### Requirement: 一局的開始順序
每局 SHALL 依序完成：重新洗牌（見 `qkmj-rules/game-model`）、分配門風、發牌、開局補花，然後由莊家開始第一手。這段期間玩家 MUST NOT 需要做任何操作。

#### Scenario: 新的一局
- **WHEN** 上一局全員確認完畢
- **THEN** 系統自動洗牌、公開門風、發牌並完成補花，接著輪到莊家

### Requirement: 分配門風
每局開始時，系統 SHALL 隨機選出「開門」的一家（四家機率相同）：他的門風為東，依輪轉順序其後三家為南、西、北，並在發牌前公開。門風與誰是莊家無關，連莊時也重新決定。這是 QKMJ 的設計，予以保留：原作者的說明以「莊家（東家）由對面的西家開門」為例，從開門的一家起算各家的門風；原版以亂數代替擲骰子決定開門。門風用於花牌與風牌的台數（見 `qkmj-rules/scoring`）。

#### Scenario: 3 號座位開門
- **WHEN** 本局由 3 號座位開門
- **THEN** 門風為 3 號東、4 號南、1 號西、2 號北，不論莊家是誰

#### Scenario: 連莊時重新決定
- **WHEN** 莊家連莊，開始下一局
- **THEN** 系統重新隨機決定開門的一家，各家的門風可能與上一局不同

### Requirement: 發牌
系統 SHALL 發給每家 16 張，莊家多發 1 張，共 17 張。每位玩家只收到自己的牌；其他人只知道各家的張數。

#### Scenario: 發牌之後
- **WHEN** 發牌完成
- **THEN** 每位玩家看到自己的 16 張（莊家 17 張），以及其他三家的張數

### Requirement: 開局補花
發牌後，系統 SHALL 從莊家開始依輪轉順序，替每家把暗手中的花牌全部亮出並各補一張；補到的若又是花牌，就繼續亮出再補，直到這家沒有花牌，才換下一家。全程不需要玩家操作。亮出的花牌公開，補到的牌只有本人知道。開局期間不詢問花牌宣告，四家都補完之後才檢查一次（見「開局後的花牌宣告」）。

```mermaid
flowchart TD
  A[從莊家開始] --> B{這家暗手有花牌？}
  B -->|有| C[亮出花牌 / 公開<br/>補一張 / 私有]
  C --> B
  B -->|沒有| D{四家都處理過了？}
  D -->|否| E[換下家] --> B
  D -->|是| F[檢查八仙過海與七搶一]
```

#### Scenario: 補到的又是花
- **WHEN** 開局時某家亮出「春１」，補到的牌是「菊３」
- **THEN** 「菊３」也被亮出，再補一張，直到補到的不是花牌

### Requirement: 開局後的花牌宣告
開局補花全部完成後，若有玩家持有全部 8 張花，或一家持有 7 張、另一家持有 1 張，系統 SHALL 依 `qkmj-rules/claim-arbitration` 的花牌宣告視窗，詢問持有 8 張或 7 張花的玩家是否宣告八仙過海或七搶一；宣告成立時，本局直接以胡牌結束，不進入莊家第一手。

#### Scenario: 開局就集滿八張花
- **WHEN** 開局補花完成後，2 號座位持有全部 8 張花
- **THEN** 系統詢問 2 號座位是否宣告八仙過海；宣告則本局以 2 號座位胡牌結束

### Requirement: 莊家第一手
開局補花完成且沒有花牌宣告成立時，莊家 SHALL 不摸牌，直接以手上的 17 張進入 `qkmj-rules/turn-cycle` 的自身宣告（可以宣告自摸，即天胡；也可以暗槓）；沒有可宣告的項目時，直接等待莊家出牌。

#### Scenario: 莊家一開始就能胡
- **WHEN** 莊家拿到的 17 張已經是胡牌型
- **THEN** 系統詢問莊家是否自摸；宣告則以天胡計算

#### Scenario: 莊家沒有可宣告的項目
- **WHEN** 莊家的 17 張不能胡也不能槓
- **THEN** 系統直接等待莊家出牌

### Requirement: 一局的結束方式
一局 SHALL 只以下列方式之一結束：胡牌（自摸、胡別人打出的牌、搶槓、七搶一、八仙過海）、流局（見 `qkmj-rules/turn-cycle`），或有人離開而中止（見 `qkmj-rules/match-progression`）。每局最多一位胡牌者。

#### Scenario: 兩家都能胡同一張牌
- **WHEN** 一張打出的牌讓兩家都能胡，兩家都宣告胡
- **THEN** 只有一家胡牌（由 `qkmj-rules/claim-arbitration` 決定），本局結束

### Requirement: 亮牌
本局以胡牌或流局結束時，系統 SHALL 向所有玩家公開四家的暗手與暗槓牌面；因有人離開而中止時不亮牌。

#### Scenario: 流局亮牌
- **WHEN** 本局流局
- **THEN** 所有玩家都看得到四家的暗手與暗槓牌面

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

### Requirement: 等待全員確認
結算或流局公開後，系統 SHALL 進入 WaitReady：同桌每位玩家都送出「確認」後，才交給 `qkmj-rules/match-progression` 更新莊家與圈風，並開始下一局。等待期間不接受其他牌局動作。原版流局時只等開桌者確認就開始下一局，不得沿用。

#### Scenario: 還有人沒確認
- **WHEN** 四人中有三人已確認，最後一人還沒確認
- **THEN** 下一局不會開始，直到最後一人也確認

#### Scenario: 流局也等全員
- **WHEN** 本局流局，只有開桌者確認
- **THEN** 下一局不會開始，直到其他三人也確認
