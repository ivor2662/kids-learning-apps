# Kids Learning Apps 2.0 — 系統架構

| 項目 | 內容 |
| --- | --- |
| 文件狀態 | 審查中（第一輪決策已確認） |
| 版本 | v0.2（2026-12-15） |
| 相關文件 | [產品規格](V2_PRODUCT_SPEC.md)、[題目格式](V2_QUESTION_SCHEMA.md)、[介面流程](V2_UI_FLOW.md)、[路線圖](V2_ROADMAP.md) |

## 1. 架構總覽

```
 開發階段                                         發布階段
 ┌──────────────┐  ┌──────────────┐  ┌──────────┐      ┌────────────────────────┐
 │ content/     │  │ subjects/    │  │ core/    │      │ dist/kids-learning.html│
 │ 題庫 JSON     │  │ 各科模組      │  │ 共用引擎  │      │  ├ 內嵌 CSS             │
 │ SVG 圖        │  │ (出題規則、   │  │ 題型、UI、│ ──►  │  ├ 內嵌 JS（單一 bundle）│
 │ ids.lock.json│  │  活動設定)    │  │ 服務      │ 建置 │  ├ 內嵌題庫 JSON         │
 └──────┬───────┘  └──────┬───────┘  └────┬─────┘      │  ├ 內嵌 SVG              │
        │ 驗證             │                │            │  └ 內嵌正楷體子集 woff2   │
        ▼                 ▼                ▼            └────────────────────────┘
   scripts/validate   scripts/build.mjs（esbuild 打包 + 字型子集 + 組裝）
```

三層分工：

| 層 | 內容 | 規則 |
| --- | --- | --- |
| `content/` | 教材與題目資料、自繪 SVG | 只有資料，沒有程式；依學期分資料夾 |
| `subjects/` | 各科的活動設定、由教材自動出題的規則（generator）、科目專屬畫面元件 | 只依賴 `core/` 的公開介面 |
| `core/` | 引擎（純邏輯）、題型、儲存、服務（語音、主題、注音排版）、共用 UI | 不知道任何科目的存在 |

依賴方向固定為 `content → subjects → core`（箭頭表示「被誰讀取」），`core` 不 import `subjects`，`subjects` 之間互不 import。建置時用 lint 規則檢查。

## 2. 關鍵技術決策

每項決策列出建議方案與理由。標「已確認」的已於 2026-12-15 審查定案。

### D1 V2 程式放在 repo 的 `v2/` 底下（已確認）

- **建議**：在同一個 repo 新增 `v2/`，裡面依任務要求建立 `apps/ core/ subjects/ content/ scripts/ tests/`；設計文件放在根目錄 `docs/`（只新增 `V2_*.md`，不改既有檔）。
- **理由**：根目錄已有 V1 的 `apps/`、`scripts/`，任務禁止修改。V1 的 `scripts/build.py` 會掃描 `apps/*/app.json`，把 V2 混在同一個 `apps/` 容易被誤建置。放在 `v2/` 兩邊完全隔離，V1 照常可維護、可發布。
- **之後**：V2 驗收、V1 停用後（路線圖 P7，需另外確認），再決定是否把 V1 移到 `legacy/`、`v2/` 提升到根目錄。
- **替代方案**：開新的 `v2` 分支、在根目錄重建結構。缺點是 V1 修正要跨分支同步，與「不合併舊分支」的限制也容易衝突，不建議。

### D2 開發用 ES Modules，發布用 esbuild 打包成單一 IIFE

- **建議**：`core/`、`subjects/` 以原生 ES Modules 撰寫（JavaScript + JSDoc 型別註解，`// @ts-check`），建置時用 esbuild 打包成一段內嵌的 `<script>`。
- **理由**：
  - V1 每個 App 一個 1,000 多行的樣板，共用程式靠複製，修一個 bug 要改四份。模組化後共用程式只有一份。
  - esbuild 是單一執行檔、零設定、毫秒級打包，適合家庭專案；不需要 webpack／Vite 的整套設定。
  - 不用 TypeScript 編譯：少一道工具鏈，JSDoc 加 `tsc --noEmit` 檢查就有型別提示。
