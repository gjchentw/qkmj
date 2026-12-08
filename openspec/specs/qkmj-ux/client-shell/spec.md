# qkmj-ux/client-shell Specification

## Purpose

定義玩家這一端的用戶端狀態機：從連線、登入問答、大廳、等桌到打牌，每個狀態顯示哪個畫面、接受哪些按鍵、游標停在哪裡，以及「按 Enter 繼續」等提示的節奏。牌局本身的規則與狀態見 `qkmj-rules/*`；座標見 `qkmj-ux/screen-matrix`；按鍵細節見 `qkmj-ux/input-controls`。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "連線中（大廳畫面）" as Connecting
  state "WaitName 詢問名稱" as WaitName
  state "WaitPassword 詢問密碼" as WaitPassword
  state "WaitNewUser 新名稱確認與設定密碼" as WaitNewUser
  state "WaitKillDup 重複登入確認" as WaitKillDup
  state "大廳（大廳畫面）" as Lobby
  state "等桌（大廳畫面）" as AtTable
  state "打牌（打牌畫面）" as Playing
  [*] --> Connecting
  Connecting --> [*] : 連不上 / 顯示無法連線
  Connecting --> WaitName : 已連線 / 顯示啟動訊息
  WaitName --> WaitPassword : 名稱已註冊
  WaitName --> WaitNewUser : 名稱未註冊
  WaitNewUser --> WaitName : 不使用此名稱
  WaitNewUser --> Lobby : 註冊完成
  WaitPassword --> WaitName : 密碼錯誤，未滿 3 次
  WaitPassword --> [*] : 連錯 3 次
  WaitPassword --> WaitKillDup : 帳號已在線上
  WaitKillDup --> [*] : 回答否
  WaitKillDup --> Lobby : 回答是
  WaitPassword --> Lobby : 密碼正確
  Lobby --> AtTable : 開桌或加入成功
  AtTable --> Lobby : 離開、被踢或桌長關桌
  AtTable --> Playing : 第 4 人入座
  Playing --> AtTable : 有人離開，未滿 4 人
  Playing --> Lobby : 自己離開、被踢或桌長關桌
  class WaitName,WaitPassword,WaitNewUser,WaitKillDup wait
