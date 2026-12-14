# 資料移轉規格（Storage Schema V2）

版本：草案 1　日期：2026-12-14　依據：commit `9dcf568` 的實際程式碼，以及 [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)
狀態：**設計文件，尚未實作。** 本文件不修改任何 App 原始碼。

## 0. 結論

- 移轉方式是**就地、只複製不搬移**：每個 App 第一次以新版開啟時，讀取自己的舊 key，寫出新 key。舊 key 一個字都不改、不刪，保留至少 60 天。
- 移轉**可以重複執行**：新資料完全由舊資料計算得出，是直接覆寫而不是累加，所以跑 10 次和跑 1 次的結果相同。
- 移轉**不依賴「各 App 是不是不同網域」的答案**：key 加上 App 前綴，兩種情況都不會衝突。這個問題的驗證方法見 TEST_STRATEGY.md §3。
- 孩子代號的對照是**寫死的明確對照表**：`g1` → `kid-01`、`g3` → `kid-02`，不依畫面名稱推測。
- 自然、社會的 216 個舊題目 ID 全部有固定的新 ID 和內容指紋，見 [migration/item-id-map-115-1.json](migration/item-id-map-115-1.json)。
- 舊資料無法還原的口徑（答對數混合了看答案和自評）一律標成 `v1-mixed`，不換算、不推測精確數字。

---

## 1. 現況：實際存在的 localStorage key

以下依程式碼盤點（`ls()` 的呼叫點），並對照本專案的發布歷史，列出 iPad 上**可能存在**的所有 key。

### 1.1 國語（舊 App ID：`guoyu-nanyi3`）

| key | 值 | 寫入位置 | 備註 |
| --- | --- | --- | --- |
| `guoyu-nanyi3:115-1:g1` | 進度 JSON（見 1.5） | `saveProg()` | 一年級孩子 |
| `guoyu-nanyi3:115-1:g3` | 進度 JSON | `saveProg()` | 三年級孩子 |
| `guoyu-nanyi3:sem` | `"115-1"` | 家長檢視切換學期 | 只有選過學期才會有 |
| `guoyu-nanyi3:lesson:g1`、`…:lesson:g3` | `"all"` 或課號，例如 `"10"` | 首頁選課 | 12/8 加入一年級之後的版本 |
| `guoyu-nanyi3:lesson` | `"all"` 或課號 | 首頁選課 | **舊版殘留**：12/8 第一版國語 App 不分孩子，現在的程式已經不讀 |

### 1.2 自然、社會（舊 App ID：`ziran-kh3`、`shehui-kh3`）

| key | 值 | 備註 |
| --- | --- | --- |
| `ziran-kh3:115-1:g1`、`ziran-kh3:115-1:g3` | 進度 JSON | g1 是一年級孩子選「我還是要玩」之後留下的紀錄 |
| `ziran-kh3:sem` | `"115-1"` | |
| `ziran-kh3:unit` | `"all"` 或 `"1"`–`"4"` | **兩個孩子共用一個 key**，不分孩子 |
| `shehui-kh3:*` | 同上 | |

### 1.3 三個 App 共用的設定 key

| key | 值 | 寫入的 App |
| --- | --- | --- |
| `kz:theme` | `"light"` 或 `"dark"`；沒有這個 key 表示跟隨系統 | 國語、自然、社會 |
| `kz:voice` | 語音的 voiceURI，空字串表示自動 | 國語、自然、社會 |
| `kz:rate` | 字串形式的數字，例如 `"0.8"` | 國語、自然、社會 |
| `kz:stylus` | `"1"` 或 `"0"` | 只有國語 |
| `kz:lastKid` | `"g1"` 或 `"g3"` | 國語、自然、社會 |

這些 key 是否真的在 App 之間共用，取決於各 App 是否在同一個儲存分區，**目前未驗證**。設計上兩種情況都要能正確運作。