- **目標語法**：`es2020`（iPadOS 17+ Safari 全支援）。

### D3 發布形式：一個學期一個整合 HTML，保留「依年級分檔」選項（已確認）

- **建議**：預設輸出 `dist/kids-learning-115-1.html`，包含該學期所有年級、科目；建置參數可改為依年級輸出（`--split grade`）。
- **理由**：
  - 介面流程要求「首頁 → 選孩子 → 科目 → 單元」，跨科目的首頁只能存在同一個頁面裡。
  - 每個發布頁面網址是獨立來源，localStorage 不互通。合成一個 HTML，家長頁才能一次看到兩個孩子、所有科目的紀錄，錯題本也能跨科。
  - 風險是檔案變大（主要是字型子集，四科合計可能 2,000–3,000 字）。若實測超過 6 MB 或 iPad 開啟超過 3 秒，切換成依年級分檔，代價是家長頁要分兩頁看。
- **學期**：一個 HTML 只放目前學期（加上可選的前一學期，供期末複習）。換學期時發布新頁面或更新同一頁面皆可；進度以學期分 key，舊學期紀錄保留。

### D4 題庫用 JSON，教材項目與題目分開

- **建議**：`content/` 裡分兩種資料：
  - **教材項目（items）**：一個生字、一張閃卡、一個詞語。國語大部分題目由 `subjects/guoyu` 的 generator 從生字項目自動產生。
  - **手寫題目（questions）**：自然、社會測驗、閱讀題等無法自動產生的題目。
- **理由**：一個生字會對應「看注音選字」「聽音找字」「寫字」等多種題目，若每種都手寫一份，資料重複且容易改了一處漏一處。自動產生的題目 ID 由「教材項目 ID + 出題方式」組成，仍然穩定唯一。
- 詳細格式見 [V2_QUESTION_SCHEMA.md](V2_QUESTION_SCHEMA.md)。

### D5 questionId 人工指定、建置鎖定

- **建議**：ID 只用小寫英數、`-`、`.`；人工命名後寫入 `content/ids.lock.json`。建置時比對 lock 檔：新 ID 自動加入；**已存在的 ID 消失或改指向不同內容時建置失敗**，必須明確標記為停用（`deprecated`）。
- **理由**：V1 自然、社會的題目 ID 是用陣列索引組成（`c1-0`、`m2-3`），中間插一題，後面所有題目的進度就錯位。進度、錯題本、家長統計全部以 ID 為鍵，ID 一定要跟內容綁定、不能跟位置綁定。

### D6 核心引擎為純邏輯、與 DOM 分離

- **建議**：`core/engine/` 與 `core/types/*.logic.js` 不碰 DOM、不讀 localStorage（透過注入的 storage adapter），可以直接在 Node 跑單元測試；畫面在 `core/ui/` 與 `core/types/*.view.js`。
- **理由**：判斷答案、選題、錯題本規則是最容易出錯、也最需要測試的部分；與畫面分開才能用自動化測試覆蓋，不必每次都上 iPad 點。

### D7 題型以外掛方式註冊

- **建議**：每個題型一組 `logic`（驗證、準備、判斷）＋ `view`（渲染、收集作答），向 registry 註冊。引擎只認識介面，不認識具體題型。
- **理由**：產品規格要求「保留未來增加題型的能力」。新增題型 = 新增一組檔案 + 一行註冊，不改引擎。

### D8 進度存 localStorage，加版本號與備份

- **建議**：所有 key 以 `klv2:` 開頭，依「孩子 × 學期」分開存；每份資料帶 `v`（格式版本），讀取時跑 migration；提供匯出／匯入 JSON。
- **理由**：不需後端是前提，但 Claude App 內頁的 localStorage 可能被清除，備份檔是唯一保險。版本號讓之後改格式不必清除孩子的進度。

### D9 建置工具：Node 為主，字型子集沿用 Python fontTools

