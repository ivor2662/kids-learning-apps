# 資料移轉規格（Storage Schema V2）

版本：草案 7（最終審查補正）　日期：2026-12-15
依據：
- commit `9dcf568` 的實際程式碼
- [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)
- 第二輪審查意見，逐項回覆見 [PHASE2_REVIEW_RESPONSE.md](PHASE2_REVIEW_RESPONSE.md)

狀態：**設計文件，尚未實作。** 本文件不修改任何 App 原始碼，也不執行移轉。

## 0. 結論

**孩子身分**
- 內部 Kid ID 改為**不透明、永久固定**的 `kid_p857a5`（Hannah）、`kid_c9ucty`（Kyle）：
  - 不含姓名、不含年級，也不依顯示名稱產生。
  - localStorage 的 key 名稱、registry、prefs、各 App 的 UI 設定、紀錄與備份中的**身分欄位**都只用這兩個 ID。
  - 孩子自己輸入的造句全文照原樣保存（A-3），即使裡面寫了名字也不修改。
  - 「Hannah」「Kyle」只出現在 App 程式碼的名冊常數中，用來在畫面上顯示。
- **不透明 ID 不是保護機制。** H2（共用儲存分區）成立時，同一個分區裡的其他 Artifact 仍然讀得到全部學習紀錄與造句；只是不會從 key 或資料中直接看到孩子的名字。§2.10 有完整說明。
- 年級寫在「學籍（Enrollment）」，依學期管理，以 Kid ID 為準，而不是以舊代號為準。學籍預設值必須由家長確認與實際孩子一致。
- 舊代號 `g1`、`g3` **不推定孩子身分**。對照表只是「提案」：
  - 升級確認畫面不預先選取，家長必須逐筆明確指定給 Hannah、Kyle，或選「不確定」。
  - 允許指定給提案以外的孩子。
  - 升級後發現指定錯誤，可以用「更正舊資料歸屬」修正（§5.4）。
  - **家長確認前，不執行移轉。**

**舊統計怎麼處理**
- v1 的 `r`、`w`、`peek`、`answered`、`correct`、`rounds` **全部只放在 `legacy`**。
- V2 新制統計一律從 0 開始。舊資料不換算、不推測。
- 星星也從 0 開始（家長於 2026-12-15 決定，A-2）。升級前的星星數保存在 `totals.legacy.stars`，家長檢視的「歷史紀錄」看得到；孩子畫面上的星星從 0 重新累積。
- 家長檢視的「舊口徑」數字由 `legacy + 新制` 即時計算，所以答題規則、給星星的規則、「只練不熟的」篩選結果都和現在完全相同。

**移轉方式**
- 就地、只複製不搬移、可以重複執行。
- 所有會寫入多個 key 的操作，寫入前都要先寫「寫入日誌（journal）」，記下每個 key 原本的值，包括 registry、prefs。適用的操作有：移轉、完整還原、合併匯入、重設、更正歸屬、回到升級前、清除舊格式。
- 啟動時**依日誌本身的 `op` 與 `phase` 判斷**是否要回復，不看 `mig.state`。只要操作還沒到達提交點，就一律回復到操作前，並讀回驗證（§4.5）。
- **回復結果與失敗紀錄分開存放**：失敗的診斷資訊只寫入獨立的 `kla:v2:failure:<app>`（§4.7）。這個 key 永遠不會是任何操作的 entry，回復時也不會寫入 mig、backup、ui 或其他交易資料。所以回復完成後，每個 entry 都能逐一和原本的 `before` 比對。

**最後選擇的孩子**：`lastKidId` 改為各 App 自己的 UI 設定（`kla:v2:ui:<app>.lastKidId`），不再放在共用的 prefs 中。三個 App 的移轉不會互相覆蓋。

**備份**
- 依 App 前綴盤點所有屬於這個 App 的 key，包括未知年級代號、其他學期和舊版殘留。
- 分成「完整還原」與「合併匯入」兩種方式（§6）。checksum 不符時一律拒絕還原。

**題目 ID**：328 個題目 ID（自然 122、社會 94、國語 112）已凍結，並用 commit `9dcf568` 的教材重新計算驗證過，見 [migration/item-id-map-115-1.json](migration/item-id-map-115-1.json)。

---

## 1. 現況：實際存在的 localStorage key

依 commit `9dcf568` 的 `ls()` 呼叫點盤點，並對照發布歷史。

### 1.1 國語（舊 App ID：`guoyu-nanyi3`）

| key | 值 | 寫入位置（行號） | 備註 |
| --- | --- | --- | --- |
| `guoyu-nanyi3:115-1:g1` | 進度 JSON（§1.5） | `saveProg()`（634） | 一年級按鈕 |
| `guoyu-nanyi3:115-1:g3` | 進度 JSON | `saveProg()` | 三年級按鈕 |
| `guoyu-nanyi3:sem` | `"115-1"` | 家長檢視切換學期（891） | 只有切換過才會有 |
| `guoyu-nanyi3:lesson:g1`、`…:lesson:g3` | `"all"` 或課號 | 首頁選課（690） | |
| `guoyu-nanyi3:lesson` | `"all"` 或課號 | — | **舊版殘留**：12/8 第一版不分孩子；現行程式不讀 |

### 1.2 自然、社會（舊 App ID：`ziran-kh3`、`shehui-kh3`）

| key | 值 | 備註 |
| --- | --- | --- |
| `ziran-kh3:115-1:g1`、`:g3` | 進度 JSON | `g1` 是一年級按鈕選「我還是要玩」後留下的 |
| `ziran-kh3:sem` | `"115-1"` | |
| `ziran-kh3:unit` | `"all"` 或 `"1"`～`"4"` | **兩個按鈕共用** |
| `shehui-kh3:*` | 同上 | |

### 1.3 三個 App 共用名稱的設定 key

| key | 值 | 寫入的 App |
| --- | --- | --- |
| `kz:theme` | `"light"`、`"dark"`；沒有 key 表示跟隨系統 | 三科 |
| `kz:voice` | voiceURI，空字串表示自動 | 三科 |
| `kz:rate` | 數字字串，例如 `"0.8"` | 三科 |
| `kz:stylus` | `"1"`、`"0"` | 國語 |
| `kz:lastKid` | `"g1"`、`"g3"` | 三科 |

這些 key 實際上是否共用，取決於儲存分區，**目前未驗證**（TEST_STRATEGY §3）。

### 1.4 第十課試作版

`l10-theme`、`l10-voice`、`l10-rate`、`l10-stylus`、`l10v2-best-handwrite`、`l10v2-best-choose`，以及第一版的 `l10-best-write`、`l10-best-pick`。不移轉、不刪除，只在國語備份中當作「附帶 key」一起匯出（§6.1）。

### 1.5 也必須考慮的「非預期」key

| 情況 | 例子 | 怎麼產生 |
| --- | --- | --- |
| 其他學期 | `ziran-kh3:114-2:g3` | 現行程式只會寫 DATA 裡有的學期，但未來版本或手動還原可能產生 |
| 未知年級代號 | `guoyu-nanyi3:115-1:g2` | 同上 |
| 未知題目 ID | `items` 裡有 `c9-0`；`chars` 裡有不在教材的字 | 教材曾改版，或資料被手動編輯 |
| 壞掉的 JSON | 值無法解析 | 寫入中斷或手動編輯 |
| 同前綴的其他 key | `ziran-kh3:foo` | 不明 |

以上全部屬於該 App，**必須備份**；移轉時不能丟棄。

### 1.6 進度 JSON 的實際格式（v1）

國語（`apps/guoyu/app.template.html:628`）：

```json
{ "stars": 12, "rounds": 5, "answered": 48, "correct": 40,
  "chars": { "極": { "r": 2, "w": 1, "peek": 0 } },
  "sentences": [ { "w": "北極", "c": "極", "t": "北極很冷。", "peek": false, "d": "2026-12-08" } ] }
```

自然、社會（`apps/ziran/app.template.html:540`）：

```json
{ "stars": 3, "rounds": 2, "answered": 20, "correct": 15,
  "items": { "c1-3": { "r": 1, "w": 0, "peek": 0 }, "m2-0": { "r": 0, "w": 1, "peek": 1 } } }
```

### 1.7 v1 欄位與計分規則的實際語意

| 項目 | 實際行為（commit `9dcf568`） |
| --- | --- |
| `record(id, ok, peeked)` | `answered++`；答對時 `r++`、`correct++`，**沒看答案**才 `stars++`；答錯時 `w++` |
| `recordPeek(id)` | `peek++`。按一次「看答案」記一次；按鈕按完就隱藏，所以每題最多一次 |
| 國語看注音選字 `zhuyin`、聽音找字 `listen`、語詞 `vocab`，以及自然社會的配對 `match` | 自動批改：`record(c, ok, peeked)` |
| 國語寫字 `handwrite` | 自評：「我寫對了」呼叫 `record(c, true, peeked)`，「寫錯了」呼叫 `record(c, false, peeked)`；可以先看範字 |
| 自然社會的閃卡 `flash` | 自評：「記住了」呼叫 `record(id, true, false)`，「還不熟」呼叫 `record(id, false, false)`；翻卡不算看答案 |
| 國語認識生字 `cards` | 不記每一題，只在開始時 `rounds++` |
| 國語造句 `compose` | 開始時 `rounds++`；「看範例」每句最多記一次 `peek`；存檔時沒看範例才 `stars++`；**不呼叫 `record`** |
| `rounds` | 選擇題、寫字、閃卡、配對在**結束時**加一；認識生字、造句在**開始時**加一 |
| `isWeak(id)`（自然、社會） | `w > 0 && w >= r`，給「只練不熟的」使用 |
| 家長檢視 | 練習次數＝`rounds`；作答題數＝`answered`；答對率＝`correct ÷ answered`；常錯＝`w > 0` 依 `w` 排序；看過答案＝依 `peek` 排序 |
| `sentences[].d` | `toISOString().slice(0,10)`，是 **UTC 日期** |
| 第一版國語的 `g1` 紀錄 | 12/8 晚上以前，一年級按鈕練的是三上的字，所以 `…:115-1:g1` 可能同時有一上和三上的字 |

---

## 2. 設計方案

### 2.1 孩子（Kid）

**Kid ID 規則**

| 規則 | 內容 |
| --- | --- |
| 格式 | `kid_` 加 6 個隨機字元（小寫英文與數字，排除容易混淆的 `i`、`l`、`o`、`0`、`1`） |
| 產生方式 | 一次性隨機產生，**不由姓名、年級、出生年或任何個人資料推導**；不依姓名的字母順序排列 |
| 永久固定 | 經架構審查確認（【待確認】R-1）後寫入 `content/kids.lock.json`；build 檢查名冊的 ID 和 lock 檔相同，不得修改或刪除（T-PRIV-02） |
| 與其他欄位的關係 | 和年級、顯示名稱、舊代號都沒有關係。改名、升年級、更正舊資料歸屬時，ID 都不變 |

**名冊 `KID_DIRECTORY`**：寫在程式碼的常數（`src/core/identity.js`），**不寫入 localStorage，也不寫入備份檔**。

```json
{
  "kid_p857a5": { "displayName": "Hannah", "face": "🐣" },
  "kid_c9ucty": { "displayName": "Kyle",   "face": "🦊" }
}
```

- 畫面顯示時，用 ID 查名冊取得顯示名稱，例如選孩子畫面顯示「🐣 Hannah（一年級）」，年級取自學籍。
- 備份預覽、升級確認畫面、家長檢視也是從名冊查名字。備份檔本身只存 ID。
- 名冊存在 App 的 HTML 裡。Artifact 預設只有擁有者看得到，但如果家長把 App 的連結分享給別人，對方就看得到名冊。這一點寫進 TESTING.md 的注意事項。

**舊代號對照（只是提案）**：

`PROPOSED_LEGACY_KID_MAP = { "g1": "kid_p857a5", "g3": "kid_c9ucty" }`

- 這只代表「一年級按鈕多半是 Hannah 用的」這個假設，**不推定孩子身分**。
- 在升級確認畫面上，這份對照只用來顯示「提示：一年級按鈕」，不會預先選取任何孩子。
- 實際歸屬以家長的選擇為準，記錄在 `mig.sources`（§4.4）。

### 2.2 學籍（Enrollment）與教材（Curriculum）

各學期的預設學籍是建置時的常數（`content/enrollments.json`），會寫進 registry 供其他 App 讀取：