### 1.4 第十課試作版（不移轉）

`l10-theme`、`l10-voice`、`l10-rate`、`l10-stylus`、`l10v2-best-handwrite`、`l10v2-best-choose`，以及第一版留下的 `l10-best-write`、`l10-best-pick`。這些 key 只有設定和最高分，沒有每一題的紀錄。

**處理方式**：不移轉、不刪除，只在備份時一併匯出。

### 1.5 進度 JSON 的實際格式（v1）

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

### 1.6 v1 欄位的實際語意

移轉時必須照實際語意處理，不能照欄位名稱推測。

| 欄位 | 實際語意 |
| --- | --- |
| `correct`、`r` | 答對就加一，**包含看答案後才答對**、閃卡按「記住了」、寫字按「我寫對了」。屬於混合口徑 |
| `w` | 答錯，加上閃卡按「還不熟」、寫字按「寫錯了」 |
| `peek` | 按「看答案」的次數。國語造句一句最多記一次 |
| `stars` | 答對**而且**沒看答案才加一。閃卡「記住了」也會加一 |
| `rounds` | 選擇題、寫字、配對是在**結束時**加一；國語的生字卡和造句是在**開始時**加一 |
| `sentences[].d` | 由 `new Date().toISOString().slice(0,10)` 產生，是 **UTC 日期**。台北時間早上 8 點以前寫的造句，會記成前一天 |
| 第一版國語 App 的 `g1` 紀錄 | 12/8 晚上加入一年級教材之前，一年級孩子練的是三年級的字。所以 `guoyu-nanyi3:115-1:g1` 的 `chars` **可能同時有一上和三上的字** |

---

## 2. 設計方案

### 2.1 孩子（Kid）

```json
{ "kidId": "kid-01", "displayName": "", "face": "🐣", "legacyCodes": ["g1"], "createdAt": "2026-12-…" }
{ "kidId": "kid-02", "displayName": "", "face": "🦊", "legacyCodes": ["g3"], "createdAt": "2026-12-…" }
```

- `kidId` 一旦建立就永遠不變，不含年級，也不含姓名。
- `displayName` 預設空白，畫面上改顯示「Enrollment 年級＋年級」，例如「一年級」。所以移轉後畫面與現在完全相同；家長之後可以填暱稱。**不要填真實姓名**，見 §2.6。
- 對照是**寫死的常數** `LEGACY_KID_MAP = { g1: "kid-01", g3: "kid-02" }`。每個 App 用同一張表，所以即使三個 App 分別移轉，結果也一致。

### 2.2 學籍（Enrollment）與教材（Curriculum）

```json
{
  "115-1": {
    "kid-01": { "grade": 1, "curricula": { "guoyu": "guoyu/kx1a-115" } },
    "kid-02": { "grade": 3, "curricula": { "guoyu": "guoyu/ny3a-115", "ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115" } }
  }
}
```

- 程式裡原本用 `kid === "g1"` 判斷的地方，改成看學籍的年級 `grade === 1`。國語目前有 2 處（`SEM()`、`G1()`，第 558–559 行）；自然、社會在選孩子時判斷 `data-kid === "g1"`（第 575 行）。
- **自然、社會的一年級**：`kid-01` 沒有 `ziran` 教材，所以維持目前的行為：先顯示「這是三年級的課」提示，按了之後用三年級教材練習，紀錄存在 `kid-01` 名下。
- **116 學年升級**時，只要新增 `"116-1"` 的學籍，例如 `kid-01` → `grade: 2`。孩子 ID 和舊紀錄都不用動。

教材的版本與來源寫在教材資料本身（目前 DATA 已經有 `book`、`src` 欄位），每份教材再加一個 `curriculumId`：

