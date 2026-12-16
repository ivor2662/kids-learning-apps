# Kids Learning Apps 2.0 — 系統架構

| 項目 | 內容 |
| --- | --- |
| 文件狀態 | 獨立 PWA 修訂草案，待審查 |
| 版本 | v0.4 草案（2026-12-16） |
| 相關文件 | [產品規格](V2_PRODUCT_SPEC.md)、[題目格式](V2_QUESTION_SCHEMA.md)、[介面流程](V2_UI_FLOW.md)、[路線圖](V2_ROADMAP.md) |

## 1. 架構總覽

```
 開發                                              發布
 ┌────────────┐  ┌────────────┐  ┌────────────┐     ┌──────────────────────────┐
 │ content/   │  │ subjects/  │  │ core/      │     │ dist/kids-learning-115-1 │
 │ 題庫 JSON   │  │ 各科活動設定 │  │ 題目引擎    │ ──► │  .html（學期入口）         │
 │ 自繪 SVG    │  │ 國語出題規則 │  │ 共用練習畫面 │ 建置 │  CSS、JS、題庫、SVG、       │
 │ ids.lock   │  │            │  │ 儲存、服務  │     │  正楷體子集全部內嵌          │
 └────────────┘  └────────────┘  └────────────┘     └──────────────────────────┘
```

| 層 | 內容 | 規則 |
| --- | --- | --- |
| `content/` | 教材與題目資料、自繪 SVG、ID 鎖定檔 | 只有資料，沒有程式；依學期分資料夾 |
| `subjects/` | 各科的活動清單；國語「由生字自動出題」的規則 | 只依賴 `core/` |
| `core/` | 題目引擎、題型判斷、共用練習畫面、儲存、語音、注音排版、寫字板 | 不知道任何科目的存在 |

### 1.1 簡化原則

- **先寫直接的程式，重複出現第二次再抽象化。** 例如題型用 `switch (q.type)` 分派，不建 plugin registry；之後題型多到 `switch` 難維護時再重構。
- **不為未來功能預留框架。** 統計、星星、深色模式等 P2 功能，到要做時才加程式；現在只確保資料有存下來、顏色用 CSS 變數。
- **沒有舊資料包袱。** 不做 V1 進度移轉或相容；只保留 V2 自己的資料格式版本號。

## 2. 關鍵技術決策

| # | 決策 | 狀態 |
| --- | --- | --- |
| D1 | V2 程式放在 repo 的 `v2/` 子目錄 | 已確認（第一輪） |
| D2 | 開發用 ES Modules，發布用 esbuild 打包 | 建議 |
| D3 | 一學期一個入口，搭配獨立 PWA 資源 | 待實測 |
| D4 | 題庫 JSON，教材項目與題目分開 | 建議 |
| D5 | questionId 人工指定，Lock 只由開發者手動更新 | 依第二輪審查修訂 |
| D6 | 題目引擎為純邏輯，與畫面分開 | 建議 |
| D7 | 題型用明確的 `switch` 分派，不建 Registry | 依第二輪審查修訂 |
| D8 | 進度存 localStorage，帶 V2 格式版本號；P0 加備份 | 依第二輪審查修訂 |
| D9 | 建置以 Node 為主，字型子集用 Python fontTools | 建議 |
| D10 | 寫字板用 Pointer Events，`pointerType === "pen"` 辨識筆 | 依第二輪審查修訂 |
| D11 | 事件一律委派（`data-action`），不寫 inline `onclick` | 建議 |

### D1 V2 程式放在 `v2/`

根目錄已有 V1 的 `apps/`、`scripts/`，且 V1 建置腳本會掃描 `apps/*/app.json`。V2 放在 `v2/` 底下與 V1 完全隔離。設計文件放根目錄 `docs/V2_*.md`。

### D2 ES Modules + esbuild

- 原始碼為原生 ES Modules（JavaScript + JSDoc 型別註解），建置時由 esbuild 打包成一段內嵌 `<script>`，目標語法 `es2020`。
- 理由：共用程式只寫一份；esbuild 單一執行檔、零設定，適合家庭專案；不用 TypeScript 編譯，少一道工具鏈。
- 產物在 iPad Safari 與 主畫面 PWA 能否正常執行，列入階段 1 驗證。