```json
{
  "115-1": {
    "kid_p857a5": { "grade": 1, "curricula": { "guoyu": "guoyu/kx1a-115" } },
    "kid_c9ucty": { "grade": 3, "curricula": { "guoyu": "guoyu/ny3a-115", "ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115" } }
  }
}
```

**學籍必須與實際孩子一致**：
- 學籍以 Kid ID 為準。「`kid_p857a5`（Hannah）讀一年級」是對**孩子本人**的陳述，和舊資料是從哪個按鈕來的無關。
- 預設值由家長確認（【待確認】A-1）；升級確認畫面的第一步也會再確認一次（§4.2）。
- 家長回答不一致時，App 維持 v1（`onHold`，原因 `enrollmentMismatch`），需要修正 `enrollments.json` 後重新發布。Phase 2 不提供在 App 內修改學籍。
- 舊資料重新指定給另一個孩子時，學籍**不會**跟著改變：年級跟著孩子走，不跟著舊代號走。

**判斷方式改變**：程式裡用 `kid === "g1"` 判斷年級的地方，全部改成看學籍的 `grade`：
- 國語：`SEM()`、`G1()`，第 558–559 行。
- 自然、社會：第 575 行的選孩子判斷。

**自然、社會的 Hannah**：學籍裡沒有 `ziran`，所以維持現行行為：先顯示「這是三年級的課」，按下後用 `ziran/kx3a-115` 練習，紀錄存在 `kid_p857a5` 名下。

**升年級**：116 學年只要在 `enrollments.json` 新增 `"116-1"`，例如 Hannah 的 `grade` 改成 2。Kid ID 和舊紀錄都不用動（T-ISO-04）。

**教材**：

| curriculumId | 出版社 | 年級學期 | 學年度 | 舊 App ID |
| --- | --- | --- | --- | --- |
| `guoyu/ny3a-115` | 南一 | 三上 | 115 | `guoyu-nanyi3` |
| `guoyu/kx1a-115` | 康軒 | 一上 | 115 | `guoyu-nanyi3` |
| `ziran/kx3a-115` | 康軒 | 三上 | 115 | `ziran-kh3` |
| `shehui/kx3a-115` | 康軒 | 三上 | 115 | `shehui-kh3` |

教材和孩子之間沒有固定關係，只透過學籍連結。對照表也移除了原本 `curricula` 裡的 `legacyKidCode` 欄位。

### 2.3 題目 ID（Item ID）

| 科目 | 格式 | 範例 |
| --- | --- | --- |
| 國語 | `<curriculumId>/<字>` | `guoyu/ny3a-115/極` |
| 自然、社會 | `<curriculumId>/u<單元>/c<兩位數>`（閃卡）、`/m<兩位數>`（配對） | `ziran/kx3a-115/u1/c04` |

規則（build 檢查，TEST_STRATEGY T-ID）：

1. 每一題在教材資料中明寫 `id`，不再由陣列位置產生。
2. `content/ids.lock.json` 記錄已發布的 ID 與指紋。ID **不可以刪除、不可以重複使用**；停用的題目標 `retired: true`。
3. 指紋改變時，必須在 lock 檔寫明原因，否則建置失敗。
4. 新題目接在該單元最大號碼之後。

**指紋算法**：SHA-256（UTF-8）取十六進位前 12 碼，各類題目的輸入如下。

| 題目類型 | 指紋輸入 |
| --- | --- |
| 國語 | `字|注音` |
| 閃卡 | `題目|答案` |
| 配對 | `圖片代碼|題目|答案`（不含選項與解說，所以調整選項不會讓 ID 失效） |

### 2.4 共用型別：計數器（Counters）

為了讓每一題、總計、練習紀錄的欄位名稱完全一致，三處共用同一組計數器。**每次作答只會落在一個答題欄位**；`peekCount` 另外計算。

| 欄位 | 意義 | 來源練習 | 給星星（沿用現行規則） |
| --- | --- | --- | --- |
| `correctCount` | 自動批改：答對，**沒看答案** | zhuyin、listen、vocab、match | 是 |
| `wrongCount` | 自動批改：答錯，沒看答案 | 同上 | 否 |
| `peekCorrectCount` | 自動批改：**看答案後**答對 | 同上 | 否 |
| `peekWrongCount` | 自動批改：看答案後仍答錯 | 同上 | 否 |
| `selfKnownCount` | 自我評量：會（記住了／我寫對了），沒看答案 | flash、handwrite | 是 |
| `selfWeakCount` | 自我評量：不會（還不熟／寫錯了），沒看答案 | flash、handwrite | 否 |
| `peekSelfKnownCount` | 自我評量：看範字後選「我寫對了」 | handwrite | 否 |
| `peekSelfWeakCount` | 自我評量：看範字後選「寫錯了」 | handwrite | 否 |
| `peekCount` | 按「看答案／看範字／看範例」的次數 | zhuyin、listen、vocab、match、handwrite、compose | — |

說明：
- 閃卡沒有「看答案」按鈕（翻卡不算），所以不會出現 peek 開頭的自評欄位。
- 造句不計答題欄位，只有 `peekCount` 和造句紀錄；沒看範例而存檔時給星星，和現行規則相同。

### 2.5 Storage Schema V2 的 key

所有新 key 都用 `kla:` 開頭。`<app>` 是新的固定 App ID：`guoyu`、`ziran`、`shehui`。

| key | 內容 | 擁有者 |
| --- | --- | --- |
| `kla:v2:registry` | 孩子清單與學籍（§2.6） | **共用**：合併寫入（§5.3） |
| `kla:v2:prefs` | `{ "theme": null, "voiceURI": "", "rate": 0.8, "stylusMode": false }`（**不含** `lastKidId`） | **共用** |
| `kla:v2:rec:<app>:<學期>:<kidId>` | 學習紀錄（§2.7），例如 `kla:v2:rec:ziran:115-1:kid_c9ucty` | 該 App |
| `kla:v2:ui:<app>` | `{ "semester": "115-1", "lastKidId": "kid_c9ucty", "scope": { "kid_p857a5": "all", "kid_c9ucty": "10" } }` | 該 App |
| `kla:v2:mig:<app>` | 移轉狀態（§4.4） | 該 App |
| `kla:v2:backup:<app>` | `{ "lastExportAt": "2026-12-20T20:00:00+08:00" }` | 該 App |
| `kla:v2:journal:<app>` | 寫入日誌（§4.5），只在多 key 操作進行中存在；同一時間最多一份 | 該 App（不備份） |
| `kla:v2:failure:<app>` | 失敗診斷紀錄（§4.7）；不屬於任何交易，不備份、不還原 | 該 App（不備份） |
| `kla:snap:<app>:<時間>` | 快照：移轉、還原、重設前所有相關 key 的原始字串；最多保留 3 份 | 該 App（不備份） |

### 2.6 Registry

```json
{
  "schemaVersion": 2,
  "kids": {
    "kid_p857a5": { "addedAt": "2026-12-20T19:02:11+08:00", "retired": false },
    "kid_c9ucty":   { "addedAt": "2026-12-20T19:02:11+08:00", "retired": false }
  },
  "enrollments": {
    "115-1": {
      "kid_p857a5": { "grade": 1, "curricula": { "guoyu": "guoyu/kx1a-115" }, "updatedAt": "2026-12-20T19:02:11+08:00", "by": "guoyu" },
      "kid_c9ucty":   { "grade": 3, "curricula": { "guoyu": "guoyu/ny3a-115", "ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115" }, "updatedAt": "2026-12-20T19:02:11+08:00", "by": "guoyu" }
    }
  },
  "writes": [ { "by": "guoyu", "nonce": "a1b2c3d4", "at": "2026-12-20T19:02:11+08:00" } ]
}
```

- Registry **只是名冊與學籍的共享副本**。真正的來源是程式常數 `KID_DIRECTORY` 和 `enrollments.json`。所以 registry 壞掉或衝突時，練習不會受影響，學習紀錄也不會歸錯人（T-RGY-04）。
- 不存 `displayName`（§2.1）。
- `writes` 只保留最近 10 筆，用來偵測同時寫入。

### 2.7 學習紀錄（Record）

以下範例是「移轉完成後、還沒有新練習」的自然紀錄。欄位定義在本範例之後的三張表中逐一列出，TEST_STRATEGY 的 T-SCHEMA-01 會自動比對兩者是否一致。

```json
{
  "schemaVersion": 2,
  "appId": "ziran",
  "kidId": "kid_c9ucty",
  "semester": "115-1",
  "createdAt": "2026-12-20T19:02:11+08:00",
  "updatedAt": "2026-12-20T19:02:11+08:00",
  "totals": {
    "stars": 0,
    "rounds": 0,
    "counters": {
      "correctCount": 0, "wrongCount": 0, "peekCorrectCount": 0, "peekWrongCount": 0,
      "selfKnownCount": 0, "selfWeakCount": 0, "peekSelfKnownCount": 0, "peekSelfWeakCount": 0,
      "peekCount": 0
    },
    "legacy": { "basis": "v1-mixed", "stars": 3, "rounds": 2, "answered": 20, "correct": 15 }
  },
  "items": {
    "ziran/kx3a-115/u1/c04": {
      "counters": {
        "correctCount": 0, "wrongCount": 0, "peekCorrectCount": 0, "peekWrongCount": 0,
        "selfKnownCount": 0, "selfWeakCount": 0, "peekSelfKnownCount": 0, "peekSelfWeakCount": 0,
        "peekCount": 0
      },
      "lastPracticedAt": null, "wrongAt": null, "fixStreak": 0, "reviewBox": 1, "dueAt": null,
      "legacy": { "basis": "v1-mixed", "r": 1, "w": 0, "peek": 0 }
    },
    "ziran/kx3a-115/u2/m01": {
      "counters": {
        "correctCount": 0, "wrongCount": 0, "peekCorrectCount": 0, "peekWrongCount": 0,
        "selfKnownCount": 0, "selfWeakCount": 0, "peekSelfKnownCount": 0, "peekSelfWeakCount": 0,
        "peekCount": 0
      },
      "lastPracticedAt": null, "wrongAt": null, "fixStreak": 0, "reviewBox": 1, "dueAt": null,
      "legacy": { "basis": "v1-mixed", "r": 0, "w": 1, "peek": 1 }
    }
  },
  "practiceLogs": [],
  "sentences": [],
  "dailyGoals": { "goal": null, "history": {} },
  "unmapped": { "items": {}, "chars": {}, "extraFields": {} },
  "migration": { "source": "ziran-kh3:115-1:g3", "sourceSha256": "0000000000000000000000000000000000000000000000000000000000000000", "decision": "confirmed", "at": "2026-12-20T19:02:11+08:00", "build": "9dcf568" }
}
```

**頂層欄位**

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `schemaVersion` | 數字 | 固定為 2 |
| `appId` | 字串 | `guoyu`、`ziran`、`shehui` |
| `kidId` | 字串 | `kid_p857a5`、`kid_c9ucty` |
| `semester` | 字串 | 例如 `115-1` |
| `createdAt`、`updatedAt` | 字串 | 台北時區的 ISO 字串 |
| `totals` | 物件 | 見「totals」表 |
| `items` | 物件 | key 是題目 ID，值見「items 每一題」表 |
| `practiceLogs` | 陣列 | §2.8 |
| `sentences` | 陣列 | §2.9；只有國語 |
| `dailyGoals` | 物件 | 預留給 R-3；Phase 2 不使用 |
| `unmapped` | 物件 | `items`：對照不到的舊題目 ID → v1 原始 `{r,w,peek}`；`chars`：對照不到的字 → 同上；`extraFields`：v1 頂層的未知欄位 |
| `migration` | 物件或 `null` | 來源 key、來源原始字串的 SHA-256、家長決定、時間、build。新建立的紀錄是 `null` |

**totals**

| 欄位 | 說明 | 移轉時 | 移轉後 |
| --- | --- | --- | --- |
| `stars` | 新制星星（孩子畫面上看到的數字） | **0**（A-2：家長決定從 0 開始；升級前的星星在 `legacy.stars`） | 依現行規則增加；重設時歸零 |
| `rounds` | 新制練習次數 | 0 | 依現行規則增加（開始或結束時加一，§1.7） |
| `counters` | §2.4 的計數器，等於所有 `items[*].counters` 的加總（不變量 I-9） | 全部 0 | 每次作答時更新 |
| `legacy` | v1 的總計，**凍結不再變動**。`basis` 固定為 `"v1-mixed"` | 複製 v1 的 `stars`、`rounds`、`answered`、`correct` | 不變。沒有 v1 來源時為 `null` |