- **建議**：`scripts/build.mjs`（Node）負責驗證、打包、組裝；字型子集呼叫 `scripts/font_subset.py`（沿用 V1 已驗證的 fontTools 設定與 emoji 排除規則）。
- **理由**：fontTools 是取字型子集最可靠的工具，V1 已處理過直排注音（`vert`、`vrt2`）與 emoji 被黑白字形蓋掉的問題，不重新踩坑。其餘工具（esbuild、Ajv、Vitest、Playwright）都在 Node 生態，統一用 Node 管理。

### D10 端對端測試用 Playwright WebKit

- **建議**：E2E 測試改用 Playwright 的 WebKit 引擎並模擬 iPad Air 視窗（820×1180、觸控）。
- **理由**：V1 冒煙測試用 Chromium，跟 iPad Safari 的排版、觸控、語音行為差異較大。WebKit 最接近實機，但仍不能取代實機（Apple Pencil、筆壓、語音清單只能實機測）。

### D11 互動事件一律用事件委派

- **建議**：HTML 不寫 inline `onclick`；按鈕以 `data-action="..."` 標記，由各畫面的委派處理器分派。
- **理由**：避開 V1 遇過的 `write`、`open`、`close`、`clear` 與 `document` 方法撞名問題，也讓畫面元件可以被測試替換。

## 3. 目錄結構

```
kids-learning-apps/
├─ apps/ scripts/ fonts/ …        V1，不動
├─ docs/
│  ├─ TESTING.md                  V1 實機清單，不動
│  └─ V2_*.md                     本次新增的設計文件
└─ v2/
   ├─ package.json                esbuild、ajv、vitest、playwright 等開發依賴
   ├─ apps/
   │  └─ kids-learning/
   │     ├─ app.config.json       標題、輸出檔名、要包含的學期與科目、分檔方式
   │     ├─ shell.html            頁面骨架（<head>、字型與資料的插入點）
   │     └─ main.js               進入點：載入題庫、註冊科目、啟動路由
   ├─ core/
   │  ├─ engine/
   │  │  ├─ catalog.js            題庫載入與索引（學期 → 科目 → 單元 → 題目）
   │  │  ├─ selector.js           選題與隨機排序
   │  │  ├─ session.js            一回合的作答狀態機
   │  │  ├─ judge.js              依題型分派判斷
   │  │  ├─ mistakes.js           錯題本規則
   │  │  ├─ progress.js           進度統計與保存
   │  │  └─ rng.js                可指定種子的亂數（測試用）
   │  ├─ types/                   題型：每型一組 logic + view
   │  │  ├─ registry.js
   │  │  ├─ single-choice.logic.js / .view.js
   │  │  ├─ true-false.*  matching.*  zhuyin.*  text-input.*
   │  │  ├─ handwriting.*  flashcard.*  ordering.*  passage.*
   │  ├─ storage/
   │  │  ├─ store.js              localStorage 包裝（try/catch、命名空間）
   │  │  ├─ migrations.js         資料格式升級
   │  │  └─ backup.js             匯出／匯入
   │  ├─ services/
   │  │  ├─ speech.js             語音選擇、速度、輕聲字改唸詞語
   │  │  ├─ theme.js              深淺色
   │  │  ├─ zhuyin.js             注音排版（直排、聲調位置）與比對正規化
   │  │  └─ parent-gate.js        家長門檻
   │  ├─ ui/
   │  │  ├─ router.js             畫面切換（hash 路由）
   │  │  ├─ screens/              kid-picker、subject、unit、activity、practice、result、parent
   │  │  ├─ components/           大按鈕、星星、頂列、寫字板 write-pad、注音標籤
   │  │  └─ styles/               tokens.css（顏色變數、深淺色）、base.css
   │  └─ i18n/
   │     └─ ui-strings.json       介面文字與一年級注音
   ├─ subjects/
   │  ├─ guoyu/
   │  │  ├─ subject.json          科目名稱、圖示、活動清單與適用年級
   │  │  ├─ generators.js         生字 → 看注音選字、聽音找字、寫字、挖空句等題目
   │  │  └─ views/                國語專屬元件（例如挖空句排版）
   │  ├─ ziran/
   │  └─ shehui/
   ├─ content/
   │  ├─ schema/                  JSON Schema（unit、item、question、asset）
   │  ├─ profiles.json            孩子 ID 與各學期年級（不含真實姓名）
   │  ├─ 115-1/
   │  │  ├─ semester.json         學期名稱、各科使用版本
   │  │  ├─ guoyu/kh-g1/l02.json  …一年級康軒一上各課
   │  │  ├─ guoyu/ny-g3/l08.json  …三年級南一三上各課
   │  │  ├─ ziran/kh-g3/u1.json
   │  │  └─ shehui/kh-g3/u1.json
   │  ├─ assets/svg/              自繪 SVG（使用 currentColor 與 CSS 變數）
   │  └─ ids.lock.json            已發出的 ID 與內容指紋
   ├─ scripts/
   │  ├─ build.mjs                建置主流程
   │  ├─ font_subset.py           字型子集（沿用 V1 規則）
   │  ├─ fetch-font.sh            下載全字庫正楷體（同 V1，字型不進 Git）
   │  ├─ validate-content.mjs     Schema、ID、注音、缺字、來源檢查
   │  └─ new-unit.mjs             產生新單元 JSON 樣板
   ├─ tests/
   │  ├─ unit/                    引擎、題型邏輯、儲存、注音正規化
   │  ├─ content/                 題庫驗證
   │  ├─ build/                   產物檢查
   │  ├─ e2e/                     Playwright WebKit
   │  └─ device/TESTING_V2.md     iPad 實機清單
   └─ dist/                       建置產物（不進 Git）
```