| curriculumId | 出版社 | 年級學期 | 學年度 | 舊 App ID |
| --- | --- | --- | --- | --- |
| `guoyu/ny3a-115` | 南一 | 三上 | 115 | `guoyu-nanyi3`（`g3`） |
| `guoyu/kx1a-115` | 康軒 | 一上 | 115 | `guoyu-nanyi3`（`g1`） |
| `ziran/kx3a-115` | 康軒 | 三上 | 115 | `ziran-kh3` |
| `shehui/kx3a-115` | 康軒 | 三上 | 115 | `shehui-kh3` |

加 `curriculumId` 只是加上中繼資料，**不修改任何教材內容**。

### 2.3 題目 ID（Item ID）

| 科目 | 新 ID 格式 | 範例 | 決定理由 |
| --- | --- | --- | --- |
| 國語 | `<curriculumId>/<字>` | `guoyu/ny3a-115/極` | 學會一個字不分是在哪一課學的。目前一上 38 字、三上 74 字，各自都沒有跨課重複，不會有歧義。不同教材是不同 ID：「蛙」同時出現在一上和三上，會是兩個 ID，日後分析時再用「字」合併 |
| 自然、社會 | `<curriculumId>/u<單元>/c<兩位數>`（閃卡）、`/m<兩位數>`（配對） | `ziran/kx3a-115/u1/c04` | 編號是在 commit `9dcf568` 時**凍結**的流水號，從此和陣列位置脫鉤 |

規則（由 build 檢查，見 TEST_STRATEGY.md T-ID）：

1. 每一題在教材資料中都要明寫 `id`，不再由陣列位置產生。
2. `content/ids.lock.json` 記錄所有已發布的 ID 和內容指紋。已發布的 ID **不可以刪除、不可以重複使用**。如果一題要停用，標 `retired: true`。
3. 修改錯字等小修時，ID 不變。指紋改變時，build 會要求在 lock 檔寫明修改原因，否則建置失敗。
4. 新題目一律使用新的流水號，接在單元最後面的號碼之後。

### 2.4 Storage Schema V2 的 key

所有新 key 都用 `kla:`（kids-learning-apps）開頭，與舊 key 完全不重疊。

| key | 內容 | 共用範圍 |
| --- | --- | --- |
| `kla:v2:registry` | 孩子清單與學籍（§2.1、§2.2） | 同一個儲存分區裡的所有 App 共用；寫入時要合併，不能整筆覆蓋 |
| `kla:v2:rec:<app>:<學期>:<kidId>` | 學習紀錄（§2.5），例如 `kla:v2:rec:ziran:115-1:kid-02` | 各 App 自己的 |
| `kla:v2:ui:<app>` | `{ "semester": "115-1", "scope": { "kid-01": "all", "kid-02": "10" } }` | 各 App 自己的 |
| `kla:v2:prefs` | `{ "theme": null, "voiceURI": "", "rate": 0.8, "stylusMode": false, "lastKidId": "kid-02" }` | 同分區共用 |
| `kla:v2:mig:<app>` | 移轉狀態（§4.3） | 各 App 自己的 |
| `kla:snap:<app>:<時間>` | 移轉或還原之前，所有舊 key 的原始字串快照 | 各 App 自己的，最多保留 3 份 |
| `kla:v2:backup:<app>` | `{ "lastExportAt": "…" }` | 各 App 自己的 |

`<app>` 是新的固定 App ID：`guoyu`、`ziran`、`shehui`。新 App ID 不再包含出版社，因為下學期換教材時 App 不變。

### 2.5 學習紀錄（Record）