**items 每一題**

| 欄位 | 說明 | 移轉時 |
| --- | --- | --- |
| `counters` | §2.4 的計數器 | 全部 0 |
| `lastPracticedAt` | 最後作答時間 | `null`（舊資料沒有時間，不偽造） |
| `wrongAt` | 最後一次答錯或自評不會的時間 | `null` |
| `fixStreak` | 答錯之後連續答對（含自評會）的次數 | 0 |
| `reviewBox`、`dueAt` | Leitner 複習盒（1–5）與下次複習日；P1 才啟用 | `1`、`null`（初始值，不是推測值） |
| `legacy` | v1 的 `r`、`w`、`peek`，**凍結**；`basis` 固定為 `"v1-mixed"` | 複製；沒有 v1 資料時為 `null` |

#### 舊口徑檢視（v1-equivalent view）

Phase 2 期間，畫面行為必須和現在完全一樣。所以凡是現行程式用到 v1 數字的地方，都改用下列**即時計算**的值，**不寫回 V2 的統計欄位**。

```
r     = legacy.r + correctCount + peekCorrectCount + selfKnownCount + peekSelfKnownCount
w     = legacy.w + wrongCount + peekWrongCount + selfWeakCount + peekSelfWeakCount
peek  = legacy.peek + peekCount
answered = legacy.answered + Σ（八個答題欄位）
correct  = legacy.correct + Σ（correctCount + peekCorrectCount + selfKnownCount + peekSelfKnownCount）
rounds   = legacy.rounds + totals.rounds
stars    = legacy.stars + totals.stars   （只用於雙寫與 I-8、I-10；孩子畫面顯示 totals.stars）
```

用到這些值的地方：

| 用途 | 計算方式 |
| --- | --- |
| `isWeak` 與「只練不熟的」篩選 | `w > 0 && w >= r` |
| 家長檢視原有的練習次數、作答題數、答對率、常錯、看過答案 | 同 §1.7 |
| 雙寫期的 v1 降級 | 同上 |

家長檢視**另外新增**一列「新制統計（從移轉日開始）」：

| 數字 | 計算方式 |
| --- | --- |
| 自動批改答對率 | `correctCount ÷ (correctCount + wrongCount + peekCorrectCount + peekWrongCount)` |
| 看答案後答對 | `peekCorrectCount` |
| 自評會／不會 | 自評相關的四個欄位 |

兩種口徑分開顯示，不合併成一個數字。

### 2.8 練習紀錄 practiceLogs

每一回合一筆。答題欄位和 §2.4 **完全同名**，不使用 `right`、`self` 這類語意不明的名稱：

```json
{
  "t": "2026-12-20T19:10:40+08:00",
  "act": "match",
  "scope": "u2",
  "n": 10,
  "counts": {
    "correctCount": 7, "wrongCount": 1, "peekCorrectCount": 1, "peekWrongCount": 1,
    "selfKnownCount": 0, "selfWeakCount": 0, "peekSelfKnownCount": 0, "peekSelfWeakCount": 0,
    "peekCount": 2
  },
  "starsEarned": 7,
  "roundCounted": true,
  "ms": 312000,
  "done": true
}
```

| 欄位 | 說明 |
| --- | --- |
| `act` | `cards`、`zhuyin`、`listen`、`handwrite`、`vocab`、`compose`（國語）；`flash`、`match`（自然、社會） |
| `scope` | 國語是課號或 `all`；自然、社會是 `u1`～`u4` 或 `all` |
| `n` | 這回合的題數 |
| `counts` | 這回合各計數器的增量；和 items 的增量加總相等（T-RULE-09） |
| `starsEarned` | 這回合得到的星星 |
| `roundCounted` | 這回合有沒有讓 `totals.rounds` 加一（沿用 §1.7 的加一時機） |
| `ms` | 用時 |
| `done` | 是否完成整回合；中途離開為 `false` |

**保留規則**：保留 400 天，最多 1,000 筆，兩個條件取較嚴格的。被刪除的舊紀錄不影響 `totals`，因為 `totals` 是每次作答時直接累加的，不是從 log 加總。

**容量估計**：每筆約 330 bytes，1,000 筆約 330 KB；3 個 App × 2 個孩子最多約 2 MB。這已經接近 localStorage 約 5 MB 上限的一半，所以：
- 家長檢視顯示目前用量。
- 剩餘空間不足 1 MB 時，自動把上限降為 500 筆（T-PERS-04）。

### 2.9 造句 sentences

```json
{ "itemId": "guoyu/ny3a-115/極", "word": "北極", "text": "北極很冷。", "peeked": false, "date": "2026-12-08", "dateBasis": "utc", "t": null }
```

- 舊資料標 `dateBasis: "utc"`；新資料用台北日期，標 `dateBasis: "taipei"`，並填 `t`。
- 最多保留 60 筆，和現在相同。
- 隱私：見 §2.10。

### 2.10 安全與隱私

**H2 的實際風險**：如果探針判定為 H2，代表孩子使用的 Claude App 中，同一個儲存分區的**任何 Artifact**都能用 `localStorage` 讀取這些 key 的全部內容。這包括：
- 家長自己做的其他頁面
- 家長開啟的、別人分享的 Artifact

能讀到的內容有學習紀錄、星星、錯題、造句全文、registry 的學籍（年級）。**這和 Kid ID 是否不透明無關**；不透明 ID 不會阻止讀取，也不會加密任何資料。

| 風險 | 何時成立 | 不透明 ID 能做到的 | 其他處理 |
| --- | --- | --- | --- |
| 其他 Artifact 讀取學習紀錄 | H2 | **無法防止** | 1. 探針判定 H2 後，由架構審查者決定是否接受這個殘留風險（【待確認】R-3）。<br>2. 在 TESTING.md 建議：孩子使用的 iPad 上，不要用同一個 Claude 帳號開啟別人分享的 Artifact。<br>3. 不加密：加密金鑰也只能放在同一個頁面或同一個分區，無法真正保護資料，反而會增加資料遺失的風險 |
| 從 key 或身分欄位直接看到孩子的名字 | H2 | **可以避免**：key 名稱、registry、prefs、UI 設定、紀錄與備份的身分欄位都只有 ID；名冊不存 localStorage | T-PRIV-01 只檢查這些身分欄位。孩子輸入的造句全文**不在檢查範圍**，也不會為了通過檢查而修改（T-PRIV-03） |
| 從資料內容推測是哪個孩子 | H2 | **無法防止**：registry 有年級，紀錄有一上或三上的字，造句可能有名字 | 只能減少寫入的個人資訊（下一列） |
| **造句內容可能有個人資訊** | 造句是孩子自由輸入的文字，可能有家人姓名、學校、班級、住址或電話。H2 時其他 Artifact 讀得到 | 無關 | 1. 造句畫面加提示「不要寫真的名字、學校或地址」（2-2）。<br>2. 家長檢視可以逐句刪除（2-2）。<br>3. 是否只記「寫過一句」、不保存全文：【待確認】A-3 |
| App 連結被分享 | 家長把 App 分享給別人 | 無關 | 對方看得到名冊中的顯示名稱；在 TESTING.md 註明 |
| 備份檔外流 | 備份檔是純 JSON，含造句全文 | 備份檔沒有名字，但仍有造句與年級 | 預覽和下載畫面提示「備份檔含孩子寫的句子，請存在自己的裝置」 |
| 探針外洩資料 | — | — | 探針報告只含 key 名稱與數量，不含任何值（T-ENV-04） |
| checksum 被誤當成安全機制 | — | — | 明確說明 checksum 只檢查資料是否完整，不防竄改 |

---

## 3. 舊資料 Migration Mapping（完整對照）

### 3.1 key 對照

| 舊 key | 新 key 或欄位 | 規則 |
| --- | --- | --- |
| `<舊AppID>:115-1:g1`、`:g3` | `kla:v2:rec:<app>:115-1:<家長指定的 kidId>` | **家長逐筆指定後**才寫入（§4.2），不依代號推定；欄位對照見 §3.2、§3.3 |
| `<舊AppID>:<DATA 中沒有的學期>:<任何代號>` | 不建立紀錄 | 列為 orphan，原因 `unknownSemester` |
| `<舊AppID>:<學期>:<g1、g3 以外的代號>` | 不建立紀錄 | 列為 orphan，原因 `unknownKidCode`；**不猜歸屬** |
| 進度 JSON 解析失敗 | 不建立紀錄 | 列為 orphan，原因 `corrupt`，並在升級確認畫面列出。這筆來源無法指定歸屬；被指定的孩子如果沒有其他來源，V2 紀錄從空白開始。原始字串保留在 v1 key 與備份 |
| `<舊AppID>:sem` | `kla:v2:ui:<app>.semester` | 只接受 DATA 中存在的學期 |
| `guoyu-nanyi3:lesson:g1`、`:g3` | `kla:v2:ui:guoyu.scope.<該代號被指定的 kidId>` | 跟著該代號的歸屬走；不在課別清單內的值改為 `"all"`；代號沒有被指定時不使用 |
| `guoyu-nanyi3:lesson`（舊殘留） | 只在對應的 per-kid key 不存在時，作為預設值 | |
| `ziran-kh3:unit`、`shehui-kh3:unit` | `kla:v2:ui:<app>.scope` 兩個孩子都設成同一個值 | v1 本來就共用 |
| `<舊AppID>:` 開頭的其他 key | 不使用 | 列為 orphan，原因 `unknownKey` |
| `kz:theme` | `kla:v2:prefs.theme` | `"light"`、`"dark"` 以外的值視為 `null` |
| `kz:voice` | `prefs.voiceURI` | 原字串 |
| `kz:rate` | `prefs.rate` | 轉成數字，限制在 0.5–1.3；無效值改為 0.8 |
| `kz:stylus` | `prefs.stylusMode` | `"1"` 為 `true` |
| `kz:lastKid` | `kla:v2:ui:<app>.lastKidId`（**各 App 各自轉換**） | 每個 App 移轉時都讀同一個 `kz:lastKid`，但用**本 App** `mig.sources` 的指定結果轉換成 kidId。沒有指定或代號未知時為 `null`，下次開啟時讓孩子自己選。結果只寫進本 App 的 UI 設定，不寫 prefs，所以不同 App 的不同指定不會互相覆蓋（T-MIG-27）。v2 不會寫回 `kz:lastKid` |
| `l10-*`、`l10v2-*` | 不移轉 | 只備份 |

**Orphan 的處理**：原始字串記錄在 `kla:v2:mig:<app>.orphans`（key、原因、SHA-256、位元組數），**原 key 不動**，並且一律列入備份（§6.1）。家長檢視會列出 orphan；Phase 2 不提供指定歸屬的功能（【待確認】R-4）。

### 3.2 進度欄位對照

| v1 | v2 |
| --- | --- |
| `stars` | `totals.legacy.stars`；`totals.stars = 0`（A-2） |
| `rounds` | `totals.legacy.rounds`；`totals.rounds = 0` |
| `answered` | `totals.legacy.answered` |
| `correct` | `totals.legacy.correct` |
| `chars[字]`（國語）、`items[舊ID]`（自然、社會）的 `r`、`w`、`peek` | `items[新ID].legacy.r`、`.w`、`.peek`；`items[新ID].counters` 全部為 0 |
| 對照不到的字或舊 ID | `unmapped.chars[字]`、`unmapped.items[舊ID]`，原樣保留 |
| `sentences[]` 的 `w`、`c`、`t`、`peek`、`d` | `sentences[]` 的 `word`、`itemId`、`text`、`peeked`、`date`，加上 `dateBasis: "utc"`、`t: null`。`itemId` 依 §3.3 對照；對照不到時為 `null`，並保留 `legacyChar` |
| 其他未知頂層欄位 | `unmapped.extraFields`，原樣保留 |

**V2 新制統計不會取用任何 v1 數字。** `legacy` 只透過 §2.7 的舊口徑檢視參與畫面顯示。

### 3.3 題目 ID 對照

**自然、社會**：共 216 筆（自然 122、社會 94），完整清單見 [migration/item-id-map-115-1.json](migration/item-id-map-115-1.json)。