### D3 一學期一個入口，獨立 PWA

2026-12-16 確認由 GitHub Pages 提供 HTTPS 靜態網站。孩子以主畫面 PWA 為主，Safari 為輔，進度依 D8 儲存，P0 即提供手動備份。

使用固定 HTTPS 來源及子目錄。學期 HTML 可內嵌題庫及字型，manifest、圖示與 Service Worker 分檔。入口上限 6 MiB，冷開啟五次中位數最多 3 秒。超標時先檢查字型與題庫，再評估依年級拆分。

- Worker 只預快取本目錄明列的靜態資源。以內容版本區分快取，安裝失敗保留舊版，關閉舊頁後才啟用新版，只清除本應用的舊快取。練習時不強制重載。
- 同源網頁可能共用 localStorage，路徑無法隔離資料。驗證程式用 klv2spike 前綴。Safari 與主畫面分開測，不承諾共用進度。保留 D8，若實測寫入或容量不足再評估 IndexedDB。儲存被清除仍需外部備份。
- 先確認離線就緒再測重啟。版本更新以相同來源和路徑驗證，檢查版本變更且兩個孩子筆數不變。回退時重新發布上一版靜態資源，保留學習資料。

### D4 教材項目與題目分開

- **教材項目（items）**：一個生字、一張閃卡。國語由 `subjects/guoyu/generate.js` 從生字自動產生題目；P0 只實作「認識生字」「看注音選字」「選對的字」三條規則，「聽音找字」「寫字」等 P1 規則到階段 4 才加入。
- **手寫題目（questions）**：自然社會測驗、配對、造句等。
- 理由：一個生字在 P0 就會對應至少兩種題目（認識生字、看注音選字），這是**已經確定的重複**，所以抽成產生規則；自然社會沒有這種重複，直接手寫題目。

### D5 questionId 與 ID Lock

- ID 人工命名（格式見題目格式文件），只用小寫英數、`-`、`.`、`#`。
- `content/ids.lock.json` 記錄每個已發出的 ID 與內容指紋。
- **只有開發者明確執行 `npm run update-lock` 才會修改 Lock。** `validate` 與 `build` 只讀取 Lock，不寫入；CI 也不產生、不修改 Lock。
- 詳細流程見 §6.3。
- 理由：進度與錯題本以 ID 為鍵，ID 改變等於孩子的紀錄錯位。讓建置自動更新 Lock，等於讓錯誤悄悄通過；改成人工確認，每次 ID 變動都會出現在 Git 差異裡。

### D6 題目引擎與畫面分開

`core/engine/` 不碰 DOM、不直接讀寫 localStorage（由呼叫端傳入 storage 物件），可直接在 Node 跑單元測試。判斷答案、選題、錯題規則是最容易出錯的部分，與畫面分開才能自動化測試。

### D7 題型用 `switch` 分派

```js
// core/engine/judge.js（示意）
import * as choice from "../types/choice.js";
import * as trueFalse from "../types/true-false.js";
import * as flashcard from "../types/flashcard.js";

export function judge(q, response) {
  switch (q.type) {
    case "single-choice": return choice.judge(q, response);
    case "true-false":    return trueFalse.judge(q, response);
    case "flashcard":     return flashcard.judge(q, response);
    default: throw new Error("未支援的題型：" + q.type);
  }
}
```

- 每個題型一個檔案，匯出需要的純函式（`judge`，必要時 `prepare`、`validate`）；畫面端 `core/ui/practice/` 也用同樣的 `switch` 決定要畫哪種作答區。
- 新增題型 = 新增一個檔案 + 在 `judge.js`、`validate.js`、練習畫面各加一個 `case`。
- 不建立 Registry、不定義通用介面。理由：P0 只有 3 種題型、P1 再加 5 種，`switch` 一眼看得完；Registry 的彈性目前用不到，反而增加理解成本。題型超過約 10 種或 `case` 內邏輯開始重複時再重構。

### D8 進度保存

- 所有 key 以 `klv2:` 開頭；每份資料帶 `v`（V2 自己的格式版本，從 1 開始）。
- 之後若 V2 改格式，在 `core/storage/upgrade.js` 加一段「v1 → v2」轉換；**不處理 V1 App 的任何資料**。
- P0 加入匯出／匯入 JSON 備份。
- 詳細格式見 §5。