```

## Requirements

### Requirement: 頂層狀態與畫面
用戶端 SHALL 只有下列頂層狀態，每個狀態固定使用一個畫面：連線中與登入問答、大廳、等桌使用大廳畫面；打牌使用打牌畫面（兩種畫面見 `qkmj-ux/screen-matrix`）。已經在牌桌、但還沒湊滿 4 人時（等桌），仍然停留在大廳畫面。

#### Scenario: 開桌之後
- **WHEN** 玩家用 /serv 開桌，桌上只有自己
- **THEN** 畫面仍是大廳畫面，訊息區出現開桌說明，玩家可以繼續下指令

### Requirement: 登入問答
連線後，用戶端 SHALL 依頂層狀態圖逐一提出問答（字串見 `qkmj-ux/session`），每個問題都從 (23,11) 開始顯示，回答接在問題之後。回答時可輸入可列印字元到長度上限（名稱 10、密碼 8、是否 1），Backspace 或 Ctrl-H 刪除最後一個字，Ctrl-U 清空，Enter 送出，方向鍵無作用；密碼以「*」顯示。登入完成前，其他按鍵都不會被當成指令或對話。

#### Scenario: 名稱超過長度
- **WHEN** 玩家在名稱提示後輸入第 11 個字元
- **THEN** 該字元不會出現，回答維持 10 個字元

### Requirement: 大廳與等桌的輸入
在大廳與等桌狀態，用戶端 SHALL 只有對話模式：按鍵都用來編輯輸入欄，Enter 送出指令或對話（見 `qkmj-ux/input-controls`），TAB 沒有作用。

#### Scenario: 大廳按 TAB
- **WHEN** 玩家在大廳按 TAB
- **THEN** 輸入欄內容與游標都不變

### Requirement: 進入打牌畫面
第 4 位玩家入座時，用戶端 SHALL 切換到打牌畫面：清空整個畫面、畫出框線、清空訊息區、輸入欄改為 43 欄，然後開始第一局。每局開始時，若玩家不在對話模式，輸入模式設為打牌模式；若玩家正在對話模式，SHALL 留在對話模式，並把「TAB 要回到的模式」設為打牌模式。原版每局開始都直接切到打牌模式，會打斷打字，不得沿用。

#### Scenario: 開局時正在打字
- **WHEN** 新的一局開始時，玩家正在輸入欄打字
- **THEN** 輸入欄內容與游標不變；玩家按 TAB 後進入打牌模式

### Requirement: 打牌畫面的輸入模式
打牌畫面的輸入模式 SHALL 有五種：打牌、動作選擇、吃法選擇、繼續與對話，依下圖轉移。TAB 在對話模式與其他四種之間切換，並記住切換前的模式。出現可宣告的選項時，若在打牌模式就立即進入動作選擇模式；若在對話模式，就留在對話模式，並把記住的模式改為動作選擇。四圈統計畫面出現時，不論原本在哪個模式都切到對話模式，並把記住的模式改為繼續；在繼續模式確認後回到對話模式，記住的模式改回打牌。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "PLAY 打牌模式" as PLAY
  state "WaitCheck 動作選擇模式" as CHECK
  state "WaitEat 吃法選擇模式" as EAT
  state "TALK 對話模式" as TALK
  state "WaitContinue 繼續模式" as CONT
  [*] --> PLAY : 一局開始
  PLAY --> CHECK : 出現可宣告的選項 / 動作列反白、提醒
  CHECK --> PLAY : 選定無、碰、槓、胡，或只有一種吃法
  CHECK --> EAT : 選吃且有兩種以上吃法 / 畫出吃法框
  EAT --> PLAY : 選定吃法 / 清除吃法框
  PLAY --> TALK : TAB
  CHECK --> TALK : TAB
  EAT --> TALK : TAB
  TALK --> PLAY : TAB，記住的是 PLAY
  TALK --> CHECK : TAB，記住的是 CHECK
  TALK --> EAT : TAB，記住的是 EAT
  PLAY --> TALK : 四圈統計畫面出現 / 記住的模式改為 CONT
  TALK --> CONT : TAB，記住的是 CONT
  CONT --> TALK : TAB
  CONT --> TALK : Enter 或 Space / 送出確認，記住的模式改為 PLAY
  class CHECK,EAT,CONT wait
  note right of TALK
    在 TALK 時出現可宣告的選項
    不切換模式，只把記住的模式改為 CHECK
    在 TALK 時四圈統計畫面出現
    留在 TALK，把記住的模式改為 CONT
  end note
```

#### Scenario: 對話中出現可碰的牌
- **WHEN** 玩家在對話模式時，對家打出一張自己可以碰的牌
- **THEN** 動作列反白並提醒，但仍在對話模式；按 TAB 後進入動作選擇模式

#### Scenario: 四圈統計畫面出現
- **WHEN** 玩家在打牌模式看完金額統計按 Enter，這一局打完一將
- **THEN** 四圈統計畫面出現，輸入模式是對話模式，游標在輸入欄；按 TAB 後進入繼續模式

#### Scenario: 確認之後的下一局
- **WHEN** 玩家在繼續模式確認，之後全員確認、下一局開始
- **THEN** 玩家仍在對話模式（依「進入打牌畫面」），按 TAB 後進入打牌模式

### Requirement: 摸打狀態
在打牌模式中，用戶端 SHALL 依下圖追蹤摸打狀態，並只在對應狀態接受對應的按鍵：等待時打牌按鍵都沒有作用；摸牌提示時 Enter 或 Space 送出摸牌；選牌出牌時可以移動選牌、按代號或 Enter、Space 出牌。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "WAIT 等待" as WAIT
  state "WaitDraw 摸牌提示" as GET
  state "WaitThrow 選牌出牌" as THROW
  [*] --> WAIT : 一局開始
  WAIT --> GET : 輪到自己摸牌 / 新牌位置反白「摸牌」、提醒
  GET --> WAIT : Enter 或 Space / 送出摸牌
  WAIT --> THROW : 收到不是花的牌、吃碰成立、或莊家第一手
  WAIT --> GET : 自己的槓成立 / 反白「摸牌」
  THROW --> WAIT : 出牌 / 牌加到牌河、手牌重新排序
  class GET,THROW wait
