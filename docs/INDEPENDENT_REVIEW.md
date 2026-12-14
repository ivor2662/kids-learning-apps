獨立技術與產品審查報告

* Repository：ivor2662/kids-learning-apps
* 審查分支：docs/phase1-review
* 審查日期：2026-12-14
* 審查範圍：Architecture、Product Roadmap、Technical Debt、UX Review、Testing
* 審查方式：文件審查、GitHub 原始碼抽查、分支與 main 檔案比對
* 本次未執行程式建置、Playwright 測試或 iPad 實機測試。

⸻

1. Executive Summary

本專案目前的技術方向合理，沒有必要改成 React、Vue、雲端後端或大型前端框架。

目前最重要的風險不是程式碼重複，而是學習紀錄的長期正確性與可復原性。

建議優先處理：

1. 孩子身分與年級分離。
2. 自然、社會題目改用固定 ID。
3. 建立資料移轉測試樣本。
4. 統一學習紀錄 Schema。
5. 建立資料備份與還原。
6. 修正橫向寫字版面。
7. 擴充自動化資料完整性測試。

共用核心應採漸進式重構，不應成為所有功能開發的前置阻塞。

核心架構決策

項目	決策
HTML 發布方式	保留單檔 HTML
執行環境	保留離線使用
前端框架	暫不引入
後端服務	不新增付費後端
資料儲存	保留 localStorage
資料保護	增加備份、還原、Schema Migration
程式組織	漸進式共用模組化
教材	獨立管理版本與來源
AI	優先用於開發時教材產生與審查

⸻

2. 對 Claude 架構審查的獨立判斷

A-1：孩子身分與年級分離

判斷：完全採用，P0。

目前程式使用 g1、g3 作為孩子代號，並用這些代號決定教材及介面。

這會讓孩子升年級後，身分與學習紀錄產生錯位。

建議模型：

* Kid：代表固定的孩子身分。
* Enrollment：代表某個學期的年級。
* Curriculum：代表該年級使用的教材。

孩子身分不應因升年級而改變。

移轉時應明確建立舊代號與新 Kid ID 的對照，不應只依畫面名稱推測。

A-2：自然、社會固定題目 ID

判斷：完全採用，P0。

目前自然、社會使用陣列索引產生 ID。

例如：

* c1-3
* m1-3

教材插入或刪除題目後，ID 可能指向另一題，造成歷史紀錄錯位。

建議：

1. 每題建立永久固定 ID。
2. ID 不依賴陣列位置。
3. 舊資料移轉必須使用移轉前的教材快照。
4. 已發布的 ID 不可刪除後重新使用。
5. 建立教材 ID 驗證腳本。

國語目前以字作為 ID，仍需決定是否要區分「跨課的同一個字」與「特定課程中的字」。

A-3：資料沒有備份

判斷：完全採用，P0。

localStorage 不能視為可靠備份。

建議提供：

* 匯出 JSON。
* 複製備份文字。
* 匯入 JSON。
* 匯入前資料預覽。
* 格式與版本驗證。
* 還原前先備份現有資料。
* 還原失敗時不得破壞現有資料。

SHA-256 可以作為資料完整性檢查，但不是必要的安全認證機制。

必須優先確認 Claude App 內建瀏覽器的下載及檔案選取能力，並保留複製／貼上文字的替代方案。

A-4：Storage Schema V2

判斷：採用，但需要調整欄位規格。

建議以統一的資料結構管理：

* schemaVersion
* appId
* kidId
* semester
* updatedAt
* totals
* items
* practiceLogs
* sentences
* dailyGoals

每題至少保留：

* correctCount
* wrongCount
* peekCount
* lastPracticedAt
* wrongAt
* fixStreak
* reviewBox
* dueAt

練習紀錄必須保留時間、活動類型、題數、答對數、看答案次數及耗時。

資料保留策略不應只用「最多 365 筆」描述，應明確定義保留期間及最大筆數。

A-5：答對率統計

判斷：採用，P1。

必須區分：

1. 自動批改結果。
2. 孩子自我評量。
3. 看答案後的結果。

看過答案後答對，不應計入一般答對率。

舊資料無法還原的部分應標示為歷史混合口徑，不應偽造精確統計。

A-6：共用核心

判斷：方向採用，實作順序調整。

不建議先花 3–5 人日完成全部模組抽離，再開始處理資料保護。

建議拆成：

第一階段：

* Storage
* Identity
* Migration
* Item ID

第二階段：

* Theme
* Parent Gate
* Speech
* Zhuyin

第三階段：

* Quiz
* Flashcard
* Result
* Handwriting Canvas

第四階段：

* 教材 JSON 化
* Build Pipeline

每次搬移都必須維持既有行為，不應一次重寫整個 App。

如果採用純 JavaScript 串接，應明確規範各模組的作用域及依賴，不要讓全域物件 KZ 逐漸變成另一個大型耦合點。

A-7：Build Pipeline

判斷：採用，P1。

建議加入：

* 教材 Schema 驗證。
* 固定 ID 唯一性驗證。
* 教材來源與版本檢查。
* 必要字型缺字檢查。
* BUILD_INFO。
* Build commit。
* 教材版本。
* 單檔大小警告。

缺字檢查應提供明確允許清單，避免把預期由系統字型顯示的符號誤判為建置失敗。

A-8：自動化測試

判斷：完全採用，P0/P1。

應新增：

* Migration Test。
* Storage Persistence Test。
* Backup / Restore Test。
* Kid Data Isolation Test。
* Item ID Stability Test。
* Correct / Wrong / Peek Rule Test。
* Full Round Test。
* Reset Scope Test。