### D9 建置工具

- `scripts/build.mjs`（Node）負責驗證、打包、組裝。
- 字型子集呼叫 `scripts/font_subset.py`，沿用 V1 已驗證的 fontTools 設定：保留注音與 `vert`、`vrt2`（直排注音），排除 emoji 相關字元（避免正楷體的黑白字形蓋掉彩色 emoji）。這是參考 V1 的做法，不是沿用 V1 程式。
- 測試：Vitest（單元）、Playwright WebKit（E2E）。

### D10 寫字板用 Pointer Events

- 以 Pointer Events 處理所有寫字輸入；`pointerType === "pen"` 為筆、`"touch"` 為手指或手掌。
- 細節見 §4.6，實機驗證見路線圖階段 1。
- 理由：Pointer Events 直接提供 `pointerType` 與 `pressure`，筆與手指在同一套事件裡分得清楚，也能用 `setPointerCapture` 讓筆畫出格子外不中斷。
- 本決策取代專案說明中「觸控用 Touch Events 加 `passive:false`、只認 `touchType === "stylus"`」的寫法（寫字板以外的一般按鈕不受影響）。

### D11 事件委派

按鈕以 `data-action="..."` 標記，由畫面的委派處理器分派；HTML 不寫 inline `onclick`，也避開 `write`、`open`、`close`、`clear` 與 `document` 方法撞名的問題。

## 3. 目錄結構

```
kids-learning-apps/
├─ apps/ scripts/ fonts/ …          V1，不動
├─ docs/V2_*.md                     設計文件
└─ v2/
   ├─ package.json
   ├─ app/
   │  ├─ app.config.json            標題、輸出檔名、學期、科目、分檔方式、大小上限
   │  ├─ shell.html                 頁面骨架與插入點
   │  └─ main.js                    進入點
   ├─ core/
   │  ├─ engine/
   │  │  ├─ catalog.js              讀題庫、建索引、呼叫國語出題規則
   │  │  ├─ round.js                選題、洗牌、一回合的作答狀態
   │  │  ├─ judge.js                依 type 分派判斷
   │  │  ├─ validate.js             依 type 分派驗證（建置與測試共用）
   │  │  ├─ progress.js             每題進度更新（P0）、錯題本（P1）
   │  │  └─ rng.js                  可指定種子的亂數
   │  ├─ types/                     每個題型一個檔案（純函式）
   │  │  ├─ choice.js  true-false.js  flashcard.js          P0
   │  │  └─ matching.js  handwriting.js  text-input.js  ordering.js   P1
   │  ├─ storage/
   │  │  ├─ store.js                localStorage 包裝（try/catch、klv2: 前綴）
   │  │  ├─ upgrade.js              V2 自身格式升級（目前為空）
   │  │  └─ backup.js               匯出／匯入（P0）
   │  ├─ services/
   │  │  ├─ zhuyin.js               直排注音排版、注音比對正規化
   │  │  ├─ speech.js               語音（P1）
   │  │  └─ parent-gate.js          長按 2 秒（P1）
   │  └─ ui/
   │     ├─ router.js               hash 路由
   │     ├─ screens/                kid、subject、unit、activity、practice、result、parent
   │     ├─ practice/               共用練習畫面與各題型作答區
   │     ├─ write-pad.js            寫字板（P1）
   │     └─ styles/                 tokens.css（顏色變數）、base.css
   ├─ subjects/
   │  ├─ guoyu/  subject.json  generate.js
   │  ├─ ziran/  subject.json
   │  └─ shehui/ subject.json
   ├─ content/
   │  ├─ profiles.json              孩子 ID 與各學期年級（無真實姓名）
   │  ├─ ui-strings.json            介面文字與一年級注音
   │  ├─ schema/                    JSON Schema
   │  ├─ 115-1/
   │  │  ├─ guoyu/kh-g1/l02.json …
   │  │  ├─ guoyu/ny-g3/l08.json …
   │  │  ├─ ziran/kh-g3/u1.json …
   │  │  └─ shehui/kh-g3/u1.json …
   │  ├─ assets/svg/
   │  └─ ids.lock.json
   ├─ scripts/
   │  ├─ build.mjs
   │  ├─ validate.mjs               只讀，不改任何檔案
   │  ├─ update-lock.mjs            唯一會修改 ids.lock.json 的程式
   │  ├─ font_subset.py
   │  └─ fetch-font.sh
   ├─ tests/
   │  ├─ unit/  content/  build/  e2e/
   │  └─ device/TESTING_V2.md
   └─ dist/                         不進 Git
```