```

#### Scenario: 等待時按 Enter
- **WHEN** 還沒輪到自己，玩家在打牌模式按 Enter
- **THEN** 沒有任何作用

### Requirement: 各模式接受的按鍵
用戶端 SHALL 依下表處理按鍵，表中沒有的按鍵都沒有作用（細節見 `qkmj-ux/input-controls`）。

| 模式 | 按鍵 | 作用 |
|---|---|---|
| 打牌（摸牌提示） | Enter、Space | 摸牌 |
| 打牌（選牌出牌） | 代號字母、← → , .、Enter、Space、5 | 出牌、移動選牌（兩端循環）、出牌、宣告或取消聽牌（見 `qkmj-ux/ready-declaration`） |
| 動作選擇 | 0–5、← → , .、Enter、Space | 直接選定、移動（六項，兩端循環）、確認；不可用的項目被忽略 |
| 吃法選擇 | 吃法的第一個數字、← → , .、Enter、Space | 直接選定、移動（不循環）、確認 |
| 繼續 | Enter、Space | 送出四圈統計的確認 |
| 對話 | 編輯鍵、Enter | 編輯輸入欄、送出 |
| 打牌畫面的五種模式 | TAB、Ctrl-L | 切換對話、重繪（原版的繼續模式不能重繪） |

```mermaid
flowchart TD
  K[收到按鍵] --> G{Ctrl-C？}
  G -->|是| Q[離開程式]
  G -->|否| M{有提示正在等待？}
  M -->|問答| A[編輯回答或送出]
  M -->|按 Enter 繼續| E{是 Enter？}
  E -->|是| C[結束提示]
  E -->|否| I[忽略]
  M -->|沒有| S{目前的輸入模式}
  S -->|對話| T[編輯輸入欄]
  S -->|打牌| P[依摸打狀態處理]
  S -->|動作選擇| H[選擇動作]
  S -->|吃法選擇| X[選擇吃法]
  S -->|繼續| Y[確認四圈統計]
```

#### Scenario: 動作選擇時按不可用的數字
- **WHEN** 只有碰可用，玩家按 1
- **THEN** 沒有任何作用，仍在動作選擇模式

#### Scenario: 選牌出牌時按 5
- **WHEN** 輪到自己出牌，玩家按 5
- **THEN** 聽牌宣告設為待確認，仍停在選牌出牌，可以繼續選牌

#### Scenario: 繼續模式按 Enter
- **WHEN** 玩家在繼續模式按 Enter
- **THEN** 送出四圈統計的確認，回到對話模式

#### Scenario: 繼續模式按數字鍵
- **WHEN** 玩家在繼續模式按 3
- **THEN** 沒有任何作用，仍在繼續模式

### Requirement: 游標位置
用戶端 SHALL 讓游標保持可見，並依目前狀態停在下表的位置。原版只用游標本身表示選中的牌、動作或吃法，沒有其他標示；重製版 SHALL 保留這個位置，可以另外加上不改變版面的標示。

| 狀態 | 游標位置 |
|---|---|
| 問答 | 提示與回答之後，(23, 11 + 提示的寬度 + 已輸入的寬度) |
| 對話 | 輸入欄目前的編輯位置，(23, 11 + 游標之前文字的寬度) |
| 打牌模式 | 第 15 列、選中那張牌的欄；新牌位置為 (15,45) |
| 動作選擇 | (13, 59+3i)，i 為選中的動作（0–5） |
| 吃法選擇 | (16, 61+4k)，k 為選中的吃法 |
| 繼續 | (16,21)，四圈統計畫面「[ ]」的中間 |
| 按 Enter 繼續 | 提示文字之後 |

#### Scenario: 選牌
- **WHEN** 暗手 16 張，玩家把選牌移到代號 C
- **THEN** 游標停在 (15,16)

#### Scenario: 問答時的游標
- **WHEN** 系統詢問「請輸入你的名字：」，玩家已輸入「小明」
- **THEN** 游標停在 (23,31)

#### Scenario: 動作選擇時移到「胡」
- **WHEN** 玩家在動作選擇模式把游標移到「胡」
- **THEN** 游標停在 (13,71)

#### Scenario: 繼續模式的游標
- **WHEN** 四圈統計畫面上，玩家按 TAB 進入繼續模式
- **THEN** 游標停在 (16,21)；再按 TAB 回到對話模式時，游標回到輸入欄的編輯位置

### Requirement: 選牌的預設位置
每次進入選牌出牌狀態（摸到牌、吃碰成立、莊家第一手），以及每次出牌之後，用戶端 SHALL 把選牌放在新牌位置（代號最大的那張，游標在 (15,45)）。

#### Scenario: 摸牌後直接出牌
- **WHEN** 玩家摸牌後立刻按 Enter
- **THEN** 打出的是剛摸到的那張牌

### Requirement: 結果畫面與按 Enter 繼續
一局結束時，用戶端 SHALL 依下圖顯示結果並等待 Enter：胡牌時先顯示胡牌畫面，按 Enter 後顯示金額統計，再按 Enter 才送出「確認」；流局時顯示流局畫面，按 Enter 後送出確認。提示「請按 <ENTER> 繼續......」顯示在 (23,11)，只有 Enter 有效；送出確認後等待其他人，全員確認後開始下一局。打完一將的那一局，金額統計按 Enter 後先不送出確認，改為顯示四圈統計畫面，由玩家在繼續模式確認（見「打牌畫面的輸入模式」）。

```mermaid
stateDiagram-v2
  classDef wait fill:#fff3bf,stroke:#e67700,stroke-width:2px
  state "WaitKeyWin 胡牌畫面" as Win
  state "WaitKeySettle 金額統計" as Settle
  state "WaitKeyDraw 流局畫面" as Draw
  state "WaitContinue 四圈統計畫面" as Stats
  state "等待其他人確認" as Others
  [*] --> Win : 有人胡牌 / 亮牌、提醒
  [*] --> Draw : 流局 / 亮牌、提醒
  Win --> Settle : Enter
  Settle --> Others : Enter，還沒打完一將 / 送出確認
  Settle --> Stats : Enter，打完一將 / 顯示四圈統計畫面
  Stats --> Others : 在繼續模式按 Enter 或 Space / 送出確認、顯示「開始新的牌局...」
  Draw --> Others : Enter / 送出確認
  Others --> [*] : 全員確認 / 下一局開始
  class Win,Settle,Draw,Stats wait
