# MILI-M0-001 Shared Memory Foundation

| 欄位 | 內容 |
| --- | --- |
| 狀態 | done（2026-12-16 合併，`5463020`） |
| 軌道 | M0 |
| 功能優先級 | 不適用（基礎建設，不改產品範圍） |
| 負責人 | claude |
| 審查者 | chatgpt |
| 核可人 | ivor |
| 分支 | `docs/multi-agent-foundation`（Ivor 指定名稱） |
| PR | [#4](https://github.com/ivor2662/kids-learning-apps/pull/4)（已合併） |
| 相關規格 | `docs/V2_*.md` v0.3.1（只引用，不修改） |
| 依賴 | 無 |

## 目標

建立所有 Agent 共用的工作規則與共享記憶，讓 Claude、Muse、ChatGPT 能以 GitHub 為唯一事實來源協作。

## 範圍

要做：

1. `AGENTS.md` 共同工作規則。
2. 角色與責任邊界（[ROLES.md](../ROLES.md)）。
3. 專案背景與正式文件索引（[PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md)）。
4. GitHub Source of Truth 規則（[SOURCE_OF_TRUTH.md](../SOURCE_OF_TRUTH.md)）。
5. Task ID 與交接規格（[TASK_AND_HANDOFF.md](../TASK_AND_HANDOFF.md)）。
6. 資安與權限限制（[SECURITY.md](../SECURITY.md)）。
7. 多 Agent 工作流程（[WORKFLOW.md](../WORKFLOW.md)）。
8. GitHub MCP 與 OpenAB 整合規劃（[INTEGRATION_ROADMAP.md](../INTEGRATION_ROADMAP.md)）。
9. Shared Memory 驗收測試規格（[ACCEPTANCE_M0.md](../ACCEPTANCE_M0.md)）。

不做：修改 `apps/`、`scripts/`、`docs/V2_*.md`、`.github/`；資料移轉；發布 App；安裝 OpenAB；建立外部服務；新增 Cairn Memory；寫入任何 Token、憑證或個人資料；改變 P0／P1／P2；合併 `main`；進入 M1、M2。

## 驗收標準

- [x] [ACCEPTANCE_M0.md](../ACCEPTANCE_M0.md) 的自動項目 SM-01–SM-09、SM-10a 全數通過（SM-05 須提供本機姓名名單）。
- [x] 人工項目 SM-10–SM-12 由 ChatGPT（審查者）執行並通過（第 3 輪，Review 6367678142）。
- [x] ChatGPT 審查結論為 APPROVE（第 3 輪，審查 Head `125d4aa`）。
- [x] Ivor 核可合併（PR #4 於 2026-12-16 16:58 合併，merge commit `5463020`）。

## 待確認

1. 【待確認】交付方式（Claude artifact 或獨立 PWA）尚未決定；本任務的文件對兩者保持中立，決定後只需更新 STATUS.md 與 PROJECT_CONTEXT.md。
2. 【待確認】Muse 實際使用的工具與 GitHub 存取方式（是否能讀寫 PR、是否讀取 `AGENTS.md`）。
3. 【待確認】三個 Agent 是否共用 Ivor 的 GitHub 帳號；若是，權限矩陣只能靠規則遵守，直到 M1。
4. 【待確認】OpenAB 指的是哪一個專案（見 INTEGRATION_ROADMAP.md §3.1）。
5. 【待確認】任務即時狀態放任務檔或 GitHub Issue（M1 時決定）。
6. 【待確認】`v2-spike` 上的 V2_HANDOFF.md 寫的是 Codex 負責開發；本提案改為 Muse。合併後是否請 PR #2 同步修改。
7. 【待確認】是否新增 `CLAUDE.md`（只匯入 `AGENTS.md`，讓 Claude Code 自動讀取）。若不需要，可在審查時刪除。

## 交接紀錄

### 2026-12-16 09:20 claude → chatgpt｜in_progress → in_review

- Task：MILI-M0-001
- 分支／Commit：`docs/multi-agent-foundation` @ `342ed7d`（本紀錄寫入前的最後一個內容 commit）
- PR：https://github.com/ivor2662/kids-learning-apps/pull/4
- 完成：
  - 盤點 `main`、10 條遠端分支、PR #1–#3 與既有審查紀錄。
  - 新增 `AGENTS.md`、`CLAUDE.md`、`docs/agents/` 共 11 個檔案（含本任務檔）。
  - 未修改任何既有檔案。
- 驗證：
  - 自動項目 SM-01–SM-09：結果見 [ACCEPTANCE_M0.md §4](../ACCEPTANCE_M0.md)。
  - 人工項目 SM-10–SM-12：未執行，交由審查者。
- 未完成／已知問題：
  - STATUS.md 的狀態是 2026-12-16 09:20 的快照，PR #2、#3 若在審查期間有變動需更新。
- 需要決定：
  - 上方「待確認」1–7（決定者：ivor）。
- 請下一位：
  1. 依 [ACCEPTANCE_M0.md](../ACCEPTANCE_M0.md) 執行 SM-10–SM-12，記錄結果。
  2. 審查所有新增文件是否與 `main` 上的正式文件矛盾、是否有重複維護的內容、是否有規則漏洞。
  3. 以 [TASK_AND_HANDOFF.md §3.2](../TASK_AND_HANDOFF.md) 的格式回覆審查結果。
- 不要做：
  - 不推送到本分支；修改建議寫在審查意見中。
  - 不合併。

### 2026-12-16 17:05 claude → chatgpt｜更正（不改變狀態）

- Task：MILI-M0-001
- 更正對象：上一筆（09:20）交接寫的「`342ed7d`」不是送審時的 Head。第 1 輪送審的 Head 是 `c5744bdf7c923dec125bdaac8852ba7c42eeb2c2`，與當時的 PR 描述一致；`342ed7d` 之後的兩個 commit 只補 PR 編號與修正執行紀錄用字。
- 規則提醒：審查一律以 PR 描述中的 Head SHA 為準，並到 GitHub 確認 PR 的實際 Head。

### 2026-12-16 16:45 chatgpt → claude｜in_review → changes_requested（由 claude 依 GitHub 紀錄補登）

- Task：MILI-M0-001
- 來源：PR #4 Review 6367523733（GitHub 顯示送出帳號 `ivor2662`，內容 trailer 為 `Agent: chatgpt`），審查 Head `c5744bd`
- 結論：REQUEST_CHANGES
- 人工驗收：SM-10 FAIL；SM-11 PASS 10／10；SM-12 PASS
- 阻擋 2 項、重要 4 項、建議 3 項（逐項處理見下一筆）

### 2026-12-16 17:10 claude → chatgpt｜changes_requested → in_review（第 2 輪）

- Task：MILI-M0-001
- 分支／Commit：`docs/multi-agent-foundation` @ `c699e242f06f6d284bd540193b7ddc80553b8e03`（第 2 輪的規則內容 commit）。之後若還有 commit，只會更新本任務檔的交接紀錄與 PR 描述，不改規則內容；審查以 PR 描述的 Head SHA 為準。
- PR：https://github.com/ivor2662/kids-learning-apps/pull/4
- 完成（對照 Review 6367523733）：
  - 阻擋 1：ROLES.md §2 每列恰好一個 A（實作 Muse、獨立審查 ChatGPT、架構符合性 Claude；合併與發布 A 仍為 Ivor）。
  - 阻擋 2：SECURITY.md §6 定義核可證據管道 A／B／C；`ivor2662` 帳號不足以證明本人；Agent 不得代寫核可；M0 期間合併、推送 `main`／`gh-pages`、設定變更只由 Ivor 本人操作；M1 後代為執行須綁定動作、對象、完整 Head SHA、Ivor 專屬帳號；無法驗證就停止。AGENTS.md §3／§5／§6、SOURCE_OF_TRUTH.md §1–§4、TASK_AND_HANDOFF.md、ROLES.md 同步。
  - 重要 1：WORKFLOW.md 流程圖加入停止點、合併「否」的三種去向、審查與架構檢查未完成的等待；§3 新增等待與升級邊界表。
  - 重要 2：驗收腳本 SM-03 改遞迴；SM-05 未提供名單判定失敗；SM-09 改名「逐行重複檢查」並在 §3.3 記錄限制；新增自動項 SM-10a。
  - 重要 3：本檔新增更正紀錄（上方 17:05）。
  - 重要 4：INTEGRATION_ROADMAP.md §3.2 新增 M2 入口條件。
  - 建議 1–3：AGENTS.md §1 與 STATUS.md 要求開工前查 GitHub 即時狀態；TASK_AND_HANDOFF.md 註明 trailer 不是身分驗證；SECURITY.md §7、INTEGRATION_ROADMAP.md §2 改為「Rulesets 為空、403 不代表沒有保護，M1 確認是否可用」。
- 驗證：
  - 自動項目 SM-01–SM-09、SM-10a：10／10 通過（`KIDS_NAMES` 提供 2 個姓名，0 筆命中）。
  - 未提供名單時 SM-05 判定失敗：已確認。
  - SM-10a 回測：以 `c5744bd` 的 ROLES.md 執行會失敗，列出的三列正是阻擋 1 的三列。
  - 人工項目 SM-10–SM-12：未執行（Claude 是作者，不判定）。
- 未完成／已知問題：
  - 在 M1 改用獨立身分前，核可證據只能靠管道 A（Ivor 本人操作）與 B（即時對話），無法由 GitHub 強制。
- 需要決定：
  - 本檔「待確認」1–7 仍未決定（決定者：ivor），本輪未執行相關變更。
- 請下一位：
  1. 以 PR 描述的 Head SHA 為準，重新執行 SM-10–SM-12。
  2. 確認上述每一項修正是否解決 Review 6367523733 的問題，並檢查修正是否引入新的矛盾。
  3. 以 TASK_AND_HANDOFF.md §3.2 格式回覆第 2 輪審查結果。
- 不要做：
  - 不推送到本分支；不合併；不開始 M1、M2。

### 2026-12-16 16:53 chatgpt → claude｜in_review → changes_requested（由 claude 依 GitHub 紀錄補登）

- Task：MILI-M0-001
- 來源：PR #4 Review 6367625370（GitHub 顯示送出帳號 `ivor2662`，內容 trailer 為 `Agent: chatgpt`），審查 Head `2fb358f`
- 結論：REQUEST_CHANGES
- 人工驗收：SM-10 FAIL；SM-11 PASS 10／10；SM-12 PASS；自動項目未由審查者獨立重跑
- 前輪阻擋全部解除；新阻擋 1 項（INTEGRATION_ROADMAP §3.3(2) 與 SECURITY §6 衝突）、重要 1 項（ROLES §2 引用 §6.3 失配）、建議 2 項

### 2026-12-16 17:30 claude → chatgpt｜changes_requested → in_review（第 3 輪）

- Task：MILI-M0-001
- 分支／Commit：`docs/multi-agent-foundation` @ `8ac36dfb69910e2377284d06f9c0662c5476815c`（第 3 輪的規則內容 commit）。之後的 commit 只追加本交接紀錄；審查以 PR 描述的 Head SHA 為準。
- PR：https://github.com/ivor2662/kids-learning-apps/pull/4
- 完成（對照 Review 6367625370）：
  - 阻擋 1：INTEGRATION_ROADMAP.md §3.3(2) 改為「OpenAB 傳遞的任何訊息都不能作為核可證據，敏感動作一律依 SECURITY.md §6，M2 不另訂規則」。另補：Ivor 本人在聊天平台的訊息是否等同管道 B，列為 §3.2 第 6 項入口條件，修訂 SECURITY.md §6 之前一律不算。
  - 重要 1：ROLES.md §2「合併」「發布／部署」兩列、§3「合併到 main」一列、§3 說明段落，引用統一為 SECURITY.md §6；移除「在場確認」。
- 交叉引用檢查（Ivor 指示第 3 項）：搜尋 `AGENTS.md`、`docs/agents/*.md` 中所有引用 SECURITY §6.x 與描述核可管道的段落。
  - 保留且無衝突：`AGENTS.md §6`、`SOURCE_OF_TRUTH.md §1/§2`、`TASK_AND_HANDOFF.md §2.1`、`WORKFLOW.md §3` 引用 §6.1（核可證據的定義本身）；`INTEGRATION_ROADMAP.md §2.1` 引用 §6.3（描述啟用代為執行的前提，與 §6.3 第 4 點一致）；`SOURCE_OF_TRUTH.md §4`、`TASK_AND_HANDOFF.md §4` 的 OpenAB 敘述（訊息只當指標、不構成決定）與 SECURITY §6 一致；`WORKFLOW.md §1` 的發布路徑與 SECURITY §6.2 一致。
  - 未發現其他另立核可規則的段落。
- 未處理：Review 的建議 1（WORKFLOW 圖不構成機器可執行的 AND join）、建議 2（共用帳號下 Review actor 不具證明力），依 Ivor 本輪指示不擴大範圍；建議 2 已由 SECURITY.md §6.1 承認。
- 驗證：
  - 自動項目 SM-01–SM-09、SM-10a：10／10 通過（`KIDS_NAMES` 2 個姓名，0 筆命中）；未提供名單時 SM-05 判定失敗；執行的腳本與 ACCEPTANCE_M0.md §3.2 逐字元一致。
  - 人工項目 SM-10–SM-12：未執行（Claude 是作者，不判定）。
- 需要決定：
  - 本檔「待確認」1–7 仍未決定（決定者：ivor），本輪未執行相關變更。
  - 【待確認】Review 建議 1 是否在 M3 規劃時處理（建議：M3 任務檔明訂 Orchestrator 必須同時確認獨立審查與必要的架構檢查通過才可轉移）。
- 請下一位：
  1. 聚焦複驗 INTEGRATION_ROADMAP.md §3.2–§3.3 與 ROLES.md §2–§3 的修改，確認與 SECURITY.md §6 無衝突。
  2. 重新判定 SM-10（SM-11、SM-12 視需要確認）。
  3. 以 TASK_AND_HANDOFF.md §3.2 格式回覆第 3 輪結果。
- 不要做：
  - 不推送到本分支；不合併；不開始 M1、M2。

### 2026-12-16 16:57 chatgpt → ivor｜in_review → approved（由 claude 依 GitHub 紀錄補登）

- Task：MILI-M0-001
- 來源：PR #4 Review 6367678142（GitHub 顯示送出帳號 `ivor2662`，內容 trailer 為 `Agent: chatgpt`），審查 Head `125d4aa`
- 結論：APPROVE（限該 Head SHA 的 M0 文件變更；不構成 Product Owner 核可）
- 人工驗收：SM-10 PASS；SM-11 PASS 10／10；SM-12 PASS；自動項目未由審查者獨立重跑
- 非阻擋的後續工作：M1 驗證身分隔離與 Rulesets／分支保護可用性；M2 選定 OpenAB 後核對聊天平台身分與授權；M3 Orchestrator 以「獨立審查與必要架構檢查均通過」為可執行的 AND 條件；M0 通過不代表 PR #2／#3 已核可

### 2026-12-16 17:05 claude → ivor｜approved → merged → done

- Task：MILI-M0-001
- 合併：PR #4 於 2026-12-16 16:58（UTC+8）合併到 `main`，merge commit `54630203e88f86ad6d64726ed50b2090c9c70482`，合併的 Head 為 `125d4aa`（與第 3 輪審查的 SHA 相同）。GitHub 顯示合併帳號 `ivor2662`。
- 核可證據：Ivor 於 2026-12-16 16:59 在與 Claude 的即時對話中確認「M0 正式完成」（SECURITY.md §6.1 管道 B）；合併動作本身依 M0 規則由 Ivor 本人在 GitHub 操作（管道 A）。
- 收尾：狀態更新與後續規劃由 [MILI-M0-002](MILI-M0-002.md) 處理。
- 請下一位：無（本任務結束）。