相較 v0.2 的簡化：拿掉 `types/registry.js`、`session.js` 與 `selector.js` 合併為 `round.js`、`mistakes.js` 併入 `progress.js`、拿掉 `migrations.js`（改為 V2 自身的 `upgrade.js`）、`theme.js` 延到 P2、`apps/kids-learning/` 簡化為 `app/`、`i18n/` 併入 `content/ui-strings.json`。

## 4. 題目引擎與共用練習畫面

### 4.1 模組職責

| 模組 | 職責 | 優先 |
| --- | --- | --- |
| `catalog` | 讀內嵌題庫，依學期 → 科目 → 單元建索引；國語呼叫 `generate.js` 展開題目；排除 `deprecated` | P0 |
| `round` | 從候選題選一回合、洗牌、管理每題作答狀態、產生每題結果 | P0 |
| `judge` | 依 `type` 判斷作答 | P0 |
| `progress` | 依結果更新每題進度（P0）；維護錯題本（P1） | P0／P1 |
| `validate` | 依 `type` 檢查題目資料；建置與單元測試共用 | P0 |

### 4.2 選題（`round`）

- P0：從候選題中隨機取 N 題（一年級 8、三年級 10），候選不足 N 就全出；Fisher–Yates 洗牌；同一個教材項目的不同題目不連續出現；選項另外洗牌。
- P1：「錯題複習」只取錯題本；一般回合優先放入錯題（最多 40%）與沒做過的題目。
- 隨機一律經過 `rng.js`，測試時可指定種子。

### 4.3 作答狀態機

```
              看答案（任何時候）
             ┌──────────────┐
             ▼              │
 [作答中] ── 送出 ──► [已判斷] ──► [回饋] ── 下一題 ──► 下一題 / [完成]
     ▲                    │
     └── 答錯且可再試 ◄────┘
```

| 規則 | 說明 |
| --- | --- |
| 嘗試次數 | 一般題型每題最多 2 次：第 1 次答錯可再試 1 次 |
| 結果 | `first`（第一次就答對，未看答案）、`second`（第二次答對）、`wrong`（兩次都錯）、`peeked`（看過答案）、`self-ok`／`self-ng`（自評對／錯） |
| 看答案 | 任何時候可按；該題結果固定為 `peeked`，之後仍可作答但不改變結果 |
| 自評題型 | 閃卡、寫字、造句不經自動判斷，由孩子按「我記住了／還不熟」「我寫對了／寫錯了」等按鈕產生 `self-ok`／`self-ng` |
| 配對題 | 在「作答中」內自行處理多次配對，全部配完才送出一次；不套用「最多 2 次」規則，計分見題目格式文件 §5.3 |
| 中途離開 | 已有結果的題目照常保存；未完成的回合不另外記錄 |

### 4.4 錯題本（P1）

- 進入：結果為 `wrong`、`peeked` 或 `self-ng`。
- 移出：之後在不同回合中連續 2 次 `first`（同一回合內重練不算）。
- 錯題本存在該孩子、該學期的進度資料中。

### 4.5 共用練習畫面

`core/ui/practice/` 提供一個練習畫面骨架（離開鈕、進度點、題幹區、作答區、看答案、回饋、下一題），各題型只負責作答區。題型作答區以 `switch (q.type)` 選擇；有兩個以上題型用到的元件（例如大按鈕選項、注音標籤）才抽成共用元件。

### 4.6 寫字板（P1）

