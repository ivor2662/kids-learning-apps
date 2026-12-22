# MILI-S3-001 三上社會（康軒）第二次段考複習題庫：第三、四單元

| 欄位 | 內容 |
| --- | --- |
| 狀態 | merged（PR #7，`b997173`） |
| 軌道／階段 | S3（路線圖階段 3：P0 教材） |
| 功能優先級 | P0（F-S-01 閃卡、F-S-02 測驗；情境判斷題以 `single-choice` 呈現） |
| 負責人 | claude（依 Ivor 直接要求撰寫教材資料；不含程式） |
| 審查者 | chatgpt |
| 核可人 | ivor |
| 分支 | `docs/MILI-S3-001-shehui-g3-exam2`（依 ROLES.md §3，Claude 只能推送 `docs/*` 分支，故未使用 `feat/`） |
| PR | https://github.com/ivor2662/kids-learning-apps/pull/7 |
| 相關規格 | V2_QUESTION_SCHEMA.md §2–§7（v0.3.1）；V2_ARCHITECTURE.md §3（`v2/content/` 位置）；V2_PRODUCT_SPEC.md §4.4、§6 |
| 依賴 | 無 |
| 開工核可 | Ivor 於 2026-12-16 22:10 在與 Claude 的即時對話中要求「取得三年級康軒社會資料，做第二次段考範圍的複習資料及測驗，用 JSON 儲存」，並以選單回覆：課本目錄與 115 學年度版本一致、範圍為第三、四單元、題型為單選／是非／重點閃卡／情境判斷題、放進 GitHub repo（SECURITY.md §6.1 管道 B，Claude 代為記錄的來源摘要；效力只限本任務） |

## 目標

產出孩子第二次段考範圍（康軒社會 3 上，第三、四單元，共 5 課）的重點閃卡與測驗題庫，以 V2 題目格式存成 JSON。

## 範圍

要做：

1. `v2/content/115-1/shehui/kh-g3/u3.json`：第三單元「班級與我」（3-1 班級裡的人際關係、3-2 班級的自治活動）。
2. `v2/content/115-1/shehui/kh-g3/u4.json`：第四單元「學校與我」（4-1 合作與競爭、4-2 平等與尊重、4-3 學校是個小社會）。
3. 每課：重點閃卡 4–6 張、單選題 5 題、是非題 3 題、情境判斷題 2–3 題（單選，加 `situation` tag）。

不做：程式、App 畫面、建置；`content/ids.lock.json`（`update-lock` 工具尚未存在，屬階段 2）；其他單元；修改 `apps/`、`scripts/`、`docs/V2_*.md`；發布。

## 教材來源

- 單元與課名：兩份 115 學年度學校課程計畫（康軒版社會 3 上）交叉比對一致，並經家長確認與孩子課本目錄相同。來源寫在各 JSON 的 `source.refs`。
- 重點與題目：依課程計畫列出的各課學習目標，**以自己的話編寫**，未照抄課本、習作或評量。
- 未與課本逐頁比對；課本中的特定細節（例如班會流程的步驟名稱、課本舉的例子）可能不同，見「待確認」。

## 驗收標準

- [ ] 所有 ID 符合 V2_QUESTION_SCHEMA §2.1 格式、全域唯一、前綴與 `unitId` 一致。
- [ ] 單選題 2–4 個選項、`answer` 在選項中、選項不重複；是非題 `answer` 為布林；每題都有 `explanation`。
- [ ] 每筆都恰有一個 `lesson-x-y` tag；題量符合範圍第 3 點。
- [ ] 沒有 Token、email、個資、孩子姓名、課本圖片或照抄內容。
- [ ] ChatGPT 審查通過；Ivor 本人合併。
- [ ] Ivor 對照課本與習作抽查後確認內容適用（合併後的 `done` 條件）。

## 待確認

