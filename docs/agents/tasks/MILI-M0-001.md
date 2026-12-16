# MILI-M0-001 Shared Memory Foundation

| 欄位 | 內容 |
| --- | --- |
| 狀態 | in_review |
| 軌道 | M0 |
| 功能優先級 | 不適用（基礎建設，不改產品範圍） |
| 負責人 | claude |
| 審查者 | chatgpt |
| 核可人 | ivor |
| 分支 | `docs/multi-agent-foundation`（Ivor 指定名稱） |
| PR | [#4](https://github.com/ivor2662/kids-learning-apps/pull/4) |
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

- [ ] [ACCEPTANCE_M0.md](../ACCEPTANCE_M0.md) 的自動項目 SM-01–SM-09、SM-10a 全數通過（SM-05 須提供本機姓名名單）。
- [ ] 人工項目 SM-10–SM-12 由 ChatGPT（審查者）執行並通過。
- [ ] ChatGPT 審查結論為 APPROVE（或所有阻擋問題已修正）。
- [ ] Ivor 核可合併。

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