```
c<單元>-<索引>  →  <curriculumId>/u<單元>/c<索引+1，補成兩位數>
m<單元>-<索引>  →  <curriculumId>/u<單元>/m<索引+1，補成兩位數>
例：ziran-kh3 的 "c1-3" → "ziran/kx3a-115/u1/c04"
```

| App | 單元 | 閃卡 | 配對 |
| --- | --- | --- | --- |
| 自然 | 1 / 2 / 3 / 4 | 19 / 15 / 14 / 14 | 20 / 16 / 12 / 12 |
| 社會 | 1 / 2 / 3 / 4 | 20 / 10 / 12 / 13 | 14 / 7 / 8 / 10 |

移轉程式啟動時，會比對「目前 App 內的教材指紋」與對照表：

| 比對結果 | 處理 |
| --- | --- |
| 全部一致 | 照表移轉 |
| 任何一筆不一致 | 停止移轉、維持 v1，`mig.state = "blocked"` |

對照表已用 commit `9dcf568` 的 DATA 重新計算全部 328 筆（含國語），ID 與指紋全部一致，ID 沒有重複。

**國語**：用「字」查表。查表順序依**來源代號**（也就是當時按鈕出的是哪份教材）決定，**和被指定給哪個孩子無關**。題目 ID 代表「練了哪一份教材的哪個字」，不代表孩子的年級。

| 來源代號 | 查表順序 | 理由 |
| --- | --- | --- |
| `g3` | 只查 `guoyu/ny3a-115` | 三年級按鈕一直只出三上的字 |
| `g1` | 先查 `guoyu/kx1a-115`，查不到再查 `guoyu/ny3a-115` | 第一版 App 的一年級按鈕出的是三上的字（§1.7） |
| 都查不到 | 放進 `unmapped.chars` | 原樣保留 |

「蛙」同時出現在兩份教材：`g1` 來源歸到 `guoyu/kx1a-115/蛙`，`g3` 來源歸到 `guoyu/ny3a-115/蛙`。

例：家長把 `g1` 來源指定給 Kyle，Kyle 的紀錄中就會有 `guoyu/kx1a-115/…` 的題目。這是歷史紀錄，不影響 Kyle 依學籍練三上的字。

---

## 4. 移轉流程

### 4.1 觸發時機

App 啟動、還沒顯示選孩子畫面之前，只處理**自己的** App。孩子在家長確認之前照常以 v1 練習，畫面完全不變。

### 4.2 盤點與家長確認

**原則**：家長確認之前，所有對應都只是提案。App 不依舊代號推定孩子身分，也不執行移轉；孩子照常以 v1 練習，畫面完全不變。

1. 用 §6.1 的規則盤點這個 App 的所有 key。
2. 對每一個候選來源（`<舊AppID>:115-1:g1`、`:g3`）產生盤點結果：

| 項目 | 例子 |
| --- | --- |
| 來源按鈕 | 「一年級按鈕」（**不顯示**「提案：Hannah」，避免家長直接接受） |
| 星星、練習次數、作答題數 | |
| 題目數，依教材分組 | 「一上 30 字、三上 12 字」 |
| 看答案次數、造句數與日期範圍 | |
| **需要家長注意的提示**（不自動判斷對錯，只提示） | S1：國語 `g1` 含三上的字（第一版 App 會產生，也可能是另一個孩子用了一年級按鈕）。S2：國語 `g1` 有造句（一年級選單沒有造句）。S3：自然、社會有 `g1` 紀錄（一年級按了「我還是要玩」）。S4：`g3` 含一上的字（三年級按鈕不會產生，可能是資料異常） |

3. 家長檢視出現「資料升級需要確認」區塊（不會跳到孩子的畫面），分兩步。
   - **第一步：確認學籍**。顯示「Hannah：115 學年上學期 一年級」「Kyle：115 學年上學期 三年級」，家長選「正確」或「不正確」。選「不正確」→ `onHold`（`enrollmentMismatch`），不寫任何 V2 資料。
   - **第二步：逐筆指定歸屬**。每一筆來源有三個選項：「Hannah」「Kyle」「不確定」，**預設都不選取**。每一筆都明確選擇之後，「開始升級」按鈕才能按。
4. 指定規則：
   - 同一個 App、同一個學期，**一個孩子最多只能接收一筆來源**。如果兩筆都指定給同一個孩子，畫面會提示「兩筆資料不能合併到同一個孩子」，不能繼續。理由：合併會讓兩份紀錄無法再分開。
   - 只要有一筆選「不確定」，這個 App 就設為 `onHold`、維持 v1，不寫任何 V2 資料。
   - 同一筆來源中如果混有兩個孩子的練習（例如兩人輪流用同一個按鈕），**無法拆分**。家長可以選「不確定」維持 v1，或指定給主要使用的孩子；不論如何，原始資料都保留在 v1 key 與備份中。
5. 確認時記下每個來源原始字串的 SHA-256，連同指定結果存在 `mig.state = "confirmed"`（§4.4）。執行時如果原始字串已經改變（例如孩子在確認前又練了一回），就重新產生盤點結果，要求再確認一次（T-MIG-19）。
6. 沒有候選來源時（新裝置、全新使用者），只需要第一步（確認學籍），之後直接建立空白的 V2。

**為什麼允許指定給另一個孩子**（建議，由架構審查者確認，【待確認】R-2）：

| 方案 | 優點 | 缺點 |
| --- | --- | --- |
| 只能確認提案或「不確定」（草案 2） | 介面簡單 | 如果孩子曾經用對方的按鈕，家長只能選「不確定」，於是那個 App **永遠**無法升級；或者被迫確認錯誤的歸屬 |
| **可以自由指定**（本草案） | 能正確處理「用了對方按鈕」的情況；歸屬錯誤時有修正的路徑 | 多一個選項；需要「一個孩子最多一筆」的檢查；歸屬與提案不同時要停用雙寫（§5.1）。約多 0.25 人日 |

**升級之後才發現指定錯誤**：用家長檢視的「更正舊資料歸屬」（§5.4）。它只搬移舊資料部分，不影響升級之後每個孩子自己的新練習；不需要回到升級前。

### 4.3 步驟

```
0. 啟動時先做日誌復原（§4.5「啟動時的復原」）。這一步只看日誌本身的 op 與 phase，不看 mig.state。
   復原失敗 → 進入安全模式，以下步驟都不執行
1. 讀 kla:v2:mig:<app>：
   committed → 檢查是否有「尚未移轉的新來源」（合併匯入加入的，§6.4）；
               沒有 → 以 v2 運作；有 → 對新來源走 §4.2
   onHold、pendingConfirm → 以 v1 運作，等家長
   confirmed → 來源 SHA-256 沒變且自動重試未滿 3 次 → 從第 4 步繼續；否則等家長
   blocked → 以 v1 運作，家長檢視顯示原因
2. 盤點（§6.1）並產生盤點結果；狀態設為 pendingConfirm
3. 家長全部確認（§4.2）→ 寫入 mig.state = "confirmed"（單一 key，含 sources、confirmedAt；沒有舊來源時不寫）
4. 寫快照 kla:snap:<app>:<時間>：包含這個 App 擁有的 key、共用 key、附帶 key 的原始字串；讀回比對
5. 教材指紋比對（§3.3）；不一致 → blocked
6. 在記憶體中產生全部 v2 物件：registry 合併結果、prefs、ui、每一份 rec，以及 state 為 committed 的 mig
7. 檢查不變量 I-1～I-10；任何一條不成立 → 不寫任何交易資料，只在 kla:v2:failure:<app> 記一筆（stage = "prepare"），維持 v1
8～11. 用 §4.5 的「操作執行順序」執行 op = "migrate"
   entries 的寫入順序：rec → ui → prefs → registry → mig（最後）
```

任何一步失敗：依日誌回復（§4.5），把 `kla:v2:mig:<app>` 回到操作前的原始值，**不寫入** `failed` 狀態，只在 `kla:v2:failure:<app>` 記一筆（§4.7）。App 繼續以 v1 運作。

**自動重試**：
- 下次開啟時自動重試。重試次數由 failure key 中「同一份確認（`confirmedAt` 相同）的 `migrate` 失敗筆數」計算，最多 3 次；之後要由家長按「重試升級」。
- 家長的確認結果保存在 `mig.state = "confirmed"`（§4.4）。它是 `migrate` 操作的 `before` 值，回復後仍然存在，所以只要來源的 SHA-256 沒變，就沿用原本的確認。

### 4.4 移轉狀態 `kla:v2:mig:<app>`

```json
{
  "state": "committed",
  "at": "2026-12-20T19:02:11+08:00",
  "build": "9dcf568",
  "attempts": 1,
  "attemptsNote": "提交時由 failure key 計算後寫入；只是紀錄，不用來判斷流程",
  "snapshotKey": "kla:snap:ziran:2026-12-20T19:02:11+08:00",
  "sources": {
    "ziran-kh3:115-1:g1": { "kidId": "kid_p857a5", "proposedKidId": "kid_p857a5", "decision": "assigned", "sha256": "1111111111111111111111111111111111111111111111111111111111111111", "flags": ["S3"] },
    "ziran-kh3:115-1:g3": { "kidId": "kid_c9ucty", "proposedKidId": "kid_c9ucty", "decision": "assigned", "sha256": "2222222222222222222222222222222222222222222222222222222222222222", "flags": [] }
  },
  "confirmedAt": "2026-12-20T19:01:58+08:00",
  "enrollmentConfirmed": { "115-1": true },
  "assignmentMatchesProposal": true,
  "dualWrite": true,
  "corrections": [],
  "counts": { "records": 2, "items": 37, "unmappedItems": 0, "sentences": 0 },
  "orphans": [ { "key": "ziran-kh3:114-2:g3", "reason": "unknownSemester", "sha256": "3333333333333333333333333333333333333333333333333333333333333333", "bytes": 212 } ],
  "warnings": [],
  "sharedWrites": {
    "kla:v2:prefs": { "before": null, "afterSha256": "8888888888888888888888888888888888888888888888888888888888888888" },
    "kla:v2:registry": { "before": null, "nonce": "a1b2c3d4", "registryAdds": ["kids.kid_p857a5", "kids.kid_c9ucty", "enrollments.115-1.kid_p857a5", "enrollments.115-1.kid_c9ucty"] }
  },
  "dualWriteUntil": "2027-01-19"
}
```

`state` 的可能值：

| 值 | 意義 |
| --- | --- |
| `pendingConfirm` | 等家長確認學籍與歸屬 |
| `onHold` | 家長選了「不確定」，或學籍不正確（`holdReason`：`uncertain`、`enrollmentMismatch`） |
| `blocked` | 教材指紋不符 |
| `confirmed` | 家長已完成學籍確認與逐筆指定，等待執行移轉；含 `sources`、`confirmedAt`、`enrollmentConfirmed`。這是 `migrate` 操作開始前的狀態，失敗回復後會回到這裡 |
| `committed` | 移轉完成 |
| `rolledBack` | 家長選了「回到升級前」 |

沒有這個 key，等同於「尚未盤點」。沒有任何舊來源的新裝置，學籍確認只保存在記憶體中，所以 `migrate` 開始前也沒有這個 key；失敗回復後一樣沒有。

`pendingConfirm`、`onHold`、`blocked`、`confirmed` 這四種狀態是在交易之外寫入的**單一 key**，寫入後讀回比對。只有 `committed` 和 `rolledBack` 會在交易中寫入，分別是 `migrate` 和 `rollback` 的最後一個 entry。**沒有** `failed` 狀態：失敗只記錄在 failure key 中。

`sources` 的欄位：
- `kidId` 是家長指定的孩子。
- `proposedKidId` 只是當時的提案，留作紀錄。
- `decision` 只會是 `assigned`；「不確定」不會進入 `committed`。

`assignmentMatchesProposal` 為 `false` 時，`dualWrite` 一定是 `false`（§5.1）。

`sharedWrites` 保存這次移轉對共用 key 的寫入紀錄（在第 6 步從日誌複製到 mig 中）。日誌在提交後就會刪除，「回到升級前」（§5.2）要靠這份紀錄回復 registry 和 prefs。

### 4.5 寫入日誌與回復

**適用的操作**：每一種會寫入或刪除多個 key 的操作都使用日誌。同一個 App 同一時間只能有一份日誌。日誌存在時，不能開始新的操作，必須先完成復原（T-JNL-09）。