| 項目 | 規格 |
| --- | --- |
| 尺寸 | 寬高直接設 `min(92vw, 62vh, 520px)`，Canvas 依 `devicePixelRatio` 放大 |
| 防捲動 | 寫字格 CSS `touch-action: none`。不預設加 `touchmove` 備援；只有階段 1 #6d 實測頁面仍會捲動或縮放時才加入，並同步更新本文件與專案說明 |
| 筆辨識 | `pointerdown` 時 `e.pointerType === "pen"` 才開始筆畫（觸控筆模式）；關閉觸控筆模式時也接受 `"touch"` |
| 單一觸點 | 記住第一個開始筆畫的 `pointerId`，其他 `pointerId` 一律忽略，直到 `pointerup`／`pointercancel` |
| 手掌誤觸 | 觸控筆模式下忽略所有 `pointerType === "touch"`；手掌先碰到不影響之後的筆輸入 |
| 筆畫不中斷 | `setPointerCapture(e.pointerId)` |
| 筆壓 | 預設固定線寬。通過輕重筆壓驗證後才提供選配，動態線寬 = 基準寬 ×（0.4 + `e.pressure`）；`pressure` 為 0 或固定 0.5 時視為不支援，改固定線寬 |
| 平順度 | 支援時使用 `getCoalescedEvents()` 補點，不支援就用一般 `pointermove`【階段 1 驗證】 |
| 橡皮擦 | 畫面上的工具（第一代 Apple Pencil 沒有橡皮擦端、不支援雙擊切換）；以「擦除筆畫」實作 |
| 擦掉一筆／全部擦掉 | 筆畫存成座標陣列，重繪即可 |
| 範字 | 「看答案」後以低透明度畫在筆跡底下 |
| 降級方案 | 若階段 1 筆壓不可用 → 固定線寬；若手掌誤觸無法排除 → 觸控筆模式強制開啟且不可關 |

### 4.7 其他共用服務

| 服務 | 優先 | 重點 |
| --- | --- | --- |
| `zhuyin` | P0 | 直排注音（聲調在右、輕聲點在上）；注音比對正規化（去空白、一聲 `ˉ` 視同無標、輕聲 `˙` 統一） |
| `speech` | P1 | 語音挑選順序：家長選過且可用的 → 台灣中文美佳 → 名稱含「加強版／Enhanced／Premium」的 `zh-TW` → 任一 `zh-TW`；監聽 `voiceschanged`；輕聲字改唸詞語（教材 `speakAs` 優先，其次共用對照表） |
| `parent-gate` | P1 | 長按 2 秒，按住時顯示進度圈，放開即取消 |

## 5. 資料保存

### 5.1 Key 與內容

| Key | 內容 | 優先 |
| --- | --- | --- |
| `klv2:p:{kidId}:{semester}` | 每題進度、錯題本 | P0（錯題本 P1） |
| `klv2:settings` | 上次選的孩子、語音、速度、觸控筆模式 | P0（語音相關 P1） |
| `klv2:meta` | 格式版本、上次備份時間 | P0 |

```json
// klv2:p:kid-a:115-1
{
  "v": 1,
  "q": {
    "gy.115-1.kh-g1.l03.c-79cb#zhuyin-to-char": { "n": 6, "ok": 5, "first": 4, "peek": 1, "last": "2026-12-20" }
  },
  "mistakes": {
    "gy.115-1.kh-g1.l03.c-79cb#write-char": { "since": "2026-12-19", "clean": 1 }
  }
}
```

- 每題只存計數與最後日期，一學期估計 < 100 KB。
- P2 的統計、星星、最近紀錄需要的欄位（例如每回合紀錄）到 P2 再加，同時把 `v` 升為 2 並在 `upgrade.js` 補轉換。
- 多孩子隔離靠 key 中的 `kidId`；切換孩子時重新載入對應 key，不共用記憶體中的物件。

### 5.2 備份（P0）

- 匯出：`{ "app": "kids-learning-v2", "v": 1, "exportedAt": "…", "data": { "klv2:p:kid-a:115-1": {…}, … } }`，以下載檔案方式提供。
- 匯入：先檢查格式與版本，先自動匯出一份目前資料，再覆蓋。
- 匯出、匯入在 主畫面 PWA 是否可行（檔案下載、檔案選取）列入階段 1 驗證；不可行時改為「複製備份文字／貼上還原」。

## 6. Build System

### 6.1 指令

| 指令 | 作用 | 會改檔案嗎 |
| --- | --- | --- |
| `npm run validate` | 檢查題庫（Schema、ID、Lock 比對、注音、干擾字、圖片、來源、缺字） | 否 |
| `npm run update-lock` | 依目前題庫更新 `ids.lock.json`，列出新增、停用、指紋變更的 ID | **只改 `ids.lock.json`** |
| `npm run build` | 先跑 validate，再打包輸出 `dist/` | 只寫 `dist/` |
| `npm run dev` | 開發用即時建置（完整字型、顯示【待確認】內容） | 只寫 `dist/` |
| `npm test` | 單元、題庫、建置測試 | 否 |

