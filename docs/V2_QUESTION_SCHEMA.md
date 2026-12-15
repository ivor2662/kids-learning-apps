# Kids Learning Apps 2.0 — 題目資料格式（Question Schema）

| 項目 | 內容 |
| --- | --- |
| 文件狀態 | 審查中（第一輪決策已確認） |
| 版本 | v0.2（2026-12-15），`schemaVersion: 1` |
| 相關文件 | [產品規格](V2_PRODUCT_SPEC.md)、[架構](V2_ARCHITECTURE.md) |

> 本文件中的教材內容僅為格式示意。正式教材一律依教育部「教育百科・生字詞彙表」或課本查證，並寫明學年度與版本。

## 1. 資料階層

```
學期 semester.json
 └─ 單元檔 unit（一課或一單元一個 JSON）
     ├─ source         來源與查證資訊
     ├─ items[]        教材項目：生字、詞語、閃卡、圖解（由各科 generator 自動出題）
     └─ questions[]    手寫題目：測驗、閱讀、造句等
```

`content/<學期>/<科目>/<版本-年級>/<單元>.json`，例如 `content/115-1/guoyu/kh-g1/l03.json`。

## 2. ID 規則

### 2.1 格式

```
<科目>.<學期>.<版本-年級>.<單元>[.<項目或題目>][#<出題方式>]
```

| 層級 | 範例 | 說明 |
| --- | --- | --- |
| 單元 | `gy.115-1.kh-g1.l03` | 康軒一上第 3 課 |
| 生字項目 | `gy.115-1.kh-g1.l03.c-79cb` | `c-` + 字的 Unicode 碼位（「秋」= U+79CB） |
| 詞語項目 | `gy.115-1.ny-g3.l08.w-<slug>` | slug 人工命名，小寫英數與 `-` |
| 閃卡項目 | `zr.115-1.kh-g3.u2.k-root-water` | `k-` + slug |
| 手寫題目 | `zr.115-1.kh-g3.u2.q-leaf-function` | `q-` + slug |
| 自動產生題目 | `gy.115-1.kh-g1.l03.c-79cb#zhuyin-to-char` | 項目 ID + `#` + generator ID |

- 科目代碼：`gy` 國語、`zr` 自然、`sh` 社會（預留 `sx` 數學）。
- 版本代碼：`kh` 康軒、`ny` 南一、`hl` 翰林。
- 正規表示式：`^[a-z]{2}\.\d{3}-[12]\.[a-z]{2}-g[1-6]\.[a-z0-9-]+(\.[a-z]-[a-z0-9-]+)?(#[a-z0-9-]+)?$`
- ID 只用 ASCII，避免檔名、網址、命令列處理中文出錯；生字用碼位，可由工具自動產生且不會撞名。

### 2.2 穩定性規則

1. **ID 一經發布永不重用、永不改指向。** 進度、錯題本、家長統計都以 ID 為鍵。
2. 修正錯字、補解析、調整干擾選項 → ID 不變，`rev` 加 1。
3. 題意或正解改變 → 舊題標 `"status": "deprecated"`，新增一個新 ID。
4. 不可用陣列位置組成 ID（V1 的 `c1-0` 方式）。
5. `content/ids.lock.json` 記錄每個 ID 的內容指紋（正解與題幹的雜湊）。建置時：
   - 新 ID → 自動加入 lock。
   - lock 中的 ID 在題庫中消失 → **建置失敗**（必須改為 `deprecated`，不能直接刪除）。
   - 同 ID 正解指紋改變但 `rev` 沒加 → **建置失敗**。

## 3. 單元檔（unit）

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
| `unitId` | ✓ | 須與檔案路徑一致（驗證） |
| `subject`、`semester`、`grade` | ✓ | 須與路徑一致 |
| `order` | ✓ | 單元排序 |
| `title` / `titleZhuyin` | ✓ / 一年級必填 | 注音以空白分隔，每個字一組，標點用 `-` |
| `source.status` | ✓ | `verified`：已查證；`pending`：【待確認】，正式建置會排除整個單元 |
| `source.refs` | ✓ | 至少一筆查證來源 |

## 4. 共用欄位（items 與 questions）

| 欄位 | 必填 | 型別 | 說明 |
| --- | --- | --- | --- |
| `id` | ✓ | string | 見 §2 |
| `kind` / `type` | ✓ | string | items 用 `kind`、questions 用 `type` |
| `rev` | | int | 小修訂版次，預設 1 |
| `status` | | enum | `verified`（預設，繼承單元）、`pending`、`deprecated` |
| `tags` | | string[] | 例如 `words`、`sentence`、`review`；活動以 tag 篩題 |
| `grades` | | int[] | 預設為單元年級；跨年級共用時才填 |
| `difficulty` | | 1–3 | 選題參考 |
| `note` | | string | 給維護者看的備註，不顯示、不收字型 |