## 4. Shared Learning Engine

### 4.1 模組與職責

| 模組 | 職責 | 主要介面 |
| --- | --- | --- |
| `catalog` | 讀入內嵌的題庫 JSON，建立索引；呼叫各科 generator 展開自動出題；排除 `deprecated` 題目 | `getUnits(semester, subject, grade)`、`getQuestions(unitIds, activity)`、`getQuestion(id)` |
| `selector` | 從候選題目挑一回合，並隨機排序 | `pickRound(candidates, progress, {size, mode, rng})` |
| `session` | 一回合的作答狀態機（見 4.3） | `start()`、`submit(response)`、`peek()`、`next()`、`summary()` |
| `judge` | 依題型呼叫該題型的 `judge()` | `judge(question, response) → {correct, detail}` |
| `explain` | 整理答錯或看答案時的解析（題目 `explanation` + 題型提供的正解呈現） | `explain(question, result)` |
| `mistakes` | 錯題本：加入、移出、列出 | `record(qid, outcome, roundId)`、`list(kid, filter)` |
| `progress` | 每題統計、每回合紀錄、星星；透過 storage adapter 存取 | `load(kid, semester)`、`apply(summary)`、`stats(filter)` |

### 4.2 選題規則（`selector`）

一回合預設 10 題（一年級 8 題），依下列順序填滿：

1. 錯題本中的題目，最多占 40%。
2. 從沒做過的題目。
3. 答對率最低的題目。
4. 其餘隨機。

接著用 Fisher–Yates 洗牌，並避免「同一個教材項目」的不同題目連續出現（例如「秋」的看注音選字緊接著聽音找字）。選項也在 `prepare()` 階段洗牌。所有隨機都經過 `rng.js`，測試時可指定種子重現。

「錯題複習」模式只取錯題本；「只練還不熟的」模式只取錯題本與答對率 < 80% 的題目。

### 4.3 作答狀態機（`session`）

```
            ┌──────── peek() ───────┐
            ▼                       │
 [presenting] ── submit() ──► [judged] ──► [feedback] ── next() ──► 下一題 / [done]
      ▲                          │
      └── 答錯且可再試（第 2 次）◄──┘
```

| 規則 | 說明 |
| --- | --- |
| 嘗試次數 | 每題最多 2 次；第 2 次答對記為「答對（非第一次）」 |
| 看答案 | 任何時候可按；記錄 `peeked=true`，之後答對不給星星，題目進錯題本 |
| 自評題型 | 寫字、閃卡、造句由孩子按「我寫對了／寫錯了」或家長按「家長判斷」；記錄 `judgedBy: self / parent` |
| 結果紀錄 | 每題產生一筆 `outcome`：`firstTry`、`secondTry`、`wrong`、`peeked`、`skipped` |
| 中途離開 | 已作答的題目照常記錄；未完成的回合不計入練習次數 |

