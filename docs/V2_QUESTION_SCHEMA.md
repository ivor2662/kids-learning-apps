# Kids Learning Apps 2.0 — 題目資料格式（Question Schema）

| 項目 | 內容 |
| --- | --- |
| 文件狀態 | 第二輪決策已確認，待最終核可 |
| 版本 | v0.3.1（2026-12-15），`schemaVersion: 1` |
| 相關文件 | [產品規格](V2_PRODUCT_SPEC.md)、[架構](V2_ARCHITECTURE.md) |

> 本文件中的教材內容僅為格式示意。正式教材依產品規格 §6 的來源與著作權規則整理：事實性資料（生字、注音、課名）查證後註明學年度與版本；例句、閃卡、測驗、短文一律自行編寫；不放課本掃描、照片或照抄的內容。

## 1. 資料階層

```
學期 semester.json
 └─ 單元檔（一課或一單元一個 JSON）
     ├─ source         來源與查證資訊
     ├─ items[]        教材項目：生字、閃卡（國語生字由出題規則自動產生題目）
     └─ questions[]    手寫題目：測驗、配對、造句等
```

路徑：`content/<學期>/<科目>/<版本-年級>/<單元>.json`，例如 `content/115-1/guoyu/kh-g1/l03.json`。

## 2. ID 規則

### 2.1 格式

```
<科目>.<學期>.<版本-年級>.<單元>[.<項目或題目>][#<出題規則>]
```

| 層級 | 範例 | 說明 |
| --- | --- | --- |
| 單元 | `gy.115-1.kh-g1.l03` | 康軒一上第 3 課 |
| 生字項目 | `gy.115-1.kh-g1.l03.c-79cb` | `c-` + 字的 Unicode 碼位（「秋」= U+79CB） |
| 閃卡項目 | `zr.115-1.kh-g3.u2.k-root-water` | `k-` + 人工命名 |
| 手寫題目 | `zr.115-1.kh-g3.u2.q-leaf-function` | `q-` + 人工命名 |
| 自動產生題目 | `gy.115-1.kh-g1.l03.c-79cb#zhuyin-to-char` | 項目 ID + `#` + 出題規則 ID |

- 科目代碼：`gy` 國語、`zr` 自然、`sh` 社會。版本代碼：`kh` 康軒、`ny` 南一、`hl` 翰林。
- 正規表示式：`^[a-z]{2}\.\d{3}-[12]\.[a-z]{2}-g[1-6]\.[a-z0-9-]+(\.[a-z]-[a-z0-9-]+)?(#[a-z0-9-]+)?$`
- 只用 ASCII；生字用碼位，可由工具產生且不會撞名。

### 2.2 穩定性規則

1. **ID 一經寫入 Lock 永不重用、永不改指向。** 進度與錯題本都以 ID 為鍵。
2. 修正錯字、補解析、調整干擾選項 → ID 不變，`rev` 加 1。
3. 題意或正解改變 → 舊題標 `"status": "deprecated"`，另開新 ID。
4. 不可用陣列位置組成 ID。

### 2.3 ID Lock

`content/ids.lock.json` 記錄每個 ID 的內容指紋（題幹與正解的雜湊）與狀態。

| 規則 | 說明 |
| --- | --- |
| 誰能改 | **只有開發者明確執行 `npm run update-lock`** |
| validate／build | 只讀 Lock、不寫入；發現新 ID、ID 消失、指紋改變但 `rev` 未加時**失敗**，並提示執行 `update-lock` 或修正題庫 |
| update-lock | 新 ID → 加入；指紋改變且 `rev` 有加 → 更新；`deprecated` → 標記停用；ID 從題庫消失或指紋改變但 `rev` 未加 → **拒絕並列出原因，不寫檔** |
| CI | 只跑 validate、test、build；不產生、不修改 Lock，不提交任何檔案 |
| 審查 | `ids.lock.json` 的變動與題庫修改一起 commit，從 Git 差異確認 |

```json
// content/ids.lock.json（示意）
{
  "v": 1,
  "ids": {
    "gy.115-1.kh-g1.l03.c-79cb#zhuyin-to-char": { "fp": "3f9a…", "rev": 1, "status": "active" },
    "zr.115-1.kh-g3.u2.q-old-question":         { "fp": "a12c…", "rev": 2, "status": "deprecated" }
  }
}
```

## 3. 單元檔