| `op` | 觸發 | entries 包含 | 最後一個 entry | 規格 |
| --- | --- | --- | --- | --- |
| `migrate` | 升級 | v2 rec、ui、prefs、registry、mig | `kla:v2:mig:A`（`committed`） | §4.3 |
| `fullRestore` | 完整還原 | 本 App 擁有的 key（寫入與刪除）、共用 key、附帶 key | `kla:v2:backup:A`（記錄還原時間） | §6.4 |
| `merge` | 合併匯入 | 新增的 key、registry | `kla:v2:backup:A` | §6.4 |
| `reset` | 家長重設一個孩子 | 該孩子的 v2 rec；雙寫期內加上對應的 v1 key；v1 階段只有 v1 key | 被刪除的最後一個 key | §5.1 |
| `correct` | 更正舊資料歸屬 | 兩份 rec、mig | `kla:v2:mig:A` | §5.4 |
| `rollback` | 回到升級前 | 從快照寫回的 v1 key、刪除的 v2 rec 與 ui、registry、prefs、mig（`rolledBack`） | `kla:v2:mig:A` | §5.2 |
| `cleanupV1` | 清除舊格式資料 | 刪除的 v1 key | 被刪除的最後一個 key | §5.1 |

**日誌格式** `kla:v2:journal:<app>`：

```json
{
  "journalVersion": 1,
  "op": "fullRestore",
  "phase": "applying",
  "startedAt": "2026-12-20T20:05:00+08:00",
  "nonce": "a1b2c3d4",
  "order": ["kla:v2:rec:ziran:115-1:kid_c9ucty", "ziran-kh3:115-1:g1", "kla:v2:mig:ziran", "kla:v2:registry", "kla:v2:backup:ziran"],
  "entries": {
    "kla:v2:rec:ziran:115-1:kid_c9ucty": { "before": "{\"schemaVersion\":2}", "afterSha256": "5555555555555555555555555555555555555555555555555555555555555555" },
    "ziran-kh3:115-1:g1": { "before": "{\"stars\":4}", "afterSha256": null },
    "kla:v2:mig:ziran": { "before": "{\"state\":\"committed\"}", "afterSha256": null },
    "kla:v2:registry": { "before": "{\"schemaVersion\":2}", "afterSha256": "6666666666666666666666666666666666666666666666666666666666666666", "registryAdds": ["enrollments.115-1.kid_c9ucty"] },
    "kla:v2:backup:ziran": { "before": "{\"lastExportAt\":\"2026-12-19T20:00:00+08:00\"}", "afterSha256": "7777777777777777777777777777777777777777777777777777777777777777" }
  },
  "applied": 2
}
```

| 欄位 | 說明 |
| --- | --- |
| `op` | 上表七種之一 |
| `phase` | `applying`（寫入中）或 `committed`（已提交，見下方提交點） |
| `order` | 套用順序；最後一個一定是上表「最後一個 entry」 |
| `entries[key].before` | 操作前的原始字串；`null` 表示操作前不存在 |
| `entries[key].afterSha256` | 寫入值的 SHA-256；`null` 表示這個 key 要刪除。只存雜湊不存全文，讓日誌大小約等於「操作前的資料」，降低空間不足的風險 |
| `registryAdds` | 只有 registry 有：本次合併新增的項目路徑 |
| `applied` | 已套用並讀回驗證的 entry 數量；只用於診斷與報告，**復原時不依賴它**，一律檢查全部 entries |

範例中 `before` 的字串為了簡短只寫了部分內容；實際上是完整的原始字串。

**操作執行順序**（七種操作共用）：

```
1. 在記憶體中準備好全部 entries（before 讀自目前的值），計算 afterSha256
2. 寫入日誌 { phase:"applying", applied:0 }，讀回比對。寫不進去 → 操作取消，沒有任何 key 被改動
3. 依 order 逐一寫入或刪除，每一個都讀回比對；比對成功後更新 applied
4. 全部完成後，再把所有 entries 讀一次，確認每個 key 的 SHA-256 都等於 afterSha256（要刪除的 key 確實不存在）
5. 把日誌的 phase 改成 "committed"，讀回比對          ← 提交點
6. 刪除日誌
任何一步失敗 → 立即依下方規則回復
```

**提交點**是第 5 步：日誌的 `phase` 成功改為 `committed` 的那一刻。
- 在這之前中斷，即使每個 key 都已經寫完，也算**沒有提交**，要回復。
- 在這之後中斷，只需要刪除日誌。

`mig.state = "committed"` 只是 `migrate` 操作寫入的其中一個 entry，**不是**提交點。

**七種操作的 entries 都不得包含** `kla:v2:journal:<app>`、`kla:v2:failure:<app>`、`kla:snap:<app>:*`。建立日誌時會檢查，違反就拒絕執行（T-JNL-15）。

**啟動時的復原**（§4.3 第 0 步；每個 App 啟動時，在讀取任何其他資料之前執行）：

| 日誌狀態 | 處理 |
| --- | --- |
| 沒有日誌 | 不需要處理 |
| `phase = "committed"` | 操作已提交。刪除日誌即可，不回復 |
| `phase = "applying"`（不論 `op` 是什麼，也不論 `mig.state` 是什麼） | 依下方「復原順序」處理 |
| 日誌無法解析，或結構、語意驗證不通過（R0） | 不刪除、不回復；在 failure key 記一筆（`result = "journalUnreadable"` 或 `"journalInvalid"`，見下方「日誌錯誤的分類」）；進入安全模式 |

**復原順序**（七種操作相同）：

```
R0. 依序檢查日誌：① 能否解析成 JSON 物件 ② 是否通過 journal.v2.schema.json ③ 是否通過語意驗證 J-1～J-7
    任何一步不通過 → 不回復任何 key，依「日誌錯誤的分類」記錄，進入安全模式
R1. 記下每個 entry 目前的值（R1 開始時的觀察值），再依「回復目標」回復全部 entries
R2. 讀回全部 entries，逐一和「回復目標」比對
    → 不通過：進入安全模式（保留日誌）
R3. 在 kla:v2:failure:<app> 寫入一筆失敗紀錄（§4.7）：
    • 依日誌的 nonce 去重；同一個 nonce 已有紀錄就更新那一筆，不新增
    • 只寫這一個 key
    • 寫入失敗（例如空間已滿）也不影響 R4，改在畫面上提示
R4. 刪除日誌
```

- R3 在 R4 之前：如果 R3、R4 之間又中斷，下次啟動會再看到 `applying` 的日誌。
  - R1 對已經回復的 key 不會有作用：自有 key 已經等於 `before`；有外部修改的共用值與 registry，再判斷一次的結果相同。
  - R2 再驗證一次。
  - R3 用同一個 nonce 更新同一筆紀錄。
  
  所以重複復原不會改變資料，也不會產生重複的失敗紀錄（T-JNL-16）。
- 家長檢視依 failure key 顯示「上次的〇〇沒有完成，資料已回到操作前」，按「知道了」只會更新 failure key。

**以題目中的情境為例**：
1. App 已是 v2，`mig.state = "committed"`。
2. 家長執行完整還原，日誌是 `op = "fullRestore"`、`phase = "applying"`。
3. 寫到第 2 個 key 時 App 中斷。
4. 下次啟動時，第 0 步看到 `phase = "applying"`，回復全部 entries：被覆寫的 rec 改回、被刪除的 `ziran-kh3:115-1:g1` 寫回、`kla:v2:mig:ziran` 維持原本的 `committed`、registry 移除本次加入的項目。
5. 讀回驗證全部成功後，刪除日誌。
6. App 以還原前的 v2 狀態運作（T-JNL-01）。

**回復目標**：

R1 與 R2 共用同一張表；TEST_STRATEGY 的 C1 也引用這張表，三處不另寫規則。

依 key 的類別決定回復目標：

| 類別 | 包含的 key | 判斷 | 回復目標（R1 寫成這個值；R2、C1 驗證這個值） | failure 紀錄 |
| --- | --- | --- | --- | --- |
| **自有** | 本 App「擁有（舊）」「擁有（新）」的 key（§6.1） | — | **一律等於 `before`**，逐位元組相同；`before = null` 時 key 不存在。這類 key 只有本 App 會寫，所以不論目前值是什麼都改回 `before` | 無 |
| **Registry** | `kla:v2:registry` | 目前值的 SHA-256 等於 `afterSha256`，或目前值等於 `before` | **等於 `before`**，逐位元組相同 | 無 |
| | | 其他值（H2：有其他 App 在這段時間合併寫入） | 以 R1 開始時的目前值為基礎，對 `registryAdds` 列出、而且仍帶有本次 nonce 的每個路徑：如果該路徑在 `before` 中存在，就改回 `before` 中的子值；如果不存在，就移除。**其他路徑保持 R1 開始時的值不變** | `conflicts` 含 `registryChangedByOther` |
| **共用值** | `kla:v2:prefs`、`kz:*`、附帶 key（`l10-*`、`l10v2-*`） | 目前值的 SHA-256 等於 `afterSha256`（或 `afterSha256 = null` 而且 key 不存在） | **等於 `before`** | 無 |
| | | 目前值等於 `before` | 等於 `before`，不需寫入 | 無 |
| | | 其他值（H2：其他 App，或第十課試作版，在這段時間改過） | **保留 R1 開始時的目前值**，逐位元組相同，不覆蓋別人的設定 | `conflicts` 含 `prefsChangedByOther` |

說明：
- 在 H1、H3（不共用分區）時，不會有其他 App 寫入。所以 Registry 與共用值一定落在「等於 `before`」那一列，**所有 entries 都等於 `before`**。
- 共用值保留外部新值，是因為這些 key 只是偏好設定或第十課的最高分，不影響學習紀錄。覆蓋它們反而會抹掉另一個 App 剛做的變更。
- 自有 key 沒有例外。學習紀錄、移轉狀態、UI 設定、備份時間都一定回到 `before`。

**回復後的驗證**（R2）：
- 讀回**全部** entries，逐一和上表的「回復目標」比對：
  - 自有 key 和沒有外部修改的 key，比對 `before`。
  - 有外部修改的 key，比對「R1 開始時的觀察值」以及 registry 的子值規則。
- 只要有一個不符，就進入安全模式。
- failure key 不是 entry，而且只在 R2 之後才寫入，所以不影響驗證結果。
- 自動化測試在 R4 之後，再用同一張表驗證一次（TEST_STRATEGY C1、T-JNL-15）。

**日誌的語意驗證**（R0；建立日誌時也同樣檢查，不通過就拒絕執行操作）：

JSON Schema（`docs/schema/journal.v2.schema.json`）只能檢查結構，以下跨欄位規則由執行時的驗證器檢查：

| 編號 | 規則 |
| --- | --- |
| J-1 | `order` 的 key 集合與 `entries` 的 key 集合**完全相同**：`order` 不得少列 entries 中的 key，也不得引用 entries 中沒有的 key |
| J-2 | `order` 的長度等於 `entries` 的數量，而且沒有重複（由 J-1 加上 schema 的 `uniqueItems` 保證） |
| J-3 | `order` 的最後一個 key 符合該 `op` 的提交規則：<br>• `migrate`、`correct`、`rollback` → `kla:v2:mig:<app>`，而且 `afterSha256` 不是 `null`<br>• `fullRestore`、`merge` → `kla:v2:backup:<app>`，而且 `afterSha256` 不是 `null`<br>• `reset`、`cleanupV1` → 任一要刪除的 key，`afterSha256` 為 `null` |
| J-4 | 每個 entry key 都屬於本 App 的自有、Registry 或共用值類別（§6.1）。不得包含其他 App 的 key、日誌、failure key 或快照 |
| J-5 | 只有 `kla:v2:registry` 可以有 `registryAdds`；registry 是 entry 時，`registryAdds` 必須存在（可以是空陣列） |
| J-6 | `reset`、`cleanupV1` 的所有 entries 都必須是刪除（`afterSha256 = null`）；`cleanupV1` 的 entries 只能是本 App 的舊 key（`<舊AppID>:` 開頭） |
| J-7 | `applied` 不大於 entries 的數量；`phase` 為 `committed` 時，`applied` 等於 entries 的數量 |

R0 不通過時，**不回復任何 key**。因為無法確定 entries 是否完整，部分回復可能讓資料更亂。處理方式：
- 依下表在 failure key 記一筆。
- 保留日誌，進入安全模式，由家長用備份做完整還原。

**日誌錯誤的分類**：