### 4.4 錯題本規則（`mistakes`）

- 進入：該題結果為 `wrong` 或 `peeked`，或自評「寫錯了／還不熟」。
- 移出：之後在**不同回合**連續 2 次 `firstTry` 答對（同一回合內重練不算）。
- 家長頁可手動移出單題。

### 4.5 題型介面（`core/types`）

```js
// single-choice.logic.js（示意）
export default {
  type: "single-choice",
  /** 建置時與載入時驗證，回傳錯誤訊息陣列 */
  validate(q) { … },
  /** 產生畫面需要的資料（例如洗牌後的選項） */
  prepare(q, rng) { … },
  /** 判斷作答 */
  judge(q, response) { return { correct: response.optionId === q.answer, detail: {} }; },
  /** 正解的呈現資料，供解析畫面使用 */
  reveal(q) { … },
  /** 是否由人判斷（自評題型為 true） */
  selfJudged: false,
};
```

```js
// single-choice.view.js（示意）
export default {
  type: "single-choice",
  render(root, vm, ctx) { … },   // ctx 提供 submit()、peek()、speak()、grade
  showResult(root, result) { … },
  destroy() { … },
};
```

### 4.6 各科模組（`subjects/<科目>`）

```json
// subjects/guoyu/subject.json（示意）
{
  "subject": "guoyu",
  "name": "國語", "nameZhuyin": "ㄍㄨㄛˊ ㄩˇ",
  "icon": "📖",
  "activities": [
    { "id": "learn-chars",  "name": "認識生字",   "grades": [1, 3], "source": { "generator": "char-card" },        "round": "browse" },
    { "id": "zhuyin-pick",  "name": "看注音選字", "grades": [1],    "source": { "generator": "zhuyin-to-char" } },
    { "id": "listen-pick",  "name": "聽音找字",   "grades": [1],    "source": { "generator": "listen-to-char" } },
    { "id": "write",        "name": "寫字練習",   "grades": [1, 3], "source": { "generator": "write-char" } },
    { "id": "words",        "name": "語詞練習",   "grades": [3],    "source": { "types": ["single-choice"], "tags": ["words"] } },
    { "id": "reading",      "name": "閱讀",       "grades": [3],    "source": { "types": ["passage"] } },
    { "id": "sentence",     "name": "造句",       "grades": [1, 3], "source": { "types": ["ordering", "text-input"], "tags": ["sentence"] } }
  ]
}
```

generator 是純函式：`(item, unit, grade) → question[]`，同一輸入永遠產生同一組題目與 ID。例如寫字題在一年級只給注音與發音鈕，在三年級改用挖空句（見題目格式文件 §6）。

### 4.7 共用服務

| 服務 | 重點 |
| --- | --- |
| `speech` | 依序挑選：使用者選過的語音 → 名稱含「加強版／Enhanced／Premium」的 `zh-TW` → 任一 `zh-TW` → `zh-*`。語音清單在 iPad 上非同步載入，需監聽 `voiceschanged`。輕聲字改唸詞語：教材項目的 `speakAs` 優先，其次查共用對照表（的→我的、了→好了、個→一個、們→我們、啊→好啊…，表內容需逐字確認）。 |
| `theme` | 預設跟 `prefers-color-scheme`；手動切換後存 `klv2:settings.theme`。顏色全用 CSS 變數；SVG 用 `currentColor` 與變數，深色模式不必另外畫圖。 |
| `zhuyin` | 直排注音排版（沿用 V1 做法：聲調在右、輕聲點在上）；注音比對正規化（去空白、一聲 `ˉ` 視同無標、輕聲 `˙` 位置統一）。 |
| `parent-gate` | 長按 2 秒（期間顯示進度圈，放開即取消），或 20 以內加減法；家長頁可選方式。 |
| `write-pad` | Canvas 寫字板；Touch Events `passive:false`；觸控筆模式只追蹤第一個 `touchType === "stylus"` 的觸點，線寬 = 基準 × (0.4 + force)；筆畫存成向量陣列以支援「擦掉一筆」與深淺色重繪。 |