```json
{
  "schemaVersion": 2,
  "appId": "ziran",
  "kidId": "kid-02",
  "semester": "115-1",
  "createdAt": "2026-12-20T19:02:11+08:00",
  "updatedAt": "2026-12-20T19:10:40+08:00",
  "totals": {
    "stars": 3,
    "rounds": 2,
    "auto":   { "answered": 0, "correct": 0 },
    "self":   { "answered": 0, "known": 0 },
    "peekCorrect": 0,
    "legacy": { "basis": "v1-mixed", "answered": 20, "correct": 15, "rounds": 2 }
  },
  "items": {
    "ziran/kx3a-115/u1/c04": {
      "correctCount": 1, "wrongCount": 0, "peekCount": 0, "selfKnownCount": 0, "selfWeakCount": 0,
      "lastPracticedAt": null, "wrongAt": null, "fixStreak": 0, "reviewBox": 1, "dueAt": null,
      "legacy": { "r": 1, "w": 0, "peek": 0, "basis": "v1-mixed" }
    }
  },
  "practiceLogs": [],
  "sentences": [],
  "dailyGoals": { "goal": null, "history": {} },
  "unmapped": {},
  "migration": { "from": "ziran-kh3:115-1:g3", "at": "2026-12-20T19:02:11+08:00", "build": "<commit>" }
}
```

**每一題的欄位**

| 欄位 | 意義 | 新資料怎麼累計 | 舊資料怎麼填 |
| --- | --- | --- | --- |
| `correctCount` | 選擇題答對，**而且沒看答案** | 自動批改 | 填入 `r`，並標 `legacy.basis = "v1-mixed"` |
| `wrongCount` | 選擇題答錯 | 自動批改 | 填入 `w` |
| `peekCount` | 按「看答案」的次數 | 不變 | 填入 `peek` |
| `peekCorrectCount` | 看答案之後才答對 | 新增 | 0（舊資料無法區分） |
| `selfKnownCount`、`selfWeakCount` | 閃卡、寫字的自我評量 | 新增 | 0（舊資料無法區分，已併入 `r`、`w`） |
| `lastPracticedAt` | 最後練習時間（台北時區的 ISO 字串） | 新增 | `null`（舊資料沒有時間，不偽造） |
| `wrongAt` | 最後一次答錯的時間 | 新增 | `null` |
| `fixStreak` | 答錯之後連續答對的次數 | 新增 | 0 |
| `reviewBox`、`dueAt` | Leitner 複習盒（1–5）與下次複習日 | P1 才啟用 | `1`、`null`（初始值，不是推測值） |
| `legacy` | v1 的原始數字，**凍結不再變動** | 不更新 | 複製 `r`、`w`、`peek` |

**錯題本**判斷規則（之後由 R-1 實作）：`wrongAt` 有值且 `fixStreak < 2`；**或是**舊資料符合 `legacy.w > 0 且 legacy.w >= legacy.r`，而且移轉之後還沒練對 2 次。這樣舊的錯題不會因為移轉而從錯題本裡消失，也就是沿用目前 `isWeak()` 的判斷方式。

**練習紀錄 practiceLogs** 每一回合一筆：

```json
{ "t": "2026-12-20T19:10:40+08:00", "act": "match", "scope": "u2", "n": 10, "right": 8, "peek": 1, "self": 0, "ms": 312000, "done": true }
```

保留規則：**保留 400 天，最多 1,000 筆**，兩個條件取較嚴格的。超過時刪掉最舊的，被刪掉的部分加總到 `totals`，不影響總數。估計每筆約 120 bytes，每份紀錄最多約 120 KB；3 個 App × 2 個孩子最多約 720 KB，在 localStorage 約 5 MB 的上限內。

**造句 sentences**：

```json
{ "itemId": "guoyu/ny3a-115/極", "word": "北極", "text": "北極很冷。", "peeked": false, "date": "2026-12-08", "dateBasis": "utc", "t": null }
```

舊資料標 `dateBasis: "utc"`，新資料改用台北日期並填 `t`。最多保留 60 筆，與目前相同。

### 2.6 安全與隱私

- 若驗證結果顯示 Claude 頁面**與其他 Artifact 共用同一個儲存分區**（TEST_STRATEGY.md §3 的情況 H2），其他頁面理論上可以讀到這些 key。目前存的只有作答次數和造句，沒有個人身分資料。`displayName` 會在介面上提醒家長只填暱稱。
- 備份檔是純 JSON，含孩子的造句。存放位置由家長決定。