```json
{
  "schemaVersion": 1,
  "unitId": "gy.115-1.kh-g1.l03",
  "subject": "guoyu",
  "semester": "115-1",
  "grade": 1,
  "order": 3,
  "title": "秋千",
  "titleZhuyin": "ㄑㄧㄡ ㄑㄧㄢ",
  "source": {
    "schoolYear": 115,
    "term": 1,
    "publisher": "康軒",
    "book": "國語 1 上",
    "lesson": "第三課",
    "refs": ["教育部教育百科・生字詞彙表（康軒 115 學年度一上）"],
    "verifiedAt": "2026-12-01",
    "status": "verified"
  },
  "items": [],
  "questions": []
}
```

| 欄位 | 必填 | 說明 |
| --- | --- | --- |
| `schemaVersion` | ✓ | 目前為 1 |
| `unitId`、`subject`、`semester`、`grade` | ✓ | 須與檔案路徑一致 |
| `order` | ✓ | 單元排序 |
| `title` / `titleZhuyin` | ✓ / 一年級必填 | 注音每字一組、空白分隔，標點用 `-` |
| `source.status` | ✓ | `verified`；`pending` = 【待確認】，正式建置排除整個單元 |
| `source.refs` | ✓ | 至少一筆查證來源 |

## 4. 共用欄位

| 欄位 | 必填 | 說明 |
| --- | --- | --- |
| `id` | ✓ | 見 §2 |
| `kind`（items）／`type`（questions） | ✓ | |
| `rev` | | 小修訂版次，預設 1 |
| `status` | | `verified`（預設，繼承單元）、`pending`、`deprecated` |
| `tags` | | 活動以 tag 篩題，例如 `words`、`sentence` |
| `note` | | 維護者備註，不顯示 |

### 4.1 文字欄位（RichText）

可為字串，或：

```json
{ "text": "我們去盪秋千。", "zhuyin": "ㄨㄛˇ ˙ㄇㄣ ㄑㄩˋ ㄉㄤˋ ㄑㄧㄡ ㄑㄧㄢ -", "speak": "我們去盪秋千" }
```

- `zhuyin` 與 `text` 逐字對齊，不標的字或標點用 `-`；驗證組數 = 字數。
- `speak`：朗讀用文字（P1）。
- **破音字注音一律人工填寫**，不由程式推導。

### 4.2 圖片（題幹或選項皆可帶）

```json
{ "image": { "asset": "zr/plant-parts.svg", "alt": "植物全株圖，標上 1 到 3 號", "hotspots": [ { "id": "h1", "label": "1", "x": 0.50, "y": 0.88 } ] } }
{ "image": { "emoji": "🌱", "alt": "幼苗" } }
```

- 圖片不是獨立題型：看圖選答案 = 單選帶圖；看圖判斷 = 是非帶圖；圖上配對 = 配對帶 hotspot。判斷邏輯不重寫。
- `asset` 只能是自繪 SVG（`content/assets/svg/`）；用 `currentColor` 或 CSS 變數上色；不含 `<script>`、事件屬性、外部連結、點陣圖。
- `alt` 必填。

## 5. 題型

| 題型 | 用途 | 優先 |
| --- | --- | --- |
| `single-choice` | 看注音選字、選對的字、語詞、測驗、看圖選答案 | P0 |
| `true-false` | 測驗 | P0 |
| `flashcard` | 認識生字、閃卡、記憶卡（自評） | P0 |
| `matching` | 看圖配對 | P1 |
| `handwriting` | 寫字、挖空寫字（自評） | P1 |
| `text-input` | 三年級造句（自評） | P1 |
| `ordering` | 一年級排句子 | P1 |
| `zhuyin` | 看字選注音 | P1 |
| `passage` | 閱讀題組 | P2 |

共用欄位：

| 欄位 | 說明 |
| --- | --- |
| `prompt` | RichText，可帶 `image` |
| `explanation` | RichText；答錯或看答案時顯示。測驗題必填 |
| `retry` | 答錯可否再試一次，預設 `true`（只適用一般題型，配對另有規則） |

結果代碼（與架構 §4.3 一致）：`first`、`second`、`wrong`、`peeked`、`self-ok`、`self-ng`。

### 5.1 單選題 `single-choice`（P0）

```json
{
  "id": "zr.115-1.kh-g3.u2.q-leaf-function",
  "type": "single-choice",
  "prompt": { "text": "植物的哪個部位最主要負責製造養分？" },
  "options": [ { "id": "a", "text": "葉" }, { "id": "b", "text": "根" }, { "id": "c", "text": "花" } ],
  "answer": "a",
  "explanation": { "text": "葉子利用陽光製造養分，再送到植物各部位。" }
}
```

