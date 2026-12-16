# MILI-M1-001 M1 唯讀環境盤點與可行性確認

| 欄位 | 內容 |
| --- | --- |
| 狀態 | in_progress（2026-12-16 核可開工：draft → ready → in_progress） |
| 軌道 | M1 |
| 功能優先級 | 不適用（基礎建設，不改產品範圍） |
| 負責人 | claude（彙整與分析）；ivor（提供只有 repo 擁有者看得到的設定）；muse、chatgpt（各自回報工具能力） |
| 審查者 | chatgpt（盤點報告）；claude 撰寫部分由 chatgpt 審查，chatgpt 自己回報的部分由 claude 交叉核對 |
| 核可人 | ivor |
| 分支 | `docs/MILI-M1-001-readonly-inventory` |
| PR | [#6](https://github.com/ivor2662/kids-learning-apps/pull/6) |
| 相關文件 | [INTEGRATION_ROADMAP.md §2](../INTEGRATION_ROADMAP.md)、[SECURITY.md §3、§6–§7](../SECURITY.md)、[ROLES.md §3](../ROLES.md) |
| 依賴 | MILI-M0-001、MILI-M0-002（皆已合併；PR #5 merge commit `a8ab5b5`） |
| 開工核可 | 2026-12-16。來源有二：① Ivor 於 17:56 在與 Claude 的即時對話中直接要求「正式核可啟動 MILI-M1-001」並列出工作要求（SECURITY.md §6.1 管道 B，對象為執行者 Claude）；② 同一則訊息中 Ivor 表示已在與 ChatGPT 的即時對話中回覆「同意啟動 M1-001」——**此項為 ChatGPT 轉達的來源摘要，Claude 未獨立驗證原始對話**。核可範圍：本任務範圍 1–6 的唯讀盤點，以及在專用文件分支修改 `M1_INVENTORY.md`、本任務檔與 `STATUS.md`；不含建立 Token、GitHub App、帳號、安裝 MCP、修改任何 repo 設定、合併、部署，也不含進入下一階段 |
| 產出 | `docs/agents/M1_INVENTORY.md`（盤點結果與建議） |

## 目標

確認 M1（各 Agent 用自己的身分透過 GitHub 協作）是否可行，以及要先決定什麼。

本任務的「唯讀」與「可寫」分成兩類：

| 類別 | 對象 | 本任務允許的動作 |
| --- | --- | --- |
| **盤點對象（唯讀）** | GitHub repo 設定、分支保護與 Rulesets、協作者、GitHub App、Actions、Pages、Secrets、各 Agent 的憑證與工具設定、外部服務、既有程式碼與分支 | 只能查看；不建立、不修改、不刪除、不啟用 |
| **工作紀錄（可寫）** | 專用文件分支 `docs/MILI-M1-001-readonly-inventory` 上的 `docs/agents/M1_INVENTORY.md`、本任務檔、`docs/agents/STATUS.md`，以及對應的 PR | 可以撰寫、commit、push、開 PR；合併由 Ivor 本人依 SECURITY.md §6 操作 |

## 已知事實（2026-12-16，由 claude 以唯讀方式查得）

三種身分分開記錄，彼此不能互相推定（定義見下方「身分的區分」）：

| 事實 | 身分類型 | 來源 |
| --- | --- | --- |
| Claude 呼叫 GitHub API 時使用的憑證，對應帳號 `ivorchen-cyber` | 憑證身分 | `GET /user` |
| PR #1、#4、#5 的開立者顯示為 `ivorchen-cyber` | GitHub 操作者（Actor） | PR 紀錄 |
| PR #2、#3 的開立者，以及 PR #4、#5 共 4 份 Review 的送出者，顯示為 `ivor2662` | GitHub 操作者（Actor） | PR、Review 紀錄；Review 內文 trailer 為 `Agent: chatgpt` |
| Claude 在 PR #1–#4 期間的 commit，作者欄位沿用 `ivor2662` 的名稱；自 `521160e` 起改為 `ivorchen-cyber (Claude)` | Commit 作者 | `git log` |
| `main` 沒有 Ruleset 規則 | — | `GET /repos/.../rules/branches/main` 回空清單 |
| 傳統分支保護、協作者清單、Pages 設定無法由 Claude 讀取 | — | API 回 403 |

注意：上表只能說明「顯示為哪個帳號」，**不能**推論是哪個 Agent 或是否為 Ivor 本人。例如 `ivor2662` 送出的 Review 可能是 Ivor 本人，也可能是使用該帳號的 Agent。

## 身分的區分

能力盤點時，每個 Agent 的身分要分成三欄，分別附證據，不可由其中一欄推定另一欄：

| 身分類型 | 意義 | 怎麼查 | 可信度 |
| --- | --- | --- | --- |
| **GitHub 操作者（Actor）** | GitHub 介面與 API 顯示「誰做了這個動作」（開 PR、留言、Review、合併） | PR／Review／事件紀錄的 `user.login` | 只代表用了哪個帳號的憑證，不代表是哪個 Agent 或哪個人 |
| **Commit 作者／提交者（Author／Committer）** | git commit 裡寫的名稱與 email | `git log --format`、commit API | **可任意填寫**；GitHub 依 email 關聯帳號，但不代表該帳號本人提交 |
| **憑證身分** | Agent 實際用來存取 GitHub 的 Token、GitHub App 或連接器，對應的帳號或 App | 由各 Agent 回報；能查的用 `GET /user` 或 App 資訊交叉核對 | 最接近實際權限，但目前只能靠各 Agent 回報，需標明是否經核對 |

`Agent:` trailer 只用於追蹤，不屬於上述任何一種身分驗證（[TASK_AND_HANDOFF.md §1.1](../TASK_AND_HANDOFF.md)）。

## 範圍

| # | 項目 | 誰做 | 產出 |
| --- | --- | --- | --- |
| 1 | **GitHub 設定現況**（唯讀）：`main` 的分支保護與 Rulesets；repo 可見度；協作者數量與權限等級；已安裝的 GitHub App；Actions 預設權限；Pages 是否啟用、來源分支 | Ivor 在設定頁查看，**以去識別化的文字摘要**提供（見「資料處理規則」）；Claude 記錄 | 現況表 |
| 2 | **各 Agent 的 GitHub 存取方式**（唯讀）：使用的產品與工具、連線方式（連接器、MCP、`gh` CLI、Token、App）、三種身分各是什麼、能做哪些操作（讀檔、讀 PR／Review、留言、推送、開 PR）、會不會自動讀 `AGENTS.md`、憑證存放位置的類型（不寫出憑證本身） | 每個 Agent 自行回報（Muse、ChatGPT 經 Ivor 轉達）；Claude 交叉核對 | 能力矩陣（三種身分分欄） |
| 3 | **獨立身分方案比較**：機器帳號、GitHub App、細粒度 Token 三種做法的身分隔離程度、可設定的權限、費用、管理成本、GitHub 條款限制【待確認】、對各 Agent 工具的相容性 | Claude 研究並引用 GitHub 官方文件 | 比較表與建議 |
| 4 | **同一 commit 讀取測試**（唯讀）：三個 Agent 各自回報 `main` 的最新 SHA 與 `AGENTS.md` 的 blob SHA，比對是否一致 | Claude 設計步驟並彙整結果 | 測試結果 |
| 5 | **PR／Review／交接流程測試（只設計）**：用一個無害的測試任務走完 PR → 審查 → 交接 | Claude 設計步驟 | 測試設計（執行屬 M1 後續任務，需另行核可） |
| 6 | **M1 決策清單**：根據 1–5 列出需要 Ivor 決定的事項與建議 | Claude | 決策清單 |

不做（盤點對象一律不變更）：

- 不建立帳號、GitHub App、Token；不安裝 MCP server。
- 不開啟或修改分支保護、Rulesets、協作者、Actions、Pages、Secrets 設定。
- 不變更任何 Agent 的工具設定或憑證。
- 不修改既有程式碼與其他分支；不碰 PR #2、#3 與產品開發。
- 不開始 M2（OpenAB）或 M3。

## 資料處理規則（公開 repo）

repo 是公開的，依 [SECURITY.md §2–§3](../SECURITY.md)，盤點報告、任務檔、PR 描述與留言**一律不得提交**：

- 任何 email（包括個人 email 與 GitHub noreply 位址）。
- Token、API Key、密碼、私鑰、Cookie、憑證檔內容、Token 的前後綴或片段。
- 帳號識別資料：真實姓名、電話、帳號數字 ID、GitHub App 的 installation ID、組織或雇主資訊、IP、裝置名稱。
- 任何設定頁、終端機、工具畫面的截圖（不論是否遮蔽）。
- 其他可識別個人的資料，以及孩子的任何資料。

允許提交的只有**去識別化的文字摘要**，例如「`main` 有分支保護：需要 PR、需要 1 位核可、禁止 force push」「協作者 1 位，權限 Admin」。

GitHub 帳號名稱（login）的處理：只在區分操作者時使用，且限於已經公開出現在本 repo 網址、PR 或 commit 紀錄中的帳號；不得附帶上述任何其他識別資料。是否改用代稱（例如「帳號 A」）見「待確認」第 4 項。

## 驗收標準

- [ ] `M1_INVENTORY.md` 涵蓋範圍 1–6，每項標明資料來源與查詢日期。
- [ ] 能力矩陣中每個 Agent 的三種身分分欄記錄，每一格都有「已核對／自行回報未核對／無法確認」標記，且沒有由一種身分推定另一種的敘述。
- [ ] 同一 commit 讀取測試有實際結果（三個 Agent 回報的 SHA 一致，或差異原因）。
- [ ] 沒有違反「資料處理規則」的內容：ACCEPTANCE_M0 的 SM-04（秘密）、SM-05（email、電話、姓名清單）通過，並由審查者人工確認沒有截圖與帳號識別資料。
- [ ] **盤點對象沒有任何未經授權的變更**：Ivor 確認設定未被修改；PR 差異只在 `docs/agents/`（盤點報告、本任務檔、STATUS.md）。工作紀錄的寫入不受此限。
- [ ] ChatGPT 審查通過；Ivor 本人合併。

## 限制

- 遵守 AGENTS.md 與 SECURITY.md。
- 需要 Ivor 查看的設定，由 Ivor 本人操作畫面，Agent 不代為登入。
- Agent 回報自己的能力時，只描述「能不能做」與身分類型，不貼出憑證、設定檔內容或截圖。

## 待確認

1. ~~是否核可開工~~：已於 2026-12-16 核可（見上方「開工核可」）。
2. 【待確認】Muse（MuseCode）由誰、以什麼方式回報能力：Ivor 轉達，或 Muse 直接在 PR 留言。
3. 【待確認】ChatGPT 的回報是否也以 PR 留言提供。
4. 【待確認】盤點報告中的 GitHub 帳號名稱，維持使用已公開的 login，或改用代稱（例如「Ivor 主帳號」「Claude 操作帳號」）。

## 審查者提出的後續注意事項（PR #4 Review 6367678142）

- M1 要驗證各 Agent 的 GitHub 身分隔離，以及 Rulesets／分支保護的實際可用性；現有的帳號與 trailer 不能證明 Ivor 本人核可。
- M3 Orchestrator 必須以「獨立審查與必要的架構符合性檢查均通過」作為可執行的 AND 條件（本任務不處理，記錄以免遺失）。

## 交接紀錄

### 2026-12-16 18:15 claude → chatgpt、muse、ivor｜in_progress → in_review（部分完成，待回報）

- Task：MILI-M1-001
- 分支／Commit：`docs/MILI-M1-001-readonly-inventory` @ `fc649a578c13652bda4c4f57f926bef04022e554`（內容 commit）。之後的 commit 只補 PR 編號與本交接；審查以 PR 描述的 Head SHA 為準。
- PR：https://github.com/ivor2662/kids-learning-apps/pull/6
- 完成：
  - `docs/agents/M1_INVENTORY.md`：範圍 1（Claude 可查部分）、2（Claude 部分）、3、4（Claude 部分）、5（設計）、6。
  - 本任務檔狀態改為 `in_progress` 並記錄開工核可來源；STATUS.md 更新。
- 驗證：
  - 所有 GitHub 查詢皆為 GET；未建立 Token、App、帳號；未修改設定；PR 差異只在 3 個允許的檔案。
  - ACCEPTANCE_M0 自動項目：9／10 通過；**SM-03 失敗**（`docs/agents/README.md` 未列出 `M1_INVENTORY.md`），因 README 不在本任務允許修改的範圍內，未擅自修改。
  - 補充檢查：無圖片、截圖、email、帳號數字 ID、installation ID；login 只有 `ivor2662`、`ivorchen-cyber`。
- 未完成：
  - Muse、ChatGPT 的能力回報與同一 commit 測試值（問卷見 M1_INVENTORY.md §2.4）。
  - Ivor 的設定確認 1-a～1-g（M1_INVENTORY.md §1.2）。
- 需要決定（ivor）：
  - 【待確認】SM-03：是否核可在本 PR 的 `docs/agents/README.md` 加一行索引（超出原允許範圍，需明確核可）。
  - M1 決策 D1–D6（M1_INVENTORY.md §7）。
- 請下一位：
  1. chatgpt：依問卷在 PR 留言獨立回報；並審查報告。
  2. muse：依問卷回報（PR 留言或經 Ivor 轉達）。
  3. ivor：提供 1-a～1-g 的去識別化文字摘要。
- 不要做：
  - 不推送到本分支；不合併；不建立 Token、App、帳號；不修改設定；不開始 M1 下一步。
