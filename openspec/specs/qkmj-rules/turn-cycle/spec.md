# qkmj-rules/turn-cycle Specification

## Purpose

定義一局中「輪到某家」之後的狀態機：等待摸牌、摸牌、補花、自身宣告（自摸、暗槓、加槓）、等待出牌、出牌後依宣告結果轉移，以及流局條件與思考時間。宣告怎麼裁決見 `qkmj-rules/claim-arbitration`。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "WaitDraw 等待摸牌" as WaitDraw
  state "取得一張牌" as Drawn
  state "亮花並補牌" as Flower
  state "計算自身選項" as SelfCheck
  state "WaitSelfDeclare 自身宣告" as WaitSelf
  state "搶槓視窗（claim-arbitration）" as RobKong
  state "WaitDiscard 等待出牌" as WaitDiscard
  state "出牌後的宣告視窗（claim-arbitration）" as Claim
  state "流局檢查" as WallCheck
  state "本局結束（hand-lifecycle）" as HandEnd

  [*] --> WaitDraw : 輪到此家 / 公開 輪到誰，私有 摸牌提示
  [*] --> SelfCheck : 莊家第一手，不摸牌
  WaitDraw --> Drawn : 摸牌 / 私有 牌面，公開 可摸張數
  Drawn --> Flower : 是花牌
  Flower --> Drawn : 自動補一張 / 公開 花牌
  Flower --> HandEnd : 宣告八仙過海或七搶一
  Drawn --> SelfCheck : 不是花牌
  SelfCheck --> WaitSelf : 可自摸或可槓 / 私有 可選項目
  SelfCheck --> WaitDiscard : 沒有可選項目
  WaitSelf --> WaitDiscard : 無
  WaitSelf --> HandEnd : 自摸
  WaitSelf --> WaitDraw : 暗槓 / 公開 有人暗槓（不含牌面）
  WaitSelf --> RobKong : 加槓
  RobKong --> HandEnd : 有人搶槓
  RobKong --> WaitDraw : 沒人搶槓 / 公開 加槓
  WaitDiscard --> Claim : 出牌 / 公開 打出的牌與思考時間
  Claim --> HandEnd : 胡
  Claim --> WaitDraw : 槓 / 公開 牌組，換宣告者
  Claim --> WaitDiscard : 碰或吃 / 公開 牌組，換宣告者
  Claim --> WallCheck : 沒人宣告
  WallCheck --> WaitDraw : 可摸張數大於 0 / 換出牌者的下家
  WallCheck --> HandEnd : 可摸張數為 0 / 公開 流局
  class WaitDraw,WaitSelf,WaitDiscard wait
```

## Requirements

### Requirement: 等待摸牌
輪到某家摸牌時（上一家出牌後沒人宣告，或自己剛槓完要補牌），系統 SHALL 公開輪到誰、私下提示該家摸牌，並進入 WaitDraw，只等待該家送出「摸牌」。槓後補牌也要玩家送出摸牌，這是原版的作法，予以保留。

#### Scenario: 沒人宣告後輪到下家
- **WHEN** 2 號座位出牌後沒有人宣告，且可摸張數大於 0
- **THEN** 系統公開輪到 3 號座位，並等待 3 號座位送出摸牌

#### Scenario: 槓後補牌
- **WHEN** 玩家剛完成暗槓
- **THEN** 系統仍由該玩家進入 WaitDraw，等待他送出摸牌來補牌

### Requirement: 摸牌
該家送出「摸牌」後，系統 SHALL 從可摸的牌中取一張給該家：牌面只有該家知道；誰摸了牌與新的可摸張數公開。摸到花牌時依「摸到花牌時補花」處理，否則進入計算自身選項。

#### Scenario: 摸到一般的牌
- **WHEN** 3 號座位送出摸牌，摸到「七筒」
- **THEN** 只有 3 號座位知道是「七筒」，其他人看到 3 號座位多了一張牌、可摸張數減一

### Requirement: 摸到花牌時補花
摸到或補到花牌時，系統 SHALL 公開亮出該花牌，並自動替該家補一張，不需要再送出摸牌；補到花牌就重複。亮花後若同一家持有 8 張花，或 7 張與 1 張分在兩家，SHALL 先進入花牌宣告視窗（見 `qkmj-rules/claim-arbitration`），沒人宣告才繼續補牌。原版開桌者摸到花要再按一次摸牌，而且牌牆會多跳過一張，其他人卻是自動補花；這種不一致不得沿用。

```mermaid
flowchart TD
  A[摸到或補到花牌] --> B[亮出花牌 / 公開]
  B --> C{同一家 8 張花<br/>或 7 張與 1 張分在兩家？}
  C -->|是| D[花牌宣告視窗<br/>claim-arbitration]
  D -->|有人宣告| E[本局以胡牌結束]
  D -->|沒人宣告| F
  C -->|否| F[自動補一張 / 私有]
  F --> G{補到花牌？}
  G -->|是| B
  G -->|否| H[計算自身選項]
