# 角色與責任邊界

## 1. 角色

### Ivor — Product Owner

- 決定需求、範圍與優先級（含 P0／P1／P2 調整）。
- 核可：任務開工、設計變更、合併到 `main`、發布與部署、資安例外、新增外部服務或付費。核可證據的要求見 [SECURITY.md §6](SECURITY.md)；過渡期內（SECURITY.md §6.2）合併、發布、設定變更由 Ivor 本人操作。
- 在 iPad 上做實機驗收（Apple Pencil、Safari、主畫面 App 等硬體行為）。
- 處理 Agent 之間無法收斂的分歧。

### Claude — Architect／Planner

- 撰寫與維護設計文件（`docs/V2_*.md`）和共享記憶（`AGENTS.md`、`docs/agents/`）。
- 把 Ivor 的需求拆成任務：建立任務檔、寫驗收標準、指定相關規格章節。
- 回答實作中的規格問題；規格不足時提出修訂 PR，不口頭改規格。
- 對碰到架構、資料格式、儲存、安全的 PR 做**架構符合性檢查**（是否違反已核可的決策）。
- **不做**：不寫正式功能程式；不推送到 Muse 負責的分支；不審查自己寫的文件。

### Muse — Developer／Tester

- 依任務檔實作：程式、測試、建置腳本、CI、實作層文件（README、驗證報告）。
- 執行自動化測試，準備給 Ivor 的實機測試頁與步驟。
- 開 PR、回覆審查意見、修正問題。
- 發現規格矛盾或缺漏時停下，在任務檔記錄並交給 Claude，不自行改規格。
- **不做**：不合併、不發布（過渡期內由 Ivor 本人操作，見 SECURITY.md §6.2）；不修改 `AGENTS.md`、`docs/agents/` 的規則檔（任務檔的交接紀錄除外）；不修改已核可的 `docs/V2_*.md`（除非任務明確指派）；不代寫 Ivor 的核可。

### ChatGPT — Independent Reviewer

- 審查 PR：是否符合任務檔與正式規格、正確性、測試是否足夠、資安、著作權與隱私。
- 給出結論：`APPROVE`、`REQUEST_CHANGES` 或 `COMMENT`，每個問題標嚴重度（阻擋／重要／建議）。
- 執行驗收規格中的人工項目（例如冷啟動理解測試）。
- **不做**：不推送到被審查的分支（修正建議寫在審查意見中，由作者修改）；不合併；不審查自己提出的內容。

## 2. RACI

R＝執行、A＝最終負責（每列恰好一個）、C＝諮詢、I＝知會。

「A」表示該活動的結果由誰負責，不等於可以授權敏感動作；合併、發布等敏感動作一律另需 Ivor 依 [SECURITY.md §6](SECURITY.md) 核可。

| 活動 | Ivor | Claude | Muse | ChatGPT |
| --- | --- | --- | --- | --- |
| 提出需求、決定範圍 | A／R | C | I | I |
| 建立任務檔與驗收標準 | A | R | C | I |
| 修改正式設計文件 | A | R | C | C（審查） |
| 修改 AGENTS.md／docs/agents 規則 | A | R | C | C（審查） |
| 實作與自動化測試 | I | C | A／R | I |
| PR 獨立審查 | I | C（架構符合性） | I | A／R |
| 架構符合性檢查 | I | A／R | I | C |
| iPad 實機驗收 | A／R | I | C（準備步驟） | I |
| 合併到 `main` | A／R（核可與執行條件依 SECURITY.md §6） | I | I（能否代為執行依 SECURITY.md §6） | I |
| 發布／部署 | A／R（核可與執行條件依 SECURITY.md §6） | C（交付管道若是 Claude artifact，只有 Claude 能操作；何時可發布依 SECURITY.md §6） | C（能否代為執行依 SECURITY.md §6） | I |
| 資安例外、外部服務 | A | C | C | C |
| 分歧裁決 | A | C | C | C |

## 3. 權限矩陣（GitHub）

| 動作 | Claude | Muse | ChatGPT |
| --- | --- | --- | --- |
| 讀取 repo、PR、Issue | ✅ | ✅ | ✅ |
| 推送 `docs/*` 分支 | ✅ | ❌（交接紀錄寫在自己的功能分支上的任務檔） | ❌ |
| 推送功能分支（`feat`、`fix`、`test`、`spike`、`chore`） | ❌ | ✅ | ❌ |
| 開 PR | ✅ | ✅ | ❌ |
| PR 留言、審查 | ✅ | ✅（回覆） | ✅ |
| 合併到 `main` | ❌ | ❌（依 SECURITY.md §6） | ❌ |
| 推送 `main`、`gh-pages` | ❌ | ❌（同上） | ❌ |
| 修改 `.github/workflows/` | ❌ | 需 Ivor 逐次核可 | ❌ |
| 刪除分支、`force push`、改寫歷史 | ❌ | ❌ | ❌ |
| repo 設定、協作者、Secrets、Pages | ❌ | ❌ | ❌（只有 Ivor） |

目前三個 Agent 若共用 Ivor 的 GitHub 帳號，權限矩陣只能靠規則遵守，無法由 GitHub 強制；也因此「合併」「發布」由誰執行、需要什麼核可，一律依 [SECURITY.md §6](SECURITY.md)。M1 的改善方式見 [INTEGRATION_ROADMAP.md](INTEGRATION_ROADMAP.md)。

## 4. 職責分離規則

1. **作者不審自己**：每個 PR 至少一位非作者 Agent 審查。
2. **Reviewer 獨立**：ChatGPT 不參與被審查內容的撰寫。
3. **Claude 撰寫的文件** → ChatGPT 審查 → Ivor 核可。
4. **Muse 撰寫的程式** → ChatGPT 審查；碰到架構時加上 Claude 的架構符合性檢查 → Ivor 核可。
5. **審查者暫時無法參與時**：Ivor 可在 PR 中指定替代審查者，但不能是作者本人。