### 6.2 建置流程

```
npm run build
 1. 讀 app/app.config.json
 2. validate（只讀）；任何錯誤即停止
 3. 篩選：只收 status = verified 的內容
 4. 展開國語出題規則，得到完整題目清單
 5. esbuild 打包 main.js → 單一 IIFE
 6. 內嵌 SVG（消毒：移除 <script>、事件屬性、外部連結）
 7. 收集頁面所有文字 → font_subset.py 產生正楷體子集（woff2, base64）
 8. 組裝 shell.html：<style>、@font-face、<script type="application/json" id="content">、<script>
 9. 產物檢查（§7.3），輸出 dist/kids-learning-115-1.html 與 build-report.json
```

- 題庫以 `<script type="application/json">` 內嵌，啟動時 `JSON.parse`，不用 `fetch`。
- **發布等級**：`subject.json` 的每個活動標註 `"level": "p0" | "p1" | "p2"`；`app.config.json` 設定 `"release": "p0"`（第一個可用版本）或 `"p1"`（V2.0）。建置只收入等級 ≤ `release` 的活動，未收入的活動不出現在畫面上，對應的出題規則也不執行。
- `build-report.json`：commit、時間、各科題數、排除的【待確認】數量、字型字數與缺字、檔案大小。

### 6.3 ID Lock 流程

```
開發者改題庫
   │
   ▼
npm run validate ──► 發現 Lock 中沒有的新 ID / 指紋改變但 rev 未加 / Lock 中的 ID 消失
   │                     │
   │                     └─► 驗證失敗，訊息提示：確認無誤後執行 npm run update-lock
   ▼
npm run update-lock ──► 列出變更清單，只更新 ids.lock.json
   │
   ▼
git diff 檢查 ids.lock.json 的變動 ──► 與題庫修改一起 commit
```

| 情況 | validate／build | update-lock |
| --- | --- | --- |
| 新 ID 不在 Lock | 失敗 | 加入 Lock |
| Lock 中的 ID 在題庫消失 | 失敗 | **拒絕**；必須先在題庫把該題標為 `deprecated` |
| 同 ID 指紋改變，`rev` 有加 | 通過 | 更新指紋 |
| 同 ID 指紋改變，`rev` 沒加 | 失敗 | **拒絕**；必須先加 `rev` 或改用新 ID |
| 題目標為 `deprecated` | 通過（不出題） | 在 Lock 標記停用，永不刪除 |

- CI（若之後設定 GitHub Actions）只執行 `validate`、`test`、`build`，**不執行 `update-lock`、不提交任何檔案**。

## 7. 測試策略

| 層級 | 工具 | 範圍 | 何時跑 |
| --- | --- | --- | --- |
| 單元 | Vitest | 選題與洗牌、狀態機、各題型 judge、配對計分、錯題本規則、注音正規化、儲存讀寫與失敗處理、國語出題規則輸出穩定 | 每次修改 |
| 題庫 | Vitest + Ajv | Schema、ID 格式與唯一、Lock 比對、注音對齊、干擾字、圖片存在、來源欄位、缺字 | 每次改題庫 |
| 建置 | Vitest（讀 dist） | 產物檢查（§7.3） | 每次建置 |
| E2E | Playwright WebKit（820×1180、hasTouch） | 完整流程、看答案記錄、換孩子後進度分開、重新整理後進度仍在、攔截網路後可用 | 發布前 |
| 實機 | iPad Air 3 + 第一代 Apple Pencil | 筆壓、手掌誤觸、語音、Scribble、主畫面 PWA 內 localStorage、離線、直橫向 | 每次發布，依 `tests/device/TESTING_V2.md` |

### 7.1 單元測試重點