### 4.1 文字欄位（RichText）

題幹、選項、解析等可以是字串，或下列物件：

```json
{ "text": "我們去盪秋千。", "zhuyin": "ㄨㄛˇ ˙ㄇㄣ ㄑㄩˋ ㄉㄤˋ ㄑㄧㄡ ㄑㄧㄢ -", "speak": "我們去盪秋千", "zhuyinMode": "all" }
```

| 欄位 | 說明 |
| --- | --- |
| `text` | 顯示文字 |
| `zhuyin` | 與 `text` 逐字對齊，以空白分隔；標點或不標注音的字用 `-`；建置驗證組數 = 字數 |
| `zhuyinMode` | `all` 全部標（一年級預設）、`hint` 只標 `hint` 範圍（三年級挖空處）、`none` |
| `speak` | 語音朗讀用文字；未填時用 `text` |

**破音字的注音一律人工填寫**，不由程式推導。

### 4.2 媒體欄位（Media）— 圖片題的做法

圖片不是獨立題型，而是任何題型的題幹或選項都可以帶圖：

```json
{ "image": { "asset": "zr/plant-parts.svg", "alt": "植物全株圖，根、莖、葉、花標上 1 到 4 號", "hotspots": [ { "id": "h1", "label": "1", "x": 0.52, "y": 0.86 } ] } }
{ "image": { "emoji": "🌱", "alt": "幼苗" } }
```

| 欄位 | 說明 |
| --- | --- |
| `asset` | `content/assets/svg/` 下的相對路徑；只能是自繪 SVG |
| `emoji` | 用 emoji 代替圖片 |
| `alt` | 必填，供語音朗讀與無法顯示時替代 |
| `hotspots` | 圖上的編號點（座標為 0–1 比例），配對題與點圖題使用 |

**決策理由**：「看圖選答案」「看圖判斷對錯」「圖上配對」的判斷邏輯分別等同單選、是非、配對；把圖片做成通用欄位，就不用為每種組合重寫判斷程式。產品規格中的「圖片題」由 `prompt.image` / `options[].image` / `hotspots` 實現。

SVG 規則：用 `currentColor` 或 CSS 變數上色（深色模式自動適用）；不含 `<script>`、事件屬性、外部連結、點陣圖；建置時消毒後內嵌。

## 5. 題型（questions）

所有題型共用欄位：

```json
{
  "id": "…",
  "type": "single-choice",
  "prompt": { "text": "…" },
  "explanation": { "text": "…" },
  "retry": true
}
```

| 欄位 | 說明 |
| --- | --- |
| `prompt` | RichText，可帶 `image` |
| `explanation` | RichText；答錯或看答案時顯示。測驗題必填 |
| `retry` | 答錯是否可再試一次，預設 `true` |

### 5.1 單選題 `single-choice`

```json
{
  "id": "zr.115-1.kh-g3.u2.q-leaf-function",
  "type": "single-choice",
  "prompt": { "text": "植物的哪個部位最主要負責製造養分？" },
  "options": [
    { "id": "a", "text": "葉" },
    { "id": "b", "text": "根" },
    { "id": "c", "text": "花" }
  ],
  "answer": "a",
  "shuffle": true,
  "explanation": { "text": "葉子利用陽光製造養分，再送到植物各部位。" }
}
```

- `options` 2–4 個；`answer` 為選項 `id`；選項 `id` 在題內唯一。
- 選項可以是 RichText 或帶 `image`（看圖選字、選圖）。
- 判斷：`response.optionId === answer`。

### 5.2 是非題 `true-false`

```json
{
  "id": "sh.115-1.kh-g3.u1.q-family-tree-uncle",
  "type": "true-false",
  "prompt": { "text": "爸爸的哥哥，我們叫他「伯父」。", "image": { "asset": "sh/family-tree.svg", "alt": "家族樹" } },
  "answer": true,
  "explanation": { "text": "爸爸的哥哥是伯父，爸爸的弟弟是叔叔。" }
}
```

- 介面顯示「⭕ 對」「❌ 不對」兩顆大按鈕。

### 5.3 配對題 `matching`

```json
{
  "id": "zr.115-1.kh-g3.u2.q-plant-parts-match",
  "type": "matching",
  "prompt": { "text": "把編號和部位名稱配起來。", "image": { "asset": "zr/plant-parts.svg", "alt": "植物全株圖", "hotspots": [
    { "id": "h1", "label": "1", "x": 0.50, "y": 0.88 },
    { "id": "h2", "label": "2", "x": 0.50, "y": 0.55 },
    { "id": "h3", "label": "3", "x": 0.70, "y": 0.40 }
  ] } },
  "left": [ { "id": "h1", "ref": "hotspot" }, { "id": "h2", "ref": "hotspot" }, { "id": "h3", "ref": "hotspot" } ],
  "right": [ { "id": "root", "text": "根" }, { "id": "stem", "text": "莖" }, { "id": "leaf", "text": "葉" } ],
  "pairs": [ ["h1", "root"], ["h2", "stem"], ["h3", "leaf"] ]
}
```

