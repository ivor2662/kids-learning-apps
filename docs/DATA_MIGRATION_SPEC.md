# 資料移轉規格（Storage Schema V2）

版本：草案 2（第二輪審查修訂）　日期：2026-12-14
依據：
- commit `9dcf568` 的實際程式碼
- [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)
- 第二輪審查意見，逐項回覆見 [PHASE2_REVIEW_RESPONSE.md](PHASE2_REVIEW_RESPONSE.md)

狀態：**設計文件，尚未實作。** 本文件不修改任何 App 原始碼，也不執行移轉。

## 0. 結論

**孩子身分**
- Kid ID 永久固定為 `hannah`、`kyle`，和年級完全分開。
- 年級寫在「學籍（Enrollment）」，依學期管理。三科共用同一組 Kid ID。
- 舊代號 `g1` → `hannah`、`g3` → `kyle` 只是**提案對照**。移轉前，App 會先列出資料盤點結果，家長逐筆確認後才寫入。只要有一筆選「不確定」，這個 App 就維持舊格式。

**舊統計怎麼處理**
- v1 的 `r`、`w`、`peek`、`answered`、`correct`、`rounds` **全部只放在 `legacy`**。
- V2 新制統計一律從 0 開始。舊資料不換算、不推測。
- 星星是孩子看得到的獎勵餘額，不是批改統計，所以餘額延續（【待確認】#1）。
- 移轉期間，畫面上的「舊口徑」數字由 `legacy + 新制` 即時計算，所以答題規則、星星規則、「只練不熟的」篩選結果都和現在完全相同。

**移轉方式**
- 就地、只複製不搬移、可以重複執行。
- 寫入前先寫「寫入日誌（journal）」，記下每個要寫的 key 原本的值，包括 registry、prefs。失敗或中斷時，用日誌回復成寫入前的狀態。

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

Kid 名冊是**寫在程式裡的常數**（`src/core/identity.js` 的 `KID_DIRECTORY`），不靠 localStorage 決定：

```json
{
  "hannah": { "displayName": "Hannah", "face": "🐣" },
  "kyle":   { "displayName": "Kyle",   "face": "🦊" }
}
```

- `kidId` 永久不變，不含年級。升年級時不改 ID，也不搬移紀錄。
- `displayName` 只用在畫面上；所有 key、紀錄、備份都只用 `kidId`。
- 選孩子畫面顯示「🐣 Hannah（一年級）」，年級取自學籍。這是 2-2 唯一的選孩子畫面變更。
- 名冊放在程式常數，而不是 localStorage，是為了在 H2（共用分區）時減少其他頁面讀得到的個人資訊（§2.7）。
- 舊代號提案對照 `LEGACY_KID_MAP = { "g1": "hannah", "g3": "kyle" }` 也是常數，但**實際歸屬以家長確認為準**（§4.2）。

### 2.2 學籍（Enrollment）與教材（Curriculum）

各學期的預設學籍是建置時的常數（`content/enrollments.json`），會寫進 registry 供其他 App 讀取：

```json
{
  "115-1": {
    "hannah": { "grade": 1, "curricula": { "guoyu": "guoyu/kx1a-115" } },
    "kyle":   { "grade": 3, "curricula": { "guoyu": "guoyu/ny3a-115", "ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115" } }
  }
}
```

**判斷方式改變**：程式裡用 `kid === "g1"` 判斷年級的地方，全部改成看學籍的 `grade`：
- 國語：`SEM()`、`G1()`，第 558–559 行。
- 自然、社會：第 575 行的選孩子判斷。

**自然、社會的 Hannah**：學籍裡沒有 `ziran`，所以維持現行行為：先顯示「這是三年級的課」，按下後用 `ziran/kx3a-115` 練習，紀錄存在 `hannah` 名下。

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
| `kla:v2:prefs` | `{ "theme": null, "voiceURI": "", "rate": 0.8, "stylusMode": false, "lastKidId": "kyle" }` | **共用** |
| `kla:v2:rec:<app>:<學期>:<kidId>` | 學習紀錄（§2.7），例如 `kla:v2:rec:ziran:115-1:kyle` | 該 App |
| `kla:v2:ui:<app>` | `{ "semester": "115-1", "scope": { "hannah": "all", "kyle": "10" } }` | 該 App |
| `kla:v2:mig:<app>` | 移轉狀態（§4.4） | 該 App |
| `kla:v2:backup:<app>` | `{ "lastExportAt": "2026-12-20T20:00:00+08:00" }` | 該 App |
| `kla:v2:journal:<app>` | 寫入日誌（§4.5），只在移轉或還原進行中存在 | 該 App（不備份） |
| `kla:snap:<app>:<時間>` | 快照：移轉、還原、重設前所有相關 key 的原始字串；最多保留 3 份 | 該 App（不備份） |