---

## 3. 舊資料 Migration Mapping（完整對照）

### 3.1 key 對照

| 舊 key | 新 key／欄位 | 規則 |
| --- | --- | --- |
| `guoyu-nanyi3:115-1:g1` | `kla:v2:rec:guoyu:115-1:kid-01` | 見 3.2、3.3 |
| `guoyu-nanyi3:115-1:g3` | `kla:v2:rec:guoyu:115-1:kid-02` | 同上 |
| `ziran-kh3:115-1:g1`、`:g3` | `kla:v2:rec:ziran:115-1:kid-01`、`kid-02` | 同上 |
| `shehui-kh3:115-1:g1`、`:g3` | `kla:v2:rec:shehui:115-1:kid-01`、`kid-02` | 同上 |
| `<舊AppID>:<學期>:<其他代號>`（例如 `g2`） | **不建立新紀錄**；原始字串存到 `kla:v2:mig:<app>.orphans` | 回報給家長，不猜測歸屬 |
| `guoyu-nanyi3:sem`、`ziran-kh3:sem`、`shehui-kh3:sem` | `kla:v2:ui:<app>.semester` | 只接受 DATA 中存在的學期，其他值改為最新學期 |
| `guoyu-nanyi3:lesson:g1`、`:g3` | `kla:v2:ui:guoyu.scope["kid-01"]`、`["kid-02"]` | 值不在課別清單內就改為 `"all"` |
| `guoyu-nanyi3:lesson`（舊版殘留） | 不使用 | 只在 per-kid 的 key 不存在時，作為兩個孩子的預設值 |
| `ziran-kh3:unit`、`shehui-kh3:unit` | `kla:v2:ui:<app>.scope` 的兩個孩子都設成同一個值 | v1 本來就是兩個孩子共用 |
| `kz:theme` | `kla:v2:prefs.theme` | `"light"`、`"dark"` 以外的值都視為 `null`（跟隨系統） |
| `kz:voice` | `prefs.voiceURI` | 原字串 |
| `kz:rate` | `prefs.rate` | 轉成數字並限制在 0.5–1.3，無效值改為 0.8 |
| `kz:stylus` | `prefs.stylusMode` | `"1"` 為 `true`，其他為 `false` |
| `kz:lastKid` | `prefs.lastKidId` | 用 `LEGACY_KID_MAP` 轉換，查不到就是 `null` |
| `l10-*`、`l10v2-*` | 不移轉 | 只在備份時匯出 |

`kla:v2:prefs` 和 `kla:v2:registry` 可能被多個 App 共用，所以**只在 key 不存在時才建立**；已存在時只補上缺少的欄位，不覆蓋。

### 3.2 進度欄位對照

| v1 | v2 |
| --- | --- |
| `stars` | `totals.stars` |
| `rounds` | `totals.rounds`，同時複製到 `totals.legacy.rounds` |
| `answered` | `totals.legacy.answered`；`totals.auto.answered = 0` |
| `correct` | `totals.legacy.correct`；`totals.auto.correct = 0` |
| `chars[字]`（國語）／`items[舊ID]`（自然、社會） | `items[新ID]`，見 3.3 |
| `chars[字]` 或 `items[舊ID]` 的 `r`、`w`、`peek` | `correctCount`、`wrongCount`、`peekCount`，以及 `legacy` |
| `sentences[]` 的 `w`、`c`、`t`、`peek`、`d` | `sentences[]` 的 `word`、`itemId`、`text`、`peeked`、`date`，加上 `dateBasis: "utc"` |
| 其他未知欄位 | 原樣保留在 `unmapped._extraFields` |