- 左右各 2–5 項；操作為「點左邊再點右邊」，不用拖曳（兒童拖曳容易失誤）。
- 左側可為文字、圖片或圖上的 hotspot（`ref: "hotspot"`）。
- 判斷：每配一組即時判斷，配錯該組彈回；整題「第一次就答對」= 全程沒有配錯。
- `right` 可多於 `left`（加干擾項）。

### 5.4 注音題 `zhuyin`

```json
{
  "id": "gy.115-1.kh-g1.l03.q-zhuyin-qiu",
  "type": "zhuyin",
  "prompt": { "text": "秋" },
  "answer": "ㄑㄧㄡ",
  "mode": "choice",
  "options": ["ㄑㄧㄡ", "ㄑㄧㄝ", "ㄐㄧㄡ"]
}
```

| `mode` | 說明 | 版本 |
| --- | --- | --- |
| `choice` | 看字選注音（選項為注音字串） | V2.0 |
| `build` | 用注音符號鍵盤拼出注音（聲母、介音、韻母、聲調） | 預留，V2.x |

- 判斷前經 `zhuyin` 服務正規化：去空白、一聲 `ˉ` 視同無標、輕聲 `˙` 統一置前。
- 一年級「看注音選字」是**題幹為注音、選項為字**，屬於 `single-choice`（由 generator 產生），不是本題型。

### 5.5 文字輸入題 `text-input`

```json
{
  "id": "gy.115-1.ny-g3.l08.q-sentence-suddenly",
  "type": "text-input",
  "tags": ["sentence"],
  "prompt": { "text": "用「忽然」造一個句子。" },
  "grading": "self",
  "check": { "mustInclude": ["忽然"], "minLength": 6, "maxLength": 40 },
  "examples": ["天空忽然下起大雨，我們趕快跑進屋裡。"],
  "explanation": { "text": "「忽然」表示事情來得很快、沒想到。" }
}
```

| 欄位 | 說明 |
| --- | --- |
| `grading` | `auto`：與 `answers` 比對；`self`：孩子對照範例自評；`parent`：需家長判斷 |
| `answers` | `auto` 時必填，可接受的答案清單 |
| `normalize` | 預設：去頭尾空白、全半形統一、忽略句尾標點 |
| `check` | `self`／`parent` 時的基本檢查（未通過時提示，不直接判錯） |
| `examples` | 範例句，按「看答案」或作答後顯示 |

- 輸入方式：iPad 鍵盤或 Apple Pencil 隨手寫（Scribble）。一年級不使用本題型（改用 `ordering`）。

### 5.6 寫字題 `handwriting`

```json
{
  "id": "gy.115-1.ny-g3.l12.c-7af9#write-char",
  "type": "handwriting",
  "target": "竹",
  "prompt": { "text": "＿節蟲常假裝自己是樹枝。", "zhuyin": "ㄓㄨˊ - - - - - - - - - - -", "zhuyinMode": "hint", "blank": 0 },
  "grading": "self"
}
```

- 上例單元編號為示意。
- 範字預設隱藏，「看答案」後淡淡疊在格子下。
- 一年級：`prompt` 只有注音與發音鈕（不顯示句子）；三年級：挖空句，`blank` 為空格位置，空格旁標注音。
- 結果一律自評或家長判斷。

### 5.7 閃卡 `flashcard`

```json
{
  "id": "zr.115-1.kh-g3.u2.k-root-water",
  "type": "flashcard",
  "front": { "text": "根有什麼功用？", "image": { "emoji": "🌱", "alt": "幼苗" } },
  "back": { "text": "吸收水分和養分，也讓植物站穩。" },
  "grading": "self"
}
```

- 點一下翻面；翻面後自評「我記住了／還不熟」。

### 5.8 排序題 `ordering`（一年級造句、步驟排序）

```json
{
  "id": "gy.115-1.kh-g1.l03.q-order-friends",
  "type": "ordering",
  "tags": ["sentence"],
  "prompt": { "text": "排成一句話", "zhuyin": "ㄆㄞˊ ㄔㄥˊ ㄧ ㄐㄩˋ ㄏㄨㄚˋ" },
  "tokens": [
    { "id": "t1", "text": "我和朋友" },
    { "id": "t2", "text": "一起" },
    { "id": "t3", "text": "玩秋千" }
  ],
  "answers": [["t1", "t2", "t3"]]
}
```

