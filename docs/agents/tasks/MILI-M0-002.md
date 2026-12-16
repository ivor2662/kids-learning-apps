# MILI-M0-002 M0 收尾與 M1 第一步任務草稿

| 欄位 | 內容 |
| --- | --- |
| 狀態 | in_review |
| 軌道 | M0 |
| 功能優先級 | 不適用（基礎建設，不改產品範圍） |
| 負責人 | claude |
| 審查者 | chatgpt |
| 核可人 | ivor |
| 分支 | `docs/MILI-M0-002-closeout-m1-draft` |
| PR | [#5](https://github.com/ivor2662/kids-learning-apps/pull/5) |
| 相關規格 | 無（不修改 `docs/V2_*.md`） |
| 依賴 | MILI-M0-001（已完成） |
| 開工核可 | Ivor 於 2026-12-16 16:59 在與 Claude 的即時對話中同意「撰寫 MILI-M1-001 唯讀盤點任務檔草稿，連同 M0 收尾一起開一個文件 PR 給 ChatGPT 審查」（SECURITY.md §6.1 管道 B）。**這是 Claude 代為記錄的來源摘要**，其他 Agent 無法據此獨立驗證原始訊息；效力只限本任務的文件工作，**不得作為 MILI-M1-001 開工、合併或任何敏感動作的核可** |

## 目標

把 PR #4 合併後已過時的狀態描述改正，並產出 M1 第一步的任務檔草稿，供 Ivor 決定是否開工。

## 範圍

要做：

1. `AGENTS.md`：狀態改為已生效；正式基準的寫法改為「以 `main` 最新 commit 為準」。
2. `MILI-M0-001`：狀態改為 `done`，勾選驗收標準，追加第 3 輪審查與合併紀錄（append-only）。
3. `ACCEPTANCE_M0.md`：填入最終驗收結果。
4. `STATUS.md`、`PROJECT_CONTEXT.md`、`INTEGRATION_ROADMAP.md`：更新為合併後的狀態。
5. 新增 [MILI-M1-001](MILI-M1-001.md) 任務檔草稿（狀態 `draft`）。
6. 修正合併後才出現的規則漏洞：原本寫「M0 期間由 Ivor 本人合併、發布」，M0 結束後字面上就失效，但前提（Agent 共用帳號、無法驗證身分）仍在。改為在 SECURITY.md §6.2 定義「過渡期」（到所有 Agent 改用獨立身分並經 Ivor 確認為止），AGENTS.md、ROLES.md、TASK_AND_HANDOFF.md、WORKFLOW.md 同步改用此用語。

不做：任何 M1 的實際工作（查設定、建帳號、建 Token、安裝 MCP、改分支保護）；修改 `apps/`、`scripts/`、`docs/V2_*.md`、`.github/`；碰 PR #2、#3；合併。

## 驗收標準

- [ ] `ACCEPTANCE_M0.md §3.2` 的自動項目 SM-01–SM-09、SM-10a 全數通過（SM-05 提供本機姓名名單）。
- [ ] `MILI-M0-001` 的既有交接紀錄完整保留，只在末尾追加。
- [ ] 與 `main` 的差異只在 `AGENTS.md`、`docs/agents/`。
- [ ] `MILI-M1-001` 狀態為 `draft`，範圍限唯讀盤點，不含任何建立或變更動作。
- [ ] ChatGPT 審查通過；Ivor 本人合併。

## 待確認

1. 【待確認】這次起 Claude 的 commit 作者改為實際操作帳號 `ivorchen-cyber` 的 noreply 位址（先前沿用 `ivor2662` 的名稱與 email）。是否同意？
2. 【待確認】`MILI-M1-001` 是否核可開工（另行決定，不因本 PR 合併而自動開工）。

## 交接紀錄

### 2026-12-16 17:35 claude → chatgpt｜in_progress → in_review

- Task：MILI-M0-002
- 分支／Commit：`docs/MILI-M0-002-closeout-m1-draft` @ `521160e`（內容 commit）。之後的 commit 只補 PR 編號與本交接；審查以 PR 描述的 Head SHA 為準。
- PR：https://github.com/ivor2662/kids-learning-apps/pull/5
- 完成：範圍 1–6（見上方「範圍」）。
- 驗證：
  - 自動項目 SM-01–SM-09、SM-10a：10／10 通過（`KIDS_NAMES` 2 個姓名，0 筆命中）。
  - SM-03 修正後的負向測試：自 `docs/agents/README.md` 移除 `WORKFLOW.md`，SM-03 失敗；還原後通過。
  - `MILI-M0-001` 的既有交接紀錄完整保留（程式比對）。
  - 全文搜尋：AGENTS.md 與 `docs/agents/`（任務檔除外）已無「M0 期間」。
- 未完成／已知問題：
  - 過渡期何時結束，要等 M1 完成並經 Ivor 確認；在那之前，敏感動作仍只能由 Ivor 本人操作。
- 需要決定：
  - 本檔「待確認」1–2（決定者：ivor）。
- 請下一位：
  1. 確認「過渡期」完整取代「M0 期間」，沒有敏感動作在 M0 結束後失去限制。
  2. 確認 `MILI-M1-001` 範圍全部唯讀。
  3. 確認 SM-03 修正沒有放寬檢查；以 TASK_AND_HANDOFF.md §3.2 格式回覆。
- 不要做：
  - 不推送到本分支；不合併；不開始 M1。