```

#### Scenario: 摸到花牌
- **WHEN** 開桌者在牌局中摸到「夏２」
- **THEN** 「夏２」公開亮出，系統自動替開桌者補一張；從摸牌到補完，可摸張數共減少兩張（摸到的花與補進來的牌）

#### Scenario: 補到的又是花
- **WHEN** 玩家摸到「梅１」，補到的是「竹４」
- **THEN** 「竹４」也公開亮出，系統再補一張，直到補到的不是花牌

### Requirement: 計算自身選項
該家摸到或補到非花牌之後，以及莊家第一手時，系統 SHALL 計算該家可做的自身宣告：自摸（暗手與牌組組成胡牌型，見 `qkmj-rules/scoring`）；暗槓（暗手中任何四張相同的牌）；加槓（暗手中任何一張與自己碰出的牌組相同的牌）。可摸張數為 0 時不提供暗槓與加槓；過水狀態中不提供自摸（見 `qkmj-rules/claim-arbitration`）。已宣告聽牌的玩家只計算自摸，不提供暗槓與加槓；已成為相公的玩家沒有任何選項（見 `qkmj-rules/ready-declaration`）。有選項時私下告知並進入 WaitSelfDeclare，否則直接進入 WaitDiscard。原版只檢查剛摸到的那張牌能不能槓，不得沿用。

#### Scenario: 早就有四張相同的牌
- **WHEN** 玩家暗手中早就有四張「五萬」，這一輪摸到的是「二索」
- **THEN** 該玩家的自身選項包含暗槓「五萬」

#### Scenario: 之前保留的牌可以加槓
- **WHEN** 玩家先前碰了「白板」，暗手中留著第四張「白板」，這一輪摸到別的牌
- **THEN** 該玩家的自身選項包含加槓「白板」

#### Scenario: 牌牆已沒有可摸的牌
- **WHEN** 玩家摸走最後一張可摸的牌，暗手中有四張相同的牌
- **THEN** 該玩家的自身選項不包含暗槓，只有能胡時才有自摸

#### Scenario: 已宣告聽牌的玩家摸到第四張
- **WHEN** 已宣告聽牌的玩家暗手有三張「五萬」，摸到第四張「五萬」，而這張牌不能讓他胡
- **THEN** 他沒有任何自身選項

### Requirement: 自身宣告
在 WaitSelfDeclare，系統 SHALL 只等待該家送出：無（進入 WaitDiscard）；自摸（本局以自摸結束）；暗槓並指定牌（公開「有人暗槓」但不含牌面，然後進入 WaitDraw 補牌）；加槓並指定牌（先進入搶槓視窗，見 `qkmj-rules/claim-arbitration`；沒人搶槓才公開加槓，然後進入 WaitDraw 補牌）。補到牌之後會重新計算自身選項，所以可以連續槓。

#### Scenario: 放棄自摸
- **WHEN** 玩家可以自摸，但送出「無」
- **THEN** 系統進入 WaitDiscard，等待該玩家出牌

#### Scenario: 加槓被搶
- **WHEN** 玩家加槓「三筒」，另一家可以用「三筒」胡牌並宣告胡
- **THEN** 加槓不成立，本局以搶槓胡結束

#### Scenario: 連續槓
- **WHEN** 玩家暗槓後補到一張牌，又能與暗手中的三張組成槓
- **THEN** 系統再次進入 WaitSelfDeclare，讓該玩家選擇是否再槓

### Requirement: 等待出牌
在 WaitDiscard，系統 SHALL 只等待該家送出「出牌」，並指定暗手中的一張牌（包括剛摸到的牌）。出牌後，系統 SHALL 公開打出的牌與出牌者，把這張牌加到出牌紀錄的最後，公開該家更新後的累計思考時間，然後進入出牌後的宣告視窗（見 `qkmj-rules/claim-arbitration`）。

#### Scenario: 打出剛摸到的牌
- **WHEN** 玩家摸到「北風」後直接把它打出
- **THEN** 所有玩家看到該玩家打出「北風」，系統開始判斷其他三家能否宣告

### Requirement: 宣告結果的轉移
出牌後的宣告視窗結束時，系統 SHALL 依結果轉移：有人胡 → 本局以胡牌結束；有人槓 → 宣告者公開牌組、成為目前的玩家，進入 WaitDraw 補牌；有人碰或吃 → 宣告者公開牌組、成為目前的玩家，直接進入 WaitDiscard；沒人宣告 → 進入流局檢查。之後的輪轉從目前玩家的下家繼續，中間的座位被跳過。

```mermaid
flowchart TD
  R{宣告視窗的結果} -->|胡| W[本局以胡牌結束]
  R -->|槓| K[宣告者公開槓<br/>成為目前的玩家<br/>WaitDraw 補牌]
  R -->|碰或吃| P[宣告者公開牌組<br/>成為目前的玩家<br/>WaitDiscard]
  R -->|沒人宣告| C{可摸張數為 0？}
  C -->|是| D[流局]
  C -->|否| N[出牌者的下家<br/>WaitDraw]