```

#### Scenario: 胡牌後按兩次 Enter
- **WHEN** 有人胡牌，這一局還沒打完一將，玩家在胡牌畫面按 Enter，再在金額統計按 Enter
- **THEN** 用戶端送出確認，等其他人都確認後開始下一局

#### Scenario: 打完一將
- **WHEN** 北風圈 4 號座位做莊，閒家胡牌，玩家在胡牌畫面按 Enter，再在金額統計按 Enter
- **THEN** 用戶端還沒送出確認，畫面換成四圈統計畫面；玩家按 TAB 再按 Enter 後才送出確認

### Requirement: 提示期間不得凍結
問答與「按 Enter 繼續」提示顯示期間，用戶端 SHALL 繼續接收並顯示其他玩家的動作、對話與計時，提示本身的位置與內容不變。原版的提示是同步迴圈，期間完全不處理網路訊息，也不更新畫面；這個作法不得沿用。

#### Scenario: 結算時有人說話
- **WHEN** 玩家停在金額統計畫面還沒按 Enter，同桌有人送出對話
- **THEN** 對話照常出現在訊息區，金額統計與提示保持不變

### Requirement: 回到大廳畫面
離開打牌畫面時（自己離開、被踢、桌長關桌，或同桌有人離開而不足 4 人），用戶端 SHALL 清空整個畫面並畫出大廳畫面、清空訊息區與輸入欄、切到對話模式，然後在訊息區顯示原因（字串見 `qkmj-ux/session`）。

#### Scenario: 同桌有人離開
- **WHEN** 打牌中另一位玩家離開
- **THEN** 畫面換回大廳畫面，訊息區顯示「<名稱> 離開此桌，目前人數剩下 3 人」，玩家仍在這一桌

### Requirement: 隨時可以離開與重繪
在任何狀態（包括問答與按 Enter 繼續），用戶端 SHALL 接受 Ctrl-C 離開程式，並正常結束連線；也 SHALL 接受 Ctrl-L 重繪（原版在問答時不接受 Ctrl-L，重製版要接受）。

#### Scenario: 在問答時按 Ctrl-C
- **WHEN** 玩家在密碼提示時按 Ctrl-C
- **THEN** 程式正常結束，終端恢復正常狀態