家長檢視的「答對率」移轉後改成兩個數字：「新制答對率」用 `auto`，從 0 開始累計；「歷史紀錄（混合口徑）」用 `legacy`。不把兩者合併成一個數字。

### 3.3 題目 ID 對照

**自然、社會**：完整對照表在 [migration/item-id-map-115-1.json](migration/item-id-map-115-1.json)，共 216 筆（自然 122、社會 94）。規則是：

```
c<單元>-<索引>  →  <curriculumId>/u<單元>/c<索引+1，補成兩位數>
m<單元>-<索引>  →  <curriculumId>/u<單元>/m<索引+1，補成兩位數>
例：ziran-kh3 的 "c1-3" → "ziran/kx3a-115/u1/c04"
```

| App | 單元 | 閃卡 | 配對 |
| --- | --- | --- | --- |
| 自然 | 1 / 2 / 3 / 4 | 19 / 15 / 14 / 14 | 20 / 16 / 12 / 12 |
| 社會 | 1 / 2 / 3 / 4 | 20 / 10 / 12 / 13 | 14 / 7 / 8 / 10 |

每一筆都附上**內容指紋**（題目、答案、圖片代碼的 SHA-256 前 12 碼）。移轉程式啟動時會先比對「目前 App 內的教材指紋」與對照表：

- **全部一致**：照表移轉。
- **有任何不一致**：教材在對照表產生之後被改過，**停止移轉**、維持 v1，並在家長檢視顯示「資料移轉暫停」。這就是 INDEPENDENT_REVIEW 要求的「舊資料移轉必須使用移轉前的教材快照」。

依本專案的發布紀錄，自然和社會的題目陣列從 12/8 第一次發布到 commit `9dcf568`，都沒有增刪或調換順序，所以 iPad 上現有的 ID 與對照表相符。

**國語**：用「字」查表。

| 來源 key | 對照順序 |
| --- | --- |
| `…:g3` | 先查 `guoyu/ny3a-115`（74 字） |
| `…:g1` | 先查 `guoyu/kx1a-115`（38 字）；查不到再查 `guoyu/ny3a-115`，對應第一版 App 時一年級孩子練到的三年級字 |
| 兩份都查不到 | 放進 `unmapped.chars`，原樣保留，不丟棄 |

「蛙」同時在兩份教材中：`g1` 的紀錄歸到 `guoyu/kx1a-115/蛙`，`g3` 的紀錄歸到 `guoyu/ny3a-115/蛙`，依「先查自己學籍的教材」規則決定，結果明確。

自然、社會若出現對照表沒有的舊 ID（例如 `c9-0`），一樣放進 `unmapped.items` 原樣保留。

---

## 4. 移轉流程

### 4.1 觸發時機

App 啟動時、還沒顯示選孩子畫面之前，對**自己的** App ID 執行一次。不同 App 不會互相移轉對方的資料。

### 4.2 步驟

```
1. 讀 kla:v2:mig:<app>。狀態是 "committed" → 跳過，直接用 v2。
2. 盤點舊 key：用 §1 的固定清單逐一讀取，不靠前綴掃描，避免在共用分區中讀到別的 App 的 key。
3. 寫快照 kla:snap:<app>:<時間> = { 舊key: 原始字串 }。寫完讀回來比對；失敗就停止，維持 v1。
4. 教材指紋比對（§3.3）。不一致就停止，維持 v1。
5. 在記憶體中產生全部 v2 物件（registry、prefs、ui、每一份 rec）。
6. 驗證不變量（§4.4）。任何一條不成立就停止，維持 v1。
7. 依序寫入 v2 key，每寫一個就讀回比對。
8. 全部成功後，寫入 kla:v2:mig:<app> = { state: "committed", … }。這個 key 一定最後寫。
9. 之後 App 以 v2 運作，並進入 30 天的「雙寫期」（§5.2）。
```

