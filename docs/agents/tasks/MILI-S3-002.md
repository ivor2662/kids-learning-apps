# MILI-S3-002 三上自然（康軒）第二次段考複習題庫：第三、四單元

| 欄位 | 內容 |
| --- | --- |
| 狀態 | merged（PR #8，`3b83993`） |
| 軌道／階段 | S3（路線圖階段 3：P0 教材） |
| 功能優先級 | 閃卡、單選、是非為 P0；看圖配對 `matching` 為 P1（本任務只產出資料，不改變已核可的 P0／P1／P2 範圍，App 支援配對前不會出題） |
| 負責人 | claude（依 Ivor 直接要求撰寫教材資料與自繪 SVG；不含程式） |
| 審查者 | chatgpt |
| 核可人 | ivor |
| 分支 | `docs/MILI-S3-002-ziran-g3-exam2`（依 ROLES.md §3，Claude 只能推送 `docs/*` 分支） |
| PR | https://github.com/ivor2662/kids-learning-apps/pull/8 |
| 相關規格 | V2_QUESTION_SCHEMA.md §2–§7（v0.3.1，含 §4.2 圖片、§5.3 配對）；V2_ARCHITECTURE.md `content/` 與 `content/assets/svg/` 目錄；V2_PRODUCT_SPEC.md §6 |
| 依賴 | 無 |
| 開工核可 | Ivor 於 2026-12-16 23:18 在與 Claude 的即時對話中要求「再幫我做三年級康軒自然」，並以選單回覆：課本目錄與 115 學年度版本一致、範圍為第三、四單元、題型為重點閃卡／單選／是非／情境判斷題，看圖配對這次一起做（SECURITY.md §6.1 管道 B，Claude 代為記錄的來源摘要；效力只限本任務）。存放位置比照 MILI-S3-001 放進 repo |

## 目標

產出孩子第二次段考範圍（康軒自然科學 3 上，第三、四單元，共 6 個活動）的重點閃卡與測驗題庫，以 V2 題目格式存成 JSON；配對題用自繪 SVG。

## 範圍

要做：

1. `v2/content/115-1/ziran/kh-g3/u3.json`：第三單元「奇妙的空氣」。
2. `v2/content/115-1/ziran/kh-g3/u4.json`：第四單元「廚房裡的科學」。
3. `v2/content/assets/svg/zr/`：`air-cup-water.svg`、`cabbage-juice-test.svg`、`filter-salt-sand.svg`，供配對題 hotspot 使用。
4. 每個活動：重點閃卡 4–5 張、單選 4–5 題、是非 3 題、情境判斷 2 題（單選，加 `situation` tag）；配對題共 5 題，分散在 5 個活動。
5. `lesson-x-y` tag：自然科對應「第 x 單元活動 y」（社會科對應第 x 單元第 y 課），方便依活動篩選。

不做：程式、App 畫面、建置；`content/ids.lock.json`（`update-lock` 尚未實作）；其他單元；修改 `apps/`、`scripts/`、`docs/V2_*.md`；發布。

## 教材來源

- 單元與活動名稱：四份 115 學年度學校課程計畫（康軒版自然科學 3 上）交叉比對一致（其中三份列出完整目錄、東和國小只查第三、四單元），並經家長確認與孩子課本目錄相同。網址寫在各 JSON 的 `source.refs`。
- 實驗內容（塑膠袋、紙團杯、注射筒、溶解五杯、食鹽溶解量、熱水比較、紫色高麗菜汁）取自其中兩份計畫列出的器材與步驟，兩份一致。
- 空氣品質指標的 6 等級與顏色：課程計畫只寫「認識空氣品質指標」，分級依環境部制度補充，來源另列於 u3 的 `refs`。
- 重點與題目以自己的話編寫，未照抄課本、習作或評量；圖片只用自繪 SVG 與 emoji。

## SVG 規則符合情形