```

#### Scenario: 對家碰牌後跳過中間的座位
- **WHEN** 1 號座位出牌，3 號座位碰了這張牌並出牌，之後沒人宣告
- **THEN** 下一個摸牌的是 4 號座位，2 號座位被跳過

#### Scenario: 吃牌不用摸牌
- **WHEN** 下家吃了上家打出的牌
- **THEN** 下家不摸牌，系統直接等待下家出牌

### Requirement: 流局條件
出牌後沒人宣告時，若可摸張數為 0，系統 SHALL 以流局結束本局並公開；否則輪到出牌者的下家，進入 WaitDraw。流局的後續見 `qkmj-rules/hand-lifecycle` 與 `qkmj-rules/match-progression`。

#### Scenario: 最後一張打出沒人胡
- **WHEN** 可摸張數為 0，目前的玩家打出一張牌，沒有人胡
- **THEN** 本局流局，所有玩家看到流局的結果

### Requirement: 最後一張只能胡
可摸張數為 0 之後打出的牌，系統 SHALL 只讓其他玩家宣告胡，不提供吃、碰、槓；這時也不提供暗槓與加槓。保留的 16 張 MUST NOT 因為補牌而被摸走。原版這時仍可吃、碰、槓，槓了會摸進保留牌，不得沿用。

#### Scenario: 最後一張可以碰但不提供
- **WHEN** 可摸張數為 0，目前的玩家打出一張下家手上有一對的牌，但下家不能胡
- **THEN** 下家不會被詢問，本局流局

#### Scenario: 最後一張可以胡
- **WHEN** 可摸張數為 0，打出的牌讓另一家可以胡
- **THEN** 該家被詢問是否胡；宣告則以河底撈魚計算

### Requirement: 思考時間
系統 SHALL 為每位玩家累計思考時間：從該家可以出牌的那一刻（摸牌、補牌或吃碰之後）開始計時，到該家出牌為止；累計值在每次出牌後公開，每局開始時歸零。基線不設決策時限（原版亦同），是否加入時限與掛機處理留給新專案決定。

#### Scenario: 出牌後更新思考時間
- **WHEN** 玩家摸牌後想了 12 秒才出牌
- **THEN** 該玩家公開的累計思考時間增加 12 秒