任何一步失敗時：刪除這一次寫入的 v2 key（不含 `registry`、`prefs`，它們只有新增、不會覆蓋），寫入 `kla:v2:mig:<app> = { state: "failed", step, error, at }`，App 繼續以 v1 運作。下次開啟時再試，最多試 3 次；之後要由家長在家長檢視按「重試移轉」。

### 4.3 移轉狀態 `kla:v2:mig:<app>`

```json
{ "state": "committed", "at": "…", "build": "<commit>", "attempts": 1,
  "snapshotKey": "kla:snap:ziran:2026-12-20T19:02:11+08:00",
  "counts": { "records": 2, "items": 37, "unmappedItems": 0, "sentences": 0 },
  "orphans": {}, "dualWriteUntil": "2027-01-19" }
```

### 4.4 不變量（每次移轉都要檢查，也是自動化驗收的依據）

| 編號 | 不變量 |
| --- | --- |
| I-1 | 每一份 v1 紀錄的 `stars`、`rounds`、`answered`、`correct`，與 v2 對應欄位完全相等 |
| I-2 | v1 每一題的 `r`、`w`、`peek`，都能在 v2 的 `items[新ID].legacy` 或 `unmapped` 找到，加總相等 |
| I-3 | v1 題目數等於 v2 對應到的題目數加上 unmapped 的題目數 |
| I-4 | `sentences` 筆數與每一筆的文字完全相同 |
| I-5 | 移轉前後，所有 v1 key 的原始字串一個位元組都沒有變 |
| I-6 | 移轉跑第二次，產生的 v2 內容與第一次完全相同（只有時間欄位可以不同） |
| I-7 | `kid-01` 的紀錄只來自 `g1`、`kid-02` 只來自 `g3`，不會混在一起 |
| I-8 | v2 降級回 v1（§5.2）之後，與原本的 v1 完全相等 |

---

## 5. 舊資料相容方式與失敗復原

### 5.1 相容方式

| 情境 | 處理 |
| --- | --- |
| 移轉成功之前 | App 完全照 v1 的方式讀寫，行為與現在一樣 |
| 移轉成功之後 30 天內（雙寫期） | 寫入 v2 時，同時把可以表示的欄位降級寫回 v1 key。v2 新增的欄位（時間、自評）不寫回 v1 |
| 30 天之後 | 停止寫入 v1，但 v1 key 繼續保留，等家長在家長檢視按「清除舊格式資料」才刪除。最早 60 天後才會出現這個按鈕，按之前會強制先備份 |
| 家長用舊的備份檔還原 | 備份格式本身不分版本（§6）；還原後再跑一次移轉 |

### 5.2 失敗復原

| 情況 | 復原方式 | 會不會遺失資料 |
| --- | --- | --- |
| 移轉中途失敗 | 自動：v1 沒動過，App 繼續用 v1 | 不會 |
| 移轉成功，但新版 App 有 bug | 把 Artifact 退回上一版。舊程式讀的是 v1，在雙寫期內持續更新，所以練習紀錄是最新的 | 只會失去 v2 新增的欄位（時間、自評細節） |
| 移轉結果錯誤（例如 ID 對錯） | 家長檢視「回到移轉前」：用 `kla:snap` 快照把 v1 key 還原，刪除 v2 紀錄，把 `mig` 設成 `"rolledBack"`。修正程式後重新移轉 | 會失去移轉之後的練習紀錄，所以執行前會先自動產生備份 |
| localStorage 已滿 | 第 3 步或第 7 步讀回比對失敗，就停止移轉，在家長檢視提示先備份並清除第十課的舊資料 | 不會 |
| 第十課試作版 | 不受影響 | 不會 |

---

## 6. 修改範圍（實作時）