目前約 40% 的測試涵蓋率屬文件中的估算，尚無正式覆蓋率報告支持，應以測試案例清單及實際結果作為衡量依據。

⸻

3. 需要修正的技術假設

3.1 Artifact 是否屬於不同 Origin

Claude 文件將三個 Artifact 頁面視為不同網域。

但 README 中的網址都是：

https://claude.ai/artifact/...

不同路徑不等於不同 Origin。

localStorage 依 Origin 隔離，不是依 URL path 隔離。

如果 Artifact 使用 sandbox iframe、獨立 origin 或其他儲存隔離機制，結果才可能不同。

因此必須在實際環境驗證：

* Claude App 內開啟。
* iPad Safari 開啟。
* 不同 Artifact 互相讀取 localStorage。
* 關閉後重新開啟是否保留資料。

在測試完成之前，不應以「不同網域」作為跨科儀表板架構的既定前提。

3.2 Safari 7 天資料清除

文件對 ITP 7 天規則的描述過於簡化。

不應將它描述成所有網站資料只要七天沒開啟就必然刪除。

應以實際 iPadOS 版本、瀏覽器環境與儲存情境驗證。

無論如何，備份還原仍然是必要功能。

3.3 Claude App 與 Safari 測試環境不一致

實際使用環境描述為 Claude App 內建瀏覽器，但 TESTING.md 的標題與步驟以 Safari 為主。

必須建立兩種環境的測試矩陣：

測試項目	Safari	Claude App
localStorage	必測	必測
資料持久化	必測	必測
檔案下載	必測	必測
檔案匯入	必測	必測
alert / confirm	必測	必測
Speech Synthesis	必測	必測
Apple Pencil	必測	必測
橫向版面	必測	必測

⸻

4. 產品 Roadmap 獨立判斷

P0：必須完成

功能	判斷	建議
備份／還原	必須	第一個對使用者交付的功能
個人學習紀錄	必須	先建立 log
錯題本	必須	依固定 ID 管理
每日目標	採用	先用題數，不急著增加獎勵星星

每日目標建議先以有效作答題數為主。

看答案、未完成的回合及重複操作，不應增加目標進度。

每日目標的統計範圍應清楚標示是單一 App 還是跨科目。

P1：第二階段

功能	判斷	建議
間隔複習	採用	Leitner 五盒法
熟練度分析	採用	以可靠的作答資料計算
弱點分析	採用	先做規則式分析
徽章	延後	避免過度強化外在獎勵
家長儀表板	採用	先做各 App 個別儀表板

P2：AI 功能

優先採用開發階段 AI：

1. 產生練習題。
2. 產生錯題解說。
3. 產生額外例句。
4. 產生弱點分析文字。

所有內容經人工審核後寫入教材。

執行階段即時 AI 評估需要網路、隱私及正式 API 能力，不應列為目前的必要功能。

⸻

5. UI / UX 獨立判斷

問題	優先級	建議
橫向寫字按鈕超出畫面	P0	左右兩欄布局
觸控筆模式手動開啟	P1	改善提示與預設操作
觸控範圍偏小	P1	以 iPad 實際觸控測試確認
首頁缺少今日學習入口	P1	等資料功能完成後調整
一年級注音橫排	P1	沿用直排注音元件
淺色模式輔助文字對比	P2	調整 muted 顏色
家長專區時間軸	P1	依學習 log 實作

目前 UX 截圖檔案已確認存在，但本次未能直接讀取圖片內容，因此這部分主要依據 UX 文件、尺寸數據及原始碼 CSS 抽查，尚不能視為完整的視覺檢查報告。

⸻

6. 建議的 Phase 2 開發順序

Phase 2-1：資料安全與資料模型

1. 建立舊資料 Fixture。
2. 建立 Migration Test。
3. 建立 Kid ID。
4. 建立 Enrollment。
5. 建立固定 Item ID。
6. 建立 Storage Schema V2。
7. 完成舊資料移轉。
8. 驗證移轉前後數據一致。

驗收： 舊資料不遺失、不錯位，Migration 可以重複執行而不重複累加。

Phase 2-2：備份與還原

1. JSON Export。
2. JSON Import。
3. 匯入格式驗證。
4. 匯入前預覽。
5. 還原前備份。
6. 複製／貼上備份文字。
7. 實際 iPad 測試。

驗收： 備份、清除、還原後，所有學習紀錄完全一致。

Phase 2-3：必要共用核心

先抽離 Storage、Identity、Migration。

其他 UI 元件逐步抽離，不要求一次完成。

驗收： 各 App 的功能及操作行為與原版本一致。

Phase 2-4：P0 產品功能

建議順序：

1. 個人學習紀錄。
2. 錯題本。
3. 每日學習目標。

驗收： 每題紀錄、每日統計、錯題狀態皆可正確追蹤。

Phase 2-5：P1 功能

1. Leitner 間隔複習。
2. 熟練度分析。
3. 各 App 家長儀表板。
4. 弱點分析。
5. 徽章。

⸻

7. 最終決策

本專案不需要大規模重寫。

應採用：

資料模型先穩定 → 備份還原 → 最小必要重構 → P0 功能 → P1 功能 → AI 輔助功能。

所有開發必須遵守：

* 保留離線使用。
* 保留單檔 HTML 發布。
* 不新增付費後端。
* 不遺失既有學習紀錄。
* 不破壞既有教材與答題功能。
* 不任意修改教材內容。
* 所有教材保留來源及版本。
* 每一階段均有自動化驗收。

本次審查沒有批准任何原始碼重寫或教材修改。後續應先完成 Phase 2-1 的設計與測試規格，再開始實作。