- `answers` 可列多種正確順序。依序點詞卡放入答案列，點答案列的詞卡可退回。

### 5.9 閱讀題組 `passage`

```json
{
  "id": "gy.115-1.ny-g3.l09.q-reading-1",
  "type": "passage",
  "passage": { "title": "【待確認：自編短文標題】", "text": "…" },
  "children": [
    { "id": "gy.115-1.ny-g3.l09.q-reading-1-a", "type": "single-choice", "prompt": { "text": "…" }, "options": [], "answer": "a" },
    { "id": "gy.115-1.ny-g3.l09.q-reading-1-b", "type": "true-false", "prompt": { "text": "…" }, "answer": false }
  ]
}
```

- 短文為自編或用自己的話改寫，不整段照抄課文。
- 子題各自有 ID、各自計分；題組本身只是容器，不計分。
- 子題只能是 `single-choice`、`true-false`、`text-input`（`grading: auto`）。

## 6. 教材項目（items）與自動出題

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
| `char` / `zhuyin` | 必填；`zhuyin` 依該課讀音 |
| `words` | 語詞，至少 1 個 |
| `sentence` | 三年級挖空句用；`blankAt` 為挖空字在句中的位置（從 0 起算） |
| `distractors` | 干擾字，**人工指定**（避免程式隨機挑到也是正確答案的字）；驗證：不可含正解、不可重複；`sound` 干擾字不可與正解**同音同調**（否則「聽音找字」「看注音選字」會有兩個正確答案） |
| `speakAs` | 輕聲字等需改唸詞語時填，例如「的」填 `"我的"`；未填時查共用對照表 |

### 6.2 國語 generator 對照

| generator ID | 適用年級 | 產生題型 | 內容 |
| --- | --- | --- | --- |
| `char-card` | 1、3 | （瀏覽卡，不計分） | 字、注音、語詞、唸字鈕 |
| `zhuyin-to-char` | 1 | `single-choice` | 題幹＝注音；選項＝正解 + 2–3 個干擾字 |
| `listen-to-char` | 1 | `single-choice` | 題幹＝語音（`speakAs` 優先）；選項同上 |
| `char-to-zhuyin` | 1 | `zhuyin`（choice） | 需要人工指定注音干擾項時才產生 |
| `write-char` | 1、3 | `handwriting` | 一年級只給注音；三年級用 `sentence` 挖空 |
| `cloze-pick` | 3 | `single-choice` | 挖空句；選項＝正解 + 形近／同音干擾字 |

generator 產生的題目 ID = `項目 ID#generator ID`。缺必要欄位（例如三年級沒有 `sentence`）時該項目不產生該題，並在建置報告列出。

### 6.3 其他項目類型

| `kind` | 用途 | 主要欄位 |
| --- | --- | --- |
| `word` | 國語語詞 | `text`、`zhuyin`、`meaning`、`example` |
| `card` | 自然、社會重點卡（直接當閃卡出題） | `front`、`back`、`tags` |
| `diagram` | 社會圖解 | `image`、`steps[]`（逐步說明 RichText）、`quiz`（題目 ID 清單） |

## 7. 驗證規則總表

| 規則 | 失敗時 |
| --- | --- |
| 符合 JSON Schema | 建置失敗 |
| ID 格式、全域唯一、與單元 ID 前綴一致 | 建置失敗 |
| `ids.lock.json` 比對（§2.2） | 建置失敗 |
| `zhuyin` 組數 = 字數 | 建置失敗 |
| 一年級題目與介面文字都有注音 | 建置失敗 |
| 單選 `answer` 在 `options` 中；干擾字不含正解、不重複 | 建置失敗 |
| 聽音、看注音類題目的干擾字與正解同音同調 | 建置失敗 |
| 配對 `pairs` 的兩端都存在、左側每項恰好一組 | 建置失敗 |
| 圖片 `asset` 存在、`alt` 非空、SVG 通過消毒檢查 | 建置失敗 |
| 單元 `source` 欄位齊全 | 建置失敗 |
| 教材文字有正楷體缺字 | 建置失敗（需改寫或確認） |
| `status: pending` 的內容 | 正式建置排除並列入報告 |
| 測驗題缺 `explanation` | 警告 |

## 8. 格式版本演進

- `schemaVersion` 變更時，`scripts/` 提供轉換工具，一次轉完 `content/` 下所有檔案，並在 CHANGELOG 記錄。
- 新增題型：在 `content/schema/question.schema.json` 的 `oneOf` 加入新型別定義，同時在 `core/types/` 新增 logic + view 並註冊；舊題庫不受影響。
- 進度資料只依賴 questionId，不依賴題目內容格式，因此 schema 升級不影響孩子的進度。
