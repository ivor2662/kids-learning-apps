# MILI-S3-002 三上自然（康軒）第二次段考複習題庫：第三、四單元

| 欄位 | 內容 |
| --- | --- |
| 狀態 | in_review |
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
4. 【待確認】`STATUS.md` 未在本 PR 更新，理由同 MILI-S3-001。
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
