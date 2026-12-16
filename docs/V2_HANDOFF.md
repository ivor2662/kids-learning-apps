# 米粒學堂 V2 開發交接｜2026-12-16

本版取代 1913a0c 的平台與分工約定。舊測試頁因裝置相容性提示停止使用，不再發布或收集舊頁結果。

- Ivor 負責需求、實機驗收、合併與發布授權。Codex 負責程式、測試、文件與 GitHub。審查直接看 PR。
- 階段 0 基準為 d31ca10。階段 1 在 v2-spike 驗證獨立 PWA，階段 2 獲准並行開發，分支 v2-core。保留 V1 apps/ 與 scripts/，不移轉進度。
- 先讀 [架構 D3](V2_ARCHITECTURE.md)、[路線圖](V2_ROADMAP.md)、[驗證報告](V2_SPIKE_REPORT.md) 及 [建置方式](../v2/spike/README.md)。題型與 UI 沿用 V2_QUESTION_SCHEMA、V2_UI_FLOW。只允許 npm run update-lock 寫入 ids.lock.json。
- 部署採用 GitHub Pages 獨立子目錄。僅發布審查過的靜態資源，禁止公開教材原件、個資、測試結果及備份。先確認同站是否已有 V1，再決定部署內容，避免覆蓋。每次發布和合併分別取得授權。