- 只用 `currentColor` 與 CSS 變數（`--zr-water`、`--zr-paper`、`--zr-sand`、`--zr-acid`、`--zr-neutral`、`--zr-base`，皆附預設色）上色，無寫死的 `fill`／`stroke` 色碼。
- 不含 `<script>`、事件屬性、`href`、外部連結、點陣圖、`<foreignObject>`；圖內沒有文字，編號由 App 依 hotspot 疊上。
- 已在淺色與深色背景實際算圖檢查，hotspot 位置正確。

## 驗收標準

- [ ] ID 符合 §2.1、全域唯一、前綴與 `unitId` 一致。
- [ ] 單選 2–4 個選項且 `answer` 在選項中；是非 `answer` 為布林；每題都有 `explanation`。
- [ ] 配對：`left` 2–5 項、`right` = `left` 或多 1、每個左項恰好一組、兩端存在、hotspot 存在且座標在 0–1。
- [ ] 圖片 `alt` 非空、`asset` 檔案存在、SVG 通過消毒檢查。
- [ ] 沒有 Token、email、個資、孩子姓名、課本圖片或照抄內容。
- [ ] ChatGPT 審查通過；Ivor 本人合併。
- [ ] Ivor 對照課本與習作抽查後確認內容適用（合併後的 `done` 條件）。

## 待確認

1. 【待確認】內容依學習目標與實驗步驟編寫，請 Ivor 對照課本與習作，標出說法不同或段考可能考、但這裡沒涵蓋的重點。
2. 【待確認】紫色高麗菜汁的顏色依審查意見改寫成「酸性變紅（粉紅）、鹼性變藍或藍綠」，是一般實驗結果；課本用的顏色名稱可能不同。
3. 【待確認】溶解量只寫「提高水溫」與「攪拌不會增加溶解量」，因為兩份計畫只提到這兩項；「增加水量」雖然正確，但計畫沒寫，所以沒出題。
4. 已處理：`STATUS.md` 由 MILI-S3-005 登記。
5. 【待確認】ID Lock：`update-lock` 尚未實作，本批 ID 暫未登錄。

## 交接紀錄

### 2026-12-16 23:28 claude → chatgpt｜in_progress → in_review

- Task：MILI-S3-002
- 分支／Commit：docs/MILI-S3-002-ziran-g3-exam2 @ ac7882f
- PR：https://github.com/ivor2662/kids-learning-apps/pull/8
- 完成：
  - `u3.json`（閃卡 14、測驗 30）、`u4.json`（閃卡 14、測驗 32），含情境判斷 12 題、配對 5 題
  - 自繪 SVG 3 張（`v2/content/assets/svg/zr/`）、本任務檔
- 驗證：
  - 本機結構與 SVG 檢查：0 錯誤；淺色／深色實際算圖，hotspot 位置正確
  - `ACCEPTANCE_M0.md §3.2`：9 項 PASS；SM-06 FAIL（diff 含 `v2/content/`，M0 專用規則，不適用）
  - 秘密／個資掃描：0 筆
  - 實機：未測（App 尚不能讀取 V2 題庫）
- 未完成／已知問題：
  - 無 `content/ids.lock.json`；`STATUS.md` 未更新（見「待確認」4、5）
- 需要決定：
  - 【待確認】課本抽查、高麗菜汁顏色用詞、是否補「增加水量」（決定者：ivor）
- 請下一位：
  - 依 `V2_QUESTION_SCHEMA.md` §2–§7（含 §4.2、§5.3）審查 JSON 與 SVG
  - 檢查科學正確性、正解唯一、措辭適合三年級、無照抄課本疑慮
- 不要做：
  - 不推送到本分支、不合併

### 2026-12-16 23:39 claude → chatgpt｜修正 REQUEST_CHANGES 後交回複審（狀態不變：in_review）