| 檔案 | 修改內容 |
| --- | --- |
| `src/core/storage.js`（新增） | 安全讀寫、讀回比對、快照、key 盤點 |
| `src/core/identity.js`（新增） | `LEGACY_KID_MAP`、registry 合併、取得學籍年級 |
| `src/core/itemid.js`（新增） | 對照表、指紋計算 |
| `src/core/migrate-v1.js`（新增） | 第 4 節的流程、不變量檢查、降級與還原 |
| `content/ids.lock.json`、`content/maps/115-1-v1.json`（新增） | 由 `docs/migration/item-id-map-115-1.json` 正式化 |
| `apps/guoyu/app.template.html` | `ls`、`progKey`、`blankProg`、`loadProg`、`saveProg`、`charStat`、`record`、`recordPeek`、造句寫入、家長檢視、`KIDS`、`SEM()`、`G1()`、`enterKid`、選課 key；約 25 處 |
| `apps/ziran/app.template.html`、`apps/shehui/app.template.html` | 題目 ID 改讀教材的 `id`、`stat`、`record`、`recordPeek`、`isWeak`、家長檢視、`KIDS`、`enterKid`、單元 key；各約 20 處 |
| `apps/*/app.template.html` 的 DATA | **只加** `id`、`curriculumId`，不改任何題目文字 |
| `scripts/build.py` | 依 `app.json` 把 `src/core/*.js` 內嵌進來；檢查 ID 與 lock 檔 |
| `apps/lesson10` | 不修改 |

模組範圍規定（回應 INDEPENDENT_REVIEW A-6 對全域物件的疑慮）：

- 四個模組各自以 IIFE 包起來，只掛在 `window.KLA.storage`、`KLA.identity`、`KLA.itemid`、`KLA.migrate` 四個名稱下，掛上後 `Object.freeze`。
- 每個模組在檔頭宣告它依賴哪些模組；build 檢查程式碼沒有使用未宣告的 `KLA.*`。
- UI 程式**不得**把任何東西掛到 `KLA` 上。

## 7. 自動化測試

詳見 [TEST_STRATEGY.md](TEST_STRATEGY.md)。本規格直接對應的測試有：

- T-MIG-01～12：Fixture 移轉，逐條檢查不變量 I-1～I-8
- T-ID-01～05：ID 唯一、lock 檔、指紋一致、已發布 ID 沒有消失
- T-RB-01～03：中途失敗、回到移轉前、退回上一版 Artifact 後讀寫正常

## 8. iPad 實機驗收條件

在**孩子實際使用的環境**（Claude App 內建瀏覽器）驗收，Safari 作為對照：

1. 移轉之前，先用 R-4 的備份功能把現有資料備份成檔案或文字，並確認備份內容的題數與家長檢視一致。
2. 開啟新版 App 後，家長檢視的星星、練習次數、常錯題、看過答案、造句紀錄與移轉前**完全相同**（逐項核對截圖）。
3. 選「一年級」進國語，仍然是一上的字和注音介面；選「三年級」是三上。
4. 練一回合後關閉 App，再開啟，新紀錄還在。
5. 家長檢視顯示「資料格式：第 2 版，移轉於某日」。
6. 在家長檢視按「回到移轉前」，資料回到步驟 1 的狀態。這一步用備份資料測，測完再還原。

## 9. 預估工時

| 項目 | 人日 |
| --- | --- |
| 正式化 ID 對照表與 lock 檔，build 加上 ID 檢查 | 0.75 |
| storage、identity、itemid 三個模組 | 1–1.5 |
| migrate-v1：流程、不變量、降級、回到移轉前 | 1.5–2 |
| 三個 App 改接 v2（約 65 處） | 1.5–2 |
| 移轉測試（不含 Fixture 製作，Fixture 列在 TEST_STRATEGY） | 1 |
| **合計** | **5.75–7.25** |

假設：已乘 1.5 倍風險係數；不含家長實機驗收時間（約 1 小時）。若驗證結果是「各 App 共用分區，而且與其他 Artifact 共用」（H2），registry 的合併邏輯和隱私提示需要再加 0.5 人日。