| R0 失敗的步驟 | 情況 | `result` | `cause` | `op` |
| --- | --- | --- | --- | --- |
| ① 解析 | 不是合法 JSON，或解析結果不是物件（例如字串、陣列、`null`） | `journalUnreadable` | `journalParseError` | 一律 `unknown`：連操作類型都讀不出來 |
| ② 結構 | 是 JSON 物件，但不符合 `journal.v2.schema.json`。例如：缺少欄位；`op` 不在七種操作中；`phase` 不合法；entries 含日誌、failure key 或快照 | `journalInvalid` | `journalSchemaInvalid` | `op` 是七種操作之一時，照記原值；不在清單中、不是字串或缺少時，記 `unknown` |
| ③ 語意 | 結構正確，但違反 J-1～J-7 | `journalInvalid` | `journalSemanticInvalid` | 照記原值；此時 `op` 一定是七種操作之一，因為已經通過 ② |

兩種 `result` 的差別：
- `journalUnreadable` 表示「讀不出內容」。
- `journalInvalid` 表示「讀得出內容，但內容不可信」。

三種情況的處理完全相同：不回復、保留日誌、進入安全模式（T-JNL-08、T-JNL-21～27）。

**安全模式**（回復或驗證失敗，例如儲存空間已滿）：
- 保留日誌，App **停止寫入任何交易資料**。孩子仍可以練習，但不會記錄。唯一例外是 failure key：寫入一筆 `result = "rollbackFailed"` 的紀錄，寫不進去也不影響安全模式。
- 家長檢視顯示「資料復原沒有完成，請先備份目前狀態，再用之前的備份做完整還原」。
- 安全模式中只允許兩個操作：備份（只讀取），以及家長確認後的完整還原。這次完整還原會先把舊日誌另存成 `kla:snap:A:<時間>`，再建立新日誌（T-JNL-08）。

在 H1、H3（不共用分區）時，registry、prefs 的例外情況不會發生，所以所有 key 都能完整回到操作前（T-MIG-12、T-MIG-17、T-MIG-18、T-JNL-01～07、T-JNL-10～15）。

**交易之外的失敗**也記在 failure key，例如：
- 移轉第 4～7 步失敗（快照寫入失敗、不變量不成立）：`stage = "prepare"`。
- 寫日誌就失敗（第 2 步，任何 key 都沒被改動）：`stage = "journal"`。
- Registry 重試 5 次仍失敗（§5.3）：`op = "registryMerge"`、`stage = "sharedWrite"`。

這些情況都沒有交易資料需要回復。

### 4.7 失敗診斷紀錄 `kla:v2:failure:<app>`

**為什麼獨立出來**：
- 失敗紀錄如果寫在 mig、backup 或 ui 中，而這些 key 本身又是交易的 entry，回復後的資料就不再等於操作前，驗收條件也會互相矛盾。
- 把診斷資訊放在一個**永遠不參與交易**的 key，「資料回到操作前」和「留下發生過什麼的紀錄」就可以同時成立。

**格式**：

```json
{
  "schemaVersion": 1,
  "appId": "ziran",
  "records": [
    {
      "id": "a1b2c3d4",
      "op": "fullRestore",
      "stage": "transaction",
      "result": "rolledBack",
      "cause": "interrupted",
      "startedAt": "2026-12-20T20:05:00+08:00",
      "detectedAt": "2026-12-20T20:07:31+08:00",
      "entryCount": 5,
      "appliedCount": 2,
      "failedKey": null,
      "conflicts": [],
      "confirmedAt": null,
      "build": "9dcf568",
      "acknowledgedAt": null
    }
  ]
}
```

| 欄位 | 說明 |
| --- | --- |
| `records[].id` | 等於日誌的 `nonce`；交易之外的失敗用新產生的 nonce。去重依據 |
| `op` | §4.5 的七種操作之一、`registryMerge`，或 `unknown`。`unknown` 只用於日誌讀不出內容，或日誌中的 `op` 不合法（§4.5「日誌錯誤的分類」） |
| `stage` | `transaction`（日誌已建立）、`journal`（寫日誌失敗）、`prepare`（交易前的準備失敗）、`sharedWrite`（registry 重試失敗） |
| `result` | `rolledBack`（已回復並驗證）、`rollbackFailed`（回復或驗證失敗，進入安全模式）、`journalUnreadable`（日誌無法解析）、`journalInvalid`（日誌結構或語意驗證不通過）、`notStarted`（交易之外的失敗，沒有資料被改動） |
| `cause` | `interrupted`（啟動時發現未提交的日誌）、`writeFailed`、`verifyFailed`、`quotaExceeded`、`invariantFailed`、`snapshotFailed`、`journalParseError`、`journalSchemaInvalid`、`journalSemanticInvalid`（後三種見 §4.5「日誌錯誤的分類」） |
| `entryCount`、`appliedCount` | 取自日誌，只用於診斷 |
| `failedKey` | 寫入或驗證失敗的 key 名稱；中斷時為 `null`。只記錄 key 名稱，**不記錄任何值** |
| `conflicts` | `prefsChangedByOther`、`registryChangedByOther` |
| `confirmedAt` | 只有 `op = "migrate"` 時填寫，用於計算自動重試次數 |
| `acknowledgedAt` | 家長按「知道了」的時間；未確認時為 `null` |

**欄位組合規則**：

以下規則寫在 `docs/schema/failure.v2.schema.json` 的條件約束中。最後一條無法用 JSON Schema 表示，由執行時的驗證器檢查。

| `stage` | 允許的 `op` | 允許的 `result` | 允許的 `cause` | 其他 |
| --- | --- | --- | --- | --- |
| `transaction` | 七種操作；`unknown`（只能搭配 `journalUnreadable` 或 `journalInvalid`） | `rolledBack`、`rollbackFailed`、`journalUnreadable`、`journalInvalid` | `interrupted`、`writeFailed`、`verifyFailed`、`quotaExceeded`、`journalParseError`、`journalSchemaInvalid`、`journalSemanticInvalid` | `conflicts` 可以有兩種值 |
| `journal`（寫日誌失敗） | 七種操作 | `notStarted` | `writeFailed`、`quotaExceeded` | `entryCount`、`appliedCount` 為 0；`conflicts` 為空 |
| `prepare`（交易前準備失敗） | 七種操作 | `notStarted` | `snapshotFailed`、`quotaExceeded`；`invariantFailed` 只能搭配 `migrate` | `entryCount`、`appliedCount` 為 0；`conflicts` 為空 |
| `sharedWrite` | 只有 `registryMerge` | `notStarted` | `writeFailed`、`verifyFailed`、`quotaExceeded` | `conflicts` 只能是空的或 `registryChangedByOther` |

另外：
- `registryMerge` 只能搭配 `sharedWrite`。
- `result` 與 `cause` 的對應：
  - `journalUnreadable` 只能搭配 `cause = "journalParseError"`、`op = "unknown"`，而且 `entryCount`、`appliedCount` 都是 0。
  - `journalInvalid` 只能搭配 `journalSchemaInvalid` 或 `journalSemanticInvalid`。
  - `op = "unknown"` 搭配 `journalInvalid` 時，`cause` 只能是 `journalSchemaInvalid`。
  - 反過來，這三種 `cause` 也只能出現在對應的 `result`。
  - `rolledBack`、`rollbackFailed` 不能使用這三種 `cause`。
- `confirmedAt` 只有 `op = "migrate"` 時可以有值，其他操作一律是 `null`。
- `appliedCount` 不大於 `entryCount`（執行時驗證）。

**寫入與覆寫規則**：
1. 只能新增紀錄、用相同 `id` 更新同一筆，或填寫 `acknowledgedAt`。不刪改其他紀錄的內容。
2. 每次寫入時順便整理：刪除超過 180 天的紀錄；超過 20 筆時刪除最舊的已確認紀錄；仍超過時再刪除最舊的紀錄。
3. 寫入失敗不影響任何交易或復原流程，只在畫面上提示。
4. 內容不含任何學習資料、造句或孩子名字，只有 key 名稱、操作類型、時間與計數（T-PRIV-01 的檢查範圍包含這個 key）。

**與備份、還原的關係**：

| 情境 | 處理 | 理由 |
| --- | --- | --- |
| 備份 | **不含** | 它是這台裝置上發生過的事件，不是學習資料。還原到另一台裝置時沒有意義 |
| 完整還原 | **不寫入、不刪除** | 還原不應該抹掉「之前曾經失敗」的紀錄；而且它不是 entry |
| 合併匯入 | 不動 | 同上 |
| 重設、更正、回到升級前、清除舊格式 | 不動 | 不是 entry |
| 家長檢視 | 列出未確認的紀錄；可以逐筆按「知道了」 | |



### 4.6 不變量（每次移轉都檢查；也是自動化驗收依據）

| 編號 | 不變量 |
| --- | --- |
| I-1 | v1 的 `stars`、`rounds`、`answered`、`correct`，分別等於 `totals.legacy` 的對應欄位；而且 `totals.stars = 0` |
| I-2 | v1 每一題的 `r`、`w`、`peek`，都能在 `items[新ID].legacy` 或 `unmapped` 找到，數值相等 |
| I-3 | v1 題目數 = v2 對應到的題目數 + `unmapped` 題目數 |
| I-4 | `sentences` 筆數和每一筆的文字完全相同 |
| I-5 | 移轉前後，所有 v1 key、orphan key、附帶 key 的原始字串一個位元組都沒變（不論歸屬是否與提案相同） |
| I-6 | 移轉跑第二次，產生的 v2 內容和第一次相同（只有時間欄位可以不同） |
| I-7 | 每一份 V2 紀錄只來自家長指定給該 kidId 的那一筆來源；一個孩子在同一個 App、同一個學期最多只有一筆來源；沒有被指定的來源不會產生任何 V2 資料 |
| I-8 | 剛移轉完時，把每一份 v2 紀錄降級成 v1，結果和**它的來源** v1 完全相等（以 JSON 解析後比較） |
| I-9 | `totals.counters` 等於所有 `items[*].counters` 的加總；剛移轉完時全部為 0 |
| I-10 | 剛移轉完時，§2.7 舊口徑檢視算出的每一個數字，和移轉前 v1 的數字相等 |

---

## 5. 舊資料相容方式與失敗復原

### 5.1 相容方式

| 情境 | 處理 |
| --- | --- |
| 移轉前（包含等待確認、`onHold`、`blocked`） | App 完全照 v1 讀寫，行為和現在一樣 |
| 移轉後 30 天內（雙寫期），而且**歸屬與提案完全相同** | 每次寫入 v2 時，同時把舊口徑檢視（§2.7）降級寫回 v1 key。`unmapped` 與 `extraFields` 也一起寫回，所以 v1 key 不會遺失任何舊資料。家長重設一個孩子時，先快照，再以 `op = "reset"` 的日誌（§4.5）同時刪除 v2 rec 與對應的 v1 key，和現行「全部清除」的行為一致 |
| 歸屬與提案不同（升級時重新指定，或升級後更正） | **停用雙寫**（`mig.dualWrite = false`）。理由：舊程式依「一年級／三年級」按鈕讀 v1 key。如果把 Kyle 的紀錄寫回 `g1` key，退回舊版時一年級按鈕會顯示 Kyle 的資料；如果改成依年級寫回，又會在一個孩子還沒練習前，讓兩個 key 處於一新一舊的混合狀態。所以乾脆不寫，v1 key 停在升級當時的原樣（【待確認】R-5） |
| 30 天之後 | 停止寫 v1，但 v1 key 保留。最早 60 天後，家長檢視才會出現「清除舊格式資料」。按之前會強制先備份，刪除時使用 `op = "cleanupV1"` 的日誌 |
| 用備份還原 | §6 |

### 5.2 失敗復原

