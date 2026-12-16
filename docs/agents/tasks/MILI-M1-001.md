# MILI-M1-001 M1 唯讀環境盤點與可行性確認

| 欄位 | 內容 |
| --- | --- |
| 狀態 | draft（未核可開工） |
| 軌道 | M1 |
| 功能優先級 | 不適用（基礎建設，不改產品範圍） |
| 負責人 | claude（彙整與分析）；ivor（提供只有 repo 擁有者看得到的設定）；muse、chatgpt（各自回報工具能力） |
| 審查者 | chatgpt（盤點報告）；claude 撰寫部分由 chatgpt 審查，chatgpt 自己回報的部分由 claude 交叉核對 |
| 核可人 | ivor |
| 分支 | `docs/MILI-M1-001-readonly-inventory`（開工後建立） |
| 相關文件 | [INTEGRATION_ROADMAP.md §2](../INTEGRATION_ROADMAP.md)、[SECURITY.md §6–§7](../SECURITY.md)、[ROLES.md §3](../ROLES.md) |
| 依賴 | MILI-M0-001（已完成） |
| 產出 | `docs/agents/M1_INVENTORY.md`（盤點結果與建議） |

## 目標

在不建立、不修改任何東西的前提下，確認 M1（各 Agent 用自己的身分透過 GitHub 協作）是否可行，以及要先決定什麼。

## 已知事實（2026-12-16，由 claude 以唯讀 API 查得）

| 事實 | 來源 |
| --- | --- |
| Claude 在 GitHub 的操作身分是 `ivorchen-cyber`（PR #1、#4 由此帳號開立） | `GET /user`、PR 開立者 |
| PR #2、#3 由 `ivor2662` 開立；PR #4 的三份 ChatGPT Review 由 `ivor2662` 送出 | PR、Review 紀錄 |
| Claude 在 PR #1–#4 期間的 commit 作者沿用 `ivor2662` 的名稱與 email，與實際操作帳號不同 | `git log` |
| `main` 沒有 Ruleset 規則 | `GET /repos/.../rules/branches/main` 回空清單 |
| 傳統分支保護、協作者清單、Pages 設定無法由 Claude 讀取 | API 回 403 |

## 範圍

要做（全部唯讀）：

| # | 項目 | 誰做 | 產出 |
| --- | --- | --- | --- |
| 1 | **GitHub 設定現況**：`main` 的分支保護與 Rulesets；repo 可見度；協作者；已安裝的 GitHub App；Actions 預設權限；Pages 是否啟用、來源分支 | Ivor 在設定頁查看，以文字或截圖描述（截圖不得含 Token、email 以外的個人資料）；Claude 記錄 | 現況表 |
| 2 | **各 Agent 的 GitHub 存取方式**：使用的產品與工具、透過什麼連線（連接器、MCP、`gh` CLI、Token）、用哪個帳號、能做哪些操作（讀檔、讀 PR／Review、留言、推送、開 PR）、會不會自動讀 `AGENTS.md`、秘密存在哪裡 | 每個 Agent 自行回報（Muse、ChatGPT 經 Ivor 轉達）；Claude 交叉核對 | 能力矩陣 |
| 3 | **獨立身分方案比較**：機器帳號、GitHub App、細粒度 Token 三種做法的身分隔離程度、可設定的權限、費用、管理成本、GitHub 條款限制【待確認】、對各 Agent 工具的相容性 | Claude 研究並引用 GitHub 官方文件 | 比較表與建議 |
| 4 | **同一 commit 讀取測試（設計）**：三個 Agent 各自回報 `main` 的最新 SHA 與 `AGENTS.md` 的 blob SHA，比對是否一致 | Claude 設計步驟 | 測試步驟（執行可在本任務內進行，因為只讀） |
| 5 | **PR／Review／交接流程測試（設計）**：用一個無害的測試任務走完 PR → 審查 → 交接 | Claude 設計步驟 | 測試設計（執行屬 M1 後續任務，需另行核可） |
| 6 | **M1 決策清單**：根據 1–5 列出需要 Ivor 決定的事項與建議 | Claude | 決策清單 |

不做：

- 不建立帳號、GitHub App、Token；不安裝 MCP server。
- 不開啟或修改分支保護、Rulesets、協作者、Actions、Pages 設定。
- 不變更任何 Agent 的工具設定或憑證。
- 不碰 PR #2、#3 與產品開發。
- 不開始 M2（OpenAB）或 M3。

## 驗收標準

- [ ] `M1_INVENTORY.md` 涵蓋範圍 1–6，每項標明資料來源與查詢日期。
- [ ] 能力矩陣中每個 Agent 的每一格都有「已確認／自行回報未驗證／無法確認」標記。
- [ ] 同一 commit 讀取測試有實際結果（三個 Agent 回報的 SHA 一致或差異原因）。
- [ ] 文件中沒有 Token、密碼、私人 email 以外的個人資料（沿用 ACCEPTANCE_M0 的 SM-04、SM-05 檢查）。
- [ ] 過程中沒有任何建立或變更動作（以 PR 差異只有 `docs/agents/` 證明）。
- [ ] ChatGPT 審查通過；Ivor 本人合併。

## 限制

- 遵守 AGENTS.md 與 SECURITY.md；本任務的所有查詢都是唯讀。
- 需要 Ivor 查看的設定，由 Ivor 本人操作畫面，Agent 不代為登入。
- 回報內容不得包含 Token、密碼、私鑰；Agent 回報自己的能力時，只描述「能不能做」，不貼出憑證或設定檔內容。

## 待確認

1. 【待確認】是否核可開工（`draft → ready`）。
2. 【待確認】Muse（MuseCode）由誰、以什麼方式回報能力：Ivor 轉達，或 Muse 直接在 PR 留言。
3. 【待確認】ChatGPT 的回報是否也以 PR 留言提供。
4. 【待確認】截圖是否允許放進 repo（建議：不放，只放文字摘要，因為 repo 公開）。

## 審查者提出的後續注意事項（PR #4 Review 6367678142）

- M1 要驗證各 Agent 的 GitHub 身分隔離，以及 Rulesets／分支保護的實際可用性；現有的帳號與 trailer 不能證明 Ivor 本人核可。
- M3 Orchestrator 必須以「獨立審查與必要的架構符合性檢查均通過」作為可執行的 AND 條件（本任務不處理，記錄以免遺失）。

## 交接紀錄