- `options` 2–4 個，`id` 題內唯一；選項可帶 `image`。
- 判斷：`optionId === answer`。第 1 次答錯，該選項變灰、可再選 1 次。

### 5.2 是非題 `true-false`（P0）

```json
{
  "id": "sh.115-1.kh-g3.u1.q-family-tree-uncle",
  "type": "true-false",
  "prompt": { "text": "爸爸的哥哥，我們叫他「伯父」。", "image": { "asset": "sh/family-tree.svg", "alt": "家族樹" } },
  "answer": true,
  "explanation": { "text": "爸爸的哥哥是伯父，爸爸的弟弟是叔叔。" }
}
```

- 預設 `retry: false`（只有兩個選項，再試等於直接給答案）。

### 5.3 配對題 `matching`（P1）

```json
{
  "id": "zr.115-1.kh-g3.u2.q-plant-parts-match",
  "type": "matching",
  "prompt": { "text": "把編號和部位名稱配起來。", "image": { "asset": "zr/plant-parts.svg", "alt": "植物全株圖", "hotspots": [
    { "id": "h1", "label": "1", "x": 0.50, "y": 0.88 },
    { "id": "h2", "label": "2", "x": 0.50, "y": 0.55 },
    { "id": "h3", "label": "3", "x": 0.70, "y": 0.40 }
  ] } },
  "left":  [ { "id": "h1", "ref": "hotspot" }, { "id": "h2", "ref": "hotspot" }, { "id": "h3", "ref": "hotspot" } ],
  "right": [ { "id": "root", "text": "根" }, { "id": "stem", "text": "莖" }, { "id": "leaf", "text": "葉" } ],
  "pairs": [ ["h1", "root"], ["h2", "stem"], ["h3", "leaf"] ]
}
```

資料規則：

- `left` 2–5 項；`right` 數量 = `left`，或多 1 個干擾項。
- 每個 `left` 恰好出現在一組 `pairs`；`pairs` 兩端都必須存在。
- 左側可為文字、圖片或圖上 hotspot（`ref: "hotspot"`）。

操作與計分規則：

| 項目 | 規則 |
| --- | --- |
| 操作 | 點左邊一項（亮起）→ 點右邊一項 = 一次配對嘗試；不用拖曳 |
| 配對正確 | 該組鎖定、上色、畫連線，不能再改 |
| 配對錯誤 | 兩項輕晃後取消選取；「配錯次數」+1；該左項的錯誤次數 +1 |
| 同一左項配錯 3 次 | 系統直接顯示該組正解並鎖定（以虛線標示），避免孩子卡住。此時整題配錯次數必定 ≥ 3，已超過任何題目的容許次數，結果必為 `wrong`，因此揭露本身不另設判斷條件 |
| 部分配對 | 題目進行中只有「已鎖定的組」與「未配的組」，**不給部分分數**；全部鎖定才算完成 |
| 看答案 | 顯示所有未配的組並鎖定；結果固定為 `peeked` |
| 中途離開 | 未完成的配對題不記錄結果 |
| 一般「再試一次」 | 不適用（`retry` 欄位忽略）；配對的重試發生在每一組內 |

整題結果（全部鎖定時，只回報一次）：

| 條件（依序判斷） | 結果 |
| --- | --- |
| 按過看答案 | `peeked` |
| 整題累計配錯 0 次 | `first` |
| 整題累計配錯次數 ≤ 容許次數（`left` ≤ 3 組容許 1 次；4–5 組容許 2 次） | `second` |
| 其他 | `wrong` |

- **只看整題累計配錯次數**，不論錯誤集中在同一組或分散在不同組。例：5 組配對，同一組錯 2 次 → 累計 2 次 → `second`；兩組各錯 1 次 → 累計 2 次 → `second`；任一組錯第 3 次 → 累計 ≥ 3 → `wrong`（並揭露該組）。
- 組數少時，右側選項會隨配對鎖定而減少，某一組可能還沒錯到 3 次就只剩正確選項；這種情況不揭露，照累計次數計分。

- 與作答狀態機的關係：配對題在「作答中」狀態內自行處理多次配對，完成時呼叫一次送出，帶 `{ mistakes, peeked, revealed, wrongPairs }`；`judge` 只依 `peeked` 與 `mistakes` 回傳結果（`revealed` 只用於回饋畫面標示，不參與計分），之後一樣進入回饋與下一題。
- 進錯題本的條件與其他題型相同：`wrong` 或 `peeked`。
- `wrongPairs`（配錯的左右組合）存在結果明細中，供 P2 家長頁顯示「常配錯」，P1 不使用。