| 情況 | 復原方式 | 會不會遺失資料 |
| --- | --- | --- |
| 盤點後家長不確認 | 維持 v1 | 不會 |
| 移轉中途失敗 | 依日誌回復，包括 registry、prefs（§4.5） | 不會 |
| 任何多 key 操作（移轉、還原、合併、重設、更正、回到升級前、清除）中 App 被關閉或當掉 | 下次啟動時依日誌的 `op`、`phase` 回復（§4.5），不看 `mig.state` | 不會 |
| 回復本身失敗（例如空間已滿） | 安全模式：停止寫入，保留日誌，請家長用備份完整還原（§4.5） | 不會再擴大；安全模式期間的練習不會記錄 |
| 移轉成功，但新版 App 有 bug | 把 Artifact 退回上一版。舊程式讀 v1，雙寫期內 v1 是最新的 | 只失去 V2 才有的欄位（時間、新制分類）。如果停用了雙寫，退回後看到的是升級當時的資料；升級後的練習仍在 V2 key 和備份中 |
| 舊資料歸屬指定錯誤 | 家長檢視「更正舊資料歸屬」（§5.4） | 不會 |
| 移轉結果其他錯誤（例如對照錯誤） | 家長檢視「回到升級前」：<br>1. 先自動備份<br>2～5 步以 `op = "rollback"` 的日誌一次執行（§4.5）：<br>2. 用 `snapshotKey` 的快照，把 v1 key 寫回<br>3. 刪除本 App 的 v2 rec、ui<br>4. 用 `mig.sharedWrites` 依 §4.5 的規則回復 registry、prefs<br>5. 最後寫入 `mig.state = "rolledBack"` | 移轉後的練習紀錄會從 v1 key 消失；但第 1 步的備份裡有 |
| localStorage 已滿 | 第 4、8、9 步讀回比對失敗 → 回復；家長檢視提示先備份 | 不會 |
| 第十課試作版 | 不受影響 | 不會 |

### 5.3 H2：多個 App 同時更新共用 key

localStorage 的單次讀寫是同步的，但兩個 Artifact 頁面**同時開著**時，「讀 → 合併 → 寫」三個步驟之間可能被另一個頁面插入，造成後寫的蓋掉先寫的。

**Registry 的寫入協定**（不論 H1、H2 都實作，避免依探針結果分兩套程式）：

1. **合併規則必須可交換、可重複**：
   - `kids` 取聯集，不刪除；停用時設 `retired: true`。
   - `enrollments` 以「學期 × 孩子」為單位，`updatedAt` 較新的勝出；時間相同時，`by` 依字母序較大的勝出。
   - `writes` 依時間排序，保留最近 10 筆。
2. 寫入流程：
   - 讀取目前內容 R0，和自己的變更合併成 R1。R1 的 `writes` 加一筆 `{ by, nonce }`。
   - `setItem(R1)`。
   - 讀回 R2，**確認自己這次的所有變更都在 R2 裡**。
3. 如果確認失敗（被別的頁面蓋掉），就以 R2 為基礎重新合併、重新寫入。最多重試 5 次，每次隨機等 20–200 ms。仍然失敗時，在 `kla:v2:failure:<app>` 記一筆（`op = "registryMerge"`），但**不阻擋練習**：名冊和學籍以程式常數為準。
4. 監聽 `storage` 事件。其他頁面改了 registry 時，重新載入記憶體中的副本（T-RGY-03）。
5. 偏好設定 `kla:v2:prefs` 採「最後寫入者勝」，只在使用者改設定時寫入，衝突不影響學習紀錄。

學習紀錄 `kla:v2:rec:<app>:…` 只有該 App 會寫，不會發生跨 App 競爭。同一個 App 開兩個分頁時，用 `storage` 事件偵測，畫面提示「另一個視窗正在使用」，並停止寫入（T-RGY-05）。

### 5.4 更正舊資料歸屬（升級後）

**用途**：升級後才發現某一筆舊資料指定錯了孩子。

**做法**：只搬移紀錄中「來自 v1 的部分」，每個孩子升級後自己練習產生的新資料**不動**。之所以能這樣做，是因為 V2 把舊資料（`legacy`）和新制統計分開存放（§2.7）。

| 搬移的部分 | 不搬移的部分 |
| --- | --- |
| `items[*].legacy`、`totals.legacy`、`unmapped`、`sentences` 中 `dateBasis = "utc"` 的舊造句、`migration` | `items[*].counters`、`totals.counters`、`totals.rounds`、`practiceLogs`、新造句、`lastPracticedAt` 等新制欄位 |

星星的處理：`legacy.stars` 跟著 `totals.legacy` 一起搬；`totals.stars`（升級後孩子自己賺的星星）不動。

操作類型：
- **交換**：兩個孩子的舊資料互換。這是最常見的錯誤情況。
- **移動**：一個孩子的舊資料移給另一個孩子，前提是對方在同一個 App、同一個學期沒有舊資料。

流程：
1. 自動備份。
2. 預覽「目前 → 更正後」每個孩子的舊口徑數字與星星。
3. 家長在頁面內確認視窗輸入「更正」。
4. 以 `op = "correct"` 執行 §4.5 的操作執行順序。entries 是兩份 rec，以及最後的 mig：更新 `sources`、在 `corrections` 加一筆紀錄、設 `dualWrite = false`。

任何失敗都依日誌回復。這個操作只更動該 App、該學期的兩份紀錄，不影響其他 App。

---

## 6. 備份與還原的資料規則

本節是 PHASE2_PLAN 批次 2-1 的資料規格。2-1 在 v1 階段就上線，到了 2-2 之後同樣適用。

### 6.1 Key Inventory（每個 App）

以 App 為單位，依下表分類。分類只看 key 名稱，不看值。

| 類別 | 規則（`A` 是新 App ID，`L` 是舊 App ID） | 備份 | 完整還原 | 合併匯入 |
| --- | --- | --- | --- | --- |
| 擁有（舊） | `L:` 開頭的**所有** key，包括未知學期、未知代號、`:sem`、`:lesson*`、`:unit` 和其他 | 含 | 覆寫；**目前有、備份沒有的刪除** | 只新增目前不存在的 key |
| 擁有（新） | `kla:v2:rec:A:`、`kla:v2:ui:A`、`kla:v2:mig:A`、`kla:v2:backup:A` | 含 | 覆寫；**目前有、備份沒有的刪除** | `rec` 只新增不存在的；`ui`、`mig`、`backup` 不動 |
| 共用（舊） | `kz:` 開頭的所有 key | 含 | 覆寫備份中有的；不刪除 | 只新增不存在的 |
| 共用（新） | `kla:v2:registry`、`kla:v2:prefs` | 含 | registry 用 §5.3 的規則合併；prefs 覆寫 | registry 合併；prefs 不動 |
| 附帶（只有國語） | `l10-`、`l10v2-` 開頭 | 含 | 覆寫備份中有的；不刪除 | 只新增不存在的 |
| 復原與診斷 | `kla:snap:A:`、`kla:v2:journal:A`、`kla:v2:failure:A` | 不含 | 不動 | 不動 |
| 不屬於本 App | 其他 App 的 key、`kla:probe:*`、其他所有 key | 不含 | 不動 | 不動 |

盤點會掃描 localStorage 的所有 key 名稱，但**只讀取上表「含」那幾類的值**。在 H2 時，這樣不會讀到其他 App 或其他 Artifact 的內容。

### 6.2 備份格式

```json
{
  "format": "kla-backup",
  "formatVersion": 1,
  "appId": "ziran",
  "legacyAppId": "ziran-kh3",
  "createdAt": "2026-12-20T20:00:00+08:00",
  "build": "9dcf568",
  "env": { "origin": "https://example.invalid", "ua": "iPad" },
  "schemaState": "v1",
  "summary": {
    "records": [ { "key": "ziran-kh3:115-1:g3", "assignedKidId": null, "items": 37, "stars": 12, "rounds": 5 } ],
    "orphans": 1,
    "keyCount": { "owned": 5, "shared": 4, "attached": 0 }
  },
  "keys": {
    "ziran-kh3:115-1:g3": "{\"stars\":12}",
    "ziran-kh3:unit": "all",
    "kz:theme": "dark"
  },
  "sha256": "4444444444444444444444444444444444444444444444444444444444444444"
}
```

- `schemaState` 的值：`v1`、`v2-pending`（盤點或確認中）、`v2-committed`。
- `summary` 只用來顯示預覽。還原時一律依 `keys` 重新計算，不信任 `summary`。
- `summary.records[].assignedKidId`：在 v1 階段（還沒有家長指定）一律是 `null`，預覽只顯示「一年級按鈕」「三年級按鈕」，不顯示推定的孩子。V2 紀錄則填 kidId，預覽時再從名冊查顯示名稱。
- 備份檔的身分欄位（`summary`、`appId` 等中繼資料，以及 `keys` 的 key 名稱）不會出現孩子的顯示名稱（T-PRIV-01）。`keys` 的值是原始字串，可能包含孩子自己寫的造句，照原樣保存（T-PRIV-03）。
- **checksum**：`sha256` 是對 `keys` 做正規化序列化後計算的 SHA-256：
  - 依 key 名稱排序。
  - 用 `JSON.stringify` 輸出，不加空白。
  - 用 UTF-8 編碼。
  
  所以備份檔被重新排版（例如換行、縮排）不影響驗證（T-BAK-17）。
- SHA-256 用內嵌的純 JavaScript 實作（約 2 KB），不依賴 `crypto.subtle`，因為它在某些嵌入情境不可用。

### 6.3 驗證規則（任何一項不通過就拒絕，目前資料不變）

| 檢查項目 | 不通過時 |
| --- | --- |
| JSON 能解析，而且 `format` 是 `"kla-backup"` | 拒絕：「這不是學習 App 的備份」 |
| `formatVersion` 不大於 App 支援的版本 | 拒絕：「這是較新版本的備份，請先更新 App」 |
| `appId` 等於目前的 App | 拒絕：「這是『自然』的備份，請到自然 App 還原」 |
| `keys` 裡的每個 key 都屬於本 App 的「含」類別（§6.1） | 拒絕，並列出不屬於本 App 的 key |
| **`sha256` 與重新計算的結果相同** | **拒絕**：「備份內容不完整或被修改過，無法還原」。一般還原不提供「仍要繼續」。原檔案不會被改動；需要時由開發者人工處理 |

### 6.4 完整還原與合併匯入

| | 完整還原 | 合併匯入 |
| --- | --- | --- |
| 用途 | 把這個 App 回到備份當時的狀態，例如換裝置、誤刪 | 補回目前**沒有**的資料，例如某個孩子被誤重設後只想補回他的紀錄、補回第十課的設定 |
| 會覆寫目前資料嗎 | 會 | **不會** |
| 會刪除目前資料嗎 | 會：本 App「擁有」類別中，目前有、備份沒有的 key 全部刪除，包括 `kla:v2:mig:A` 和所有 `kla:v2:rec:A:*` | 不會 |
| 移轉狀態 | 跟著備份走：<br>• 備份沒有 `mig` key → 刪除，下次啟動重新盤點<br>• 備份有 → 寫入備份裡的值 | 不動 |
| 確認方式 | 預覽列出新增、覆寫、**刪除**的 key 數量，以及每個孩子的星星、題數「目前 → 還原後」；要輸入「還原」兩個字 | 預覽列出會新增和略過的 key；按「確認」 |
| 完成後 | 重新載入頁面 | 如果加入了舊格式紀錄，而且 App 已經是 v2，就對這些新來源走 §4.2 的確認流程；確認之前不影響 V2 紀錄 |

兩者共同的流程：

```
1. 驗證（§6.3）；不通過 → 拒絕
2. 產生預覽，家長確認
3. 寫快照（所有可能被寫入或刪除的 key），供「復原到還原之前」使用
4. 以 op = "fullRestore" 或 "merge" 執行 §4.5 的操作執行順序：
   • 要刪除的 key，afterSha256 設為 null
   • 最後一個 entry 是 kla:v2:backup:A（記錄這次還原的時間與備份的 createdAt）
   • 提交點是日誌 phase 改成 "committed"；之後才刪除日誌
5. 完整還原：提交並刪除日誌之後才重新載入頁面
任何失敗，或在提交點之前中斷 → 依 §4.5 回復：
   • 被覆寫的 key 改回
   • 被刪除的 key 寫回
   • kla:v2:mig:A 回到還原前的值（例如原本的 committed）
   • 讀回驗證全部 entries
   • 失敗紀錄只寫入 kla:v2:failure:A，不寫入 kla:v2:backup:A
```

**`mig.state` 與還原中斷**：完整還原會改寫或刪除 `kla:v2:mig:A`。啟動時的復原只看日誌，所以：
- 還原中斷時，即使 `mig` 已經被改寫或刪除，也會被改回還原前的值。
- 還原前 `mig` 是 `committed` 時，也**不會**因此跳過復原（T-JNL-01）。

**v1 備份還原到 v2 App（第二輪審查第 5 點）**：