## 5. 資料保存（localStorage）

| Key | 內容 | 預估大小 |
| --- | --- | --- |
| `klv2:settings` | 主題、語音、速度、觸控筆模式、家長門檻方式、目前學期 | < 1 KB |
| `klv2:profiles` | 裝置上的顯示名稱覆寫、頭像 emoji（孩子 ID 與年級來自 `profiles.json`） | < 1 KB |
| `klv2:p:{kidId}:{semester}` | 每題統計、錯題本、最近 200 回合紀錄、星星 | 每學期約 50–150 KB |
| `klv2:meta` | 資料格式版本、上次備份時間 | < 1 KB |

```json
// klv2:p:kid-a:115-1（示意）
{
  "v": 1,
  "stars": 128,
  "q": {
    "gy.115-1.kh-g1.l03.c-79cb#zhuyin-to-char": { "n": 6, "ok": 5, "first": 4, "peek": 1, "last": "2026-12-20", "streak": 2, "self": 0 }
  },
  "mistakes": { "gy.115-1.kh-g1.l03.c-79cb#write-char": { "since": "2026-12-19", "clean": 1 } },
  "rounds": [ { "at": "2026-12-20T19:05", "subject": "guoyu", "activity": "zhuyin-pick", "units": ["l03"], "total": 8, "first": 6, "peek": 1 } ]
}
```

- 所有讀寫經過 `store.js`，任何例外都吞掉並回報「無法儲存」狀態給 UI，畫面不會壞。
- 統計以 questionId 為鍵；題目停用（`deprecated`）後統計保留、但不再出題，家長頁顯示為「已停用」。
- 備份檔格式：`{ "app": "kids-learning-v2", "exportedAt": …, "meta": …, "profiles": …, "progress": { "kid-a:115-1": … } }`；匯入時先驗證再覆蓋，並先自動匯出一份目前資料。

## 6. Build System

### 6.1 流程

```
npm run build  →  scripts/build.mjs
 1. 讀 apps/kids-learning/app.config.json（學期、科目、分檔方式）
 2. 驗證題庫：JSON Schema、ID 格式與唯一、ids.lock 比對、注音與字數對齊、
    干擾選項不含正解、圖片引用存在、來源欄位齊全
 3. 篩選：status = verified 才進入正式版；pending（【待確認】）只在 --dev 建置出現並加標記
 4. 展開 generator，產生完整題目清單（這一步在建置時也跑一次，用來做驗證與收集文字）
 5. esbuild 打包 main.js → 單一 IIFE（minify）
 6. 內嵌 SVG：消毒（移除 <script>、事件屬性、外部 href）後以字串放入資料
 7. 收集頁面所有文字：shell.html + CSS content + JS 字串 + ui-strings + 展開後題庫
 8. font_subset.py：取正楷體子集（排除 emoji 相關字元、保留注音與標點、vert/vrt2），輸出 woff2 base64
 9. 組裝：shell.html 依序插入 <style>、@font-face、<script type="application/json" id="content">、<script>
10. 產物檢查（見測試 §7.2），輸出 dist/kids-learning-115-1.html 與 build-report.json
```

### 6.2 產物格式

- 題庫以 `<script type="application/json" id="content">` 內嵌，程式啟動時 `JSON.parse`，不用 `fetch`（離線、同源都不受影響）。
- `build-report.json` 記錄：commit、建置時間、各科題數、排除的【待確認】數量、字型字數與缺字、檔案大小。家長頁「關於」顯示 commit 與建置時間，回報問題時可對應版本。

### 6.3 開發模式

- `npm run dev`：esbuild watch + 本機靜態伺服器，字型改用完整字型檔（不取子集）加速；顯示【待確認】內容並加紅色標記。
- 開發模式產物不可發布；建置腳本在 `--dev` 產物的 `<title>` 加上「DEV」。

## 7. 測試策略