### 5.4 注音題 `zhuyin`（P1）

```json
{
  "id": "gy.115-1.kh-g1.l03.q-zhuyin-qiu",
  "type": "zhuyin",
  "prompt": { "text": "秋" },
  "answer": "ㄑㄧㄡ",
  "options": ["ㄑㄧㄡ", "ㄑㄧㄝ", "ㄐㄧㄡ"]
}
```

- 看字選注音；判斷前經注音正規化（去空白、一聲 `ˉ` 視同無標、輕聲 `˙` 統一）。
- 「看注音選字」是題幹為注音、選項為字，屬於 `single-choice`，不是本題型。

### 5.5 文字輸入題 `text-input`（P1，三年級造句）

```json
{
  "id": "gy.115-1.ny-g3.l08.q-sentence-suddenly",
  "type": "text-input",
  "tags": ["sentence"],
  "prompt": { "text": "用「忽然」造一個句子。" },
  "check": { "mustInclude": ["忽然"], "minLength": 6, "maxLength": 40 },
  "examples": ["天空忽然下起大雨，我們趕快跑進屋裡。"]
}
```

- 一律自評：送出後顯示範例句，孩子按「我寫好了／再想想」→ `self-ok`／`self-ng`。
- `check` 未通過時只提示（例如「記得用到：忽然」），不直接判錯。
- 輸入：iPad 鍵盤或 Apple Pencil 隨手寫（Scribble）。
- 自動比對答案（`grading: auto`）目前不做，等有實際需要再加。

### 5.6 寫字題 `handwriting`（P1）

```json
{
  "id": "gy.115-1.ny-g3.l12.c-7af9#write-char",
  "type": "handwriting",
  "target": "竹",
  "prompt": { "text": "＿節蟲常假裝自己是樹枝。", "zhuyin": "ㄓㄨˊ - - - - - - - - - - -", "blank": 0 }
}
```

- 上例單元編號為示意。由國語出題規則 `write-char` 產生。
- 一年級：只顯示注音與發音鈕；三年級：挖空句，空格旁標注音。
- 範字預設隱藏，「看答案」後淡淡疊在格子下。
- 一律自評（家長陪練時可由家長按）。

### 5.7 閃卡 `flashcard`（P0）

```json
{
  "id": "zr.115-1.kh-g3.u2.k-root-water",
  "type": "flashcard",
  "front": { "text": "根有什麼功用？", "image": { "emoji": "🌱", "alt": "幼苗" } },
  "back":  { "text": "吸收水分和養分，也讓植物站穩。" }
}
```

- 點一下翻面；翻面後自評「我記住了／還不熟」。
- 國語「認識生字」也用本題型呈現（由出題規則 `char-card` 產生），但只瀏覽、不自評、不計入進度。

### 5.8 排序題 `ordering`（P1，一年級排句子）

```json
{
  "id": "gy.115-1.kh-g1.l03.q-order-friends",
  "type": "ordering",
  "tags": ["sentence"],
  "prompt": { "text": "排成一句話", "zhuyin": "ㄆㄞˊ ㄔㄥˊ ㄧ ㄐㄩˋ ㄏㄨㄚˋ" },
  "tokens": [
    { "id": "t1", "text": "我和朋友", "zhuyin": "ㄨㄛˇ ㄏㄢˋ ㄆㄥˊ ˙ㄧㄡ" },
    { "id": "t2", "text": "一起", "zhuyin": "ㄧˋ ㄑㄧˇ" },
    { "id": "t3", "text": "玩秋千", "zhuyin": "ㄨㄢˊ ㄑㄧㄡ ㄑㄧㄢ" }
  ],
  "answers": [["t1", "t2", "t3"]]
}
```

- 依序點詞卡放入答案列，點答案列的詞卡可退回；全部放好才能按「檢查」。
- 屬於一般題型：檢查一次 = 一次嘗試，最多 2 次（第 1 次錯時，位置錯的詞卡退回）。
- `answers` 可列多種正確順序。

### 5.9 閱讀題組 `passage`（P2）

- 結構：`passage`（自編短文）+ `children`（子題，只能是 `single-choice`、`true-false`）。
- 子題各自有 ID、各自計分；題組本身不計分。
- 短文一律自行編寫，不改寫或照抄課文段落。
- 詳細格式到 P2 開發時再補。

## 6. 教材項目與自動出題

### 6.1 生字 `kind: "char"`