- 完整還原時，`kla:v2:mig:A` 屬於「擁有（新）」，而 v1 備份裡沒有這個 key，所以會被**刪除**。
- 同時刪除所有 `kla:v2:rec:A:*`。
- 重新載入後，App 看到「沒有 `mig`」，於是重新盤點 → 請家長確認 → 從還原回來的 v1 key 重新移轉。舊的 `committed` 不會留下來讓移轉被跳過（T-BAK-11）。
- 如果是在雙寫期內，還原回來的 v1 key 就是備份當時的資料，重新移轉的結果與備份一致。

**合併匯入加入舊來源到 v2 App**：合併匯入只新增目前不存在的 key，所以新加入的 v1 來源一定是 `mig.sources` 裡沒有的。這些來源**不會依代號推定歸屬**，而是進入 §4.2 的確認流程。
- 指定時沿用「一個孩子最多一筆舊資料」的規則：如果某個孩子的 V2 紀錄已經有 `totals.legacy`（已經接收過一筆來源），就不能再指定給他，避免兩份舊資料混在一起。
- 不能指定的來源，家長可以選「不確定」，它會保留在 v1 key 與備份中。
- 確認之前，V2 紀錄完全不變（T-BAK-14）。

---

## 7. 修改範圍（實作時）

| 檔案 | 修改內容 | 批次 |
| --- | --- | --- |
| `src/core/storage.js`（新增） | 安全讀寫與讀回比對、§6.1 盤點、快照、§4.5 日誌（操作執行順序、提交點、啟動時復原、安全模式）、§4.7 失敗診斷紀錄、SHA-256、備份編解碼與 §6.3 驗證、完整還原、合併匯入、重設 | 2-1 |
| `src/core/identity.js`（新增） | `KID_DIRECTORY`、`PROPOSED_LEGACY_KID_MAP`、學籍查詢、registry 的 §5.3 協定 | 2-2 |
| `src/core/itemid.js`（新增） | 對照表、指紋計算 | 2-2 |
| `src/core/migrate-v1.js`（新增） | 盤點結果與提示 S1～S4、學籍確認、逐筆指定與檢查、§4.3 流程、不變量、降級、雙寫開關、§5.4 更正舊資料歸屬、回到升級前 | 2-2 |
| `content/enrollments.json`、`content/kids.lock.json`、`content/ids.lock.json`、`content/maps/115-1-v1.json`（新增） | 由 `docs/migration/item-id-map-115-1.json` 正式化 | 2-2 |
| 三個 App 樣板的家長檢視 | 備份與還原區塊 | 2-1 |
| 三個 App 樣板的家長檢視 | 升級確認區塊（學籍確認、逐筆指定）、更正舊資料歸屬、新制統計列、orphan 列表、逐句刪除造句（國語） | 2-2 |
| `apps/guoyu/app.template.html` | `ls`、`progKey`、`blankProg`、`loadProg`、`saveProg`、`charStat`、`record`、`recordPeek`、造句寫入、`KIDS`、`SEM()`、`G1()`、`enterKid`、選課 key、選孩子畫面（顯示名稱與年級）；約 30 處 | 2-2 |
| `apps/ziran`、`apps/shehui` 樣板 | 題目 ID 改讀 `id`、`stat`、`record`、`recordPeek`、`isWeak`（改用舊口徑檢視）、`KIDS`、`enterKid`、單元 key、選孩子畫面；各約 22 處 | 2-2 |
| 三個 App 的 DATA | **只加** `id`、`curriculumId`，不改任何題目文字 | 2-2 |
| `scripts/build.py` | 依 `app.json` 內嵌 `src/core/*.js`；ID 與 lock 檔檢查 | 2-1、2-2 |
| `apps/lesson10` | 不修改 | — |

模組範圍規定：

- 各模組用 IIFE 包起來，只掛在 `window.KLA.storage`、`.identity`、`.itemid`、`.migrate` 下，掛上後 `Object.freeze`。
- 檔頭宣告依賴的模組；build 檢查程式碼只使用有宣告的 `KLA.*`。
- UI 程式不得把任何東西掛到 `KLA` 上。

## 8. 自動化測試

詳見 [TEST_STRATEGY.md](TEST_STRATEGY.md)。本規格對應：

| 規格 | 測試 |
| --- | --- |
| 不變量 I-1～I-10 | T-MIG-01～03、T-MIG-13 |
| 家長確認、學籍、指定與更正 | T-MIG-14～16、T-MIG-19、T-MIG-22～26 |
| 隱私：不透明 ID、身分欄位不含名字、使用者輸入不被修改 | T-PRIV-01～03 |
| 日誌與回復 | T-MIG-12、T-MIG-17、T-MIG-18、T-BAK-08、T-BAK-16、T-JNL-01～09 |
| 失敗紀錄與交易資料分離 | T-JNL-10～18、T-BAK-18 |
| 共用 key 的回復目標（外部修改） | T-JNL-19、T-JNL-20 |
| 日誌結構與語意驗證、日誌錯誤分類、failure 欄位組合 | T-JNL-21～27、T-SCHEMA-03 |
| 各 App 獨立的 lastKidId | T-MIG-27、T-ISO-05 |
| Orphan 與盤點完整性 | T-MIG-07、T-MIG-20、T-BAK-15 |
| 備份與還原 | T-BAK-01～17 |
| Registry 競爭 | T-RGY-01～05 |
| 計數器與規則 | T-RULE-01～09 |
| Schema 範例與欄位定義一致 | T-SCHEMA-01、02 |
| 題目 ID | T-ID-01～05 |
| 回復 | T-RB-01～03 |

## 9. iPad 實機驗收條件

在孩子實際使用的 Claude App 內建瀏覽器驗收，Safari 作為對照：

1. 升級前，先用 2-1 的備份功能備份三個 App。
2. 開啟新版 App，家長檢視出現「資料升級需要確認」，孩子的練習畫面不受影響。
3. 第一步顯示「Hannah 一年級、Kyle 三年級」，家長確認正確。
4. 第二步每一筆來源都**沒有預先選取**；盤點的星星、題數與升級前的家長檢視一致；S1～S4 提示合理。故意把兩筆都選同一個孩子，畫面會阻止。
5. 家長逐筆指定後開始升級。升級後，家長檢視原有的數字（練習次數、作答題數、答對率、常錯、看過答案、造句）和升級前的截圖**完全相同**；新制統計全部為 0。
6. 選孩子畫面顯示「Hannah（一年級）」「Kyle（三年級）」。Hannah 進國語是一上，Kyle 是三上。
7. 孩子畫面上的星星從 0 開始；家長檢視的歷史紀錄顯示升級前的星星數，和升級前相同。
8. 練一回合後關閉再開，新紀錄還在；新制統計正確增加。
9. 用探針查看 key 名稱：只看到 `kid_` 開頭的 ID，沒有孩子的名字。
10. 測試「更正舊資料歸屬」：先備份，交換一次再交換回來，數字都回到原樣。
11. 用第 1 步的備份做一次「完整還原」：資料回到備份當時，App 重新出現升級確認。
12. 在家長檢視按「回到升級前」，資料回到第 1 步的狀態，再完整還原回來。

## 10. 預估工時

| 項目 | 人日 |
| --- | --- |
| 正式化 ID 對照表、lock 檔（題目與 Kid）、enrollments；build 的 ID 檢查 | 0.75 |
| identity（含 registry 協定）、itemid 模組 | 1.5–2 |
| migrate-v1：盤點與提示、學籍確認、逐筆指定、日誌、不變量、降級、雙寫開關、回到升級前 | 2–2.5 |
| §5.4 更正舊資料歸屬 | 0.5 |
| 家長檢視：升級確認（兩步）、更正歸屬、新制統計、orphan 列表、造句刪除；選孩子畫面 | 1.0 |
| 三個 App 改接 v2（約 74 處） | 1.5–2 |
| 移轉相關測試（T-MIG、T-SCHEMA、T-PRIV；Fixture 另計） | 1.5 |
| **合計** | **8.75–10.25** |

假設：
- 已乘 1.5 倍風險係數。
- 不含 2-1 的 `storage.js`（列在 PHASE2_PLAN 2-1）。
- 不含家長實機時間（約 1.5 小時，包含逐筆指定與更正歸屬測試）。
- Registry 協定不論探針結果都實作。

## 11. 待確認事項

共 14 項，分成三類。**PHASE2_PLAN §10 與 DATA_MIGRATION_SPEC §11 使用同一張表、同一組編號**，任何修改兩處一起改。

**決定紀錄（2026-12-15）**：
- 家長已逐項回覆全部 14 項。
- A 類已定案。
- R 類家長同意本文件的建議，仍待最終架構審查確認。
- E 類照預設執行。

**A. 家長必須確認（5 項）**

| # | 事項 | 決定 | 狀態 |
| --- | --- | --- | --- |
| A-1 | Hannah 在 115 學年上學期讀一年級、Kyle 讀三年級（學籍必須與實際孩子一致） | 正確。依此寫入 `enrollments.json`；升級確認畫面仍會再確認一次 | 已決定 |
| A-2 | 星星餘額要延續舊的數字，還是從 0 開始？ | **從 0 開始**。升級前的星星保存在 `totals.legacy.stars`，家長檢視的歷史紀錄看得到 | 已決定（與原建議不同，已改寫 DATA_MIGRATION_SPEC §0、§2.7、§3.2、§4.6、§5.4、§9） |
| A-3 | H2 成立時，造句是否只記「寫過一句」，不保存全文？ | 保存全文，加提示與逐句刪除 | 已決定 |
| A-4 | 每一筆舊資料屬於哪個孩子 | 家長表示 12/8 以來兩個孩子「各用各的」，沒有按過對方的按鈕。實際歸屬仍在升級確認畫面逐筆指定，畫面不預先選取 | 背景已確認；逐筆指定在升級時進行 |
| A-5 | 橫向寫字版面（2-3）是否插在 2-2 之前？ | 插入：2-1 完成後就做 | 已決定 |

**R. 架構審查者必須確認（5 項）**

| # | 事項 | 本文件的建議 | 狀態 |
| --- | --- | --- | --- |
| R-1 | 不透明 Kid ID 方案，以及 `kid_p857a5`、`kid_c9ucty` 兩個值 | 採用；確認後永久固定，由 `content/kids.lock.json` 防止變更 | 家長同意；待最終架構審查確認（2-2 開始前） |
| R-2 | 是否允許家長把舊資料指定給另一個孩子（確認時自由指定，以及升級後「更正舊資料歸屬」） | 允許（理由見 DATA_MIGRATION_SPEC §4.2） | 家長同意；待最終架構審查確認（2-2 開始前） |
| R-3 | H2 的殘留風險：不透明 ID **不能**防止其他 Artifact 讀取學習紀錄。H2 成立時，是否仍接受把紀錄存在 localStorage？ | 接受，並採用 DATA_MIGRATION_SPEC §2.10 的緩解措施 | 家長接受；待最終架構審查確認（探針判定後） |
| R-4 | 未知代號或學期的 orphan 資料，是否需要指定歸屬的功能？ | Phase 2 不提供，只列出並備份 | 家長同意；待最終架構審查確認（2-2 開始前） |
| R-5 | 歸屬與提案不同（重新指定或更正）時，停用雙寫的取捨 | 停用（理由見 DATA_MIGRATION_SPEC §5.1） | 家長同意；待最終架構審查確認（2-2 開始前） |

**E. 已有預設值、不需要額外確認的執行規則（4 項）**

家長同意全部照預設。

| # | 規則 | 規格位置 |
| --- | --- | --- |
| E-1 | 雙寫 30 天；舊 key 至少保留 60 天；清除舊資料前強制備份；2-2 開始前三個 App 必須各備份一次 | DATA_MIGRATION_SPEC §5.1；PHASE2_PLAN §5 |
| E-2 | 任何一筆歸屬「不確定」、學籍不符或指紋不符時，整個 App 維持 v1（`onHold` 或 `blocked`）；未知代號、未知學期、壞掉的 JSON 一律保留為 orphan 並列入備份 | DATA_MIGRATION_SPEC §3.1、§4.2 |
| E-3 | checksum 不符一律拒絕還原，沒有「仍要繼續」；快照最多 3 份 | DATA_MIGRATION_SPEC §6.3、§2.5 |
| E-4 | 練習紀錄保留 400 天、最多 1,000 筆，剩餘空間不足 1 MB 時降為 500 筆；registry 合併最多重試 5 次；prefs 採最後寫入者勝 | DATA_MIGRATION_SPEC §2.8、§5.3 |