### 2.6 Registry

```json
{
  "schemaVersion": 2,
  "kids": {
    "hannah": { "addedAt": "2026-12-20T19:02:11+08:00", "retired": false },
    "kyle":   { "addedAt": "2026-12-20T19:02:11+08:00", "retired": false }
  },
  "enrollments": {
    "115-1": {
      "hannah": { "grade": 1, "curricula": { "guoyu": "guoyu/kx1a-115" }, "updatedAt": "2026-12-20T19:02:11+08:00", "by": "guoyu" },
      "kyle":   { "grade": 3, "curricula": { "guoyu": "guoyu/ny3a-115", "ziran": "ziran/kx3a-115", "shehui": "shehui/kx3a-115" }, "updatedAt": "2026-12-20T19:02:11+08:00", "by": "guoyu" }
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
  "kidId": "kyle",
  "semester": "115-1",
  "createdAt": "2026-12-20T19:02:11+08:00",
  "updatedAt": "2026-12-20T19:02:11+08:00",
  "totals": {
    "stars": 3,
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
| `kidId` | 字串 | `hannah`、`kyle` |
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
| `stars` | 星星餘額（孩子看得到） | **= v1 `stars`**（【待確認】#1） | 依現行規則增加；重設時歸零 |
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
stars    = totals.stars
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

| 風險 | 何時成立 | 處理 |
| --- | --- | --- |
| 其他頁面讀得到孩子的紀錄 | H2：同一個 Claude 帳號開啟的所有 Artifact 共用儲存分區 | 1. 名冊、顯示名稱不存 localStorage（§2.1）。2. 只用 key 名稱就無法知道是哪個孩子的資料（`hannah`、`kyle` 本身是名字，【待確認】#2）。3. 文件中建議：孩子使用的 iPad 上，不要用同一個 Claude 帳號開啟別人分享的 Artifact |
| **造句內容可能有個人資訊** | 造句是孩子自由輸入的文字，可能寫出家人姓名、學校、班級、住址或電話。H2 時，任何同分區頁面都讀得到 | 1. 造句畫面加一行提示「不要寫真的名字、學校或地址」（2-2）。2. 家長檢視可以逐句刪除（2-2）。3. 是否乾脆不保存造句全文、只記「寫過一句」：【待確認】#3 |
| 備份檔外流 | 備份檔是純 JSON，含造句全文 | 預覽和下載畫面提示「備份檔含孩子寫的句子，請存在自己的裝置」；探針的報告**不含**任何 key 的值（T-ENV-04） |
| checksum 被當成安全機制 | — | 明確說明 checksum **只檢查資料是否完整**，不防竄改 |

---

## 3. 舊資料 Migration Mapping（完整對照）

### 3.1 key 對照

| 舊 key | 新 key 或欄位 | 規則 |
| --- | --- | --- |
| `<舊AppID>:115-1:g1` | `kla:v2:rec:<app>:115-1:hannah` | **家長確認後**才寫入（§4.2）；欄位對照見 §3.2、§3.3 |
| `<舊AppID>:115-1:g3` | `kla:v2:rec:<app>:115-1:kyle` | 同上 |
| `<舊AppID>:<DATA 中沒有的學期>:<任何代號>` | 不建立紀錄 | 列為 orphan，原因 `unknownSemester` |
| `<舊AppID>:<學期>:<g1、g3 以外的代號>` | 不建立紀錄 | 列為 orphan，原因 `unknownKidCode`；**不猜歸屬** |
| 進度 JSON 解析失敗 | 不建立紀錄 | 列為 orphan，原因 `corrupt`；這個孩子的 V2 紀錄從空白開始，【需家長確認】 |
| `<舊AppID>:sem` | `kla:v2:ui:<app>.semester` | 只接受 DATA 中存在的學期 |
| `guoyu-nanyi3:lesson:g1`、`:g3` | `kla:v2:ui:guoyu.scope.hannah`、`.kyle` | 不在課別清單內的值改為 `"all"` |
| `guoyu-nanyi3:lesson`（舊殘留） | 只在對應的 per-kid key 不存在時，作為預設值 | |
| `ziran-kh3:unit`、`shehui-kh3:unit` | `kla:v2:ui:<app>.scope` 兩個孩子都設成同一個值 | v1 本來就共用 |
| `<舊AppID>:` 開頭的其他 key | 不使用 | 列為 orphan，原因 `unknownKey` |
| `kz:theme` | `kla:v2:prefs.theme` | `"light"`、`"dark"` 以外的值視為 `null` |
| `kz:voice` | `prefs.voiceURI` | 原字串 |
| `kz:rate` | `prefs.rate` | 轉成數字，限制在 0.5–1.3；無效值改為 0.8 |
| `kz:stylus` | `prefs.stylusMode` | `"1"` 為 `true` |
| `kz:lastKid` | `prefs.lastKidId` | `g1` 轉 `hannah`、`g3` 轉 `kyle`，其他為 `null` |
| `l10-*`、`l10v2-*` | 不移轉 | 只備份 |

**Orphan 的處理**：原始字串記錄在 `kla:v2:mig:<app>.orphans`（key、原因、SHA-256、位元組數），**原 key 不動**，並且一律列入備份（§6.1）。家長檢視會列出 orphan；Phase 2 不提供指定歸屬的功能，【待確認】#4。

### 3.2 進度欄位對照

| v1 | v2 |
| --- | --- |
| `stars` | `totals.stars`、`totals.legacy.stars`（兩者相同） |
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

**國語**：用「字」查表，依**被確認的孩子**決定查表順序。

| 確認後的歸屬 | 查表順序 | 理由 |
| --- | --- | --- |
| `kyle`（來源 `g3`） | 只查學籍教材 `guoyu/ny3a-115` | 三年級按鈕一直只出三上的字 |
| `hannah`（來源 `g1`） | 先查學籍教材 `guoyu/kx1a-115`，查不到再查 `guoyu/ny3a-115` | 第一版 App 的一年級按鈕練的是三上的字（§1.7） |
| 都查不到 | 放進 `unmapped.chars` | 原樣保留 |

「蛙」同時出現在兩份教材：`g1` 的紀錄歸到 `guoyu/kx1a-115/蛙`，`g3` 的紀錄歸到 `guoyu/ny3a-115/蛙`。

---

## 4. 移轉流程

### 4.1 觸發時機

App 啟動、還沒顯示選孩子畫面之前，只處理**自己的** App。孩子在家長確認之前照常以 v1 練習，畫面完全不變。

### 4.2 盤點與家長確認

1. 用 §6.1 的規則盤點這個 App 的所有 key。
2. 對每一個候選來源（`<舊AppID>:115-1:g1`、`:g3`）產生盤點結果：

| 項目 | 例子 |
| --- | --- |
| 舊代號與提案歸屬 | `g1` → Hannah |
| 星星、練習次數、作答題數 | |
| 題目數，依教材分組 | 「一上 30 字、三上 12 字」 |
| 看答案次數、造句數與日期範圍 | |
| **需要家長注意的提示**（不自動判斷對錯，只提示） | S1：國語 `g1` 含三上的字（第一版 App 會產生，也可能是 Kyle 用了一年級按鈕）。S2：國語 `g1` 有造句（一年級選單沒有造句）。S3：自然、社會有 `g1` 紀錄（一年級按了「我還是要玩」）。S4：`g3` 含一上的字（三年級按鈕不會產生，可能是資料異常） |

3. 家長檢視出現「資料升級需要確認」區塊（不會跳到孩子的畫面）。家長逐筆選擇：
   - 「確認是 Hannah 的」或「確認是 Kyle 的」：只能選提案的那一個孩子。
   - 「不確定，先不要升級」。
   
   是否也要開放「改成另一個孩子」，【待確認】#5。
4. 必須**全部**選「確認」，才會執行 §4.3。只要有一筆選「不確定」，這個 App 就把狀態設為 `onHold`、維持 v1，不寫任何 V2 資料。
5. 確認時記下每個來源原始字串的 SHA-256。執行時如果原始字串已經改變（例如孩子在確認前又練了一回），就重新產生盤點結果，要求再確認一次（T-MIG-19）。
6. 沒有候選來源時（新裝置、全新使用者），不需要確認，直接建立空白的 V2。

### 4.3 步驟

```
0. 啟動時先檢查 kla:v2:journal:<app>：
   存在而且 mig.state 不是 committed → 依日誌回復（§4.5），狀態設為 failed(step="interrupted")
   存在而且 mig.state 是 committed     → 刪除日誌即可