```json
{
  "id": "gy.115-1.kh-g1.l03.c-79cb",
  "kind": "char",
  "char": "秋",
  "zhuyin": "ㄑㄧㄡ",
  "words": [ { "text": "秋千", "zhuyin": "ㄑㄧㄡ ㄑㄧㄢ" }, { "text": "秋天", "zhuyin": "ㄑㄧㄡ ㄊㄧㄢ" } ],
  "sentence": { "text": "我們去盪秋千。", "blankAt": 4, "zhuyin": "ㄨㄛˇ ˙ㄇㄣ ㄑㄩˋ ㄉㄤˋ ㄑㄧㄡ ㄑㄧㄢ -" },
  "distractors": { "shape": ["秒", "和"], "sound": ["球", "揪"] },
  "speakAs": null
}
```

| 欄位 | 說明 |
| --- | --- |
| `char` / `zhuyin` | 必填；注音依該課讀音 |
| `words` | 至少 1 個 |
| `sentence` | 三年級挖空用；自行編寫，`blankAt` 從 0 起算 |
| `distractors` | 人工指定；不可含正解、不可重複；`sound` 干擾字不可與正解同音同調 |
| `speakAs` | 輕聲字等需改唸詞語時填（P1） |

### 6.2 國語出題規則（`subjects/guoyu/generate.js`）

| 規則 ID | 年級 | 產生題型 | 優先 |
| --- | --- | --- | --- |
| `char-card` | 1、3 | `flashcard`（只瀏覽） | P0 |
| `zhuyin-to-char` | 1 | `single-choice`：題幹注音，選項＝正解 + 2–3 個干擾字 | P0 |
| `cloze-pick` | 3 | `single-choice`：挖空句，選項＝正解 + 形近／同音干擾字 | P0 |
| `listen-to-char` | 1 | `single-choice`：題幹為語音 | P1 |
| `write-char` | 1、3 | `handwriting` | P1 |

- 題目 ID = 項目 ID + `#` + 規則 ID；同一輸入永遠產生同一組題目。
- 缺必要欄位（例如三年級沒有 `sentence`）時不產生該題，並列入建置報告。
- 自動產生的題目一樣要經過 Lock 檢查。

### 6.3 其他項目類型

| `kind` | 用途 | 優先 |
| --- | --- | --- |
| `card` | 自然、社會重點卡（以 `flashcard` 出題） | P0 |
| `word` | 國語語詞（`text`、`zhuyin`、`meaning`、自編 `example`） | P0 |
| `diagram` | 社會圖解 | P2 |

## 7. 驗證規則

| 規則 | 失敗時 |
| --- | --- |
| 符合 JSON Schema | 失敗 |
| ID 格式、全域唯一、與單元 ID 前綴一致 | 失敗 |
| Lock 比對（§2.3） | 失敗；提示執行 `update-lock` 或修正題庫 |
| `zhuyin` 組數 = 字數；一年級題目有注音 | 失敗 |
| 單選 `answer` 在 `options` 中 | 失敗 |
| 干擾字不含正解、不重複；聽音、看注音類干擾字不可與正解同音同調 | 失敗 |
| 配對：每個左項恰好一組、兩端存在、右項數量 = 左項或多 1 | 失敗 |
| 圖片存在、`alt` 非空、SVG 通過消毒 | 失敗 |
| 單元 `source` 齊全 | 失敗 |
| 教材文字有正楷體缺字 | 失敗 |
| `status: pending` | 正式建置排除並列入報告 |
| 測驗題缺 `explanation` | 警告 |

- validate 不修改任何檔案（包括 Lock）。

## 8. 格式版本

- `schemaVersion` 目前為 1。改格式時由 `scripts/` 提供一次性轉換工具，轉完 `content/` 下所有檔案並記錄在 CHANGELOG。
- 進度資料只依賴 questionId，不依賴題目內容格式；題庫 schema 升級不影響進度。
- 不處理 V1 題庫格式的相容；V1 教材只作參考，依本格式重新整理。

## 9. 修訂紀錄

| 版本 | 日期 | 內容 |
| --- | --- | --- |
| v0.3.1 | 2026-12-15 | 配對計分統一以整題累計配錯次數判斷；同一組錯第 3 次才揭露 |
| v0.3 | 2026-12-15 | Lock 改為只由 `update-lock` 修改；補齊配對題計分與重試規則；各題型標註優先級；造句改為一律自評；閱讀延到 P2；教材來源與著作權說明 |
| v0.2 | 2026-12-15 | 版本號更新 |
| v0.1 | 2026-12-15 | 初稿 |