- 同一種子產生同一回合；候選不足時全出；同一教材項目不連續。
- 看答案後答對 → `peeked`；第二次答對 → `second`；自評題不經 judge。
- 配對：結果只依整題累計配錯次數——0 次 → `first`；在容許次數內 → `second`；超過 → `wrong`；看答案 → `peeked`。同一組錯 2 次與兩組各錯 1 次結果相同；同一組錯第 3 次時揭露該組且結果為 `wrong`。
- 錯題本：同回合重練不計入移出；不同回合連續 2 次 `first` 才移出。
- 儲存：localStorage 丟例外時不崩潰並回報；`kid-a`、`kid-b` 資料互不影響。
- 國語出題規則：同一份 JSON 產生的題目 ID 與內容每次相同（快照測試）。

### 7.2 Lock 測試

- `validate` 執行前後 `ids.lock.json` 的雜湊不變。
- `build` 執行前後 `ids.lock.json` 的雜湊不變。
- Lock 中的 ID 消失時 `update-lock` 回傳錯誤、不寫檔。

### 7.3 建置產物檢查

```
✗ 出現 http:// 或 https://（SVG 的 xmlns 除外）
✗ 出現 <script src=…>、<link href=…>、@import
✗ 出現 fetch( 或 XMLHttpRequest
✗ 出現 aspect-ratio
✗ 出現 HTML 屬性 on[a-z]+=
✗ 出現「待確認」字樣
✗ 字型子集含 U+FE0F、U+200D 或 emoji 區段
✗ release = p0 時，產物中出現 P1／P2 活動（例如聽音找字、寫字練習）
✓ 恰好一個 @font-face，且為 data:font/woff2
✓ 檔案大小 ≤ app.config.json 的上限（預設 6 MB）
```

## 8. 與 V1 的關係

- V1 程式、頁面、分支都不動、不刪除。
- V1 的教材與功能**只作為參考**；V2 題庫依現行規則重新整理與查證。
- **不做 V1 學習進度移轉，也不做任何 V1 資料相容。** V2 從零開始記錄。
- 參考 V1 的經驗：字型子集與 emoji 排除、直排注音、寫字格尺寸、避免函式撞名、不用 `aspect-ratio`。

## 9. 審查結論

### 第一輪（2026-12-15）

| # | 事項 | 結論 |
| --- | --- | --- |
| 1 | V2 程式位置 | `v2/` 子目錄 |
| 2 | 發布形式 | 一個學期一個入口；太大或太慢再依年級分檔，上限暫定 6 MB |
| 3 | GitHub repo | 維持公開；教材規則見產品規格 §6 |
| 4 | 家長門檻 | 長按 2 秒 |
| 5 | 語音設定 | 只放家長區 |

### 第二輪修訂（2026-12-15）

| 審查意見 | 本文件對應修改 |
| --- | --- |
| 簡化共用引擎 | §1.1 簡化原則；D7 改用 `switch`；§3 拿掉 Registry 並合併模組 |
| ID Lock 流程 | D5、§6.1、§6.3、§7.2 |
| 排除 V1 進度移轉 | D8、§5、§8 |
| Apple Pencil 規格 | D10、§4.6 |
| 配對計分 | §4.3 配對題、§7.1；詳細規則在題目格式文件 §5.3 |

### 第二輪確認（2026-12-15）

| # | 事項 | 結論 |
| --- | --- | --- |
| 1 | 一年級國語 P0 活動 | 維持「認識生字」「看注音選字」兩個；聽音找字、寫字練習在 P1 |
| 2 | 正楷體字型 | 維持 P0 |
| 3 | 配對容許次數 | 3 組以內容許配錯 1 次、4–5 組容許 2 次；依整題累計配錯次數判斷（最終核對時修正：同一組錯第 3 次才揭露，揭露不另設判斷條件） |
| 4 | 三年級閱讀 | P2 |
| 5 | 專案說明的寫字規格 | 改為 Pointer Events 寫法，以本文件 §4.6 為準 |

## 10. 修訂紀錄

| 版本 | 日期 | 內容 |
| --- | --- | --- |
| v0.3.1 | 2026-12-15 | 最終核對修正：配對計分統一以整題累計配錯次數判斷；移除寫字板預設 `touchmove` 備援；新增發布等級，P0 建置不出現 P1 活動 |
| v0.3 | 2026-12-15 | 第二輪審查修訂與確認結論（見 §9） |
| v0.2 | 2026-12-15 | 寫入第一輪審查結論 |
| v0.1 | 2026-12-15 | 初稿 |