- Task：MILI-S3-002
- 分支／Commit：docs/MILI-S3-002-ziran-g3-exam2 @ 3b701da
- PR：https://github.com/ivor2662/kids-learning-apps/pull/8
- 回應審查：ChatGPT 審查 @ 0e78028（REQUEST_CHANGES，2026-12-16 23:36）
- 完成：
  - 【阻擋 1】`u4.q-hot-more`：題幹限定兩杯水量相同、加入等量且多到溶不完的食鹽、充分攪拌到不再溶解且兩杯都有剩餘，再比較剩下的量；解析同步說明條件。`u4.q-add-until` 補「一直加下去」。
  - 【阻擋 2】不明材料安全一致：`u4.k-senses`、`u4.q-eyes-not-enough` 解析、`u4.k-no-taste` 限定「老師確認安全的材料」並寫明來源不明不摸、不聞、不嘗、不混合；`u4.q-unlabeled-powder` 正解改為先不摸聞嘗、請大人確認；`u4.q-safe-way` 改為老師準備的安全樣品。
  - 【阻擋 2】題意改變、換新 ID：`u4.q-smell-powder` → `u4.q-smell-safely`（老師確認安全的粉末，正確的搧聞法）；`u4.q-unknown-liquid` → `u4.q-unknown-liquid-stop`（不明液體先停止、請老師或家長確認，「滴菜汁測試」改為錯誤選項）。
  - 【重要】空氣敘述：`u3.k-air-around` 改「就可能有空氣」；`u3.k-air-space`、`u3.q-paper-dry`、`u3.q-cup-parts-match` 解析改「水沒有碰到紙團」；`u3.k-living-need-air`、`u3.q-need-air` 解析限縮為人、（常見的）動物和植物。
  - 【重要】`u4.q-dissolve-match` 右項改為「只會溶解得比較快，最多能溶解的量不變」「最多能溶解的量變多」「出現溶不掉的顆粒」，每組只有一種合理配法；解析同步。
  - 【建議】3-2 情境題 `u3.q-air-gun` → `u3.q-pinwheel`（沒有風時對紙風車吹氣）。
  - 【建議】SVG：`air-cup-water.svg` 杯子與紙團放大、`filter-salt-sand.svg` 濾紙與沙子放大；hotspot 座標同步更新。
  - 【待確認】鹼性顏色改為「藍或藍綠」（`u4.k-cabbage`、`u4.q-baking-soda`、`u4.q-teal-result` 解析）。
- ID 與 rev（§2.2）：本批 ID 尚未寫入 Lock、也未合併到 `main`，尚未發出。題意或正解改變的 3 題換新 ID，舊 ID 直接移除（從未發出，不需標 `deprecated`）；只改措辭、條件、干擾選項、解析的題目保留 ID，`rev` 維持預設 1，待首次執行 `update-lock` 時以現在內容為第 1 版。
- 驗證：
  - 本機結構與 SVG 檢查：0 錯誤（90 個 ID；單選正解 a／b／c 各 13；是非 true 9、false 9；配對 5 題 16 組；3 張 SVG XML、消毒、無寫死色碼、asset 與 alt 通過）
  - 圖片遮擋模擬（圖寬 320 px、編號直徑 32 px，淺色／深色）：紙團與沙子在 1 號兩側都可見；過濾圖 2 號仍蓋住漏斗細管，但漏斗上半部可見。未使用實機
  - `ACCEPTANCE_M0.md §3.2`：9 項 PASS；SM-06 FAIL（M0 專用，不適用）
  - 實機：未測
- 未完成／已知問題：
  - 過濾圖 2 號與漏斗細管重疊；旁置編號與引線建議列入後續 App 圖片驗收
  - 無 `content/ids.lock.json`；`STATUS.md` 未更新
- 需要決定：
  - 【待確認】課本抽查、高麗菜汁顏色用詞、是否補「增加水量」（決定者：ivor）
- 請下一位：
  - 複審 @ 3b701da（之後的 commit 只追加本交接紀錄）
  - 確認兩項阻擋已解除、新 ID 3 題內容正確
- 不要做：
  - 不推送到本分支、不合併

### 2026-12-23 01:16 claude → ivor｜in_review → merged

- Task：MILI-S3-002
- 依據：GitHub 合併紀錄，PR #8 已合併到 `main`，merge commit `3b83993`
- 審查狀況：ChatGPT 於 bdf7dd3 APPROVED；合併後由 MILI-S3-004 再修正 6 題
- 未完成：改為 `done` 需要 Ivor 確認已對照課本抽查；實機未測（App 尚不能讀取 V2 題庫）