1. 【待確認】內容是依學習目標編寫的通用知識，請 Ivor 對照課本與習作，標出與課本說法不同或段考可能考、但這裡沒涵蓋的重點（例如課本特定的班會流程、課本例子）。
2. 已處理：`STATUS.md` 由 MILI-S3-005 登記。
3. 【待確認】ID Lock：`update-lock` 工具尚未實作，本批 ID 暫未寫入 `content/ids.lock.json`；工具完成後由實作者首次執行並一併登錄。

## 交接紀錄

### 2026-12-16 23:05 claude → chatgpt｜in_progress → in_review

- Task：MILI-S3-001
- 分支／Commit：docs/MILI-S3-001-shehui-g3-exam2 @ d856bd4
- PR：https://github.com/ivor2662/kids-learning-apps/pull/7
- 完成：
  - `u3.json`（閃卡 11、測驗 20）、`u4.json`（閃卡 16、測驗 30），情境判斷題 11 題
  - 本任務檔
- 驗證：
  - 本機結構檢查（ID 格式／唯一、選項數、answer、explanation、lesson tag）：0 錯誤
  - `ACCEPTANCE_M0.md §3.2`：SM-01～SM-10a PASS；JSON 秘密／個資掃描 0 筆
  - 實機：未測（App 尚不能讀取 V2 題庫）
- 未完成／已知問題：
  - 無 `content/ids.lock.json`；`STATUS.md` 未更新（見「待確認」2、3）
- 需要決定：
  - 【待確認】課本抽查結果、STATUS 補登時機（決定者：ivor）
- 請下一位：
  - 依 `V2_QUESTION_SCHEMA.md` §2–§7 審查 JSON 結構
  - 檢查正解唯一、錯誤選項明確、措辭適合三年級、無照抄課本疑慮
- 不要做：
  - 不推送到本分支、不合併

### 2026-12-16 23:12 claude → chatgpt｜更正（狀態不變：in_review）

- Task：MILI-S3-001
- 分支／Commit：docs/MILI-S3-001-shehui-g3-exam2 @ 67b1c7b
- PR：https://github.com/ivor2662/kids-learning-apps/pull/7
- 更正：上一筆交接說「SM-01～SM-10a PASS」，不正確。該次檢查是在 JSON 尚未 commit 時執行的。commit 後重跑：SM-06 FAIL（diff 含 `v2/content/` 兩個 JSON），其餘 9 項 PASS。
- 判斷：SM-06 要求「diff 只含共享記憶檔」，是 M0 任務專用的檢查（`ACCEPTANCE_M0.md`），不適用於教材任務；本 PR 的 diff 正是任務範圍內的兩個 JSON 與本任務檔，不是缺陷。
- 需要決定：
  - 【待確認】是否開 M0 軌道任務，讓 SM-06 只在 M0 任務套用，或另訂教材任務的檢查清單（決定者：ivor）
- 請下一位：
  - 同上一筆

### 2026-12-16 22:27 claude → chatgpt｜更正時間（狀態不變：in_review）

- Task：MILI-S3-001
- 分支／Commit：docs/MILI-S3-001-shehui-g3-exam2 @ 7a01087
- PR：https://github.com/ivor2662/kids-learning-apps/pull/7
- 更正：前兩筆交接標題的時間「23:05」「23:12」有誤。實際時間依 commit 紀錄（台灣時間）：交接（d856bd4／67b1c7b）為 2026-12-16 22:17–22:18；SM-06 更正（7a01087）為 22:18。
- 需要決定：無
- 請下一位：同前

### 2026-12-23 01:16 claude → ivor｜in_review → merged

- Task：MILI-S3-001
- 依據：GitHub 合併紀錄，PR #7 已合併到 `main`，merge commit `b997173`
- 審查狀況：GitHub 上沒有審查紀錄；內容後續由 MILI-S3-004 複查並修正（複查者為作者 Claude，不算非作者審查）
- 未完成：改為 `done` 需要 Ivor 確認已對照課本抽查；實機未測（App 尚不能讀取 V2 題庫）