1. 讀 kla:v2:mig:<app>：
   committed → 檢查是否有「尚未移轉的新來源」（合併匯入加入的，§6.4）；
               沒有 → 以 v2 運作；有 → 對新來源走 §4.2
   onHold、pendingConfirm → 以 v1 運作，等家長
   blocked → 以 v1 運作，家長檢視顯示原因
2. 盤點（§6.1）並產生盤點結果；狀態設為 pendingConfirm
3. 家長全部確認（§4.2）
4. 寫快照 kla:snap:<app>:<時間>：包含這個 App 擁有的 key、共用 key、附帶 key 的原始字串；讀回比對
5. 教材指紋比對（§3.3）；不一致 → blocked
6. 在記憶體中產生全部 v2 物件：registry 合併結果、prefs、ui、每一份 rec
7. 檢查不變量 I-1～I-10；任何一條不成立 → failed，不寫入
8. 寫日誌 kla:v2:journal:<app> = { phase:"writing", entries:{ key:{ before, after } } }；讀回比對
9. 依序寫入每個 v2 key，每寫一個就讀回比對
10. 寫 kla:v2:mig:<app> = { state:"committed", … }
11. 刪除日誌
```

任何一步失敗：依日誌回復（§4.5），`mig.state = "failed"`，App 繼續以 v1 運作。下次開啟時自動重試，最多 3 次；之後要由家長按「重試升級」。重試仍然需要家長確認過的決定；只要來源的 SHA-256 沒變，就沿用原本的確認。

### 4.4 移轉狀態 `kla:v2:mig:<app>`

```json
{
  "state": "committed",
  "at": "2026-12-20T19:02:11+08:00",
  "build": "9dcf568",
  "attempts": 1,
  "snapshotKey": "kla:snap:ziran:2026-12-20T19:02:11+08:00",
  "sources": {
    "ziran-kh3:115-1:g1": { "kidId": "hannah", "decision": "confirmed", "sha256": "1111111111111111111111111111111111111111111111111111111111111111", "flags": ["S3"] },
    "ziran-kh3:115-1:g3": { "kidId": "kyle",   "decision": "confirmed", "sha256": "2222222222222222222222222222222222222222222222222222222222222222", "flags": [] }
  },
  "confirmedAt": "2026-12-20T19:01:58+08:00",
  "counts": { "records": 2, "items": 37, "unmappedItems": 0, "sentences": 0 },
  "orphans": [ { "key": "ziran-kh3:114-2:g3", "reason": "unknownSemester", "sha256": "3333333333333333333333333333333333333333333333333333333333333333", "bytes": 212 } ],
  "warnings": [],
  "sharedWrites": {
    "kla:v2:prefs": { "before": null, "after": "{\"theme\":\"dark\"}" },
    "kla:v2:registry": { "before": null, "nonce": "a1b2c3d4", "registryAdds": ["kids.hannah", "kids.kyle", "enrollments.115-1.hannah", "enrollments.115-1.kyle"] }
  },
  "dualWriteUntil": "2027-01-19"
}
```

`state` 的可能值：

| 值 | 意義 |
| --- | --- |
| `pendingConfirm` | 等家長確認 |
| `onHold` | 家長選了「不確定」 |
| `blocked` | 教材指紋不符 |
| `failed` | 寫入失敗或中斷，已回復 |
| `committed` | 移轉完成 |
| `rolledBack` | 家長選了「回到升級前」 |

沒有這個 key，等同於「尚未盤點」。

`sharedWrites` 保存這次移轉對共用 key 的寫入紀錄（從日誌複製而來）。日誌在移轉完成後就會刪除，「回到升級前」（§5.2）要靠這份紀錄回復 registry 和 prefs。

### 4.5 寫入日誌與回復

日誌 `kla:v2:journal:<app>`：

```json
{
  "phase": "writing",
  "op": "migrate",
  "startedAt": "2026-12-20T19:02:11+08:00",
  "nonce": "a1b2c3d4",
  "entries": {
    "kla:v2:rec:ziran:115-1:kyle": { "before": null, "after": "{\"schemaVersion\":2}" },
    "kla:v2:prefs": { "before": null, "after": "{\"theme\":\"dark\"}" },
    "kla:v2:registry": { "before": "{\"schemaVersion\":2}", "after": "{\"schemaVersion\":2}", "registryAdds": ["enrollments.115-1.kyle"] }
  }
}
```

範例中的 `after` 字串為了簡短只寫了部分內容；實際上是寫入的完整字串。

**回復規則**（移轉、還原、重設共用）：

| 情況 | 回復方式 |
| --- | --- |
| 目前值 `=== after`（沒有被其他程式改過） | 改回 `before`；`before` 為 `null` 時刪除該 key |
| 目前值 `!== after`，而且是**這個 App 擁有的 key** | 改回 `before`。擁有的 key 不會有別人寫入，不一致代表寫入本身失敗 |
| 目前值 `!== after`，而且是 **`kla:v2:registry`** | 只有 H2 才可能發生（其他 App 在這段時間合併寫入過）。只移除 `registryAdds` 列出的、而且仍是本次 nonce 寫入的項目；其他 App 寫入的部分保留 |
| 目前值 `!== after`，而且是 **`kla:v2:prefs`** | 保留目前值，並在 `mig.warnings` 記錄 `prefsChangedByOther`。prefs 只是偏好設定，可以從 `kz:*` 重算，不影響學習紀錄 |

回復完成後讀回驗證，再刪除日誌。在 H1、H3（不共用）時，第一種情況一定成立，所以所有 key 都能完整回到寫入前（T-MIG-12、T-MIG-17、T-MIG-18）。

### 4.6 不變量（每次移轉都檢查；也是自動化驗收依據）

| 編號 | 不變量 |
| --- | --- |
| I-1 | v1 的 `stars`、`rounds`、`answered`、`correct`，分別等於 `totals.legacy` 的對應欄位；而且 `totals.stars` 等於 v1 `stars` |
| I-2 | v1 每一題的 `r`、`w`、`peek`，都能在 `items[新ID].legacy` 或 `unmapped` 找到，數值相等 |
| I-3 | v1 題目數 = v2 對應到的題目數 + `unmapped` 題目數 |
| I-4 | `sentences` 筆數和每一筆的文字完全相同 |
| I-5 | 移轉前後，所有 v1 key、orphan key、附帶 key 的原始字串一個位元組都沒變 |
| I-6 | 移轉跑第二次，產生的 v2 內容和第一次相同（只有時間欄位可以不同） |
| I-7 | `hannah` 的紀錄只來自家長確認為 `hannah` 的來源，`kyle` 也一樣 |
| I-8 | 剛移轉完時，把 v2 降級成 v1，結果和原本的 v1 完全相等（以 JSON 解析後比較） |
| I-9 | `totals.counters` 等於所有 `items[*].counters` 的加總；剛移轉完時全部為 0 |
| I-10 | 剛移轉完時，§2.7 舊口徑檢視算出的每一個數字，和移轉前 v1 的數字相等 |

---

## 5. 舊資料相容方式與失敗復原

### 5.1 相容方式

| 情境 | 處理 |
| --- | --- |
| 移轉前（包含等待確認、`onHold`、`blocked`） | App 完全照 v1 讀寫，行為和現在一樣 |
| 移轉後 30 天內（雙寫期） | 每次寫入 v2 時，同時把舊口徑檢視（§2.7）降級寫回 v1 key。`unmapped` 與 `extraFields` 也一起寫回，所以 v1 key 不會遺失任何舊資料。家長重設一個孩子時，先快照，再同時刪除 v2 rec 與對應的 v1 key，和現行「全部清除」的行為一致 |
| 30 天之後 | 停止寫 v1，但 v1 key 保留。最早 60 天後，家長檢視才會出現「清除舊格式資料」，而且按之前會強制先備份 |
| 用備份還原 | §6 |

### 5.2 失敗復原

| 情況 | 復原方式 | 會不會遺失資料 |
| --- | --- | --- |
| 盤點後家長不確認 | 維持 v1 | 不會 |
| 移轉中途失敗 | 依日誌回復，包括 registry、prefs（§4.5） | 不會 |
| 移轉中 App 被關閉或當掉 | 下次啟動時第 0 步依日誌回復 | 不會 |
| 移轉成功，但新版 App 有 bug | 把 Artifact 退回上一版。舊程式讀 v1，雙寫期內 v1 是最新的 | 只失去 V2 才有的欄位（時間、新制分類） |
| 移轉結果錯誤（例如歸屬錯了） | 家長檢視「回到升級前」：<br>1. 先自動備份<br>2. 用 `snapshotKey` 的快照，把 v1 key 寫回<br>3. 刪除本 App 的 v2 rec、ui、mig<br>4. 用 `mig.sharedWrites` 依 §4.5 的規則回復 registry、prefs<br>5. 寫入 `mig.state = "rolledBack"` | 移轉後的練習紀錄會從 v1 key 消失；但第 1 步的備份裡有 |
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
3. 如果確認失敗（被別的頁面蓋掉），就以 R2 為基礎重新合併、重新寫入。最多重試 5 次，每次隨機等 20–200 ms。仍然失敗時，記入 `mig.warnings`，但**不阻擋練習**：名冊和學籍以程式常數為準。
4. 監聽 `storage` 事件。其他頁面改了 registry 時，重新載入記憶體中的副本（T-RGY-03）。
5. 偏好設定 `kla:v2:prefs` 採「最後寫入者勝」，只在使用者改設定時寫入，衝突不影響學習紀錄。

學習紀錄 `kla:v2:rec:<app>:…` 只有該 App 會寫，不會發生跨 App 競爭。同一個 App 開兩個分頁時，用 `storage` 事件偵測，畫面提示「另一個視窗正在使用」，並停止寫入（T-RGY-05）。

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
| 復原用 | `kla:snap:A:`、`kla:v2:journal:A` | 不含 | 不動 | 不動 |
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
    "records": [ { "key": "ziran-kh3:115-1:g3", "kid": "kyle", "items": 37, "stars": 12, "rounds": 5 } ],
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
- `summary.records[].kid` 在 v1 階段是提案歸屬，標示為「提案」。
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
3. 寫快照（所有可能被寫入或刪除的 key）
4. 寫日誌 { phase:"restoring", op:"fullRestore" 或 "merge", entries:{ key:{ before, after } } }
   要刪除的 key，after 設為 null
5. 依序寫入或刪除，每一個都讀回比對
6. 刪除日誌；更新 kla:v2:backup:A
任何失敗 → 依 §4.5 回復，包括把刪除的 key 寫回
```