| 層級 | 工具 | 範圍 | 何時跑 |
| --- | --- | --- | --- |
| 單元測試 | Vitest（Node） | 引擎（選題、狀態機、錯題本、統計）、各題型 `validate/judge`、注音正規化、儲存 migration、備份匯入驗證、generator 輸出穩定性 | 每次修改；commit 前 |
| 題庫測試 | Vitest + Ajv | Schema、ID 唯一與格式、ids.lock、注音對齊、干擾選項、圖片存在、來源欄位、正楷體缺字（教材缺字 = 失敗，介面缺字 = 警告） | 每次改題庫 |
| 建置測試 | Vitest（讀 dist） | 單一檔案、無外部網址、無 `fetch(`／`import(`、字型已內嵌、不含 emoji 字元、無 `aspect-ratio`、無 inline `on*=`、檔案大小在預算內、不含【待確認】文字 | 每次建置 |
| E2E | Playwright WebKit（iPad Air 820×1180、hasTouch） | 選孩子 → 科目 → 單元 → 練習 → 結果；看答案記錄；換人後進度分開；家長門檻；深淺色；離線（攔截所有網路請求）；重新整理後進度保留 | 發布前 |
| 實機 | iPad Air 3 + Apple Pencil | 筆壓、手掌誤觸、語音清單與加強版語音、Scribble 輸入、Claude App 內 localStorage 保存、離線開啟、直橫向 | 每次發布後，依 `tests/device/TESTING_V2.md` |

### 7.1 單元測試重點案例

- 選題：同一種子產生同一回合；錯題占比不超過 40%；同一教材項目不連續出現。
- 狀態機：看答案後答對 → `peeked`、不給星；第 2 次答對 → `secondTry`；自評題型不經自動判斷。
- 錯題本：同回合重練不計入移出條件；不同回合連續 2 次第一次答對才移出。
- 注音：`ㄑㄧㄡ` 與 `ㄑㄧㄡˉ` 視為相同；輕聲標記位置不同仍相同；破音字不自動推導。
- Generator：同一份 JSON 產生的題目 ID 與內容在不同執行間完全相同（快照測試）。

### 7.2 建置產物檢查規則

```
✗ 出現 http:// 或 https://（`xmlns` 命名空間除外）
✗ 出現 <link rel="stylesheet" href=…>、<script src=…>、@import
✗ 出現 fetch( 或 XMLHttpRequest
✗ 出現 aspect-ratio
✗ 出現 HTML 屬性 on[a-z]+=
✗ 出現「待確認」字樣（正式建置）
✗ 字型子集含 U+FE0F、U+200D 或 emoji 區段
✓ 恰好一個 @font-face 且為 data:font/woff2
✓ 檔案大小 ≤ 預算（預設 6 MB，可在 app.config.json 調整）
```

## 8. 與 V1 的關係

| 項目 | 做法 |
| --- | --- |
| V1 程式 | 不修改；V2 驗收前 V1 頁面持續可用 |
| V1 教材 | 作為內容參考；轉成 V2 JSON 是路線圖中的獨立階段，需另外確認才執行（本階段禁止資料移轉） |
| V1 進度 | 不移轉。V2 發布在新頁面網址，屬於不同的 localStorage 來源 |
| V1 經驗沿用 | 字型子集與 emoji 排除、直排注音、寫字格尺寸、觸控筆模式、避免函式撞名、不用 `aspect-ratio` |
| V1 問題修正 | 索引式題目 ID → 穩定 ID；四份重複程式 → 共用核心；Chromium 冒煙測試 → WebKit E2E；孩子 ID 綁年級（`g1`、`g3`）→ 固定孩子 ID + 學期年級對照 |

## 9. 審查結論（2026-12-15）

| # | 事項 | 結論 |
| --- | --- | --- |
| 1 | D1 V2 程式位置 | 放在 `v2/` 子目錄 |
| 2 | D3 發布形式 | 一個學期一個 HTML；實測太大或太慢再改為依年級分檔。大小上限暫定 6 MB，P1 實測後再調 |
| 3 | GitHub repo 公開與否 | 維持公開，風險已接受；repo 不放任何孩子個人資料 |
| 4 | 家長門檻預設 | 長按 2 秒（算術題為家長頁可選項） |
| 5 | 語音設定位置 | 只放家長頁 |