**v1 備份還原到 v2 App（第二輪審查第 5 點）**：

- 完整還原時，`kla:v2:mig:A` 屬於「擁有（新）」，而 v1 備份裡沒有這個 key，所以會被**刪除**。
- 同時刪除所有 `kla:v2:rec:A:*`。
- 重新載入後，App 看到「沒有 `mig`」，於是重新盤點 → 請家長確認 → 從還原回來的 v1 key 重新移轉。舊的 `committed` 不會留下來讓移轉被跳過（T-BAK-11）。
- 如果是在雙寫期內，還原回來的 v1 key 就是備份當時的資料，重新移轉的結果與備份一致。

**合併匯入遇到 v2 已有的孩子**：v1 來源 `L:115-1:g3` 要新增時，如果 `kla:v2:rec:A:115-1:kyle` 已經存在，就略過這個 v1 來源，並在預覽中列出「Kyle 已有新格式紀錄，略過」。這樣不會產生兩份互相衝突的紀錄（T-BAK-14）。

---

## 7. 修改範圍（實作時）

| 檔案 | 修改內容 | 批次 |
| --- | --- | --- |
| `src/core/storage.js`（新增） | 安全讀寫與讀回比對、§6.1 盤點、快照、日誌與 §4.5 回復、SHA-256、備份編解碼與 §6.3 驗證、完整還原與合併匯入 | 2-1 |
| `src/core/identity.js`（新增） | `KID_DIRECTORY`、`LEGACY_KID_MAP`、學籍查詢、registry 的 §5.3 協定 | 2-2 |
| `src/core/itemid.js`（新增） | 對照表、指紋計算 | 2-2 |
| `src/core/migrate-v1.js`（新增） | 盤點結果與提示 S1～S4、§4.3 流程、不變量、降級、回到升級前 | 2-2 |
| `content/enrollments.json`、`content/ids.lock.json`、`content/maps/115-1-v1.json`（新增） | 由 `docs/migration/item-id-map-115-1.json` 正式化 | 2-2 |
| 三個 App 樣板的家長檢視 | 備份與還原區塊 | 2-1 |
| 三個 App 樣板的家長檢視 | 升級確認區塊、新制統計列、orphan 列表、逐句刪除造句（國語） | 2-2 |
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
| 家長確認 | T-MIG-14～16、T-MIG-19 |
| 日誌與回復 | T-MIG-12、T-MIG-17、T-MIG-18、T-BAK-08、T-BAK-16 |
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
2. 開啟新版 App，家長檢視出現「資料升級需要確認」。盤點結果的星星、題數與升級前的家長檢視一致；S1～S4 提示合理。
3. **家長逐筆確認歸屬**；確認前，孩子照常練習不受影響。
4. 升級後，家長檢視原有的數字（練習次數、作答題數、答對率、常錯、看過答案、造句）和升級前的截圖**完全相同**；新制統計全部為 0。
5. 選孩子畫面顯示「Hannah（一年級）」「Kyle（三年級）」。Hannah 進國語是一上，Kyle 是三上。
6. 星星餘額和升級前相同（依【待確認】#1 的決定）。
7. 練一回合後關閉再開，新紀錄還在；新制統計正確增加。
8. 用步驟 1 的備份做一次「完整還原」：資料回到備份當時，App 重新出現升級確認。
9. 在家長檢視按「回到升級前」，資料回到步驟 1 的狀態，再完整還原回來。

## 10. 預估工時

| 項目 | 人日 |
| --- | --- |
| 正式化 ID 對照表、lock 檔、enrollments；build 的 ID 檢查 | 0.75 |
| identity（含 registry 協定）、itemid 模組 | 1.5–2 |
| migrate-v1：盤點與提示、確認流程、日誌、不變量、降級、回到升級前 | 2–2.5 |
| 家長檢視：升級確認、新制統計、orphan 列表、造句刪除；選孩子畫面 | 0.75 |
| 三個 App 改接 v2（約 74 處） | 1.5–2 |
| 移轉相關測試（T-MIG、T-SCHEMA；Fixture 另計） | 1.25 |
| **合計** | **7.75–9.25** |

假設：
- 已乘 1.5 倍風險係數。
- 不含 2-1 的 `storage.js`（列在 PHASE2_PLAN 2-1）。
- 不含家長實機時間（約 1–1.5 小時，包含逐筆確認）。
- Registry 協定不論探針結果都實作，所以不再有「H2 另加 0.5 人日」的條件項。

## 11. 待確認事項

| # | 事項 | 預設做法（確認前） |
| --- | --- | --- |
| 1 | 星星餘額是否延續 v1 的數字？還是也從 0 開始？ | 延續（孩子看得到，歸零會影響學習動機）；`legacy.stars` 另外保存 |
| 2 | Kid ID 用孩子的名字（`hannah`、`kyle`），在 H2 時會讓其他頁面從 key 名稱知道孩子的名字。可以接受嗎？ | 依指示使用；在探針結果出來後再確認 |
| 3 | H2 成立時，是否改成不保存造句全文？ | 保存，加提示與逐句刪除 |
| 4 | Orphan（未知代號或學期）是否需要家長手動指定歸屬的功能？ | Phase 2 只列出並備份，不提供指定歸屬 |
| 5 | 盤點確認時，是否開放「改成另一個孩子」？ | 不開放；只能確認或「不確定」 |
| 6 | 12/8 以來，兩個孩子有沒有用過對方的按鈕？ | 移轉時由盤點結果的 S1～S4 提示輔助家長判斷 |
